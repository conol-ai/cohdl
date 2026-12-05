// The 3D body viewer: lazy-loaded (React.lazy from apidocs.tsx) so neither
// three.js nor the STEP converter costs a page that never opens it.
//
// The STEP is converted in a Web Worker (step-worker.ts) and the resulting
// meshes are kept per page, keyed by package, version and path, so reopening
// a body — or opening it from another item — never converts twice.

import { useEffect, useRef, useState } from "react";
import {
  AmbientLight,
  Box3,
  BufferAttribute,
  BufferGeometry,
  Color,
  DirectionalLight,
  DoubleSide,
  Group,
  LineBasicMaterial,
  LineLoop,
  Mesh,
  MeshBasicMaterial,
  MeshStandardMaterial,
  Path,
  PerspectiveCamera,
  Scene,
  Shape,
  ShapeGeometry,
  Vector3,
  WebGLRenderer,
} from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import type { FootprintDoc, LandBodyDoc, PadDoc } from "./api";
import { docUrl, modelFileUrl } from "./api";
import { landGeometry, modelPlacement, type Pt } from "./land3d";
import type { FromWorker, MeshOut, ToWorker } from "./step-worker";

type ModelLand = Extract<LandBodyDoc, { state: "model" }>;

// --- conversion, one worker per page ------------------------------------------

type Progress =
  | { stage: "converter" | "model"; received: number; total: number | null }
  | { stage: "converting" }
  | { stage: "starting" };

let worker: Worker | null = null;
let nextId = 1;
const waiting = new Map<
  number,
  { resolve: (m: MeshOut[]) => void; reject: (e: Error) => void; progress: (p: Progress) => void }
>();
/// Converted bodies for this page. Bounded: a body is a few MB of
/// Float32Arrays at most, and a reader rarely looks at more than a handful.
const converted = new Map<string, Promise<MeshOut[]>>();
const CONVERTED_MAX = 8;
const listeners = new Map<string, Set<(p: Progress) => void>>();

function stepWorker(): Worker {
  if (!worker) {
    worker = new Worker(new URL("./step-worker.ts", import.meta.url), { type: "module" });
    worker.onmessage = (ev: MessageEvent<FromWorker>) => {
      const m = ev.data;
      const w = waiting.get(m.id);
      if (!w) return;
      if (m.kind === "progress") w.progress(m);
      else {
        waiting.delete(m.id);
        if (m.kind === "done") w.resolve(m.meshes);
        else w.reject(new Error(m.message));
      }
    };
    worker.onerror = (ev) => {
      // A worker that cannot even start (blocked script, no WebAssembly)
      // fails every pending conversion with what the browser said.
      const err = new Error(ev.message || "the converter could not start in this browser");
      for (const w of waiting.values()) w.reject(err);
      waiting.clear();
      worker?.terminate();
      worker = null;
    };
  }
  return worker;
}

function convert(key: string, url: string, size: number): Promise<MeshOut[]> {
  const hit = converted.get(key);
  if (hit) return hit;
  const p = new Promise<MeshOut[]>((resolve, reject) => {
    const id = nextId++;
    waiting.set(id, {
      resolve,
      reject,
      progress: (pr) => listeners.get(key)?.forEach((f) => f(pr)),
    });
    stepWorker().postMessage({ id, url, size } satisfies ToWorker);
  });
  converted.set(key, p);
  // A failure is not remembered: the next open tries again.
  p.catch(() => converted.delete(key));
  while (converted.size > CONVERTED_MAX) converted.delete(converted.keys().next().value!);
  return p;
}

// --- scene ----------------------------------------------------------------------

const COPPER = 0xc95a4d; // --fp-copper, as the 2D preview
const COURTYARD = 0xcb72e0; // --fp-courtyard
const BODY = 0x9aa3ad; // a STEP with no colour of its own

function shapeOf(outline: Pt[], hole: Pt[] | null): Shape {
  const s = new Shape(outline.map(([x, y]) => ({ x, y }) as never));
  if (hole) s.holes.push(new Path(hole.map(([x, y]) => ({ x, y }) as never)));
  return s;
}

function bodyMeshes(meshes: MeshOut[]): Group {
  const g = new Group();
  for (const m of meshes) {
    const geom = new BufferGeometry();
    geom.setAttribute("position", new BufferAttribute(m.position, 3));
    if (m.normal) geom.setAttribute("normal", new BufferAttribute(m.normal, 3));
    geom.setIndex(new BufferAttribute(m.index, 1));
    if (!m.normal) geom.computeVertexNormals();
    const base = new Color(m.color ? new Color(...m.color) : BODY);
    const materials = [new MeshStandardMaterial({ color: base, roughness: 0.6, metalness: 0.1 })];
    const colored = m.faces.filter((f) => f.color);
    if (colored.length > 0) {
      const byColor = new Map<string, number>();
      let covered = 0;
      for (const f of m.faces) {
        let mi = 0;
        if (f.color) {
          const key = f.color.join(",");
          if (!byColor.has(key)) {
            byColor.set(key, materials.length);
            materials.push(
              new MeshStandardMaterial({ color: new Color(...f.color), roughness: 0.6, metalness: 0.1 }),
            );
          }
          mi = byColor.get(key)!;
        }
        geom.addGroup(f.first * 3, (f.last - f.first + 1) * 3, mi);
        covered = Math.max(covered, (f.last + 1) * 3);
      }
      if (covered < m.index.length) geom.addGroup(covered, m.index.length - covered, 0);
      g.add(new Mesh(geom, materials));
    } else {
      g.add(new Mesh(geom, materials[0]));
    }
  }
  return g;
}

interface Facts {
  /// Body extents after placement, mm: x, y, height above the board.
  extents: [number, number, number];
  zMin: number;
}

function buildScene(
  canvas: HTMLCanvasElement,
  meshes: MeshOut[],
  land: ModelLand,
  footprint: FootprintDoc | undefined,
  pads: ReadonlyMap<string, PadDoc>,
): { dispose: () => void; facts: Facts } {
  const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  const scene = new Scene();
  scene.add(new AmbientLight(0xffffff, 1.1));
  const sun = new DirectionalLight(0xffffff, 2.2);
  sun.position.set(-3, -5, 8);
  scene.add(sun);
  const fill = new DirectionalLight(0xffffff, 0.8);
  fill.position.set(4, 6, 3);
  scene.add(fill);

  const body = bodyMeshes(meshes);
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
    const copper = new MeshBasicMaterial({ color: COPPER, side: DoubleSide });
    for (const pad of g.pads) {
      const mesh = new Mesh(new ShapeGeometry(shapeOf(pad.outline, pad.hole)), copper);
      mesh.position.z = 0.002;
      scene.add(mesh);
      for (const [x, y] of pad.outline) box.expandByPoint(new Vector3(x, y, 0));
    }
    if (g.courtyard) {
      const line = new LineLoop(
        new BufferGeometry().setFromPoints(g.courtyard.map(([x, y]) => new Vector3(x, y, 0.004))),
        new LineBasicMaterial({ color: COURTYARD }),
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
  camera.position.copy(center).addScaledVector(dir, radius / Math.sin((35 * Math.PI) / 360) * 1.05);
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

const mb = (n: number) => (n / 1_000_000).toFixed(1);
const kb = (n: number) => Math.max(1, Math.round(n / 1000)).toLocaleString();

function progressText(p: Progress): string {
  switch (p.stage) {
    case "starting":
      return "Starting the STEP converter…";
    case "converter":
      return p.total
        ? `Downloading the STEP converter: ${mb(p.received)} of ${mb(p.total)} MB (once per visit)`
        : `Downloading the STEP converter: ${mb(p.received)} MB received (once per visit)`;
    case "model":
      return `Downloading the model: ${kb(p.received)} of ${kb(p.total ?? p.received)} kB`;
    case "converting":
      return "Converting STEP to a mesh…";
  }
}

export default function ModelViewer({
  pkg,
  version,
  land,
  footprint,
  pads,
}: {
  pkg: string;
  version: string;
  land: ModelLand & { blob: { offset: number; size: number } };
  footprint: FootprintDoc | undefined;
  pads: ReadonlyMap<string, PadDoc>;
}) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const key = `${pkg}@${version}:${land.path}`;
  const [progress, setProgress] = useState<Progress>({ stage: "starting" });
  const [meshes, setMeshes] = useState<MeshOut[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [facts, setFacts] = useState<Facts | null>(null);

  useEffect(() => {
    let live = true;
    setMeshes(null);
    setError(null);
    setProgress({ stage: "starting" });
    const listen = (p: Progress) => live && setProgress(p);
    if (!listeners.has(key)) listeners.set(key, new Set());
    listeners.get(key)!.add(listen);
    if (typeof WebAssembly !== "object") {
      setError("this browser cannot run WebAssembly, which the STEP converter needs");
    } else {
      convert(key, modelFileUrl(pkg, version, land.path, land.blob.offset), land.blob.size).then(
        (m) => live && setMeshes(m),
        (e: unknown) => live && setError(e instanceof Error ? e.message : String(e)),
      );
    }
    return () => {
      live = false;
      listeners.get(key)?.delete(listen);
    };
  }, [key, pkg, version, land.path, land.blob.offset, land.blob.size]);

  useEffect(() => {
    if (!meshes || !canvas.current) return;
    try {
      const built = buildScene(canvas.current, meshes, land, footprint, pads);
      setFacts(built.facts);
      return built.dispose;
    } catch (e) {
      setError(`the model could not be drawn: ${e instanceof Error ? e.message : e}`);
    }
  }, [meshes, land, footprint, pads]);

  const download = docUrl(pkg, version, land.path);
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

  if (error) {
    return (
      <div className="viewer3d viewer3d-failed" role="alert">
        <p>
          <strong>The 3D body could not be shown:</strong> {error.replace(/[\s."]+$/, "")}.
        </p>
        <p>
          The file itself is unaffected: <a href={download}>download {land.path}</a>.
        </p>
      </div>
    );
  }

  return (
    <div className="viewer3d">
      <div className="viewer3d-stage">
        <canvas
          ref={canvas}
          className="viewer3d-canvas"
          aria-label={`3D body ${land.path} on land ${land.name}`}
        />
        {!meshes && (
          <div className="viewer3d-progress" role="status" aria-live="polite">
            {progressText(progress)}
          </div>
        )}
      </div>
      {meshes && (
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
            Drag to turn, scroll to zoom. <a href={download}>Download the STEP</a>. Converted in your
            browser by occt-import-js (Open CASCADE, LGPL-2.1).
          </p>
        </div>
      )}
    </div>
  );
}
