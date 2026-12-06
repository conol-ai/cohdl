// DESIGN-CHECKLIST G5, K9 and D1, measured on rendered pages (gate, 2026-12-07).
//   G5  characters on the longest rendered line of every running-text block:
//       Body (>=16.5px) at most 72 (the 68 target plus narrow-glyph
//       tolerance), Small at most 80. Counted, never inferred
//       from a declared width.
//   K9  on a registry package page, every land's body state is above the fold.
//   D1  a sticky table head sits at or above the first row it heads.
// Run the repo-root server first:  python3 -m http.server 5310 --bind 127.0.0.1
// Usage: node tools/measure.mjs [page ...]   (default: every prototype page)
import { createRequire } from "node:module";
import fs from "node:fs";
const require = createRequire("/Users/tony/.npm/_npx/e41f203b7505f1fb/node_modules/");
const { chromium } = require("playwright-core");
const BASE = "http://127.0.0.1:5310/design/prototypes/";
const args = process.argv.slice(2);
const PAGES = args.length ? args : ["site", "registry"].flatMap((d) =>
  fs.readdirSync(new URL(`../${d}/`, import.meta.url)).filter((f) => f.endsWith(".html")).map((f) => `${d}/${f}`));
const b = await chromium.launch({ channel: "chrome", headless: true });
let bad = 0;
for (const [w, h] of [[1440, 900], [1024, 768], [390, 844]]) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, isMobile: w < 500, hasTouch: w < 500 });
  for (const rel of PAGES) {
    const p = await ctx.newPage();
    await p.goto(BASE + rel, { waitUntil: "networkidle" });
    const r = await p.evaluate(() => {
      const out = { g5: [], k9: [], d1: [] };
      for (const e of document.querySelectorAll("main p, main td, main dd, main figcaption, main li")) {
        if (e.closest(".code, .cmd, svg") || e.getBoundingClientRect().height < 40) continue;
        if (e.querySelector("p, td, dd, li")) continue;
        const size = parseFloat(getComputedStyle(e).fontSize);
        const walk = document.createTreeWalker(e, NodeFilter.SHOW_TEXT), lines = {};
        for (let n; (n = walk.nextNode()); ) for (let i = 0; i < n.length; i++) {
          const g = document.createRange(); g.setStart(n, i); g.setEnd(n, i + 1);
          const c = g.getClientRects()[0]; if (!c || !c.width) continue;
          const k = Math.round(c.bottom / 7); lines[k] = (lines[k] || 0) + 1;
        }
        const max = Math.max(0, ...Object.values(lines)), cap = size >= 16.5 ? 72 : 80;
        if (max > cap) out.g5.push(`${e.tagName.toLowerCase()}.${e.className || e.parentElement.className} ${max}>${cap}`);
      }
      for (const c of document.querySelectorAll(".lands .chip"))
        if (c.getBoundingClientRect().bottom > innerHeight) out.k9.push(Math.round(c.getBoundingClientRect().bottom));
      for (const t of document.querySelectorAll(".dense--long table")) {
        const th = t.querySelector("thead th"), r1 = t.querySelector("tbody tr");
        if (th && r1 && getComputedStyle(th).position === "sticky" && th.getBoundingClientRect().bottom > r1.getBoundingClientRect().top + 1)
          out.d1.push(`head bottom ${Math.round(th.getBoundingClientRect().bottom)} > first row top ${Math.round(r1.getBoundingClientRect().top)}`);
      }
      return out;
    });
    for (const k of ["g5", "k9", "d1"]) if (r[k].length) { bad++; console.log(`${k.toUpperCase()} ${rel}@${w}: ${r[k].slice(0, 5).join(" | ")}${r[k].length > 5 ? ` (+${r[k].length - 5})` : ""}`); }
    await p.close();
  }
  await ctx.close();
}
await b.close();
console.log(bad ? `${bad} findings` : "G5, K9 and D1 clean on every page at every width");
process.exit(bad ? 1 : 0);
