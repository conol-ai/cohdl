// Client-side SVG previews for the API explorer: an auto-drawn IC-style
// schematic symbol for devices, and an exact footprint rendering from the
// docs payload. Every drawn string is publisher content and only ever
// becomes React text or an SVG attribute. Colors come from CSS variables
// (the `--fp-*` layer palette and the design tokens) — never hex in here.

import React from "react";
import type { DevicePinDoc, PadDoc, SilkDoc } from "./api";
import {
  arcPath,
  asArray,
  chamferPoints,
  mm,
  symbolSides,
} from "./apidocs-model";

// --- schematic symbol -------------------------------------------------------

const PITCH = 26; // pin grid, viewBox units
const STUB = 30; // pin stub length
const CHAR_W = 6.2; // 10px mono advance estimate, for body sizing

function centers(count: number, extent: number): number[] {
  const start = (extent - (count - 1) * PITCH) / 2;
  return Array.from({ length: count }, (_, i) => start + i * PITCH);
}

function maxNameLen(pins: DevicePinDoc[]): number {
  return pins.reduce((max, pin) => Math.max(max, String(pin?.name ?? "").length), 0);
}

function pinClass(pin: DevicePinDoc): string | undefined {
  return pin.obligation === "optional" ? "sym-optional" : undefined;
}

function pinTitle(pin: DevicePinDoc): string {
  const numbers = asArray(pin.numbers).join(", ");
  return `${pin.name} — ${pin.role}, pin ${numbers}${
    pin.obligation === "optional" ? " (optional)" : ""
  }`;
}

/// IC-style auto-drawn symbol: rect body, pin stubs with physical numbers
/// outside and names inside, optional pins dashed. The caller passes the
/// chosen variant's pin set. Height scales with pin count — tall is fine.
export function SymbolPreview({ label, pins }: { label: string; pins: DevicePinDoc[] }) {
  const sides = symbolSides(pins);
  const lrRows = Math.max(sides.left.length, sides.right.length);
  const tbCols = Math.max(sides.top.length, sides.bottom.length);
  const bodyW = Math.max(
    110,
    (tbCols + 1) * PITCH,
    (maxNameLen(sides.left) + maxNameLen(sides.right)) * CHAR_W + 40,
  );
  const bodyH = Math.max(
    70,
    (lrRows + 1) * PITCH,
    Math.max(maxNameLen(sides.top), maxNameLen(sides.bottom)) * CHAR_W + 26,
  );
  const leftY = centers(sides.left.length, bodyH);
  const rightY = centers(sides.right.length, bodyH);
  const topX = centers(sides.top.length, bodyW);
  const bottomX = centers(sides.bottom.length, bodyW);
  const padLeft = sides.left.length > 0 ? STUB + 10 : 12;
  const padRight = sides.right.length > 0 ? STUB + 10 : 12;
  const padTop = sides.top.length > 0 ? STUB + 16 : 12;
  const padBottom = sides.bottom.length > 0 ? STUB + 16 : 12;
  const totalW = padLeft + bodyW + padRight;
  const totalH = padTop + bodyH + padBottom;

  return (
    <svg
      className="sym-svg"
      viewBox={`${-padLeft} ${-padTop} ${totalW} ${totalH}`}
      width={totalW}
      height={totalH}
      role="img"
      aria-label={label}
    >
      <rect className="sym-body" x={0} y={0} width={bodyW} height={bodyH} rx={3} />
      {sides.left.map((pin, i) => (
        <g key={pin.name} className={pinClass(pin)}>
          <title>{pinTitle(pin)}</title>
          <line className="sym-pin" x1={-STUB} y1={leftY[i]} x2={0} y2={leftY[i]} />
          <text className="sym-number" x={-STUB / 2} y={leftY[i] - 4} textAnchor="middle">
            {asArray(pin.numbers).join(",")}
          </text>
          <text className="sym-name" x={8} y={leftY[i]} dominantBaseline="central">
            {pin.name}
          </text>
        </g>
      ))}
      {sides.right.map((pin, i) => (
        <g key={pin.name} className={pinClass(pin)}>
          <title>{pinTitle(pin)}</title>
          <line className="sym-pin" x1={bodyW} y1={rightY[i]} x2={bodyW + STUB} y2={rightY[i]} />
          <text
            className="sym-number"
            x={bodyW + STUB / 2}
            y={rightY[i] - 4}
            textAnchor="middle"
          >
            {asArray(pin.numbers).join(",")}
          </text>
          <text
            className="sym-name"
            x={bodyW - 8}
            y={rightY[i]}
            textAnchor="end"
            dominantBaseline="central"
          >
            {pin.name}
          </text>
        </g>
      ))}
      {sides.top.map((pin, i) => (
        <g key={pin.name} className={pinClass(pin)}>
          <title>{pinTitle(pin)}</title>
          <line className="sym-pin" x1={topX[i]} y1={-STUB} x2={topX[i]} y2={0} />
          <text className="sym-number" x={topX[i]} y={-STUB - 5} textAnchor="middle">
            {asArray(pin.numbers).join(",")}
          </text>
          <text
            className="sym-name"
            x={topX[i]}
            y={8}
            transform={`rotate(90 ${topX[i]} 8)`}
            dominantBaseline="central"
          >
            {pin.name}
          </text>
        </g>
      ))}
      {sides.bottom.map((pin, i) => (
        <g key={pin.name} className={pinClass(pin)}>
          <title>{pinTitle(pin)}</title>
          <line className="sym-pin" x1={bottomX[i]} y1={bodyH} x2={bottomX[i]} y2={bodyH + STUB} />
          <text
            className="sym-number"
            x={bottomX[i]}
            y={bodyH + STUB + 12}
            textAnchor="middle"
          >
            {asArray(pin.numbers).join(",")}
          </text>
          <text
            className="sym-name"
            x={bottomX[i]}
            y={bodyH - 8}
            transform={`rotate(90 ${bottomX[i]} ${bodyH - 8})`}
            textAnchor="end"
            dominantBaseline="central"
          >
            {pin.name}
          </text>
        </g>
      ))}
    </svg>
  );
}

// --- footprint --------------------------------------------------------------

/// One pad's copper (plus its drill), drawn in the pad's own frame — the
/// caller translates/rotates. Resolved shapes: rect, circle, oval (stadium),
/// annulus (ring), roundrect via corner_radius, one-corner 45° chamfer.
export function PadCopper({ pad, hair }: { pad: PadDoc; hair: number }) {
  const size = pad.size ?? [];
  const shape = pad.shape ?? "rect";
  let copper: React.ReactNode;
  if (shape === "circle") {
    copper = <circle className="fp-copper-fill" r={mm(size[0]) / 2} />;
  } else if (shape === "annulus") {
    const outer = mm(size[0]) / 2;
    const inner = mm(size[1]) / 2;
    copper = (
      <circle
        className="fp-copper-stroke"
        r={(outer + inner) / 2}
        strokeWidth={Math.max(outer - inner, hair)}
      />
    );
  } else if (pad.chamfer) {
    const points = chamferPoints(
      mm(size[0]) / 2,
      mm(size[1]) / 2,
      pad.chamfer.corner,
      mm(pad.chamfer.cut),
    );
    copper = (
      <polygon
        className="fp-copper-fill"
        points={points.map(([x, y]) => `${x},${y}`).join(" ")}
      />
    );
  } else {
    const w = mm(size[0]);
    const h = mm(size[1]);
    const rx =
      shape === "oval"
        ? Math.min(w, h) / 2
        : pad.corner_radius !== undefined
          ? Math.min(mm(pad.corner_radius), Math.min(w, h) / 2)
          : 0;
    copper = (
      <rect className="fp-copper-fill" x={-w / 2} y={-h / 2} width={w} height={h} rx={rx} ry={rx} />
    );
  }
  let drill: React.ReactNode = null;
  if (pad.drill?.round !== undefined) {
    drill = <circle className="fp-hole" r={mm(pad.drill.round) / 2} />;
  } else if (pad.drill?.slot) {
    const w = mm(pad.drill.slot[0]);
    const l = mm(pad.drill.slot[1]);
    const rx = Math.min(w, l) / 2;
    drill = (
      <rect className="fp-hole" x={-w / 2} y={-l / 2} width={w} height={l} rx={rx} ry={rx} />
    );
  }
  return (
    <>
      {copper}
      {drill}
    </>
  );
}

export function SilkShape({ g, hair }: { g: SilkDoc; hair: number }) {
  if (!g) return null;
  switch (g.kind) {
    case "line":
      return (
        <line
          className="fp-silk"
          x1={mm(g.from?.[0])}
          y1={mm(g.from?.[1])}
          x2={mm(g.to?.[0])}
          y2={mm(g.to?.[1])}
          strokeWidth={mm(g.width)}
          strokeLinecap="round"
        />
      );
    case "circle": {
      if (g.fill) {
        // A filled circle with stroke width w is a filled circle of r + w/2.
        return <circle className="fp-silk-fill" cx={mm(g.at?.[0])} cy={mm(g.at?.[1])} r={mm(g.radius) + mm(g.width) / 2} />;
      }
      return (
        <circle
          className="fp-silk"
          cx={mm(g.at?.[0])}
          cy={mm(g.at?.[1])}
          r={mm(g.radius)}
          strokeWidth={mm(g.width) || hair}
        />
      );
    }
    case "arc": {
      // A degenerate zero-sweep arc has an empty path — draw nothing,
      // matching the compiler's degenerate point.
      const d = arcPath(mm(g.at?.[0]), mm(g.at?.[1]), mm(g.radius), g.start_angle, g.end_angle);
      if (!d) return null;
      return (
        <path className="fp-silk" d={d} strokeWidth={mm(g.width)} strokeLinecap="round" />
      );
    }
    case "polygon": {
      const points = asArray(g.points)
        .map((p) => `${mm(p?.[0])},${mm(p?.[1])}`)
        .join(" ");
      if (g.fill) return <polygon className="fp-silk-fill" points={points} />;
      return (
        <polygon
          className="fp-silk"
          points={points}
          strokeWidth={mm(g.width) || hair}
          strokeLinejoin="round"
        />
      );
    }
    default:
      return null;
  }
}
