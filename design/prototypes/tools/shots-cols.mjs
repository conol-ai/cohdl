// The column sets. Four shots of one page, because the sets are the answer to
// a fourteen-field row and the default shot only ever shows the first of them.
// "All" is a pinned pane, so these are viewport shots, not full-page ones.
import { createRequire } from "node:module";
const require = createRequire("/Users/tony/.npm/_npx/e41f203b7505f1fb/node_modules/");
const { chromium } = require("playwright-core");
const BASE = "http://127.0.0.1:5310/design/prototypes/";
const b = await chromium.launch({ channel: "chrome", headless: true });
for (const [w, h] of [[1440, 900], [1024, 900]]) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  await p.goto(BASE + "registry/package-passive.html", { waitUntil: "networkidle", timeout: 45000 });
  for (const set of ["identity", "sourcing", "fab", "all"]) {
    await p.click(`.dense__bar .seg [data-cols="${set}"]`);
    await p.evaluate(() => document.querySelector("#api").scrollIntoView({ block: "start" }));
    await p.waitForTimeout(500);
    await p.screenshot({ path: `shots/registry-parts-${set}@${w}.png` });
  }
  await ctx.close();
}
await b.close();
console.log("done");
