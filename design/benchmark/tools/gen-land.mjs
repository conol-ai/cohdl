// Generates the dimensioned land drawing in index.html from the land's published
// geometry (tools/SOP8P65X490X110N.json, cut from the registry's API docs).
//   node design/benchmark/tools/gen-land.mjs > land.svg
// Units are millimetres; the authoring frame is y-down, which is SVG's own.
// Every dimension numeral is computed from the geometry, never typed.
import fs from "node:fs";
const here = new URL(".", import.meta.url).pathname;
const doc = JSON.parse(fs.readFileSync(here + "SOP8P65X490X110N.json", "utf8"));
const fp = doc.items.find((i) => i.kind === "footprint").footprint;
const pad = doc.items.find((i) => i.kind === "pad").pad;
const [pw, ph] = pad.size.map(Number);
const P = Object.fromEntries(fp.pads.map((p) => [p.number, { x: +p.x, y: +p.y }]));
const cy = { w: +fp.courtyard.size[0], h: +fp.courtyard.size[1] };
const f = (n) => (Math.round(n * 1000) / 1000).toString();
const mm = (n) => n.toFixed(2);
const A = 0.2; // arrowhead length
const arrow = (x, y, dir) => {
  const [dx, dy] = { l: [1, 0], r: [-1, 0], u: [0, 1], d: [0, -1] }[dir];
  const [nx, ny] = [dy, dx];
  return `<path class="tip" d="M${f(x)} ${f(y)}L${f(x + dx * A + nx * A * 0.3)} ${f(y + dy * A + ny * A * 0.3)}L${f(x + dx * A - nx * A * 0.3)} ${f(y + dy * A - ny * A * 0.3)}Z"/>`;
};
const line = (d) => `<path class="stroke" pathLength="1" d="${d}"/>`;
const out = [];
const pitch = P[2].y - P[1].y;
const rows = P[8].x - P[1].x;
out.push(`<svg class="land" viewBox="-5.6 -3.5 11.2 7.2" role="img" aria-labelledby="land-title land-desc">`);
out.push(`<title id="land-title">Land pattern contrib_rtc::SOP8P65X490X110N</title>`);
out.push(`<desc id="land-desc">Eight pads of ${mm(pw)} by ${mm(ph)} millimetres in two columns ${mm(rows)} millimetres apart, at a ${mm(pitch)} millimetre pitch, inside a ${mm(cy.w)} by ${mm(cy.h)} millimetre courtyard. Pin 1 is marked by a dot at the upper left.</desc>`);
out.push(`<rect class="court" x="${f(-cy.w / 2)}" y="${f(-cy.h / 2)}" width="${f(cy.w)}" height="${f(cy.h)}"/>`);
for (const s of fp.silk) if (s.kind === "circle") out.push(`<circle class="silk" cx="${s.at[0]}" cy="${s.at[1]}" r="${s.radius}"/>`);
out.push(`<g class="pads">`);
for (const p of fp.pads) out.push(`<rect x="${f(+p.x - pw / 2)}" y="${f(+p.y - ph / 2)}" width="${f(pw)}" height="${f(ph)}"/>`);
out.push(`</g><g class="nums">`);
for (const p of fp.pads) out.push(`<text x="${f(+p.x)}" y="${f(+p.y)}">${p.number}</text>`);
out.push(`</g>`);

// 1. The pitch, between pads 3 and 4 (clear of the pin 1 dot): the callout.
//    Arrows sit outside a gap this small.
{
  const x = -4.35, y1 = P[3].y, y2 = P[4].y, left = P[3].x - pw / 2;
  out.push(`<g class="dim dim--pitch">`);
  out.push(line(`M${f(left - 0.12)} ${f(y1)}H${f(x - 0.18)}M${f(left - 0.12)} ${f(y2)}H${f(x - 0.18)}`));
  out.push(line(`M${f(x)} ${f(y1 - 0.62)}V${f(y2 + 0.62)}`));
  out.push(arrow(x, y1, "d") + arrow(x, y2, "u"));
  out.push(`<text class="fig fig--callout" x="${f(x - 0.22)}" y="${f((y1 + y2) / 2)}" text-anchor="end">${mm(pitch)}</text>`);
  out.push(`</g>`);
}
// 2. Column spacing, centre to centre, below the land.
{
  const y = 2.78, x1 = P[4].x, x2 = P[5].x, bottom = P[4].y + ph / 2;
  out.push(`<g class="dim dim--rows">`);
  out.push(line(`M${f(x1)} ${f(bottom + 0.12)}V${f(y + 0.18)}M${f(x2)} ${f(bottom + 0.12)}V${f(y + 0.18)}`));
  out.push(line(`M${f(x1)} ${f(y)}H${f(x2)}`));
  out.push(arrow(x1, y, "l") + arrow(x2, y, "r"));
  out.push(`<text class="fig" x="0" y="${f(y - 0.2)}" text-anchor="middle">${mm(rows)}</text>`);
  out.push(`</g>`);
}
// 3. Pad length, above pad 8.
{
  const y = -2.78, x1 = P[8].x - pw / 2, x2 = P[8].x + pw / 2, top = P[8].y - ph / 2;
  out.push(`<g class="dim dim--len">`);
  out.push(line(`M${f(x1)} ${f(top - 0.12)}V${f(y - 0.18)}M${f(x2)} ${f(top - 0.12)}V${f(y - 0.18)}`));
  out.push(line(`M${f(x1)} ${f(y)}H${f(x2)}`));
  out.push(arrow(x1, y, "l") + arrow(x2, y, "r"));
  out.push(`<text class="fig" x="${f(P[8].x)}" y="${f(y - 0.2)}" text-anchor="middle">${mm(pw)}</text>`);
  out.push(`</g>`);
}
// 4. Pad width, right of pad 5.
{
  const x = 4.35, y1 = P[5].y - ph / 2, y2 = P[5].y + ph / 2, right = P[5].x + pw / 2;
  out.push(`<g class="dim dim--wid">`);
  out.push(line(`M${f(right + 0.12)} ${f(y1)}H${f(x + 0.18)}M${f(right + 0.12)} ${f(y2)}H${f(x + 0.18)}`));
  out.push(line(`M${f(x)} ${f(y1 - 0.62)}V${f(y2 + 0.62)}`));
  out.push(arrow(x, y1, "d") + arrow(x, y2, "u"));
  out.push(`<text class="fig" x="${f(x + 0.22)}" y="${f((y1 + y2) / 2)}" text-anchor="start">${mm(ph)}</text>`);
  out.push(`</g>`);
}
out.push(`</svg>`);
process.stdout.write(out.join("\n") + "\n");
