// The 3D body viewer: lazy-loaded (React.lazy from apidocs.tsx) so three.js
// costs nothing on a page that never opens it.
//
// The body arrives as a GLB precomputed from the published STEP by the
// registry's tooling (tools/gen-meshes.mjs) and served by
// `/api/model-mesh`, which finds it by the sha256 of the exact STEP this
// version publishes. The browser converts nothing: no WebAssembly, no
// worker, no CSP relaxation. Fetched GLB bytes are kept per page, so
// reopening a body never downloads it twice.

import { useEffect, useRef, useState } from "react";
import {
  AmbientLight,
  Box3,
  BufferGeometry,
  Color,
  DirectionalLight,
  DoubleSide,
  type Group,
  LineBasicMaterial,
  LineLoop,
  Mesh,
  MeshBasicMaterial,
  Path,
  PerspectiveCamera,
  Scene,
  Shape,
  ShapeGeometry,
  Vector3,
  WebGLRenderer,
} from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import type { FootprintDoc, LandBodyDoc, PadDoc } from "./api";
import { modelFileUrl, modelMeshUrl } from "./api";
import { landGeometry, modelPlacement, type Pt } from "./land3d";
import { Loading } from "./registry-pages";

type ModelLand = Extract<LandBodyDoc, { state: "model" }>;

/// The provenance a GLB carries in `asset.extras` (tools/mesh.mjs).
interface MeshRecordDoc {
  source_sha256?: string;
  converter?: string;
  converter_version?: string;
  triangles?: number;
}

// --- fetching -------------------------------------------------------------------

type Fetched = { kind: "mesh"; bytes: ArrayBuffer } | { kind: "missing"; sha: string | null };

/// GLB bytes per page, bounded: the whole library's meshes total 15 MB, and
/// a reader rarely opens more than a handful of bodies.
const fetched = new Map<string, Promise<Fetched>>();
const FETCHED_MAX = 8;

async function readBody(resp: Response, onProgress: (received: number, total: number | null) => void) {
  const total = Number(resp.headers.get("Content-Length")) || null;
  if (!resp.body) return resp.arrayBuffer();
  const reader = resp.body.getReader();
  const parts: Uint8Array[] = [];
  let received = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    parts.push(value);
    received += value.length;
    onProgress(received, total);
  }
  const out = new Uint8Array(received);
  let off = 0;
  for (const p of parts) {
    out.set(p, off);
    off += p.length;
  }
  return out.buffer;
}

function fetchMesh(url: string, onProgress: (received: number, total: number | null) => void): Promise<Fetched> {
  const hit = fetched.get(url);
  if (hit) return hit;
  const p = (async (): Promise<Fetched> => {
    const resp = await fetch(url);
    if (resp.status === 404) {
      const body = (await resp.json().catch(() => null)) as { source_sha256?: string } | null;
      if (body?.source_sha256) return { kind: "missing", sha: body.source_sha256 };
    }
    if (!resp.ok) {
      const body = (await resp.json().catch(() => null)) as { error?: string } | null;
      throw new Error(body?.error ?? `HTTP ${resp.status}`);
    }
    return { kind: "mesh", bytes: await readBody(resp, onProgress) };
  })();
  fetched.set(url, p);
  // Neither a failure nor a not-yet-generated mesh is remembered.
  p.then(
    (f) => f.kind === "missing" && fetched.delete(url),
    () => fetched.delete(url),
  );
  while (fetched.size > FETCHED_MAX) fetched.delete(fetched.keys().next().value!);
  return p;
}

// --- scene ----------------------------------------------------------------------

// Physical neutral white scene lights; UI and drawing colours come from CSS tokens.
const SCENE_LIGHT_WHITE = 0xffffff;

/// Read the 2D drawing's copper and courtyard inks from computed CSS tokens so
/// the 3D land matches system.css (.land .pads = --pcb-cu-top, .land .court = --tx-3).
export function resolveViewerColors(element: Element): { copper: string; courtyard: string } {
  const style = getComputedStyle(element);
  const copper = style.getPropertyValue("--pcb-cu-top").trim();
  const courtyard = style.getPropertyValue("--tx-3").trim();
  if (!copper || !courtyard) {
    throw new Error("missing design tokens --pcb-cu-top or --tx-3");
  }
  return { copper, courtyard };
}

function shapeOf(outline: Pt[], hole: Pt[] | null): Shape {
  const s = new Shape(outline.map(([x, y]) => ({ x, y }) as never));
  if (hole) s.holes.push(new Path(hole.map(([x, y]) => ({ x, y }) as never)));
  return s;
}

interface Facts {
  /// Body extents after placement, mm: x, y, height above the board.
  extents: [number, number, number];
  zMin: number;
}

function buildScene(
  canvas: HTMLCanvasElement,
  body: Group,
  land: ModelLand,
  footprint: FootprintDoc | undefined,
  pads: ReadonlyMap<string, PadDoc>,
): { dispose: () => void; facts: Facts } {
  const colors = resolveViewerColors(canvas);
  const copperColor = new Color(colors.copper);
  const courtyardColor = new Color(colors.courtyard);
  canvas.dataset.copper = `#${copperColor.getHexString()}`;
  canvas.dataset.courtyard = `#${courtyardColor.getHexString()}`;

  const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  const scene = new Scene();
  scene.add(new AmbientLight(SCENE_LIGHT_WHITE, 1.1));
  const sun = new DirectionalLight(SCENE_LIGHT_WHITE, 2.2);
  sun.position.set(-3, -5, 8);
  scene.add(sun);
  const fill = new DirectionalLight(SCENE_LIGHT_WHITE, 0.8);
  fill.position.set(4, 6, 3);
  scene.add(fill);

  // The GLB is in the STEP's own frame; the clause places it on the land.
  if (land.transform) {
    const { position, euler, order } = modelPlacement(land.transform);
    body.position.set(...position);
    body.rotation.set(...euler, order);
  }
  scene.add(body);
  body.updateMatrixWorld(true);
  const bodyBox = new Box3().setFromObject(body);

  // The land, at z = 0 — only when the body's placement on it is known.
  const box = bodyBox.clone();
  if (land.transform && footprint) {
    const g = landGeometry(footprint, pads);
    const copper = new MeshBasicMaterial({ color: copperColor, side: DoubleSide });
    for (const pad of g.pads) {
      const mesh = new Mesh(new ShapeGeometry(shapeOf(pad.outline, pad.hole)), copper);
      mesh.position.z = 0.002;
      scene.add(mesh);
      for (const [x, y] of pad.outline) box.expandByPoint(new Vector3(x, y, 0));
    }
    if (g.courtyard) {
      const line = new LineLoop(
        new BufferGeometry().setFromPoints(g.courtyard.map(([x, y]) => new Vector3(x, y, 0.004))),
        new LineBasicMaterial({ color: courtyardColor }),
      );
      scene.add(line);
      for (const [x, y] of g.courtyard) box.expandByPoint(new Vector3(x, y, 0));
    }
  }

  // Camera: from the front-left, above, framing body and land together.
  const center = box.getCenter(new Vector3());
  const radius = Math.max(box.getSize(new Vector3()).length() / 2, 0.5);
  const camera = new PerspectiveCamera(35, 1, radius / 100, radius * 100);
  camera.up.set(0, 0, 1);
  const dir = new Vector3(-0.55, -1, 0.85).normalize();
  camera.position.copy(center).addScaledVector(dir, (radius / Math.sin((35 * Math.PI) / 360)) * 1.05);
  const controls = new OrbitControls(camera, canvas);
  controls.target.copy(center);
  controls.update();

  const render = () => renderer.render(scene, camera);
  const resize = () => {
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    if (w === 0 || h === 0) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    render();
  };
  controls.addEventListener("change", render);
  const observer = new ResizeObserver(resize);
  observer.observe(canvas);
  resize();

  const size = bodyBox.getSize(new Vector3());
  return {
    facts: { extents: [size.x, size.y, bodyBox.max.z], zMin: bodyBox.min.z },
    dispose: () => {
      observer.disconnect();
      controls.dispose();
      scene.traverse((o) => {
        if (o instanceof Mesh || o instanceof LineLoop) {
          o.geometry.dispose();
          for (const m of Array.isArray(o.material) ? o.material : [o.material]) m.dispose();
        }
      });
      renderer.dispose();
    },
  };
}

// --- component --------------------------------------------------------------------

const kb = (n: number) => Math.max(1, Math.round(n / 1000)).toLocaleString();

type Status =
  | { kind: "loading"; received: number; total: number | null }
  | { kind: "missing"; sha: string | null }
  | { kind: "ready"; body: Group; record: MeshRecordDoc | null }
  | { kind: "error"; message: string };

export default function ModelViewer({
  pkg,
  version,
  land,
  footprint,
  pads,
  onShowLand,
}: {
  pkg: string;
  version: string;
  land: ModelLand & { blob: { offset: number; size: number } };
  footprint: FootprintDoc | undefined;
  pads: ReadonlyMap<string, PadDoc>;
  onShowLand?: () => void;
}) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const url = modelMeshUrl(pkg, version, land.path, land.blob.offset);
  const [attempt, setAttempt] = useState(0);
  const [status, setStatus] = useState<Status>({ kind: "loading", received: 0, total: null });
  const [facts, setFacts] = useState<Facts | null>(null);

  useEffect(() => {
    let live = true;
    setStatus({ kind: "loading", received: 0, total: null });
    fetchMesh(url, (received, total) => live && setStatus({ kind: "loading", received, total }))
      .then(async (f) => {
        if (!live) return;
        if (f.kind === "missing") return setStatus({ kind: "missing", sha: f.sha });
        // Parse a copy: the cached bytes must survive for the next open.
        const gltf = await new GLTFLoader().parseAsync(f.bytes.slice(0), "");
        const record = (gltf.asset?.extras ?? null) as MeshRecordDoc | null;
        if (live) setStatus({ kind: "ready", body: gltf.scene, record });
      })
      .catch((e: unknown) => live && setStatus({ kind: "error", message: e instanceof Error ? e.message : String(e) }));
    return () => {
      live = false;
    };
  }, [url, attempt]);

  const body = status.kind === "ready" ? status.body : null;
  useEffect(() => {
    if (!body || !canvas.current) return;
    try {
      const built = buildScene(canvas.current, body, land, footprint, pads);
      setFacts(built.facts);
      return built.dispose;
    } catch (e) {
      setStatus({ kind: "error", message: `the mesh could not be drawn: ${e instanceof Error ? e.message : e}` });
    }
  }, [body, land, footprint, pads]);

  const download = modelFileUrl(pkg, version, land.path, land.blob.offset);
  const g = footprint && land.transform ? landGeometry(footprint, pads) : null;
  const notShown: string[] = [];
  if (!land.transform) {
    notShown.push(
      "the land: this page could not read the clause's transform exactly, so the body is shown alone at its own origin",
    );
  } else if (!footprint) {
    notShown.push("the land: this version's API docs carry no geometry for this footprint");
  } else {
    if (g && g.missing.length > 0) {
      notShown.push(`pad ${g.missing.join(", ")}: its definition is not in this version's API docs`);
    }
    if (!footprint.courtyard) notShown.push("a courtyard: the footprint declares none");
    notShown.push("silkscreen, mask, paste and mount holes");
  }

  if (status.kind === "missing") {
    return (
      <div className="viewer3d viewer3d-missing" role="status">
        <p>
          <strong>No mesh has been generated for this body yet.</strong> The STEP is published, but the
          registry has no view of it to draw
          {status.sha ? (
            <>
              {" "}
              (STEP sha256 <code>{status.sha.slice(0, 16)}…</code>)
            </>
          ) : null}
          .
        </p>
        <p>
          <a href={download}>Download {land.path}</a> to view it in your own CAD tool.
        </p>
        {onShowLand && (
          <div className="actions">
            <button type="button" className="btn btn--sec" onClick={onShowLand}>
              Show land drawing
            </button>
          </div>
        )}
      </div>
    );
  }
  if (status.kind === "error") {
    return (
      <div className="viewer3d viewer3d-failed" role="alert">
        <p>
          <strong>The 3D body could not be shown:</strong> {status.message.replace(/[\s."]+$/, "")}.
        </p>
        <p>
          The file itself is unaffected: <a href={download}>download {land.path}</a>.
        </p>
        <div className="actions">
          <button
            type="button"
            className="btn btn--sec"
            onClick={() => setAttempt((n) => n + 1)}
          >
            Try again
          </button>
          {onShowLand && (
            <button type="button" className="btn btn--sec" onClick={onShowLand}>
              Show land drawing
            </button>
          )}
        </div>
      </div>
    );
  }

  const record = status.kind === "ready" ? status.record : null;
  return (
    <div className="viewer3d">
      <div className="viewer3d-stage">
        <canvas ref={canvas} className="viewer3d-canvas" aria-label={`3D body ${land.path} on land ${land.name}`} />
        {status.kind === "loading" && (
          <div className="viewer3d-progress">
            {status.total ? (
              <span role="status" aria-live="polite">
                Downloading the mesh: {kb(status.received)} of {kb(status.total)} kB
              </span>
            ) : status.received > 0 ? (
              <span role="status" aria-live="polite">
                Downloading the mesh: {kb(status.received)} kB
              </span>
            ) : (
              <Loading>Loading the 3D mesh…</Loading>
            )}
          </div>
        )}
      </div>
      {status.kind === "ready" && (
        <div className="viewer3d-facts">
          {facts && (
            <p>
              Body as placed: {facts.extents[0].toFixed(2)} × {facts.extents[1].toFixed(2)} mm,{" "}
              {facts.extents[2].toFixed(2)} mm above the board
              {Math.abs(facts.zMin) > 0.005 ? ` (lowest point at z = ${facts.zMin.toFixed(2)} mm)` : ""}.
              {g ? ` Drawn under it: ${g.pads.length} pad${g.pads.length === 1 ? "" : "s"}` : ""}
              {g?.courtyard ? " and the courtyard" : ""}
              {g ? "." : ""}
            </p>
          )}
          {notShown.length > 0 && <p>Not shown: {notShown.join("; ")}.</p>}
          <p className="viewer3d-credit">
            Drag to turn, scroll to zoom. <a href={download}>Download the STEP</a>.{" "}
            {record?.source_sha256
              ? `Mesh of ${record.triangles?.toLocaleString() ?? "?"} triangles, generated by ${record.converter ?? "?"} ${record.converter_version ?? ""} from the STEP with sha256 ${record.source_sha256.slice(0, 12)}….`
              : null}
          </p>
        </div>
      )}
    </div>
  );
}
