// The land under a 3D body, and the body's placement on it — pure geometry,
// no three.js, so the frame conversions are unit-tested on their own.
//
// The viewer works in the frame a STEP model is authored in: KiCad's 3D
// model frame, +x right, +y UP, +z out of the board (RFC-035 §2: "a model
// file is in its consumer's model frame — a STEP bound for KiCad has +y up").
// CoHDL's footprint frame is +y DOWN, so every land point is y-negated on the
// way in, exactly as `emit::models` negates `at`'s y on the way out to KiCad.
//
// The clause's `rotate (rx, ry, rz)` reaches KiCad unchanged, and KiCad
// applies it as Rz(−rz)·Ry(−ry)·Rx(−rx) — X first, then Y, then Z, each
// negated (tools/check_models.py `transform`: "KiCad applies Rz(−rz)").
// A model point p therefore lands at  Rz(−rz)·Ry(−ry)·Rx(−rx)·p + (x, −y, z).

import type { FootprintDoc, ModelTransformDoc, OutlineDoc, PadDoc } from "./api";
import { asArray, chamferPoints, mm } from "./apidocs-model";

export type Pt = [number, number];

export interface PadOutline {
  number: string;
  outline: Pt[];
  /// A drill or an annulus' inner edge, cut out of the copper.
  hole: Pt[] | null;
}

export interface LandGeometry {
  pads: PadOutline[];
  courtyard: Pt[] | null;
  /// Pad numbers whose definition this version's API docs do not carry; they
  /// are not drawn, and the viewer says so.
  missing: string[];
}

const ARC_STEPS = 12;

function circle(r: number, cx = 0, cy = 0, steps = ARC_STEPS * 4): Pt[] {
  const out: Pt[] = [];
  for (let i = 0; i < steps; i++) {
    const a = (i / steps) * Math.PI * 2;
    out.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]);
  }
  return out;
}

/// A rectangle w × h centred on the origin with corner radius r (0 = sharp).
function roundRect(w: number, h: number, r: number): Pt[] {
  const hw = w / 2;
  const hh = h / 2;
  const rr = Math.max(0, Math.min(r, hw, hh));
  if (rr === 0) {
    return [
      [-hw, -hh],
      [hw, -hh],
      [hw, hh],
      [-hw, hh],
    ];
  }
  const out: Pt[] = [];
  const corners: [number, number, number][] = [
    [hw - rr, -hh + rr, -Math.PI / 2],
    [hw - rr, hh - rr, 0],
    [-hw + rr, hh - rr, Math.PI / 2],
    [-hw + rr, -hh + rr, Math.PI],
  ];
  for (const [cx, cy, start] of corners) {
    for (let i = 0; i <= ARC_STEPS; i++) {
      const a = start + (i / ARC_STEPS) * (Math.PI / 2);
      out.push([cx + rr * Math.cos(a), cy + rr * Math.sin(a)]);
    }
  }
  return out;
}

/// One pad's copper (and hole) in the pad's own frame, +y down — the same
/// shapes, and the same reading of the document, as the SVG preview's
/// `PadCopper` (preview.tsx), plus polygon pads' own vertices.
export function padShape(pad: PadDoc): { outline: Pt[]; hole: Pt[] | null } {
  const size = asArray(pad.size);
  // `polygon` is RFC-018's fifth shape; the UI's PadShapeName predates it.
  const shape: string = pad.shape ?? "rect";
  let outline: Pt[];
  let hole: Pt[] | null = null;
  const vertices = asArray((pad as { vertices?: string[][] }).vertices);
  if (shape === "polygon" && vertices.length >= 3) {
    outline = vertices.map((v) => [mm(v?.[0]), mm(v?.[1])] as Pt);
  } else if (shape === "circle") {
    outline = circle(mm(size[0]) / 2);
  } else if (shape === "annulus") {
    outline = circle(mm(size[0]) / 2);
    hole = circle(mm(size[1]) / 2);
  } else if (pad.chamfer) {
    outline = chamferPoints(mm(size[0]) / 2, mm(size[1]) / 2, pad.chamfer.corner, mm(pad.chamfer.cut));
  } else {
    const w = mm(size[0]);
    const h = mm(size[1]);
    const r =
      shape === "oval"
        ? Math.min(w, h) / 2
        : pad.corner_radius !== undefined
          ? mm(pad.corner_radius)
          : 0;
    outline = roundRect(w, h, r);
  }
  if (!hole && pad.drill?.round !== undefined) hole = circle(mm(pad.drill.round) / 2);
  else if (!hole && pad.drill?.slot) {
    const w = mm(pad.drill.slot[0]);
    const l = mm(pad.drill.slot[1]);
    hole = roundRect(w, l, Math.min(w, l) / 2);
  }
  return { outline, hole };
}

/// Pad-frame point → model frame: rotate as the SVG preview does
/// (`translate(x y) rotate(−angle)` in the y-down frame), then negate y.
export function placePoint(p: Pt, x: number, y: number, angleDeg: number): Pt {
  const a = (-angleDeg * Math.PI) / 180;
  const dx = p[0] * Math.cos(a) - p[1] * Math.sin(a);
  const dy = p[0] * Math.sin(a) + p[1] * Math.cos(a);
  return [x + dx, -(y + dy)];
}

function outlinePoints(o: OutlineDoc): Pt[] | null {
  const x = mm(o?.at?.[0]);
  const y = mm(o?.at?.[1]);
  const size = asArray(o?.size);
  if (o?.shape === "circle" && size.length >= 1) return circle(mm(size[0]) / 2, x, -y);
  if (o?.shape === "rect" && size.length >= 2) {
    return roundRect(mm(size[0]), mm(size[1]), 0).map(([px, py]) => [x + px, -(y + py)] as Pt);
  }
  return null;
}

export function landGeometry(fp: FootprintDoc, pads: ReadonlyMap<string, PadDoc>): LandGeometry {
  const out: LandGeometry = { pads: [], courtyard: null, missing: [] };
  for (const placement of asArray(fp.pads)) {
    const def = pads.get(placement?.pad);
    if (!def) {
      out.missing.push(String(placement?.number));
      continue;
    }
    const x = mm(placement?.x);
    const y = mm(placement?.y);
    const r = typeof placement?.rotate === "number" ? placement.rotate : 0;
    const { outline, hole } = padShape(def);
    out.pads.push({
      number: String(placement?.number),
      outline: outline.map((p) => placePoint(p, x, y, r)),
      hole: hole ? hole.map((p) => placePoint(p, x, y, r)) : null,
    });
  }
  if (fp.courtyard) out.courtyard = outlinePoints(fp.courtyard);
  return out;
}

/// The clause's transform as an Object3D placement: position in the model
/// frame and Euler angles (radians) for order "ZYX", whose matrix is
/// Rz·Ry·Rx — so X is applied first, then Y, then Z, as KiCad does.
export function modelPlacement(t: ModelTransformDoc): {
  position: [number, number, number];
  euler: [number, number, number];
  order: "ZYX";
} {
  const rad = (d: number) => (-d * Math.PI) / 180;
  return {
    position: [t.at[0], -t.at[1], t.at[2]],
    euler: [rad(t.rotate[0]), rad(t.rotate[1]), rad(t.rotate[2])],
    order: "ZYX",
  };
}

/// Apply `modelPlacement` to one point — the reference the three.js scene
/// must agree with (tested), and what the viewer's extents read from.
export function placeModelPoint(t: ModelTransformDoc, p: [number, number, number]): [number, number, number] {
  const { position, euler } = modelPlacement(t);
  let [x, y, z] = p;
  const [ax, ay, az] = euler;
  // Rx, then Ry, then Rz.
  [y, z] = [y * Math.cos(ax) - z * Math.sin(ax), y * Math.sin(ax) + z * Math.cos(ax)];
  [x, z] = [x * Math.cos(ay) + z * Math.sin(ay), -x * Math.sin(ay) + z * Math.cos(ay)];
  [x, y] = [x * Math.cos(az) - y * Math.sin(az), x * Math.sin(az) + y * Math.cos(az)];
  return [x + position[0], y + position[1], z + position[2]];
}
