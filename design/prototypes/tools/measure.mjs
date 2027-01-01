// DESIGN-CHECKLIST G5, K9 and D1, measured on rendered pages (gate, 2026-12-07).
//   G5  characters on the longest rendered line of every running-text block:
//       Body (>=16.5px) at most 72 (the 68 target plus narrow-glyph
//       tolerance), Small at most 80. Counted, never inferred
//       from a declared width.
//   K9  on a registry package page, every land's body state is above the fold
//       AND inside the viewport sideways; a plate that scrolls must show at
//       least a quarter of its first out-of-view cell (gate 2).
//   D1  a sticky table head sits at or above the first row it heads.
//   G2  in a data table, every cell of a row sets its text on the same line and
//       no two neighbouring cells' text touch (gate 2: `td.mono` had lost its
//       padding, so values sat 6px above their row and columns ran together).
//   K10 a tab strip or segmented control has exactly one current item.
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
      const out = { g5: [], k9: [], d1: [], g2: [], k10: [] };
      for (const e of document.querySelectorAll("main p, main td, main dd, main figcaption, main li")) {
        if (e.closest(".code, .cmd, svg") || e.getBoundingClientRect().height < 40) continue;
        if (e.querySelector("p, td, dd, li")) continue;
        const size = parseFloat(getComputedStyle(e).fontSize);
        // A line is a cluster of glyph centres. Gate 1 bucketed by rounded
        // bottom edge, which split a line wherever inline code sat on it and
        // undercounted 15 blocks (worst: 68 read as 61). None crossed a cap.
        const walk = document.createTreeWalker(e, NodeFilter.SHOW_TEXT), ys = [];
        for (let n; (n = walk.nextNode()); ) for (let i = 0; i < n.length; i++) {
          const g = document.createRange(); g.setStart(n, i); g.setEnd(n, i + 1);
          const c = g.getClientRects()[0]; if (!c || !c.width) continue;
          ys.push((c.top + c.bottom) / 2);
        }
        ys.sort((a, b) => a - b);
        const lines = []; let y0 = -99;
        for (const y of ys) { if (y - y0 < 9) lines[lines.length - 1]++; else lines.push(1); y0 = lines[lines.length - 1] === 1 ? y : y0; }
        const max = Math.max(0, ...lines), cap = size >= 16.5 ? 72 : 80;
        if (max > cap) out.g5.push(`${e.tagName.toLowerCase()}.${e.className || e.parentElement.className} ${max}>${cap}`);
      }
      for (const c of document.querySelectorAll(".lands .chip"))
        if (c.getBoundingClientRect().bottom > innerHeight) out.k9.push(Math.round(c.getBoundingClientRect().bottom));
      const plate = document.querySelector(".lands__row");
      if (plate) {
        const f = plate.getBoundingClientRect();
        const seen = [...plate.children].map((c) => { const r = c.getBoundingClientRect(); return Math.max(0, Math.min(r.right, f.right) - Math.max(r.left, f.left)) / r.width; });
        const gone = seen.filter((v) => v < 0.25).length, cut = seen.some((v) => v >= 0.25 && v <= 0.9);
        if (gone && !cut) out.k9.push(`${gone} cell(s) out of view sideways and no cell visibly cut (visible fractions ${seen.map((v) => Math.round(v * 100) + "%").join(", ")})`);
      }
      for (const tr of document.querySelectorAll(".tbl--data tbody tr")) {
        const cells = [...tr.children].filter((c) => c.getBoundingClientRect().width > 0 && c.textContent.trim());
        if (cells.length < 2 || getComputedStyle(tr).display !== "table-row") continue;
        const box = cells.map((c) => { const g = document.createRange(); g.selectNodeContents(c); const q = [...g.getClientRects()].filter((x) => x.width)[0]; return q; }).filter(Boolean);
        const mid = box.map((q) => (q.top + q.bottom) / 2);
        if (Math.max(...mid) - Math.min(...mid) > 2) { out.g2.push(`text off its row by ${(Math.max(...mid) - Math.min(...mid)).toFixed(1)}px`); break; }
        const cs = cells.map((c) => { const g = document.createRange(); g.selectNodeContents(c); return g.getBoundingClientRect(); });
        const gap = Math.min(...cs.slice(1).map((r, i) => r.left - cs[i].right));
        if (gap < 8) { out.g2.push(`neighbouring cells ${Math.round(gap)}px apart`); break; }
      }
      for (const nav of document.querySelectorAll(".tabs, .seg")) {
        const n = nav.querySelectorAll("[aria-current]").length;
        if (n !== 1) out.k10.push(`${nav.className.split(" ")[0]} has ${n} current items`);
      }
      for (const t of document.querySelectorAll(".dense--long table")) {
        const th = t.querySelector("thead th"), r1 = t.querySelector("tbody tr");
        if (th && r1 && getComputedStyle(th).position === "sticky" && th.getBoundingClientRect().bottom > r1.getBoundingClientRect().top + 1)
          out.d1.push(`head bottom ${Math.round(th.getBoundingClientRect().bottom)} > first row top ${Math.round(r1.getBoundingClientRect().top)}`);
      }
      return out;
    });
    for (const k of ["g5", "k9", "d1", "g2", "k10"]) if (r[k].length) { bad++; console.log(`${k.toUpperCase()} ${rel}@${w}: ${r[k].slice(0, 5).join(" | ")}${r[k].length > 5 ? ` (+${r[k].length - 5})` : ""}`); }
    await p.close();
  }
  await ctx.close();
}
await b.close();
console.log(bad ? `${bad} findings` : "G5, K9, D1, G2 and K10 clean on every page at every width");
process.exit(bad ? 1 : 0);
