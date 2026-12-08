// Renders every prototype page at the three widths into shots/.
// Run the repo-root static server first:  python3 -m http.server 5310 --bind 127.0.0.1
import { createRequire } from "node:module";
const require = createRequire("/Users/tony/.npm/_npx/e41f203b7505f1fb/node_modules/");
const { chromium } = require("playwright-core");

const BASE = "http://127.0.0.1:5310/design/prototypes/";
const PAGES = [
  "site/home.html", "site/docs.html", "site/doc-errors.html", "site/start.html",
  "site/blog.html", "site/post.html",
  "registry/home.html", "registry/home-recent.html",
  "registry/search.html", "registry/search-empty.html",
  "registry/search-loading.html", "registry/search-error.html",
  "registry/package.html", "registry/package-passive.html",
  "registry/package-loading.html", "registry/package-error.html",
  "registry/footprint.html", "registry/footprint-pending.html",
  "registry/footprint-nobody.html", "registry/footprint-viewer-error.html",
];
const WIDTHS = [[1440, 900], [1024, 900], [390, 844]];
// With page arguments, re-render only those (same sweep, same waits).
const ONLY = process.argv.slice(2);
const TODO = ONLY.length ? ONLY : PAGES;

const b = await chromium.launch({ channel: "chrome", headless: true });
for (const [w, h] of WIDTHS) {
  const ctx = await b.newContext({
    viewport: { width: w, height: h },
    deviceScaleFactor: 1,
    isMobile: w < 500,
    hasTouch: w < 500,
  });
  for (const rel of TODO) {
    const p = await ctx.newPage();
    await p.goto(BASE + rel, { waitUntil: "networkidle", timeout: 45000 });
    await p.evaluate(() => [...document.images].forEach((i) => (i.loading = "eager")));
    // Every figure draws itself once, on arrival: walk the page so each one arrives.
    await p.evaluate(async () => {
      const step = Math.round(innerHeight * 0.7);
      for (let y = 0; y < document.body.scrollHeight; y += step) {
        scrollTo(0, y);
        await new Promise((r) => setTimeout(r, 90));
      }
      scrollTo(0, 0);
    });
    await p.waitForTimeout(2800);
    const name = rel.replace("/", "-").replace(".html", "");
    await p.screenshot({ path: `shots/${name}@${w}.png`, fullPage: true });
    await p.close();
    process.stdout.write(`${name}@${w} `);
  }
  await ctx.close();
}
await b.close();
console.log("\ndone");
