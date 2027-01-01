// Geometry and dimension placement follow the frozen land.mjs. Publisher
// strings are React text, never HTML. Rotated/non-rectangular pads retain
// the existing exact preview derivation rather than becoming rectangles.
import React, { useEffect, useId, useRef } from "react";
import type { ApiDocsItem, PadDoc } from "./api";
import { PadCopper, SilkShape } from "./preview";
import { rotatedHalfExtents } from "./apidocs-model";
export type FootprintItem = Extract<ApiDocsItem, {
  kind: "footprint";
}>;
const near = (a: number, b: number) => Math.abs(a - b) < 1e-6;
const fixed = (n: number) => (Math.round(n * 1000) / 1000).toString();
const mm = (n: number) => n.toFixed(2);
export function Identifier({ name }: {
  name: string;
}) {
  return <>{[...name].map((ch, i) => <React.Fragment key={i}>{ch}{((ch === "_" && i + 1 < name.length && !(/\d/.test(name[i - 1] ?? "") && /\d/.test(name[i + 1]))) || (/\d/.test(ch) && /[a-zA-Z]/.test(name[i + 1] ?? ""))) && <wbr />}</React.Fragment>)}</>;
}
export function LandDrawing({ item, pads, plain = false }: {
  item: FootprintItem;
  pads: ReadonlyMap<string, PadDoc>;
  plain?: boolean;
}) {
  const id = useId().replace(/:/g, "");
  const ref = useRef<SVGSVGElement>(null);
  useEffect(() => {
    const svg = ref.current;
    if (!svg || plain || svg.classList.contains("is-drawn"))
      return;
    if (matchMedia("(prefers-reduced-motion: reduce)").matches || !("IntersectionObserver" in window)) {
      svg.classList.add("is-drawn");
      return;
    }
    const observer = new IntersectionObserver(entries => {
      if (entries.some(e => e.isIntersecting && e.intersectionRatio >= 0.45)) {
        svg.classList.add("is-drawn");
        observer.disconnect();
      }
    }, { threshold: 0.45 });
    observer.observe(svg);
    return () => observer.disconnect();
  }, [item.fq, plain]);
  const fp = item.footprint;
  const positions = (fp.pads ?? []).flatMap(p => {
    const def = pads.get(p.pad);
    if (!def?.size?.length)
      return [];
    return [{ ...p, x: +p.x, y: +p.y, w: +def.size[0], h: +(def.size[1] ?? def.size[0]), def }];
  });
  if (!positions.length)
    return plain ? <span className="t-small muted">No pad geometry declared.</span> : <p className="empty">No pad geometry declared for <span className="mono">{item.name}</span>.</p>;
  let gx0 = Infinity, gy0 = Infinity, gx1 = -Infinity, gy1 = -Infinity;
  const grow = (x: number, y: number, w: number, h: number) => { gx0 = Math.min(gx0, x - w / 2); gx1 = Math.max(gx1, x + w / 2); gy0 = Math.min(gy0, y - h / 2); gy1 = Math.max(gy1, y + h / 2); };
  for (const p of positions) {
    const e = rotatedHalfExtents(p.w / 2, p.h / 2, p.rotate ?? 0);
    grow(p.x, p.y, e.hw * 2, e.hh * 2);
  }
  const cy = fp.courtyard;
  if (cy)
    grow(+(cy.at?.[0] ?? 0), +(cy.at?.[1] ?? 0), +cy.size[0], +(cy.size[1] ?? cy.size[0]));
  for (const s of fp.silk ?? [])
    if (s.kind === "circle")
      grow(+s.at[0], +s.at[1], +s.radius * 2, +s.radius * 2);
  let [x0, y0, x1, y1] = [gx0, gy0, gx1, gy1];
  let pitch: number | null = null;
  let axis: "x" | "y" = "y";
  let pair = [positions[0], positions[0]];
  for (const a of ["y", "x"] as const) {
    const other = a === "y" ? "x" : "y";
    for (const p of positions)
      for (const q of positions) {
        const d = Math.abs(p[a] - q[a]);
        if (near(p[other], q[other]) && d > 1e-6 && (pitch === null || d < pitch - 1e-9)) {
          pitch = d;
          axis = a;
          pair = p[a] < q[a] ? [p, q] : [q, p];
        }
      }
    if (pitch !== null)
      break;
  }
  const spanAxis = axis === "y" ? "x" : "y";
  const values = positions.map(p => p[spanAxis]);
  const span = Math.max(...values) - Math.min(...values);
  const big = positions.reduce((a, b) => a.w * a.h >= b.w * b.h ? a : b);
  const len = positions.reduce((a, b) => a.y < b.y || (near(a.y, b.y) && a.x <= b.x) ? a : b);
  const wid = positions.reduce((a, b) => a.x > b.x || (near(a.x, b.x) && a.y < b.y) ? a : b);
  const dims: React.ReactNode[] = [];
  const arrow = (x: number, y: number, dir: "l" | "r" | "u" | "d") => {
    const [dx, dy] = { l: [1, 0], r: [-1, 0], u: [0, 1], d: [0, -1] }[dir];
    return <path className="tip" d={`M${fixed(x)} ${fixed(y)}L${fixed(x + dx * .2 + dy * .06)} ${fixed(y + dy * .2 + dx * .06)}L${fixed(x + dx * .2 - dy * .06)} ${fixed(y + dy * .2 - dx * .06)}Z`} />;
  };
  const line = (d: string) => <path className="stroke" pathLength="1" d={d} />;
  const vdim = (cls: string, x: number, a: number, b: number, text: number, left: boolean, callout = false) => {
    const from = left ? gx0 - .15 : gx1 + .15, to = left ? x - .18 : x + .18;
    dims.push(<g key={cls} className={`dim ${cls}`}>{line(`M${fixed(from)} ${fixed(a)}H${fixed(to)}M${fixed(from)} ${fixed(b)}H${fixed(to)}`)}{line(`M${fixed(x)} ${fixed(a - .3)}V${fixed(b + .3)}`)}{arrow(x, a, "u")}{arrow(x, b, "d")}<text className={`fig${callout ? " fig--callout" : ""}`} x={fixed(left ? x - .22 : x + .22)} y={fixed((a + b) / 2)} textAnchor={left ? "end" : "start"}>{mm(text)}</text>
    </g>);
    if (left)
      x0 = Math.min(x0, x - 1.6);
    else
      x1 = Math.max(x1, x + 1.6);
  };
  const hdim = (cls: string, y: number, a: number, b: number, text: number, top: boolean, callout = false) => {
    const from = top ? gy0 - .15 : gy1 + .15, to = top ? y + .18 : y - .18;
    dims.push(<g key={cls} className={`dim ${cls}`}>{line(`M${fixed(a)} ${fixed(from)}V${fixed(to)}M${fixed(b)} ${fixed(from)}V${fixed(to)}`)}{line(`M${fixed(a - .3)} ${fixed(y)}H${fixed(b + .3)}`)}{arrow(a, y, "l")}{arrow(b, y, "r")}<text className={`fig${callout ? " fig--callout" : ""}`} x={fixed((a + b) / 2)} y={fixed(y - .2)} textAnchor="middle">{mm(text)}</text>
    </g>);
    if (top)
      y0 = Math.min(y0, y - .9);
    else
      y1 = Math.max(y1, y + .3);
  };
  if (!plain) {
    if (pitch !== null) {
      if (axis === "y")
        vdim("dim--pitch", gx0 - .75, pair[0].y, pair[1].y, pitch, true, true);
      else
        hdim("dim--pitch", gy0 - .75, pair[0].x, pair[1].x, pitch, true, true);
    }
    if (span > 1e-6) {
      if (spanAxis === "x")
        hdim("dim--rows", gy1 + .75, Math.min(...values), Math.max(...values), span, false);
      else
        vdim("dim--rows", gx1 + .75, Math.min(...values), Math.max(...values), span, false);
    }
    if (positions.length === 1 && big.def.shape === "circle")
      hdim("dim--len", gy0 - .75, big.x - big.w / 2, big.x + big.w / 2, big.w, true, true);
    else {
      hdim("dim--len", gy0 - .75, len.x - len.w / 2, len.x + len.w / 2, len.w, true);
      vdim("dim--wid", gx1 + .75 * 2.2, wid.y - wid.h / 2, wid.y + wid.h / 2, wid.h, false);
    }
  }
  const desc = `${positions.length} pads of ${mm(Math.max(big.w, big.h))} by ${mm(Math.min(big.w, big.h))} millimetres${pitch !== null ? `, at a ${mm(pitch)} millimetre pitch` : ""}${span > 1e-6 ? `, ${mm(span)} millimetres between the outer rows` : ""}${cy ? `, inside a ${cy.size.map(n => mm(+n)).join(" by ")} millimetre courtyard` : ""}.`;
  return <svg ref={ref} key={item.fq} className={`land${plain ? "" : " draw"}`} viewBox={[x0 - .25, y0 - .25, x1 - x0 + .5, y1 - y0 + .5].map(fixed).join(" ")} role="img" aria-labelledby={`${id}-t ${id}-d`}>
    <title id={`${id}-t`}>{`Land pattern ${item.fq}`}</title>
    <desc id={`${id}-d`}>{desc}</desc>
    {cy && (cy.shape === "circle" ? <circle className="court" cx={+(cy.at?.[0] ?? 0)} cy={+(cy.at?.[1] ?? 0)} r={+cy.size[0] / 2} /> : <rect className="court" x={+(cy.at?.[0] ?? 0) - +cy.size[0] / 2} y={+(cy.at?.[1] ?? 0) - +cy.size[1] / 2} width={+cy.size[0]} height={+cy.size[1]} />)}
    <g className="pads">{positions.map((p, i) => <g key={i} transform={`translate(${p.x} ${p.y}) rotate(${-(p.rotate ?? 0)})`}>
      <PadCopper pad={p.def} hair={.018} />
    </g>)}</g>
    {(fp.silk ?? []).map((s, i) => <SilkShape key={i} g={s} hair={.018} />)}
    {!plain && <g className="nums">{positions.map((p, i) => <text key={i} x={fixed(p.x)} y={fixed(p.y)}>{p.number}</text>)}</g>}{dims}
  </svg>;
}
