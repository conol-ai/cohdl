// The gate's non-script rows, measured: D4, B4 (the plate exception), Y8.
// Usage: node tools/verify.mjs      (needs the repo-root server on 5310)
import { createRequire } from "node:module";
const require = createRequire("/Users/tony/.npm/_npx/e41f203b7505f1fb/node_modules/");
const { chromium } = require("playwright-core");
const BASE = "http://127.0.0.1:5310/design/prototypes/";
const b = await chromium.launch({ channel: "chrome", headless: true });
let bad = 0;
const say = (ok, line) => { if (!ok) bad++; console.log(`${ok ? "ok  " : "FAIL"} ${line}`); };

// ---- D4: the stacked parts table at 390 --------------------------------
{
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  const p = await ctx.newPage();
  await p.goto(BASE + "registry/package-passive.html", { waitUntil: "networkidle" });
  const r = await p.evaluate(() => {
    const t = document.querySelector("#parts");
    const rows = [...t.querySelectorAll("tbody tr:not(.group)")];
    const cells = [...t.querySelectorAll("tbody tr:not(.group) td")];
    const vis = cells.filter((c) => c.getBoundingClientRect().height > 0);
    return {
      set: t.getAttribute("data-cols"),
      rowH: [...new Set(rows.map((x) => x.getBoundingClientRect().height))],
      maxRowH: Math.max(...rows.map((x) => x.getBoundingClientRect().height)),
      cells: cells.length, labelled: cells.filter((c) => c.getAttribute("data-label")).length,
      visible: vis.length, visLabelled: vis.filter((c) => c.getAttribute("data-label")).length,
      perRow: vis.length / rows.length,
      allOffered: [...document.querySelectorAll('.dense__bar .seg a')].filter((a) => a.getBoundingClientRect().height > 0).map((a) => a.textContent.trim()),
    };
  });
  say(r.labelled === r.cells, `D4 every cell carries data-label (${r.labelled}/${r.cells})`);
  say(r.visLabelled === r.visible, `D4 every shown value prints its label (${r.visLabelled}/${r.visible})`);
  say(r.perRow === 5, `D4 only the active set is shown: ${r.perRow} values a row in "${r.set}" + the identifier`);
  say(r.maxRowH <= 147, `D4 a row is at most 6 lines: ${r.maxRowH}px (cap 147), heights ${r.rowH.join("/")}`);
  say(!r.allOffered.includes("All"), `D4 "All" is not offered at 390: ${r.allOffered.join(", ")}`);
  await ctx.close();
}

// ---- G2: a one-line data row is 35px in every set, including All -------
for (const w of [1440, 1024]) {
  const ctx = await b.newContext({ viewport: { width: w, height: 900 } });
  const p = await ctx.newPage();
  await p.goto(BASE + "registry/package-passive.html", { waitUntil: "networkidle" });
  for (const set of ["identity", "sourcing", "fab", "all"]) {
    await p.click(`.dense__bar .seg [data-cols="${set}"]`);
    const r = await p.evaluate(() => {
      const t = document.querySelector("#parts");
      const tbl = t.querySelector("table");
      const rows = [...t.querySelectorAll("tbody tr:not(.group)")];
      const th = tbl.querySelector("thead th"), r1 = tbl.querySelector("tbody tr");
      return {
        set: t.getAttribute("data-cols"),
        heights: [...new Set(rows.map((x) => Math.round(x.getBoundingClientRect().height)))],
        tblW: Math.round(tbl.getBoundingClientRect().width),
        frameW: Math.round(t.clientWidth),
        cols: tbl.querySelectorAll("thead th:not([style])").length,
        scrolls: t.scrollWidth > t.clientWidth + 1,
        sticky: getComputedStyle(th).position,
        headOverRow: Math.round(th.getBoundingClientRect().bottom - r1.getBoundingClientRect().top),
      };
    });
    say(r.heights.length === 1 && r.heights[0] === 35,
        `G2 ${set}@${w} a one-line data row is 35px (${r.heights.join("/")}), table ${r.tblW} in a ${r.frameW} frame`);
    say(r.headOverRow <= 1,
        `D1 ${set}@${w} the head sits above the first row (${r.sticky}, overlap ${r.headOverRow}px)`);
    if (set === "all") say(r.scrolls, `D1 ${set}@${w} "All" is the set that scrolls sideways (${r.scrolls})`);
    else say(!r.scrolls, `D1 ${set}@${w} fits its frame, so no scroll container (${r.scrolls})`);

    // D1 says "at no scroll position", and a check that never scrolls cannot
    // see the failure it is for: a frame-sticky head leaves the viewport with
    // its frame. Sweep the page to the bottom with the frame scrolled to its
    // own, and require the head still in view above the rows it heads.
    const sweep = await p.evaluate(async () => {
      const f = document.querySelector("#parts"), t = f.querySelector("table");
      const bar = document.querySelector(".bar").getBoundingClientRect().height;
      const max = document.documentElement.scrollHeight - innerHeight;
      const bad = [];
      for (const P of [0, Math.round(Math.max(max, 0) / 2), Math.max(max, 0)]) {
        scrollTo(0, P);
        f.scrollTop = f.scrollHeight;
        await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
        const th = t.querySelector("thead th").getBoundingClientRect();
        const port = { top: Math.max(f.getBoundingClientRect().top, bar), bottom: Math.min(f.getBoundingClientRect().bottom, innerHeight) };
        const rows = [...t.querySelectorAll("tbody tr:not(.group)")]
          .filter((x) => { const q = x.getBoundingClientRect(); return q.bottom > port.top + 1 && q.top < port.bottom - 1; });
        if (rows.length && !(th.bottom > bar + 1 && th.top < innerHeight - 1)) bad.push(`${P}px: ${rows.length} rows, head at ${Math.round(th.top)}`);
      }
      scrollTo(0, 0);
      return { max: Math.round(max), bad };
    });
    say(sweep.bad.length === 0,
        `D1 ${set}@${w} the head is in view at every page scroll (0..${sweep.max})` + (sweep.bad.length ? ` -- ${sweep.bad.join("; ")}` : ""));
  }
  await ctx.close();
}

// ---- B4: the plate exception, at all three widths ----------------------
for (const [w, h] of [[1440, 900], [1024, 768], [390, 844]]) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, isMobile: w < 500, hasTouch: w < 500 });
  for (const page of ["registry/package.html", "registry/package-passive.html"]) {
    const p = await ctx.newPage();
    await p.goto(BASE + page, { waitUntil: "networkidle" });
    const r = await p.evaluate(() => {
      const cells = [...document.querySelectorAll(".lands .landcell")];
      const box = (e) => { const c = getComputedStyle(e); return { bg: c.backgroundColor, sh: c.boxShadow, bd: c.borderTopWidth }; };
      return {
        n: cells.length,
        tops: [...new Set(cells.map((e) => Math.round(e.getBoundingClientRect().top)))],
        boxed: cells.filter((e) => { const x = box(e); return x.bg !== "rgba(0, 0, 0, 0)" || x.sh !== "none" || x.bd !== "0px"; }).length,
        kids: cells.map((e) => [...e.children].map((c) => c.className).join("+")),
        chips: cells.map((e) => e.querySelectorAll(".chip").length),
      };
    });
    say(r.tops.length === 1, `B4 ${page}@${w} plate is one row (${r.n} cells, ${r.tops.length} distinct tops)`);
    say(r.boxed === 0, `B4 ${page}@${w} no cell has a fill, ring or border (${r.boxed} boxed)`);
    say(new Set(r.kids).size === 1 && r.kids[0] === "landcell__draw+landcell__name+landcell__state",
        `B4 ${page}@${w} under each drawing: an identifier and one state (${r.kids[0]})`);
    say(r.chips.every((c) => c === 1), `B4 ${page}@${w} exactly one state chip a cell (${r.chips.join(",")})`);
    await p.close();
  }
  await ctx.close();
}

// ---- B4 hover: colour only ---------------------------------------------
{
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const p = await ctx.newPage();
  await p.goto(BASE + "registry/package.html", { waitUntil: "networkidle" });
  const before = await p.evaluate(() => { const e = document.querySelector(".lands .landcell"); const r = e.getBoundingClientRect(); return { bg: getComputedStyle(e).backgroundColor, w: r.width, h: r.height }; });
  await p.hover(".lands .landcell");
  const after = await p.evaluate(() => { const e = document.querySelector(".lands .landcell"); const r = e.getBoundingClientRect(); return { bg: getComputedStyle(e).backgroundColor, w: r.width, h: r.height }; });
  say(before.bg === after.bg && before.w === after.w && before.h === after.h,
      `B4 hover adds no fill and moves nothing (${before.bg} -> ${after.bg}, ${before.w}x${before.h} -> ${after.w}x${after.h})`);
  await ctx.close();
}

// ---- Y8: nothing below 13px, on every page -----------------------------
{
  const fs = await import("node:fs");
  const PAGES = ["site", "registry"].flatMap((d) =>
    fs.readdirSync(new URL(`../${d}/`, import.meta.url)).filter((f) => f.endsWith(".html")).map((f) => `${d}/${f}`));
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const small = [];
  for (const rel of PAGES) {
    const p = await ctx.newPage();
    await p.goto(BASE + rel, { waitUntil: "networkidle" });
    const r = await p.evaluate(() => {
      const out = [];
      for (const e of document.querySelectorAll("body *")) {
        if (e.closest("svg")) continue;
        if (![...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) continue;
        const px = parseFloat(getComputedStyle(e).fontSize);
        if (px < 13) out.push(`${e.tagName}.${typeof e.className === "string" ? e.className : ""}=${px.toFixed(2)}`);
        const bp = parseFloat(getComputedStyle(e, "::before").fontSize);
        const bc = getComputedStyle(e, "::before").content;
        if (bc && bc !== "none" && bc !== "normal" && bp < 13) out.push(`${e.tagName}::before=${bp.toFixed(2)}`);
      }
      return [...new Set(out)];
    });
    if (r.length) small.push(`${rel}: ${r.join(" | ")}`);
    await p.close();
  }
  say(small.length === 0, `Y8 no rendered text below 13px${small.length ? ": " + small.join(" ;; ") : ""}`);
  await ctx.close();
}

await b.close();
console.log(bad ? `${bad} failures` : "D4, B4 and Y8 all pass");
process.exit(bad ? 1 : 0);
