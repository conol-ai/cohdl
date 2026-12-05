#!/usr/bin/env node
// Generate (and optionally upload) the 3D viewer's meshes for published
// package versions — the registry's derived-artefact step for RFC-035 bodies.
//
//   node tools/gen-meshes.mjs [--registry URL] [--out DIR] [--upload] [--force] NAME[@X.Y.Z]...
//
// For each version: GET /api/models (which lands have a STEP body and where
// it sits in the tar), GET /api/model-file (the exact published bytes), then
// convert with tools/mesh.mjs (Node + occt-import-js — no browser, no
// Worker). Every GLB is written to DIR as `<STEP sha256>.glb` with its record
// beside it as `<STEP sha256>.json`; a STEP shared by several lands or
// versions is converted once. Each conversion is run twice and the bytes
// compared, so a non-deterministic conversion fails here, loudly.
//
// --upload PUTs each GLB to /api/model-mesh with the publish token
// (COHDL_TOKEN, else `token = "…"` in $COHDL_HOME/credentials.toml, the file
// `cohdl login` writes). The server recomputes the STEP's sha256 from the
// published tar and refuses a GLB whose record names any other. Without
// --force, a body whose mesh the registry already serves is skipped.
//
// Nothing here touches a package: no archive, hash, lock or sidecar.

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import { sha256Hex, stepToGlb } from "./mesh.mjs";

const args = process.argv.slice(2);
const opt = (name, fallback) => {
  const i = args.indexOf(name);
  if (i < 0) return fallback;
  const v = args[i + 1];
  args.splice(i, 2);
  return v;
};
const flag = (name) => {
  const i = args.indexOf(name);
  if (i >= 0) args.splice(i, 1);
  return i >= 0;
};
const registry = (opt("--registry", process.env.COHDL_REGISTRY ?? "https://registry.cohdl.org")).replace(/\/$/, "");
const out = opt("--out", "meshes-out");
const upload = flag("--upload");
const force = flag("--force");
if (args.length === 0 || args.some((a) => a.startsWith("--"))) {
  console.error("usage: node tools/gen-meshes.mjs [--registry URL] [--out DIR] [--upload] [--force] NAME[@X.Y.Z]...");
  process.exit(2);
}

function token() {
  if (process.env.COHDL_TOKEN) return process.env.COHDL_TOKEN;
  const home = process.env.COHDL_HOME ?? join(homedir(), ".cohdl");
  try {
    const m = /^\s*token\s*=\s*"?([^"\n]+)"?\s*$/m.exec(readFileSync(join(home, "credentials.toml"), "utf8"));
    if (m) return m[1].trim();
  } catch {
    // fall through
  }
  console.error("--upload needs COHDL_TOKEN or a `cohdl login` credentials file");
  process.exit(2);
}
const bearer = upload ? token() : null;

async function getJson(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url}: HTTP ${r.status} ${await r.text()}`);
  return r.json();
}

mkdirSync(out, { recursive: true });
const done = new Map(); // sha256 → record
let converted = 0;
let skipped = 0;
let uploaded = 0;
const t0 = performance.now();

for (const spec of args) {
  const [name, pinned] = spec.split(/@(?=\d)/);
  const version = pinned ?? (await getJson(`${registry}/api/packages/${encodeURIComponent(name)}`)).versions[0].version;
  const models = await getJson(`${registry}/api/models?${new URLSearchParams({ pkg: name, version })}`);
  for (const land of models.lands) {
    if (land.state !== "model" || !land.viewable || !land.blob) continue;
    const q = new URLSearchParams({ pkg: name, version, path: land.path, offset: String(land.blob.offset) });
    if (!force) {
      const have = await fetch(`${registry}/api/model-mesh?${q}`, { method: "GET" });
      if (have.ok) {
        await have.body?.cancel();
        skipped++;
        continue;
      }
    }
    const step = new Uint8Array(await (await fetch(`${registry}/api/model-file?${q}`)).arrayBuffer());
    const sha = sha256Hex(step);
    let record = done.get(sha);
    let glb;
    if (!record) {
      const a = await stepToGlb(step);
      const b = await stepToGlb(step);
      if (sha256Hex(a.glb) !== sha256Hex(b.glb)) {
        throw new Error(`${name}@${version} ${land.path}: two conversions of one STEP differ`);
      }
      ({ glb, record } = a);
      writeFileSync(join(out, `${sha}.glb`), glb);
      writeFileSync(join(out, `${sha}.json`), JSON.stringify({ ...record, glb_sha256: sha256Hex(glb), glb_bytes: glb.length }, null, 2) + "\n");
      done.set(sha, record);
      converted++;
    } else {
      glb = new Uint8Array(readFileSync(join(out, `${sha}.glb`)));
    }
    if (upload) {
      const r = await fetch(`${registry}/api/model-mesh?${q}`, {
        method: "PUT",
        headers: { Authorization: `Bearer ${bearer}`, "Content-Type": "model/gltf-binary" },
        body: glb,
      });
      if (!r.ok) throw new Error(`upload ${name}@${version} ${land.path}: HTTP ${r.status} ${await r.text()}`);
      uploaded++;
    }
    console.log(`${name}@${version} ${land.name}: ${sha.slice(0, 12)} ${record.triangles} triangles, ${glb.length} bytes`);
  }
}
console.log(
  `converted ${converted}, skipped ${skipped} already served, uploaded ${uploaded}, in ${((performance.now() - t0) / 1000).toFixed(1)} s`,
);
