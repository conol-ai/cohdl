import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";
import { CONVERTER_VERSION, PARAMS, sha256Hex, stepToGlb } from "../tools/mesh.mjs";
import {
  handleMeshGet,
  handleMeshPut,
  meshKey,
  readMeshRecord,
  type MeshRecord,
  type MeshStore,
} from "../src/worker/meshes";

// A real published body: sod's SOD-123 (52,836 bytes, sha256 recorded in its
// own provenance record lib/sod/models/SOD3716X135N.step.md).
const STEP_PATH = fileURLToPath(new URL("../../lib/sod/models/SOD3716X135N.step", import.meta.url));
const STEP = new Uint8Array(readFileSync(STEP_PATH));
const STEP_SHA = "b3dc4065573abc72e3d5b4cca0e908f72a24205a41b6284b1f75ccacbe99adf8";

describe("tools/mesh.mjs", () => {
  it("records the exact source, the tool and the counts in the GLB itself", async () => {
    const { glb, record } = await stepToGlb(STEP);
    expect(record.source_sha256).toBe(STEP_SHA);
    expect(record.converter).toBe("occt-import-js");
    expect(record.converter_version).toBe(CONVERTER_VERSION);
    expect(record.params).toEqual({ ...PARAMS });
    expect(record.triangles).toBeGreaterThan(0);
    expect(record.vertices).toBeGreaterThan(0);
    // The server reads the same record back out of the bytes.
    expect(readMeshRecord(glb)).toMatchObject({ source_sha256: STEP_SHA, triangles: record.triangles });
  }, 60_000);

  it("regenerates the same bytes, in this process and in a fresh one", async () => {
    const a = await stepToGlb(STEP);
    const b = await stepToGlb(STEP);
    expect(sha256Hex(b.glb)).toBe(sha256Hex(a.glb));
    const script = `import { readFileSync } from "node:fs";
      const { stepToGlb, sha256Hex } = await import(${JSON.stringify(new URL("../tools/mesh.mjs", import.meta.url).href)});
      const { glb } = await stepToGlb(new Uint8Array(readFileSync(${JSON.stringify(STEP_PATH)})));
      process.stdout.write(sha256Hex(glb));`;
    const fresh = execFileSync(process.execPath, ["--input-type=module", "-e", script], { encoding: "utf8" });
    expect(fresh).toBe(sha256Hex(a.glb));
  }, 120_000);

  it("produces the pinned bytes on every platform CI runs (generated on macOS arm64)", async () => {
    // WebAssembly arithmetic is IEEE-exact and single-threaded here, so the
    // mesh must not depend on the host. If this fails after a deliberate
    // converter or writer change, re-pin it and bump TOOL_VERSION.
    const { glb, record } = await stepToGlb(STEP);
    expect([glb.length, record.vertices, record.triangles]).toEqual([23992, 560, 500]);
    expect(sha256Hex(glb)).toBe("13be88ed124586c8c992a4ea0261c878a7afd6f7ded40b41829ff3102a61f5ed");
  }, 60_000);
});

// --- the routes over a fake store --------------------------------------------------

function header(name: string, size: number): Uint8Array {
  const h = new Uint8Array(512);
  const enc = new TextEncoder();
  h.set(enc.encode(name), 0);
  h.set(enc.encode(size.toString(8).padStart(11, "0")), 124);
  h[156] = 0x30;
  h.set(enc.encode("ustar"), 257);
  return h;
}

function tarOf(name: string, content: Uint8Array): Uint8Array {
  const pad = (512 - (content.length % 512)) % 512;
  const out = new Uint8Array(512 + content.length + pad + 1024);
  out.set(header(name, content.length), 0);
  out.set(content, 512);
  return out;
}

/// A minimal GLB whose record names `sha`.
function glbFor(sha: string, extras: Record<string, unknown> = {}): Uint8Array {
  const json = new TextEncoder().encode(
    JSON.stringify({
      asset: {
        version: "2.0",
        extras: {
          source_sha256: sha,
          tool: "t",
          converter: "occt-import-js",
          converter_version: "0.0.23",
          vertices: 3,
          triangles: 1,
          ...extras,
        },
      },
    }),
  );
  const jsonPad = (4 - (json.length % 4)) % 4;
  const total = 20 + json.length + jsonPad;
  const out = new Uint8Array(total);
  const v = new DataView(out.buffer);
  v.setUint32(0, 0x46546c67, true);
  v.setUint32(4, 2, true);
  v.setUint32(8, total, true);
  v.setUint32(12, json.length + jsonPad, true);
  v.setUint32(16, 0x4e4f534a, true);
  out.set(json, 20);
  out.fill(0x20, 20 + json.length);
  return out;
}

const BODY = new TextEncoder().encode("ISO-10303-21; a body\n");
const BODY_SHA = createHash("sha256").update(BODY).digest("hex");
const TAR = tarOf("models/A.step", BODY);
const target = { pkg: "pkg", version: "1.0.0", path: "models/A.step", offset: 512 };

function store(): MeshStore & { meshes: Map<string, Uint8Array>; records: MeshRecord[] } {
  const meshes = new Map<string, Uint8Array>();
  const records: MeshRecord[] = [];
  return {
    meshes,
    records,
    version: async () => ({ r2_key: "t", api_docs_size: null, api_docs_r2_key: null }),
    stream: async () => null,
    bytes: async (_k, offset, length) => TAR.slice(offset, offset + length),
    packageOwner: async () => 7,
    getMesh: async (key) => {
      const m = meshes.get(key);
      return m ? { body: new Response(m as Uint8Array<ArrayBuffer>).body!, size: m.length } : null;
    },
    putMesh: async (key, glb, record) => {
      meshes.set(key, glb);
      records.push(record);
    },
  };
}

const put = (body: Uint8Array) =>
  new Request("https://x/api/model-mesh", { method: "PUT", body: body as Uint8Array<ArrayBuffer> });

describe("/api/model-mesh", () => {
  it("says no mesh has been generated, naming the STEP it would be made from", async () => {
    const r = await handleMeshGet(store(), target);
    expect(r.status).toBe(404);
    expect(await r.json()).toMatchObject({ source_sha256: BODY_SHA });
    expect(r.headers.get("Cache-Control")).toBe("no-store");
  });

  it("stores a GLB under the sha256 of the published STEP, then serves it", async () => {
    const s = store();
    const glb = glbFor(BODY_SHA);
    const r = await handleMeshPut(s, target, { id: 7 }, put(glb));
    expect(r.status).toBe(200);
    expect([...s.meshes.keys()]).toEqual([meshKey(BODY_SHA)]);
    const g = await handleMeshGet(s, target);
    expect(g.status).toBe(200);
    expect(g.headers.get("Content-Type")).toBe("model/gltf-binary");
    expect(g.headers.get("X-Source-Sha256")).toBe(BODY_SHA);
    expect(new Uint8Array(await g.arrayBuffer())).toEqual(glb);
  });

  it("refuses a GLB made from any other STEP — it can never be served against a different body", async () => {
    const s = store();
    const r = await handleMeshPut(s, target, { id: 7 }, put(glbFor("0".repeat(64))));
    expect(r.status).toBe(422);
    expect(s.meshes.size).toBe(0);
  });

  it("refuses strangers, anonymous uploads, non-GLBs and records without provenance", async () => {
    const glb = glbFor(BODY_SHA);
    expect((await handleMeshPut(store(), target, null, put(glb))).status).toBe(401);
    expect((await handleMeshPut(store(), target, { id: 8 }, put(glb))).status).toBe(403);
    expect((await handleMeshPut(store(), target, { id: 7 }, put(new Uint8Array(64)))).status).toBe(400);
    const noSha = glbFor(BODY_SHA, { source_sha256: undefined });
    expect((await handleMeshPut(store(), target, { id: 7 }, put(noSha))).status).toBe(400);
  });

  it("refuses an offset that is not the named file", async () => {
    const r = await handleMeshGet(store(), { ...target, offset: 1024 });
    expect(r.status).toBe(404);
  });
});
