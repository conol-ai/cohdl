// DESIGN-CHECKLIST G1 (every block height is a multiple of 7px) and G4
// (the document never scrolls sideways), run over every prototype page at the
// three widths -- and then over the four states a page only reaches by being
// used: inside the pinned "All" pane, after a narrowing out of it, and on a
// ?cols=all load at 390. A rule that holds until the reader touches something
// is not a rule. (The pane is where it did NOT hold: anchored to both edges
// its height was 900 - 70 = 830.)
import { createRequire } from "node:module";
const require = createRequire("/Users/tony/.npm/_npx/e41f203b7505f1fb/node_modules/");
const { chromium } = require("playwright-core");
const BASE = "http://127.0.0.1:5310/design/prototypes/";
const PAGES = [
  "site/home.html","site/docs.html","site/doc-errors.html","site/start.html","site/blog.html","site/post.html",
  "registry/home.html","registry/home-recent.html","registry/search.html","registry/search-empty.html",
  "registry/search-loading.html","registry/search-error.html","registry/package.html",
  "registry/package-passive.html","registry/package-loading.html","registry/package-error.html",
  "registry/footprint.html","registry/footprint-pending.html","registry/footprint-nobody.html",
  "registry/footprint-viewer-error.html",
];
const G = () => ({
  wide: document.documentElement.scrollWidth > innerWidth,
  off: [...document.querySelectorAll("body *")].filter((e) => {
    const r = e.getBoundingClientRect(), d = getComputedStyle(e).display;
    if (!r.height || d.startsWith("inline") || (e.closest("svg") && e.tagName !== "svg")) return false;
    return r.height > 2 && Math.abs(r.height / 7 - Math.round(r.height / 7)) > 0.01;
  }).map((e) => `${e.tagName}.${typeof e.className === "string" ? e.className : ""}=${e.getBoundingClientRect().height.toFixed(1)}`),
});
const b = await chromium.launch({ channel: "chrome", headless: true });
let bad = 0;
for (const [w, h] of [[1440, 900],[1024, 900],[390, 844]]) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, isMobile: w < 500, hasTouch: w < 500 });
  for (const rel of PAGES) {
    const p = await ctx.newPage();
    await p.goto(BASE + rel, { waitUntil: "networkidle", timeout: 45000 });
    await p.waitForTimeout(400);
    const r = await p.evaluate(G);
    if (r.wide || r.off.length) {
      bad++;
      console.log(`${rel}@${w}  G4=${r.wide ? "SCROLLS" : "ok"}  G1 off-grid ${r.off.length}: ${[...new Set(r.off)].slice(0, 6).join(" | ")}`);
    }
    await p.close();
  }
  await ctx.close();
}

// The used states. "All" is a mode above 47rem, so the pin is entered at the
// two wide viewports and then narrowed out of; at 390 it can only be asked
// for by URL, and the answer is a set that exists there.
const PARTS = "registry/package-passive.html";
const enter = (p) => p.evaluate(() => document.querySelector('.dense__bar .seg [data-cols="all"]').click());
const state = (tag, r) => {
  if (!r.wide && !r.off.length) return;
  bad++;
  console.log(`${tag}  G4=${r.wide ? "SCROLLS" : "ok"}  G1 off-grid ${r.off.length}: ${[...new Set(r.off)].slice(0, 6).join(" | ")}`);
};
for (const [w, h] of [[1440, 900], [1024, 900]]) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  await p.goto(BASE + PARTS, { waitUntil: "networkidle", timeout: 45000 });
  await enter(p);
  await p.waitForTimeout(250);
  state(`${PARTS}@${w} in the pinned pane`, await p.evaluate(G));
  await p.setViewportSize({ width: 390, height: 844 });
  await p.waitForTimeout(350);
  state(`${PARTS}@${w}->390 narrowed out of the pane`, await p.evaluate(G));
  await ctx.close();
}
{
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  const p = await ctx.newPage();
  await p.goto(BASE + PARTS + "?cols=all", { waitUntil: "networkidle", timeout: 45000 });
  await p.waitForTimeout(350);
  state(`${PARTS}?cols=all@390`, await p.evaluate(G));
  await ctx.close();
}
await b.close();
console.log(bad === 0 ? "G1 and G4 clean on every page at every width, and in the pinned pane" : `${bad} page/width combinations with findings`);
