// Development-only capture; this is never loaded by a site page.
// Serve the repository root at PROTOTYPE_ORIGIN (default :15310).
// PLAYWRIGHT_MODULE points to an existing playwright-core installation.
import { createRequire } from 'node:module';
const require=createRequire(import.meta.url);
const {chromium}=require(process.env.PLAYWRIGHT_MODULE || 'playwright-core');
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try {
 const page=await browser.newPage({viewport:{width:1200,height:900},deviceScaleFactor:1});
 const origin=process.env.PROTOTYPE_ORIGIN || 'http://127.0.0.1:15310';
 await page.goto(origin+'/design/benchmark/tools/render-body.html?glb=SOP8P65X490X110N.glb&view=iso');
 await page.waitForFunction(()=>document.title.startsWith('ready'),null,{timeout:30000});
 await page.locator('canvas').screenshot({path:process.argv[2] || '/tmp/cohdl-body.png',omitBackground:true});
 console.log(await page.title());
} finally {await browser.close();}
