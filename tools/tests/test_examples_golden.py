"""Exercise the same example-output gate and exit status used by CI."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "examples_golden.sh"

# A tiny compiler stand-in keeps failure cases cheap. CI also runs the gate
# once with the real compiler and library against the full examples.
COMPILER = """#!/bin/sh
set -eu
cd "$2"
test ! -e out
test ! -e deps
test -z "${COHDL_STD+x}"
test "$COHDL_REGISTRY" = http://127.0.0.1:9
test ! -e "$COHDL_HOME/host"
if grep -q "fail-$1" cohdl.toml; then echo "deliberate $1 failure"; exit 7; fi
if [ "$1" = check ]; then exit 0; fi
test "$1" = build
mkdir -p out/3d
cp src/design.cohdl out/board.net
echo model > out/3d/body.step
echo manifest > out/.cohdl-manifest
echo design > design.lock
echo package > cohdl.lock
"""


class ExampleGoldenTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="example with spaces ")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / "examples/board"
        self.out = self.project / "out"
        self.compiler = self.root / "target/debug/cohdl"
        self.compiler.parent.mkdir(parents=True)
        self.compiler.write_text(COMPILER)
        self.compiler.chmod(0o755)
        (self.project / "src").mkdir(parents=True)
        (self.out / "3d").mkdir(parents=True)
        (self.project / "cohdl.toml").write_text("board\n")
        (self.project / "src/design.cohdl").write_bytes(b"net\n")
        (self.project / "cohdl.lock").write_text("package\n")
        (self.project / "design.lock").write_text("design\n")
        (self.out / "board.net").write_bytes(b"net\n")
        (self.out / "3d/body.step").write_text("model\n")
        (self.out / ".cohdl-manifest").write_text("manifest\n")
        self.git("init", "-q")
        self.git("add", "-f", "examples")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True)

    def gate(self, success=False):
        env = dict(os.environ, COHDL_STD="host-override", COHDL_HOME=str(self.root))
        (self.root / "host").touch()
        result = subprocess.run(["sh", SCRIPT, self.root, "test"], env=env,
                                capture_output=True, text=True)
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode == 0, success, output)
        return output

    def test_clean_build_ignores_local_deps_and_optional_exports(self):
        (self.project / "deps").mkdir()
        optional = self.out / "board.kicad_pcb"
        optional.write_text("local")
        self.assertIn("diff: NONE", self.gate(success=True))
        self.assertEqual(optional.read_text(), "local")

    def test_emit_manifest_is_flagged_without_sweeping_a_local_board(self):
        board = self.out / "board.kicad_pcb"
        board.write_text("local edits")
        manifest = self.out / ".cohdl-manifest"
        manifest.write_text("manifest\nout/board.kicad_pcb\n")
        output = self.gate()
        self.assertIn("content differs: out/.cohdl-manifest", output)
        self.assertIn("clean worktree", output)
        self.assertEqual(board.read_text(), "local edits")
        self.assertEqual(manifest.read_text(), "manifest\nout/board.kicad_pcb\n")

    def test_detects_changed_missing_and_obsolete_outputs(self):
        (self.out / "board.net").write_bytes(b"NET\n")
        (self.out / "3d/body.step").unlink()
        (self.out / "obsolete.csv").touch()
        self.git("add", "examples/board/out/obsolete.csv")
        output = self.gate()
        self.assertIn("content differs: out/board.net", output)
        self.assertIn("missing from tracked files: out/3d/body.step", output)
        self.assertIn("no longer generated: out/obsolete.csv", output)

    def test_missing_entire_output_is_not_skipped_even_if_present_locally(self):
        self.git("rm", "-qrf", "--cached", "examples/board/out")
        self.assertIn("missing from tracked files: out/board.net", self.gate())

    def test_manifest_and_rewritten_locks_count_and_checkout_is_untouched(self):
        paths = ["out/.cohdl-manifest", "cohdl.lock", "design.lock"]
        for path in paths:
            (self.project / path).write_text("stale")
        output = self.gate()
        for path in paths:
            self.assertIn(f"content differs: {path}", output)
            self.assertEqual((self.project / path).read_text(), "stale")

    def test_check_and_build_failures_surface_diagnostics(self):
        for phase in ("check", "build"):
            with self.subTest(phase=phase):
                (self.project / "cohdl.toml").write_text(f"fail-{phase}")
                self.assertIn(f"deliberate {phase} failure", self.gate())

    def test_a_later_match_cannot_mask_a_failed_example(self):
        shutil.copytree(self.project, self.root / "examples/second")
        self.git("add", "-f", "examples/second")
        (self.project / "src/design.cohdl").write_text("changed")
        output = self.gate()
        self.assertIn("[test] board diff:", output)
        self.assertIn("[test] second check exit 0 build exit 0; diff: NONE", output)

    def test_orphaned_outputs_fail_even_if_manifest_is_still_on_disk(self):
        self.git("rm", "-qf", "--cached", "examples/board/cohdl.toml")
        self.assertIn("missing tracked cohdl.toml", self.gate())

    def test_empty_checkout_and_missing_binary_fail(self):
        self.git("rm", "-qrf", "--cached", "examples")
        self.assertIn("no tracked example", self.gate())
        self.compiler.unlink()
        self.assertIn("cargo build", self.gate())
