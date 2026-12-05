// The 3D viewer's STEP → triangle-mesh conversion, off the main thread.
//
// occt-import-js is Open CASCADE compiled to WebAssembly (LGPL-2.1, shipped
// unmodified as its own asset). It is fetched by THIS worker, only when a
// viewer is first opened, with progress reported back; the instance is
// kept for the life of the page so later conversions pay nothing to start.
// The worker script's response carries the one CSP relaxation WASM needs
// (`'wasm-unsafe-eval'`, see the Worker's VIEWER_WORKER_POLICY) — the page's
// own policy is unchanged.
//
// The model file is fetched here too, from `/api/model-file` (a ranged read
// out of the immutable package tar), so its bytes never cross the thread
// boundary twice. No conversion ever runs on the server.

import occtimportjs from "occt-import-js";
import wasmUrl from "occt-import-js/dist/occt-import-js.wasm?url";

export type ToWorker = { id: number; url: string; size: number };

export interface MeshOut {
  position: Float32Array;
  normal: Float32Array | null;
  index: Uint32Array;
  /// Per-mesh colour (0..1), when the STEP carries one.
  color: [number, number, number] | null;
  /// Faces with their own colour: triangle ranges [first, last] inclusive.
  faces: { first: number; last: number; color: [number, number, number] | null }[];
}

export type FromWorker =
  | { id: number; kind: "progress"; stage: "converter" | "model"; received: number; total: number | null }
  | { id: number; kind: "progress"; stage: "converting" }
  | { id: number; kind: "done"; meshes: MeshOut[] }
  | { id: number; kind: "error"; message: string };

const post = (m: FromWorker, transfer: Transferable[] = []) =>
  (self as unknown as Worker).postMessage(m, transfer);

/// Read a response body to the end, reporting progress.
async function readAll(
  resp: Response,
  total: number | null,
  onProgress: (received: number) => void,
): Promise<Uint8Array> {
  if (!resp.body) return new Uint8Array(await resp.arrayBuffer());
  const reader = resp.body.getReader();
  const parts: Uint8Array[] = [];
  let received = 0;
  let last = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    parts.push(value);
    received += value.length;
    if (received - last > 128 * 1024 || (total !== null && received >= total)) {
      onProgress(received);
      last = received;
    }
  }
  onProgress(received);
  const out = new Uint8Array(received);
  let off = 0;
  for (const p of parts) {
    out.set(p, off);
    off += p.length;
  }
  return out;
}

/// Content-Length is only a byte count of what arrives when nothing
/// re-encoded the body; a compressed response's length is not the WASM's.
function knownLength(resp: Response): number | null {
  if (resp.headers.get("Content-Encoding")) return null;
  const n = Number(resp.headers.get("Content-Length"));
  return Number.isFinite(n) && n > 0 ? n : null;
}

type Occt = Awaited<ReturnType<typeof occtimportjs>>;
let occt: Promise<Occt> | null = null;

function converter(id: number): Promise<Occt> {
  if (!occt) {
    occt = (async () => {
      const resp = await fetch(wasmUrl);
      if (!resp.ok) throw new Error(`the STEP converter could not be downloaded (HTTP ${resp.status})`);
      const total = knownLength(resp);
      const wasm = await readAll(resp, total, (received) =>
        post({ id, kind: "progress", stage: "converter", received, total }),
      );
      return occtimportjs({ wasmBinary: wasm.buffer });
    })();
    // A failed download is retried on the next open, not cached as failure.
    occt.catch(() => {
      occt = null;
    });
  }
  return occt;
}

function color(v: unknown): [number, number, number] | null {
  return Array.isArray(v) && v.length === 3 && v.every((x) => typeof x === "number")
    ? [v[0], v[1], v[2]]
    : null;
}

self.onmessage = async (ev: MessageEvent<ToWorker>) => {
  const { id, url, size } = ev.data;
  try {
    const engine = await converter(id);
    const resp = await fetch(url);
    if (!resp.ok) {
      let detail = `HTTP ${resp.status}`;
      try {
        detail = ((await resp.json()) as { error?: string }).error ?? detail;
      } catch {
        // keep the status
      }
      throw new Error(`the model file could not be downloaded: ${detail}`);
    }
    const bytes = await readAll(resp, size, (received) =>
      post({ id, kind: "progress", stage: "model", received, total: size }),
    );
    post({ id, kind: "progress", stage: "converting" });
    const result = engine.ReadStepFile(bytes, { linearUnit: "millimeter" });
    if (!result?.success) throw new Error("the converter could not read this STEP file");
    const meshes: MeshOut[] = [];
    const transfer: Transferable[] = [];
    for (const m of result.meshes ?? []) {
      const position = new Float32Array(m.attributes.position.array);
      const normal = m.attributes.normal ? new Float32Array(m.attributes.normal.array) : null;
      const index = new Uint32Array(m.index.array);
      meshes.push({
        position,
        normal,
        index,
        color: color(m.color),
        faces: (m.brep_faces ?? []).map((f) => ({ first: f.first, last: f.last, color: color(f.color) })),
      });
      transfer.push(position.buffer, index.buffer);
      if (normal) transfer.push(normal.buffer);
    }
    if (meshes.length === 0) throw new Error("the STEP file converted to no geometry");
    post({ id, kind: "done", meshes }, transfer);
  } catch (e) {
    post({ id, kind: "error", message: e instanceof Error ? e.message : String(e) });
  }
};
