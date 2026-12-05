// STEP → GLB, in Node, for the registry's 3D viewer (a derived artefact).
//
// The conversion is occt-import-js (Open CASCADE compiled to WebAssembly)
// run here, in a tooling step — never in the Worker and never in a browser,
// so the registry's pages need neither the 7.6 MB converter nor any CSP
// relaxation. The GLB is self-describing: `asset.extras` records the sha256
// of the exact STEP bytes it came from, the tool and its version, the
// tessellation parameters and the vertex/triangle counts, and the registry
// refuses an upload whose recorded sha256 is not the one it computes itself
// from the published STEP.
//
// The writer is hand-rolled and deterministic: fixed JSON key order, fixed
// chunk padding, Float32 positions/normals and Uint32 indices in source
// order, materials numbered by first appearance. Same STEP + same converter
// version + same parameters → same bytes (tested).
//
// Frame: the STEP's own, unchanged — millimetres, KiCad's model frame (+y up,
// +z out of the board). The viewer applies the footprint's `model` clause.

import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);

export const TOOL = "cohdl-registry tools/mesh.mjs";
export const TOOL_VERSION = 1;
export const CONVERTER = "occt-import-js";
export const CONVERTER_VERSION = JSON.parse(
  readFileSync(require.resolve("occt-import-js/package.json"), "utf8"),
).version;
/// occt-import-js's defaults, stated rather than implied, so a change of
/// default upstream cannot silently change the bytes.
export const PARAMS = Object.freeze({
  linearUnit: "millimeter",
  linearDeflectionType: "bounding_box_ratio",
  linearDeflection: 0.001,
  angularDeflection: 0.5,
});
const DEFAULT_COLOR = [0.6, 0.64, 0.68];

let occt = null;
async function converter() {
  occt ??= require("occt-import-js")();
  return occt;
}

export function sha256Hex(bytes) {
  return createHash("sha256").update(bytes).digest("hex");
}

/// Round a 0..1 colour channel so float noise in a STEP's colour cannot make
/// two otherwise-identical materials distinct.
const channel = (v) => Math.round(Math.min(1, Math.max(0, v)) * 1e6) / 1e6;

function colorOf(c) {
  return Array.isArray(c) && c.length === 3 && c.every((v) => typeof v === "number")
    ? c.map(channel)
    : null;
}

const pad4 = (n) => (4 - (n % 4)) % 4;

/// Convert one STEP file. Returns { glb: Uint8Array, record }.
export async function stepToGlb(step) {
  const engine = await converter();
  const result = engine.ReadStepFile(step, PARAMS);
  if (!result?.success) throw new Error("occt-import-js could not read this STEP file");

  const bins = []; // [Uint8Array] in buffer order
  let binLength = 0;
  const bufferViews = [];
  const accessors = [];
  const materials = [];
  const materialIndex = new Map();
  const meshes = [];
  let vertices = 0;
  let triangles = 0;

  const addView = (typed, target) => {
    const bytes = new Uint8Array(typed.buffer, typed.byteOffset, typed.byteLength);
    const offset = binLength;
    bins.push(bytes);
    binLength += bytes.length;
    const padding = pad4(binLength);
    if (padding) {
      bins.push(new Uint8Array(padding));
      binLength += padding;
    }
    bufferViews.push({ buffer: 0, byteOffset: offset, byteLength: bytes.length, target });
    return bufferViews.length - 1;
  };
  const material = (color) => {
    const c = color ?? DEFAULT_COLOR;
    const key = c.join(",");
    if (!materialIndex.has(key)) {
      materialIndex.set(key, materials.length);
      materials.push({
        pbrMetallicRoughness: { baseColorFactor: [...c, 1], metallicFactor: 0.1, roughnessFactor: 0.6 },
        doubleSided: true,
      });
    }
    return materialIndex.get(key);
  };

  for (const m of result.meshes ?? []) {
    const position = Float32Array.from(m.attributes.position.array);
    const count = position.length / 3;
    if (count === 0) continue;
    const min = [Infinity, Infinity, Infinity];
    const max = [-Infinity, -Infinity, -Infinity];
    for (let i = 0; i < position.length; i += 3) {
      for (let k = 0; k < 3; k++) {
        min[k] = Math.min(min[k], position[i + k]);
        max[k] = Math.max(max[k], position[i + k]);
      }
    }
    accessors.push({
      bufferView: addView(position, 34962),
      componentType: 5126,
      count,
      type: "VEC3",
      min,
      max,
    });
    const attributes = { POSITION: accessors.length - 1 };
    if (m.attributes.normal?.array?.length === position.length) {
      accessors.push({
        bufferView: addView(Float32Array.from(m.attributes.normal.array), 34962),
        componentType: 5126,
        count,
        type: "VEC3",
      });
      attributes.NORMAL = accessors.length - 1;
    }
    const index = Uint32Array.from(m.index.array);
    vertices += count;
    triangles += index.length / 3;

    // One primitive per colour run of B-rep faces (triangle ranges), so a
    // body keeps its marking/lead colours; uncovered triangles take the
    // mesh colour.
    const meshColor = colorOf(m.color);
    const ranges = [];
    let covered = 0;
    for (const f of [...(m.brep_faces ?? [])].sort((a, b) => a.first - b.first)) {
      if (f.first > covered) ranges.push([covered, f.first - 1, meshColor]);
      ranges.push([f.first, f.last, colorOf(f.color) ?? meshColor]);
      covered = f.last + 1;
    }
    if (covered < index.length / 3) ranges.push([covered, index.length / 3 - 1, meshColor]);
    // Merge consecutive runs of one colour.
    const merged = [];
    for (const r of ranges) {
      const last = merged[merged.length - 1];
      if (last && String(last[2]) === String(r[2]) && last[1] + 1 === r[0]) last[1] = r[1];
      else merged.push([...r]);
    }
    const primitives = [];
    for (const [first, last, color] of merged) {
      accessors.push({
        bufferView: addView(index.slice(first * 3, (last + 1) * 3), 34963),
        componentType: 5125,
        count: (last - first + 1) * 3,
        type: "SCALAR",
      });
      primitives.push({ attributes, indices: accessors.length - 1, material: material(color), mode: 4 });
    }
    meshes.push({ primitives });
  }
  if (meshes.length === 0) throw new Error("the STEP file converted to no geometry");

  const record = {
    source_sha256: sha256Hex(step),
    source_bytes: step.length,
    tool: TOOL,
    tool_version: TOOL_VERSION,
    converter: CONVERTER,
    converter_version: CONVERTER_VERSION,
    params: { ...PARAMS },
    vertices,
    triangles,
  };
  const gltf = {
    asset: { version: "2.0", generator: `${TOOL} ${TOOL_VERSION} (${CONVERTER} ${CONVERTER_VERSION})`, extras: record },
    scene: 0,
    scenes: [{ nodes: meshes.map((_, i) => i) }],
    nodes: meshes.map((_, i) => ({ mesh: i })),
    meshes,
    materials,
    accessors,
    bufferViews,
    buffers: [{ byteLength: binLength }],
  };

  const json = new TextEncoder().encode(JSON.stringify(gltf));
  const jsonPad = pad4(json.length);
  const total = 12 + 8 + json.length + jsonPad + 8 + binLength;
  const glb = new Uint8Array(total);
  const view = new DataView(glb.buffer);
  view.setUint32(0, 0x46546c67, true); // "glTF"
  view.setUint32(4, 2, true);
  view.setUint32(8, total, true);
  view.setUint32(12, json.length + jsonPad, true);
  view.setUint32(16, 0x4e4f534a, true); // "JSON"
  glb.set(json, 20);
  glb.fill(0x20, 20 + json.length, 20 + json.length + jsonPad);
  let off = 20 + json.length + jsonPad;
  view.setUint32(off, binLength, true);
  view.setUint32(off + 4, 0x004e4942, true); // "BIN\0"
  off += 8;
  for (const b of bins) {
    glb.set(b, off);
    off += b.length;
  }
  return { glb, record };
}
