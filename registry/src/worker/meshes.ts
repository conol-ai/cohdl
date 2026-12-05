// Derived meshes for the 3D viewer: a GLB per STEP body, keyed by the
// sha256 of the STEP bytes it was converted from.
//
//   GET /api/model-mesh?pkg&version&path&offset
//   PUT /api/model-mesh?pkg&version&path&offset      (Bearer publish token,
//                                                     package owner only)
//
// The conversion happens in a tooling step (tools/gen-meshes.mjs, Node +
// occt-import-js), never here and never in a browser. This Worker only ever
// HASHES the published STEP — one ranged read of one tar entry, at most
// STEP_HASH_MAX_BYTES — and that hash is the R2 key, `meshes/<sha256>.glb`.
// So a mesh is reached only through the exact body a version publishes: two
// versions (or packages) shipping the same STEP share one mesh, and a GLB
// can never be served against a different body. An upload is accepted only
// when the sha256 recorded in the GLB's own `asset.extras.source_sha256`
// equals the one computed here from the published bytes.
//
// Like the API-docs sidecar, a mesh is a replaceable derived view, never
// package identity: uploading again (a newer converter) replaces it, and no
// package hash, lock or archive is touched.

import { locateTarEntry, MODEL_FILE, type ModelsStore } from "./models";

/// The largest STEP this route will hash; the library's own cap is 1 MB
/// (RFC-035 open question 5), so this is generous headroom, not a target.
export const STEP_HASH_MAX_BYTES = 16_000_000;
/// The largest GLB an upload may carry. The whole library's 243 bodies
/// total 15.1 MB; the largest single one is well under 2 MB.
export const MESH_MAX_BYTES = 16_000_000;

export function meshKey(sha256: string): string {
  return `meshes/${sha256}.glb`;
}

export interface MeshStore extends ModelsStore {
  packageOwner(pkg: string): Promise<number | null>;
  getMesh(key: string): Promise<{ body: ReadableStream<Uint8Array>; size: number } | null>;
  putMesh(key: string, glb: Uint8Array, record: MeshRecord): Promise<void>;
}

export interface MeshRecord {
  source_sha256: string;
  tool: string;
  converter: string;
  converter_version: string;
  vertices: number;
  triangles: number;
}

type Target = { pkg: string; version: string; path: string; offset: number };

function json(status: number, body: unknown, headers: Record<string, string> = {}): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json", "X-Content-Type-Options": "nosniff", ...headers },
  });
}

const EXACT_VERSION = /^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$/;

export function parseTarget(url: URL, validPath: (p: string) => boolean): Target | null {
  const pkg = url.searchParams.get("pkg") ?? "";
  const version = url.searchParams.get("version") ?? "";
  const path = url.searchParams.get("path") ?? "";
  const offset = Number(url.searchParams.get("offset") ?? "");
  if (!pkg || !EXACT_VERSION.test(version) || !validPath(path) || !MODEL_FILE.test(path)) return null;
  if (!Number.isSafeInteger(offset)) return null;
  return { pkg, version, path, offset };
}

async function sha256Hex(bytes: Uint8Array): Promise<string> {
  const digest = await crypto.subtle.digest("SHA-256", bytes as Uint8Array<ArrayBuffer>);
  return [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

/// The sha256 of the published STEP at `t`, or an error response.
async function sourceHash(store: ModelsStore, t: Target): Promise<string | Response> {
  const row = await store.version(t.pkg, t.version);
  if (!row) return json(404, { error: "not found" });
  const size = await locateTarEntry(store, row.r2_key, t.path, t.offset);
  if (size === null) {
    return json(404, { error: `\`${t.pkg} ${t.version}\` has no file \`${t.path}\` at that offset` });
  }
  if (size > STEP_HASH_MAX_BYTES) {
    return json(413, { error: `\`${t.path}\` is larger than the ${STEP_HASH_MAX_BYTES}-byte mesh limit` });
  }
  const bytes = size === 0 ? new Uint8Array(0) : await store.bytes(row.r2_key, t.offset, size);
  if (!bytes || bytes.length !== size) return json(404, { error: "content missing" });
  return sha256Hex(bytes);
}

export async function handleMeshGet(store: MeshStore, t: Target): Promise<Response> {
  const sha = await sourceHash(store, t);
  if (sha instanceof Response) return sha;
  const mesh = await store.getMesh(meshKey(sha));
  if (!mesh) {
    // A normal state, not a failure: the body exists, its mesh was not made.
    return json(
      404,
      { error: "no mesh has been generated for this body", source_sha256: sha },
      { "Cache-Control": "no-store", "X-Source-Sha256": sha },
    );
  }
  return new Response(mesh.body, {
    headers: {
      "Content-Type": "model/gltf-binary",
      "Content-Length": String(mesh.size),
      "X-Content-Type-Options": "nosniff",
      "X-Source-Sha256": sha,
      // Replaceable (a newer converter may regenerate it), so not immutable.
      "Cache-Control": "public, max-age=600",
    },
  });
}

/// The GLB's container and its recorded provenance, or why it is refused.
/// Only the envelope is checked — magic, version, declared length, a JSON
/// first chunk, and `asset.extras` — not the geometry: the viewer renders it
/// through three.js as inert triangles.
export function readMeshRecord(glb: Uint8Array): MeshRecord | string {
  if (glb.length < 28) return "not a GLB: too short";
  const view = new DataView(glb.buffer, glb.byteOffset, glb.byteLength);
  if (view.getUint32(0, true) !== 0x46546c67) return "not a GLB: bad magic";
  if (view.getUint32(4, true) !== 2) return "not a glTF 2.0 GLB";
  if (view.getUint32(8, true) !== glb.length) return "GLB length header does not match the body";
  const jsonLength = view.getUint32(12, true);
  if (view.getUint32(16, true) !== 0x4e4f534a || 20 + jsonLength > glb.length) {
    return "GLB has no JSON chunk first";
  }
  let doc: unknown;
  try {
    doc = JSON.parse(new TextDecoder().decode(glb.subarray(20, 20 + jsonLength)));
  } catch {
    return "GLB JSON chunk does not parse";
  }
  const extras: unknown = (doc as { asset?: { extras?: unknown } })?.asset?.extras;
  if (typeof extras !== "object" || extras === null) return "GLB carries no asset.extras record";
  const r = extras as Record<string, unknown>;
  const str = (k: string) => (typeof r[k] === "string" ? (r[k] as string) : null);
  const int = (k: string) => (Number.isSafeInteger(r[k]) && (r[k] as number) >= 0 ? (r[k] as number) : null);
  const record = {
    source_sha256: str("source_sha256"),
    tool: str("tool"),
    converter: str("converter"),
    converter_version: str("converter_version"),
    vertices: int("vertices"),
    triangles: int("triangles"),
  };
  for (const [k, v] of Object.entries(record)) if (v === null) return `GLB record has no valid \`${k}\``;
  if (!/^[0-9a-f]{64}$/.test(record.source_sha256!)) return "GLB record's source_sha256 is not 64 lowercase hex";
  return record as MeshRecord;
}

export async function handleMeshPut(
  store: MeshStore,
  t: Target,
  account: { id: number } | null,
  request: Request,
): Promise<Response> {
  if (!account) return json(401, { error: "login required" });
  const owner = await store.packageOwner(t.pkg);
  if (owner === null) return json(404, { error: "not found" });
  if (owner !== account.id) return json(403, { error: `\`${t.pkg}\` is owned by another account` });
  const declared = Number(request.headers.get("Content-Length") ?? "");
  if (Number.isFinite(declared) && declared > MESH_MAX_BYTES) {
    return json(413, { error: `a mesh may be at most ${MESH_MAX_BYTES} bytes` });
  }
  const glb = new Uint8Array(await request.arrayBuffer());
  if (glb.length > MESH_MAX_BYTES) return json(413, { error: `a mesh may be at most ${MESH_MAX_BYTES} bytes` });

  const record = readMeshRecord(glb);
  if (typeof record === "string") return json(400, { error: record });
  const sha = await sourceHash(store, t);
  if (sha instanceof Response) return sha;
  if (record.source_sha256 !== sha) {
    return json(422, {
      error: `the GLB was made from STEP ${record.source_sha256}, but \`${t.pkg} ${t.version}\` publishes \`${t.path}\` as ${sha}`,
    });
  }
  await store.putMesh(meshKey(sha), glb, record);
  return json(200, { source_sha256: sha, bytes: glb.length, triangles: record.triangles });
}
