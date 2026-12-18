import { createRequire } from "node:module";
const require = createRequire("/Users/tony/.npm/_npx/e41f203b7505f1fb/node_modules/");
const { chromium } = require("playwright-core");
const BASE = "http://127.0.0.1:5310/design/prototypes/";
const b = await chromium.launch({ channel: "chrome", headless: true });
const JOBS = [
  ["registry/footprint-pending.html", "registry-footprint-pending", null],
  ["registry/footprint-nobody.html", "registry-footprint-nobody", null],
  ["registry/footprint.html", "registry-footprint-body", "#view-body"],
  ["registry/footprint.html", "registry-footprint", null],
];
for (const [w, h] of [[1440, 900], [1024, 900], [390, 844]]) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, isMobile: w < 500, hasTouch: w < 500 });
  for (const [rel, name, click] of JOBS) {
    const p = await ctx.newPage();
    await p.goto(BASE + rel, { waitUntil: "networkidle", timeout: 45000 });
    await p.evaluate(() => [...document.images].forEach((i) => (i.loading = "eager")));
    if (click) await p.click(`a[href="${click}"]`);
    await p.evaluate(async () => {
      const step = Math.round(innerHeight * 0.7);
      for (let y = 0; y < document.body.scrollHeight; y += step) { scrollTo(0, y); await new Promise((r) => setTimeout(r, 90)); }
      scrollTo(0, 0);
    });
    await p.waitForTimeout(2600);
    await p.screenshot({ path: `shots/${name}@${w}.png`, fullPage: true });
    await p.close();
  }
  await ctx.close();
}
await b.close();
console.log("done");
