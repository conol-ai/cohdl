import hashlib
import io
import json
import struct
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import publish_package as pp

BODY_A = b"ISO-10303-21; body A\n"
BODY_B = b"ISO-10303-21; body B\n"
BODY_C = b"ISO-10303-21; body C\n"
SHA = {k: hashlib.sha256(v).hexdigest() for k, v in {"A": BODY_A, "B": BODY_B, "C": BODY_C}.items()}


def make_tar(files):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as t:
        for name, data in files:
            info = tarfile.TarInfo(name)
            info.size = len(data)
            t.addfile(info, io.BytesIO(data))
    raw = buf.getvalue()
    offsets = {}
    with tarfile.open(fileobj=io.BytesIO(raw)) as t:
        for m in t.getmembers():
            offsets[m.name] = (m.offset_data, m.size)
    return raw, offsets


def glb(source_sha):
    doc = json.dumps({"asset": {"version": "2.0", "extras": {"source_sha256": source_sha}}}).encode()
    doc += b" " * ((4 - len(doc) % 4) % 4)
    return b"glTF" + struct.pack("<II", 2, 20 + len(doc)) + struct.pack("<I", len(doc)) + b"JSON" + doc


ABSENT = object()  # an `api_docs` value meaning "the row carries no such key"


class FakeRegistry:
    """A fabricated registry: one package, three bodies and two lands that expect no mesh."""

    def __init__(self, meshes, api_docs=True, list_version=True):
        self.api_docs = api_docs
        self.list_version = list_version
        self.json_paths = []
        self.tar, off = make_tar([
            ("cohdl.toml", b"[package]\n"),
            ("models/A.step", BODY_A),
            ("models/B.step", BODY_B),
            ("models/C.step", BODY_C),
        ])
        self.off = off

        def body(name):
            o, s = off[f"models/{name}.step"]
            return {"state": "model", "name": f"FP_{name}", "path": f"models/{name}.step",
                    "viewable": True, "blob": {"offset": o, "size": s}}

        self.models = {"lands": [
            body("A"), body("B"), body("C"),
            {"state": "no-body", "name": "FP_REASON", "reason": "No part sits on this land."},
            {"state": "pending", "name": "FP_PENDING"},
        ]}
        self.meshes = meshes  # path -> (served X-Source-Sha256, GLB bytes) or absent
        self.tar_fetches = 0

    def json(self, path):
        self.json_paths.append(path)
        if path.startswith("/api/models?"):
            return self.models
        if path.startswith("/api/search?"):
            tier = path.rsplit("tier=", 1)[1]
            return {"results": [{"name": "pkg"}] if tier == "official" else [], "truncated": False}
        if path == "/api/packages/pkg":
            newest = {"version": "1.0.0"}
            if self.api_docs is not ABSENT:
                newest["api_docs"] = self.api_docs
            rows = [newest] if self.list_version else []
            return {"versions": rows + [{"version": "0.9.0", "api_docs": False}]}
        raise pp.RegistryError(path)

    def bytes(self, path):
        assert path == "/packages/pkg/1.0.0.tar", path
        self.tar_fetches += 1
        return self.tar

    def mesh(self, path):
        for name in "ABC":
            if f"path=models%2F{name}.step" in path:
                if name not in self.meshes:
                    return 404, {}, b'{"error":"no mesh"}'
                served, data = self.meshes[name]
                return 200, {"x-source-sha256": served}, data
        return 404, {}, b""


def good(name):
    return (SHA[name], glb(SHA[name]))


class Audit(unittest.TestCase):
    def test_every_body_with_its_own_mesh_passes(self):
        reg = FakeRegistry({n: good(n) for n in "ABC"})
        self.assertEqual(pp.audit_version(reg, "pkg", "1.0.0"),
                         (3, 3, [], {"no-body": 1, "pending": 1}))
        self.assertEqual(reg.tar_fetches, 1)  # one tarball read per version, not per body

    def test_a_body_whose_mesh_is_missing_fails_by_name(self):
        reg = FakeRegistry({"A": good("A"), "C": good("C")})
        bodies, meshes, failures, _ = pp.audit_version(reg, "pkg", "1.0.0")
        self.assertEqual((bodies, meshes), (3, 2))
        self.assertEqual(failures, [f"FP_B: no mesh for its STEP (sha256 {SHA['B']})"])

    def test_a_body_served_another_steps_mesh_fails(self):
        # The header claims the right body but the GLB records another one...
        reg = FakeRegistry({"A": good("A"), "B": (SHA["B"], glb(SHA["A"])), "C": good("C")})
        _, meshes, failures, _ = pp.audit_version(reg, "pkg", "1.0.0")
        self.assertEqual(meshes, 2)
        self.assertEqual(len(failures), 1)
        self.assertIn("FP_B: the mesh served belongs to STEP " + SHA["A"], failures[0])
        # ...and when both header and record name another body.
        reg = FakeRegistry({"A": good("A"), "B": good("C"), "C": good("C")})
        _, _, failures, _ = pp.audit_version(reg, "pkg", "1.0.0")
        self.assertIn("FP_B: the mesh served belongs to STEP " + SHA["C"], failures[0])

    def test_no_body_and_pending_lands_are_never_counted(self):
        reg = FakeRegistry({n: good(n) for n in "ABC"})
        bodies, _, failures, other = pp.audit_version(reg, "pkg", "1.0.0")
        self.assertEqual(bodies, 3)
        self.assertEqual(failures, [])
        self.assertEqual(other, {"no-body": 1, "pending": 1})

    def test_an_offset_that_is_not_the_named_file_fails(self):
        reg = FakeRegistry({n: good(n) for n in "ABC"})
        reg.models["lands"][0]["blob"]["offset"] = reg.off["models/B.step"][0]
        _, _, failures, _ = pp.audit_version(reg, "pkg", "1.0.0")
        self.assertTrue(failures[0].startswith("FP_A: the tarball has no `models/A.step`"))

    def test_verify_only_audits_the_newest_version_of_every_listed_package(self):
        reg = FakeRegistry({"A": good("A"), "C": good("C")})
        out = io.StringIO()
        rc = pp.main(["--verify-only"], client=reg, out=out)
        self.assertEqual(rc, 1)
        text = out.getvalue()
        self.assertIn("1 package version(s); 3 bodies; 2 with a mesh keyed to their STEP; 1 without", text)
        self.assertIn("lands expecting no mesh, as these published versions declare them (pending = named in "
                      "the version's own docs/RELEASE-STATUS.md; not counted): no-body 1, pending 1", text)
        self.assertIn("FAIL pkg@1.0.0 FP_B: no mesh", text)
        out = io.StringIO()
        reg = FakeRegistry({n: good(n) for n in "ABC"})
        self.assertEqual(pp.main(["--verify-only", "pkg@1.0.0"], client=reg, out=out), 0)

    def test_verify_only_never_checks_api_docs(self):
        # Versions published before API docs existed have none; auditing meshes must not fail them.
        reg = FakeRegistry({n: good(n) for n in "ABC"}, api_docs=False)
        out = io.StringIO()
        self.assertEqual(pp.main(["--verify-only"], client=reg, out=out), 0)
        self.assertNotIn("API docs", out.getvalue())


class Publish(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        (self.dir / "cohdl.toml").write_text('[package]\nname = "pkg"\nversion = "1.0.0"\n')

    def test_a_failed_publish_stops_before_meshes(self):
        calls = []
        rc = pp.main([str(self.dir), "--registry", "https://r"], client=FakeRegistry({}),
                     run=lambda cmd, env: calls.append(cmd) or 3, out=io.StringIO())
        self.assertEqual(rc, 3)
        self.assertEqual(len(calls), 1)

    def test_a_failed_conversion_is_still_verified_and_named(self):
        calls = []
        out = io.StringIO()
        rc = pp.main([str(self.dir), "--registry", "https://r"],
                     client=FakeRegistry({"A": good("A"), "C": good("C")}),
                     run=lambda cmd, env: calls.append(cmd) or (0 if cmd[1] == "publish" else 1), out=out)
        self.assertEqual(rc, 1)
        self.assertEqual(calls[1][-2:], ["--upload", "pkg@1.0.0"])
        self.assertIn("FAIL pkg@1.0.0 FP_B", out.getvalue())

    def test_success_needs_every_body_and_never_prints_the_token(self):
        import os
        secret = "tok_SENTINEL_never_printed"
        os.environ["COHDL_TOKEN"] = secret
        try:
            out = io.StringIO()
            rc = pp.main([str(self.dir), "--registry", "https://r"],
                         client=FakeRegistry({n: good(n) for n in "ABC"}),
                         run=lambda cmd, env: 0, out=out)
        finally:
            del os.environ["COHDL_TOKEN"]
        self.assertEqual(rc, 0)
        self.assertNotIn(secret, out.getvalue())
        self.assertIn("pkg@1.0.0: API docs present", out.getvalue())

    def publish_with(self, reg):
        out = io.StringIO()
        rc = pp.main([str(self.dir), "--registry", "https://r"], client=reg, run=lambda cmd, env: 0, out=out)
        return rc, out.getvalue()

    def test_skipped_api_docs_fail_the_publish_with_the_remedy(self):
        # `cohdl publish` exits 0 after printing `api docs: skipped`; every mesh is in place.
        reg = FakeRegistry({n: good(n) for n in "ABC"}, api_docs=False)
        rc, text = self.publish_with(reg)
        self.assertEqual(rc, 1)
        self.assertIn("1 package version(s); 3 bodies; 3 with a mesh keyed to their STEP; 0 without", text)
        self.assertIn("FAIL pkg@1.0.0 has no confirmed API docs: the registry reports `api_docs: false`", text)
        self.assertIn(f"Run `cohdl docs {self.dir} --publish` with a cohdl built in the tree being published", text)
        # The second cause: a package that does not compile on its own merits. Re-running the
        # docs step cannot fix that; the operator is told the fix is a new version.
        self.assertIn("If that command fails too, the failure is in the package, not in the binary: "
                      "pkg@1.0.0 is immutable and already out, so the fix ships as a new patch version "
                      "with the compile fixed.", text)
        # The check reads the web API's version rows, never the per-version endpoint.
        self.assertIn("/api/packages/pkg", reg.json_paths)
        self.assertFalse(any(p.startswith("/packages/") for p in reg.json_paths))

    def test_a_row_without_the_api_docs_field_is_unconfirmed_not_a_pass(self):
        rc, text = self.publish_with(FakeRegistry({n: good(n) for n in "ABC"}, api_docs=ABSENT))
        self.assertEqual(rc, 1)
        self.assertIn("the 1.0.0 row in `/api/packages/pkg` carries no `api_docs` field", text)

    def test_a_version_the_registry_does_not_list_is_unconfirmed(self):
        rc, text = self.publish_with(FakeRegistry({n: good(n) for n in "ABC"}, list_version=False))
        self.assertEqual(rc, 1)
        self.assertIn("`/api/packages/pkg` lists no 1.0.0 row", text)

    def test_an_unreadable_version_list_is_unconfirmed_not_a_crash(self):
        reg = FakeRegistry({n: good(n) for n in "ABC"})
        real_json = reg.json

        def failing_json(path):
            if path == "/api/packages/pkg":
                raise pp.RegistryError(f"{path}: HTTP 503")
            return real_json(path)

        reg.json = failing_json
        rc, text = self.publish_with(reg)
        self.assertEqual(rc, 1)
        self.assertIn("could not read the registry's version rows (/api/packages/pkg: HTTP 503)", text)

    def test_missing_docs_do_not_hide_a_missing_mesh(self):
        # Both failures are named; the mesh/verify result is combined as before.
        rc, text = self.publish_with(FakeRegistry({"A": good("A"), "C": good("C")}, api_docs=False))
        self.assertEqual(rc, 1)
        self.assertIn("FAIL pkg@1.0.0 FP_B: no mesh", text)
        self.assertIn("FAIL pkg@1.0.0 has no confirmed API docs", text)


if __name__ == "__main__":
    unittest.main()
