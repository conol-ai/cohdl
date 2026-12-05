import { describe, expect, it } from "vitest";
import {
  buildModelsDoc,
  locateTarEntry,
  noBodyReason,
  pendingLands,
  scanFootprints,
  SCAN_KEEP_MAX_BYTES,
  sidecarFootprints,
  type ModelsStore,
} from "../src/worker/models";
import { readTar, walkTarStream } from "../src/worker/tar";

// A tar writer mirroring the CLI's (src/registry.rs::pack_tar).
function header(name: string, size: number): Uint8Array {
  const h = new Uint8Array(512);
  const enc = new TextEncoder();
  h.set(enc.encode(name).subarray(0, 100), 0);
  h.set(enc.encode("0000644"), 100);
  h.set(enc.encode(size.toString(8).padStart(11, "0")), 124);
  h[156] = 0x30;
  h.set(enc.encode("ustar"), 257);
  h.set(enc.encode("00"), 263);
  return h;
}

function pack(files: [string, string | Uint8Array][]): Uint8Array {
  const enc = new TextEncoder();
  const parts: Uint8Array[] = [];
  for (const [name, text] of [...files].sort(([a], [b]) => (a < b ? -1 : 1))) {
    const content = typeof text === "string" ? enc.encode(text) : text;
    parts.push(header(name, content.length), content);
    parts.push(new Uint8Array((512 - (content.length % 512)) % 512));
  }
  parts.push(new Uint8Array(1024));
  const out = new Uint8Array(parts.reduce((n, p) => n + p.length, 0));
  let off = 0;
  for (const p of parts) {
    out.set(p, off);
    off += p.length;
  }
  return out;
}

/// The bytes as a stream of deliberately awkward chunk sizes, so every header
/// and every entry straddles a chunk boundary somewhere.
function chunked(bytes: Uint8Array, sizes = [1, 7, 511, 513, 1000, 3]): ReadableStream<Uint8Array> {
  let off = 0;
  let i = 0;
  return new ReadableStream({
    pull(controller) {
      if (off >= bytes.length) return controller.close();
      const n = sizes[i++ % sizes.length];
      controller.enqueue(bytes.slice(off, off + n));
      off += n;
    },
  });
}

describe("walkTarStream", () => {
  const tar = pack([
    ["cohdl.toml", "[package]\n"],
    ["models/A.step", "x".repeat(1300)],
    ["src/a.cohdl", "footprint A {}\n"],
    ["docs/empty.md", ""],
  ]);

  it("finds every entry at the offsets the buffered reader sees, keeping only what is asked", async () => {
    const walk = await walkTarStream(chunked(tar), (name) => name.endsWith(".cohdl"));
    const buffered = readTar(tar);
    expect(walk.entries.map((e) => e.name)).toEqual([...buffered.keys()]);
    for (const e of walk.entries) {
      expect(tar.slice(e.offset, e.offset + e.size)).toEqual(buffered.get(e.name));
    }
    expect([...walk.kept.keys()]).toEqual(["src/a.cohdl"]);
    expect(new TextDecoder().decode(walk.kept.get("src/a.cohdl"))).toBe("footprint A {}\n");
  });

  it("reads the whole archive up to its end block — the honest cost", async () => {
    const walk = await walkTarStream(chunked(tar), () => false);
    // Everything but the second of the two zero blocks.
    expect(walk.bytesRead).toBe(tar.length - 512);
  });

  it("rejects a truncated entry", async () => {
    await expect(walkTarStream(chunked(tar.slice(0, 1200)), () => true)).rejects.toThrow(/truncated/);
  });

  it("rejects path traversal", async () => {
    await expect(walkTarStream(chunked(pack([["../x", "y"]])), () => true)).rejects.toThrow(/escapes/);
  });
});

describe("scanFootprints", () => {
  it("reads the clause in every form the grammar allows", () => {
    const src = `
// footprint Commented { model "no.step" }
pub footprint Plain {
    pad 1: P at (0mm, 0mm)
    model "models/plain.step"
}
pub footprint Moved {
    courtyard rect at (0mm, 0mm) size (1mm, 1mm)
    model "models/moved.STEP" at (0.5mm, -1.25mm, 0.1mm) rotate (0, 90, 270)
}
pub footprint Bare {
    pad 1: P at (0mm, 0mm)
}
pub part X: D {
    footprint: Plain
}
`;
    expect(scanFootprints(src)).toEqual([
      { name: "Plain", model: { path: "models/plain.step", transform: { at: [0, 0, 0], rotate: [0, 0, 0] } } },
      {
        name: "Moved",
        model: { path: "models/moved.STEP", transform: { at: [0.5, -1.25, 0.1], rotate: [0, 90, 270] } },
      },
      { name: "Bare", model: null },
    ]);
  });

  it("reports a transform it cannot read exactly as unread, never as a guess", () => {
    const src = `footprint E {\n model "m.step" at (H / 2, 0mm, 0mm)\n pad 1: P at (0mm, 0mm)\n}\nfootprint F { model "f.step" }`;
    expect(scanFootprints(src)).toEqual([
      { name: "E", model: { path: "m.step", transform: null } },
      { name: "F", model: { path: "f.step", transform: { at: [0, 0, 0], rotate: [0, 0, 0] } } },
    ]);
  });
});

describe("shipped records", () => {
  it("quotes the no-body reason line verbatim", () => {
    const md = "# X — no body\n\nIntro.\n\n- Reason: No part sits on this land.\n- Other: y\n";
    expect(noBodyReason(md)).toBe("No part sits on this land.");
    expect(noBodyReason("# X\n\nNo reason line.\n")).toBeNull();
  });

  it("reads only this package's pending paragraph, never the release-wide list", () => {
    const doc = [
      "# Release status: `connectors` 0.5.0",
      "",
      "## This package's lands",
      "",
      "14 lands: 2 with a 3D body, 1 with a written reason they cannot have one, 11 pending.",
      "",
      "Pending (unfinished: no body, and no established reason): `FP_A`, `FP_B`,",
      "`FP_C`.",
      "",
      "Each no-body reason is in `models/<LAND>.no-body.md`: `FP_DEBUG`.",
      "",
      "## Pending lands outside this release",
      "",
      "Pending (x): `FP_OTHER`",
      "- `switches` 0.1.3: `FP_CK`",
    ].join("\n");
    expect([...pendingLands(doc)].sort()).toEqual(["FP_A", "FP_B", "FP_C"]);
  });
});

describe("sidecarFootprints", () => {
  it("is null for a v1 sidecar, which cannot say a footprint has no clause", () => {
    expect(sidecarFootprints({ schema_version: 1, items: [] })).toBeNull();
  });

  it("reads RFC-035 §5's per-footprint model object from a v2 sidecar", () => {
    const doc = {
      schema_version: 2,
      items: [
        {
          kind: "footprint",
          file: "src/f.cohdl",
          name: "A",
          footprint: { model: { path: "models/a.step", offset: ["0", "-1.5", "0.25"], rotate: [0, 0, 90] } },
        },
        { kind: "footprint", file: "src/f.cohdl", name: "B", footprint: { model: { path: "models/b.step" } } },
        { kind: "footprint", file: "src/f.cohdl", name: "C", footprint: {} },
        { kind: "part", file: "src/f.cohdl", name: "P" },
      ],
    };
    expect(sidecarFootprints(doc)).toEqual([
      { file: "src/f.cohdl", name: "A", model: { path: "models/a.step", transform: { at: [0, -1.5, 0.25], rotate: [0, 0, 90] } } },
      { file: "src/f.cohdl", name: "B", model: { path: "models/b.step", transform: { at: [0, 0, 0], rotate: [0, 0, 0] } } },
      { file: "src/f.cohdl", name: "C", model: null },
    ]);
  });
});

// --- the route's logic over a fake store -------------------------------------------

const STATUS = [
  "# Release status: `pkg` 1.0.0",
  "",
  "## This package's lands",
  "",
  "Pending (unfinished: no body, and no established reason): `FP_PENDING`.",
  "",
].join("\n");

const SOURCE = `
pub footprint FP_BODY { model "models/FP_BODY.step" at (0mm, 0mm, 0.1mm) }
pub footprint FP_REASON { pad 1: P at (0mm, 0mm) }
pub footprint FP_PENDING { pad 1: P at (0mm, 0mm) }
pub footprint FP_SILENT { pad 1: P at (0mm, 0mm) }
`;

function fakeStore(
  objects: Record<string, Uint8Array>,
  row = { r2_key: "pkg/pkg/1.0.0.tar", api_docs_size: null as number | null, api_docs_r2_key: null as string | null },
): ModelsStore & { streams: number } {
  const store = {
    streams: 0,
    version: async () => row,
    stream: async (key: string) => {
      store.streams++;
      return objects[key] ? chunked(objects[key]) : null;
    },
    bytes: async (key: string, offset: number, length: number) =>
      objects[key] ? objects[key].slice(offset, offset + length) : null,
  };
  return store;
}

describe("buildModelsDoc", () => {
  const tar = pack([
    ["cohdl.toml", "[package]\n"],
    ["docs/RELEASE-STATUS.md", STATUS],
    ["models/FP_BODY.step", "ISO-10303-21;\n"],
    ["models/FP_REASON.no-body.md", "# FP_REASON\n\n- Reason: The land carries no part.\n"],
    ["src/footprints.cohdl", SOURCE],
  ]);
  const row = { r2_key: "t", api_docs_size: null, api_docs_r2_key: null };

  it("tells the four states apart from the published bytes, in one walk", async () => {
    const store = fakeStore({ t: tar });
    const r = await buildModelsDoc(store, "pkg", "1.0.0", null, row);
    expect(r.ok).toBe(true);
    if (!r.ok) return;
    expect(store.streams).toBe(1);
    expect(r.doc.source).toBe("source-scan");
    expect(r.doc.status_document).toBe("docs/RELEASE-STATUS.md");
    const by = Object.fromEntries(r.doc.lands.map((l) => [l.name, l]));
    expect(by.FP_BODY).toMatchObject({
      state: "model",
      path: "models/FP_BODY.step",
      transform: { at: [0, 0, 0.1], rotate: [0, 0, 0] },
      viewable: true,
    });
    const blob = (by.FP_BODY as { blob: { offset: number; size: number } }).blob;
    expect(new TextDecoder().decode(tar.slice(blob.offset, blob.offset + blob.size))).toBe("ISO-10303-21;\n");
    expect(by.FP_REASON).toEqual({
      file: "src/footprints.cohdl",
      name: "FP_REASON",
      state: "no-body",
      reason: "The land carries no part.",
      record: "models/FP_REASON.no-body.md",
    });
    expect(by.FP_PENDING).toMatchObject({ state: "pending", status_document: "docs/RELEASE-STATUS.md" });
    // Not modelled, no record, not named pending: nothing is claimed.
    expect(by.FP_SILENT).toEqual({ file: "src/footprints.cohdl", name: "FP_SILENT", state: "none" });
  });

  it("without a status document, an unmodelled land is never called pending", async () => {
    const old = pack([["src/footprints.cohdl", SOURCE]]);
    const r = await buildModelsDoc(fakeStore({ t: old }), "pkg", "0.1.0", null, row);
    expect(r.ok && r.doc.status_document).toBeNull();
    expect(r.ok && r.doc.lands.map((l) => l.state)).toEqual(["model", "none", "none", "none"]);
  });

  it("prefers a v2 sidecar's model object and does not scan sources", async () => {
    const sidecar = new TextEncoder().encode(
      JSON.stringify({
        schema_version: 2,
        generator: "cohdl 0.12.0",
        items: [
          {
            kind: "footprint",
            file: "src/footprints.cohdl",
            name: "FP_BODY",
            footprint: { model: { path: "models/FP_BODY.step", offset: ["0", "0", "0.2"], rotate: [0, 0, 0] } },
          },
          { kind: "footprint", file: "src/footprints.cohdl", name: "FP_REASON", footprint: {} },
        ],
      }),
    );
    const r = await buildModelsDoc(fakeStore({ t: tar, s: sidecar }), "pkg", "1.0.0", "s", {
      r2_key: "t",
      api_docs_size: sidecar.length,
    });
    expect(r.ok).toBe(true);
    if (!r.ok) return;
    expect(r.doc.source).toBe("api-docs");
    expect(r.doc.lands.map((l) => [l.name, l.state])).toEqual([
      ["FP_BODY", "model"],
      ["FP_REASON", "no-body"],
    ]);
    expect(r.doc.lands[0]).toMatchObject({ transform: { at: [0, 0, 0.2] } });
  });

  it("falls back to the scan for a v1 sidecar", async () => {
    const sidecar = new TextEncoder().encode('{"schema_version":1,"generator":"cohdl 0.11.0","items":[]}');
    const r = await buildModelsDoc(fakeStore({ t: tar, s: sidecar }), "pkg", "1.0.0", "s", {
      r2_key: "t",
      api_docs_size: sidecar.length,
    });
    expect(r.ok && r.doc.source).toBe("source-scan");
    expect(r.ok && r.doc.lands).toHaveLength(4);
  });

  it("refuses, rather than buffers, more source than the bound", async () => {
    const big = pack([["src/huge.cohdl", new Uint8Array(SCAN_KEEP_MAX_BYTES + 1)]]);
    const r = await buildModelsDoc(fakeStore({ t: big }), "pkg", "1.0.0", null, row);
    expect(r).toMatchObject({ ok: false, status: 422 });
  });
});

describe("locateTarEntry", () => {
  const tar = pack([
    ["models/A.step", "AAAA"],
    ["models/B.step", "BBBB"],
  ]);
  const store = fakeStore({ t: tar });

  it("accepts the offset /api/models handed out and returns the size", async () => {
    expect(await locateTarEntry(store, "t", "models/A.step", 512)).toBe(4);
    expect(await locateTarEntry(store, "t", "models/B.step", 1536)).toBe(4);
  });

  it("refuses an offset whose header names another file, or no header at all", async () => {
    expect(await locateTarEntry(store, "t", "models/A.step", 1536)).toBeNull();
    expect(await locateTarEntry(store, "t", "models/A.step", 1024)).toBeNull();
    expect(await locateTarEntry(store, "t", "models/A.step", 0)).toBeNull();
    expect(await locateTarEntry(store, "t", "models/A.step", 513)).toBeNull();
  });
});
