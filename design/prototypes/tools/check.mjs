// DESIGN-CHECKLIST G1 (every block height is a multiple of 7px) and G4
// (the document never scrolls sideways), run over every prototype page at the
// three widths.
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
const b = await chromium.launch({ channel: "chrome", headless: true });
let bad = 0;
for (const [w, h] of [[1440, 900],[1024, 900],[390, 844]]) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, isMobile: w < 500, hasTouch: w < 500 });
  for (const rel of PAGES) {
    const p = await ctx.newPage();
    await p.goto(BASE + rel, { waitUntil: "networkidle", timeout: 45000 });
    await p.waitForTimeout(400);
    const r = await p.evaluate(() => ({
      wide: document.documentElement.scrollWidth > innerWidth,
      off: [...document.querySelectorAll("body *")].filter((e) => {
        const r = e.getBoundingClientRect(), d = getComputedStyle(e).display;
        if (!r.height || d.startsWith("inline") || (e.closest("svg") && e.tagName !== "svg")) return false;
        return r.height > 2 && Math.abs(r.height / 7 - Math.round(r.height / 7)) > 0.01;
      }).map((e) => `${e.tagName}.${typeof e.className === "string" ? e.className : ""}=${e.getBoundingClientRect().height.toFixed(1)}`),
    }));
    if (r.wide || r.off.length) {
      bad++;
      console.log(`${rel}@${w}  G4=${r.wide ? "SCROLLS" : "ok"}  G1 off-grid ${r.off.length}: ${[...new Set(r.off)].slice(0, 6).join(" | ")}`);
    }
    await p.close();
  }
  await ctx.close();
}
await b.close();
console.log(bad === 0 ? "G1 and G4 clean on every page at every width" : `${bad} page/width combinations with findings`);
