// Generates a dimensioned land drawing (DESIGN.md §5.10) from a package's
// published API-docs document. Every numeral is computed from the footprint
// and pad records; none is typed.
//
//   node tools/land.mjs <apidocs.json> <FOOTPRINT_NAME> [--plain] [--id PREFIX]
//
// Units are millimetres and the authoring frame is y-down, which is SVG's own.
// --plain omits the dimension layer and the pin numbers: the card-sized
// drawing on a package page is a silhouette, not a drawing to read.
//
// Four dimensions at most, chosen by rule, never by hand:
//   pitch  the smallest non-zero centre distance between two pads sharing a
//          column or a row -- the callout, set larger than the rest
//   span   between the outermost columns (or rows) of pad centres
//   length the long side of the top-left pad
//   width  the short side of the right-most pad
// A single round pad is measured by its diameter instead.
//
// Witness lines start clear of ALL geometry on their side, not at the pad
// edge: a witness that crosses a pad or a courtyard is a drawing error, and
// the checklist (K6) says so.
import fs from "node:fs";

const [docPath, fpName, ...rest] = process.argv.slice(2);
const plain = rest.includes("--plain");
const idIx = rest.indexOf("--id");
const id = idIx >= 0 ? rest[idIx + 1] : fpName.toLowerCase();

const doc = JSON.parse(fs.readFileSync(docPath, "utf8"));
const all = [...(doc.items ?? []), ...(doc.foreign ?? [])];
const item = all.find((i) => i.kind === "footprint" && i.name === fpName);
if (!item) throw new Error(`no footprint ${fpName} in ${docPath}`);
const fp = item.footprint;
const padOf = (ref) => {
  const short = ref.split("::").pop();
  const p = all.find((i) => i.kind === "pad" && (i.fq === ref || i.name === short));
  if (!p) throw new Error(`no pad ${ref}`);
  return p.pad;
};

const n = (v) => Number(v);
const f = (v) => (Math.round(v * 1000) / 1000).toString();
const mm = (v) => v.toFixed(2);
const A = 0.2; // arrowhead length
const CLEAR = 0.15; // a witness line starts this far clear of the drawing
const GAP = 0.75; // a dimension line sits this far outside the drawing

// ---- geometry -------------------------------------------------------------
const pads = fp.pads.map((p) => {
  const rec = padOf(p.pad);
  const size = rec.size.map(n);
  return {
    num: p.number,
    x: n(p.x),
    y: n(p.y),
    shape: rec.shape,
    w: size[0],
    h: size.length > 1 ? size[1] : size[0],
  };
});
const big = pads.reduce((a, b) => (a.w * a.h >= b.w * b.h ? a : b));
const cy = fp.courtyard;
const silk = (fp.silk ?? []).filter((s) => s.kind === "circle");

let gx0 = Infinity, gy0 = Infinity, gx1 = -Infinity, gy1 = -Infinity;
const grow = (x, y, w, h) => {
  gx0 = Math.min(gx0, x - w / 2); gx1 = Math.max(gx1, x + w / 2);
  gy0 = Math.min(gy0, y - h / 2); gy1 = Math.max(gy1, y + h / 2);
};
for (const p of pads) grow(p.x, p.y, p.w, p.h);
for (const s of silk) grow(n(s.at[0]), n(s.at[1]), n(s.radius) * 2, n(s.radius) * 2);
if (cy) {
  const at = (cy.at ?? ["0", "0"]).map(n);
  const s = cy.size.map(n);
  grow(at[0], at[1], s[0], cy.shape === "circle" ? s[0] : s[1]);
}
let [x0, y0, x1, y1] = [gx0, gy0, gx1, gy1];

// ---- which dimensions -----------------------------------------------------
const near = (a, b) => Math.abs(a - b) < 1e-6;
let pitch = null, pitchAxis = null, pitchPair = null;
for (const axis of ["y", "x"]) {
  const other = axis === "y" ? "x" : "y";
  for (const a of pads) {
    for (const b of pads) {
      if (a === b || !near(a[other], b[other])) continue;
      const d = Math.abs(a[axis] - b[axis]);
      if (d > 1e-6 && (pitch === null || d < pitch - 1e-9)) {
        pitch = d;
        pitchAxis = axis;
        pitchPair = a[axis] < b[axis] ? [a, b] : [b, a];
      }
    }
  }
  if (pitch !== null) break;
}
const spanAxis = pitchAxis === "y" ? "x" : "y";
const spanVals = pads.map((p) => p[spanAxis]);
const span = spanVals.length ? Math.max(...spanVals) - Math.min(...spanVals) : 0;
// The two pad sides are measured on different pads so one corner is not crowded.
const lenPad = pads.reduce((a, b) => (a.y < b.y || (near(a.y, b.y) && a.x <= b.x) ? a : b));
const widPad = pads.reduce((a, b) => (a.x > b.x || (near(a.x, b.x) && a.y < b.y) ? a : b));

// ---- drawing primitives ---------------------------------------------------
const dims = [];
const line = (d) => `<path class="stroke" pathLength="1" d="${d}"/>`;
const arrow = (x, y, dir) => {
  const [dx, dy] = { l: [1, 0], r: [-1, 0], u: [0, 1], d: [0, -1] }[dir];
  const [nx, ny] = [dy, dx];
  return `<path class="tip" d="M${f(x)} ${f(y)}L${f(x + dx * A + nx * A * 0.3)} ${f(
    y + dy * A + ny * A * 0.3
  )}L${f(x + dx * A - nx * A * 0.3)} ${f(y + dy * A - ny * A * 0.3)}Z"/>`;
};

// A vertical dimension at x, between y=a and y=b, witnesses reaching in from
// the drawing's right or left edge.
function vdim(cls, x, a, b, text, side, callout) {
  const from = side === "left" ? gx0 - CLEAR : gx1 + CLEAR;
  const to = side === "left" ? x - 0.18 : x + 0.18;
  const g = [`<g class="dim ${cls}">`];
  g.push(line(`M${f(from)} ${f(a)}H${f(to)}M${f(from)} ${f(b)}H${f(to)}`));
  g.push(line(`M${f(x)} ${f(a - A * 1.5)}V${f(b + A * 1.5)}`));
  g.push(arrow(x, a, "u"), arrow(x, b, "d"));
  const tx = side === "left" ? x - 0.22 : x + 0.22;
  g.push(
    `<text class="fig${callout ? " fig--callout" : ""}" x="${f(tx)}" y="${f(
      (a + b) / 2
    )}" text-anchor="${side === "left" ? "end" : "start"}">${text}</text>`
  );
  g.push(`</g>`);
  dims.push(g.join("\n"));
  if (side === "left") x0 = Math.min(x0, x - 1.6);
  else x1 = Math.max(x1, x + 1.6);
}

// A horizontal dimension at y, between x=a and x=b.
function hdim(cls, y, a, b, text, side, callout) {
  const from = side === "top" ? gy0 - CLEAR : gy1 + CLEAR;
  const to = side === "top" ? y + 0.18 : y - 0.18;
  const g = [`<g class="dim ${cls}">`];
  g.push(line(`M${f(a)} ${f(from)}V${f(to)}M${f(b)} ${f(from)}V${f(to)}`));
  g.push(line(`M${f(a - A * 1.5)} ${f(y)}H${f(b + A * 1.5)}`));
  g.push(arrow(a, y, "l"), arrow(b, y, "r"));
  g.push(
    `<text class="fig${callout ? " fig--callout" : ""}" x="${f((a + b) / 2)}" y="${f(
      side === "top" ? y - 0.2 : y - 0.2
    )}" text-anchor="middle">${text}</text>`
  );
  g.push(`</g>`);
  dims.push(g.join("\n"));
  if (side === "top") y0 = Math.min(y0, y - 0.9);
  else y1 = Math.max(y1, y + 0.3);
}

if (!plain) {
  if (pitch !== null && pitchAxis === "y") {
    vdim("dim--pitch", gx0 - GAP, pitchPair[0].y, pitchPair[1].y, mm(pitch), "left", true);
  } else if (pitch !== null) {
    hdim("dim--pitch", gy0 - GAP, pitchPair[0].x, pitchPair[1].x, mm(pitch), "top", true);
  }
  if (span > 1e-6 && spanAxis === "x") {
    hdim("dim--rows", gy1 + GAP, Math.min(...spanVals), Math.max(...spanVals), mm(span), "bottom");
  } else if (span > 1e-6) {
    vdim("dim--rows", gx1 + GAP, Math.min(...spanVals), Math.max(...spanVals), mm(span), "right");
  }
  if (big.shape === "circle" && pads.length === 1) {
    hdim("dim--len", gy0 - GAP, big.x - big.w / 2, big.x + big.w / 2, mm(big.w), "top", true);
  } else {
    hdim("dim--len", gy0 - GAP, lenPad.x - lenPad.w / 2, lenPad.x + lenPad.w / 2, mm(lenPad.w), "top");
    vdim("dim--wid", gx1 + GAP * 2.2, widPad.y - widPad.h / 2, widPad.y + widPad.h / 2, mm(widPad.h), "right");
  }
}

// ---- document -------------------------------------------------------------
const out = [];
const pad = 0.25;
out.push(
  `<svg class="${plain ? "land" : "land draw"}" viewBox="${f(x0 - pad)} ${f(y0 - pad)} ${f(
    x1 - x0 + pad * 2
  )} ${f(y1 - y0 + pad * 2)}" role="img" aria-labelledby="${id}-t ${id}-d">`
);
out.push(`<title id="${id}-t">Land pattern ${item.fq}</title>`);
const court = cy
  ? cy.shape === "circle"
    ? `, inside a ${mm(n(cy.size[0]))} millimetre courtyard`
    : `, inside a ${mm(n(cy.size[0]))} by ${mm(n(cy.size[1]))} millimetre courtyard`
  : "";
const desc =
  pads.length === 1
    ? `One ${big.shape} pad ${mm(big.w)} millimetres across${court}.`
    : `${pads.length} pads of ${mm(Math.max(big.w, big.h))} by ${mm(
        Math.min(big.w, big.h)
      )} millimetres${pitch !== null ? `, at a ${mm(pitch)} millimetre pitch` : ""}${
        span > 1e-6 ? `, ${mm(span)} millimetres between the outer rows` : ""
      }${court}.`;
out.push(`<desc id="${id}-d">${desc}</desc>`);

if (cy) {
  const at = (cy.at ?? ["0", "0"]).map(n);
  const s = cy.size.map(n);
  out.push(
    cy.shape === "circle"
      ? `<circle class="court" cx="${f(at[0])}" cy="${f(at[1])}" r="${f(s[0] / 2)}"/>`
      : `<rect class="court" x="${f(at[0] - s[0] / 2)}" y="${f(at[1] - s[1] / 2)}" width="${f(
          s[0]
        )}" height="${f(s[1])}"/>`
  );
}
for (const s of silk) {
  out.push(
    `<circle class="silk" cx="${f(n(s.at[0]))}" cy="${f(n(s.at[1]))}" r="${f(n(s.radius))}"/>`
  );
}
out.push(`<g class="pads">`);
for (const p of pads) {
  out.push(
    p.shape === "circle"
      ? `<circle cx="${f(p.x)}" cy="${f(p.y)}" r="${f(p.w / 2)}"/>`
      : `<rect x="${f(p.x - p.w / 2)}" y="${f(p.y - p.h / 2)}" width="${f(p.w)}" height="${f(
          p.h
        )}"/>`
  );
}
out.push(`</g>`);
if (!plain) {
  out.push(`<g class="nums">`);
  for (const p of pads) out.push(`<text x="${f(p.x)}" y="${f(p.y)}">${p.num}</text>`);
  out.push(`</g>`);
}
out.push(...dims);
out.push(`</svg>`);
process.stdout.write(out.join("\n") + "\n");
