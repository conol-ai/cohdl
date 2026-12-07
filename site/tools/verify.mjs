// No new package: use an existing playwright-core via NODE_PATH, or the module path
// in PLAYWRIGHT_MODULE. Serve site/public and the repository on separate origins.
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright-core');
const SITE=process.env.SITE_URL || 'http://127.0.0.1:15311';
const PROTO=process.env.PROTOTYPE_URL || 'http://127.0.0.1:15310/design/prototypes/site';
const OUT=process.env.REVIEW_OUT || '/tmp/cohdl-site-review';
fs.mkdirSync(OUT,{recursive:true});
const pages=[['home','/'],['docs','/docs/'],['doc-errors','/docs/errors/'],['start','/docs/getting-started/'],['blog','/blog/'],['post','/blog/cohdl-0-11-0/']];
const browser=await chromium.launch({channel:process.env.CHROME_CHANNEL || 'chrome',headless:true});
let failures=0,checks=0;const results=[];
function check(ok,label,detail=''){checks++;if(!ok){failures++;console.log('FAIL',label,JSON.stringify(detail));}}
const measure=()=>{
 const off=[...document.querySelectorAll('body *')].filter(e=>{
  const r=e.getBoundingClientRect(),d=getComputedStyle(e).display;
  return r.height>2&&!d.startsWith('inline')&&!(e.closest('svg')&&e.tagName!=='svg')&&Math.abs(r.height/7-Math.round(r.height/7))>.01;
 }).map(e=>`${e.tagName}.${e.className}=${e.getBoundingClientRect().height}`);
 const tables=[];
 for(const tr of document.querySelectorAll('.tbl tbody tr')) {
  const r=tr.getBoundingClientRect();if(!r.height)continue;
  if(tr.closest('.tbl--read')&&Math.abs(r.height/28-Math.round(r.height/28))>.01)tables.push('reading row height '+r.height);
  if(getComputedStyle(tr).display!=='table-row'||!tr.closest('.tbl--data'))continue;
  if(Math.abs((r.height-14)/21-Math.round((r.height-14)/21))>.01)tables.push('data row height '+r.height);
  const cells=[...tr.children].filter(e=>e.getBoundingClientRect().width&&e.textContent.trim());
  // Measure text nodes, not a block span's union box: a wrapped value's
  // full wrapper is two lines tall even when its first line aligns exactly.
  const rects=cells.map(e=>{
   const walk=document.createTreeWalker(e,NodeFilter.SHOW_TEXT),boxes=[];
   for(let n;(n=walk.nextNode());){
    if(!n.textContent.trim())continue;
    const g=document.createRange();g.selectNodeContents(n);
    boxes.push(...[...g.getClientRects()].filter(r=>r.width));
   }
   if(!boxes.length)return null;
   return {top:boxes[0].top,bottom:boxes[0].bottom,left:Math.min(...boxes.map(r=>r.left)),right:Math.max(...boxes.map(r=>r.right))};
  }).filter(Boolean);
  const centers=rects.map(r=>(r.top+r.bottom)/2);
  if(centers.length&&Math.max(...centers)-Math.min(...centers)>2)tables.push('first-line centers '+(Math.max(...centers)-Math.min(...centers)));
  for(let i=1;i<rects.length;i++)if(rects[i].left-rects[i-1].right<8)tables.push('cell gap '+(rects[i].left-rects[i-1].right));
 }
 const moving=[...document.querySelectorAll('body *')].filter(e=>getComputedStyle(e).transitionDuration.split(',').some(v=>parseFloat(v)>0)).map(e=>e.tagName+'.'+e.className);
 const small=[];for(const e of document.querySelectorAll('main *,header *,footer *')){
  if(e.closest('svg')||!e.getBoundingClientRect().height)continue;
  if([...e.childNodes].some(n=>n.nodeType===Node.TEXT_NODE&&n.textContent.trim())&&parseFloat(getComputedStyle(e).fontSize)<13)small.push(e.tagName+'.'+e.className);
 }
 const lines=[];
 for(const e of document.querySelectorAll('main p,main td,main dd,main figcaption,main li')){
  if(e.closest('.code,.cmd,svg')||e.getBoundingClientRect().height<40||e.querySelector('p,td,dd,li'))continue;
  const walk=document.createTreeWalker(e,NodeFilter.SHOW_TEXT),ys=[];
  for(let n;(n=walk.nextNode());)for(let i=0;i<n.length;i++){
   const g=document.createRange();g.setStart(n,i);g.setEnd(n,i+1);const c=g.getClientRects()[0];if(c?.width)ys.push((c.top+c.bottom)/2);
  }
  ys.sort((a,b)=>a-b);const counts=[];let y0=-99;
  for(const y of ys){if(y-y0<9)counts[counts.length-1]++;else{counts.push(1);y0=y;}}
  const max=Math.max(0,...counts),cap=parseFloat(getComputedStyle(e).fontSize)>=16.5?72:80;
  if(max>cap)lines.push({element:e.tagName+'.'+e.className,max,cap,text:e.textContent.trim().slice(0,70)});
 }
 const box=e=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}};
 const gaps=[...document.querySelectorAll('main>section')].map(e=>parseFloat(getComputedStyle(e).paddingTop));
 const copper=[...document.querySelectorAll('body *')].filter(e=>getComputedStyle(e).backgroundColor==='rgb(214, 138, 85)'&&e.getBoundingClientRect().height>0).map(e=>box(e)).filter(r=>r.y>=0);
 let maxCopper=0;for(let y=0;y<document.documentElement.scrollHeight;y+=7)maxCopper=Math.max(maxCopper,copper.filter(r=>r.y<y+900&&r.y+r.height>y).length);
 return {moving,tableFindings:tables,off,wide:document.documentElement.scrollWidth-innerWidth,small,lines,gaps,maxCopper,height:document.documentElement.scrollHeight,h1:box(document.querySelector('h1')),main:box(document.querySelector('main')),tables:[...document.querySelectorAll('table')].map(box),missingImages:[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.src)};
};
for(const [w,h] of [[1440,900],[1024,768],[390,844]]){
 const ctx=await browser.newContext({viewport:{width:w,height:h},deviceScaleFactor:1,reducedMotion:'reduce',permissions:['clipboard-read','clipboard-write']});
 for(const [name,url] of pages){
  const p=await ctx.newPage();const errors=[];p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
  await p.goto(SITE+url,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
  await p.evaluate(async()=>{for(const i of document.images){i.loading='eager';await i.decode().catch(()=>{})}});
  const m=await p.evaluate(measure);
  check(!m.moving.length,`${name}@${w} M1`,m.moving);
  check(!m.tableFindings.length,`${name}@${w} G2`,m.tableFindings);
  check(!m.wide,`${name}@${w} G4`,m.wide);check(!m.off.length,`${name}@${w} G1`,m.off);check(!m.small.length,`${name}@${w} Y8`,m.small);
  if(w>390)check(!m.lines.length,`${name}@${w} G5`,m.lines);
  check(m.maxCopper<=1,`${name}@${w} C1`,m.maxCopper);if(name==='home')check(m.gaps.every((v,i)=>v>=112&&v<=224&&v%28===0&&(!i||v!==m.gaps[i-1])),`home@${w} G6`,m.gaps);
  check(!m.missingImages.length,`${name}@${w} images`,m.missingImages);check(!errors.length,`${name}@${w} browser/CSP`,errors);
  check(await p.locator('h1').count()===1,`${name}@${w} Y6`);
  await p.keyboard.press('Tab');check(await p.evaluate(()=>document.activeElement.matches('.skip')),`${name}@${w} K3`);
  check(await p.evaluate(()=>getComputedStyle(document.activeElement).outlineWidth==='2px'),`${name}@${w} K2`);
  await p.locator('h1').click();
  await p.screenshot({path:path.join(OUT,`${name}-${w}-site.png`),fullPage:true});
  await p.screenshot({path:path.join(OUT,`${name}-${w}-site-top.png`)});
  const reference=await ctx.newPage();await reference.goto(`${PROTO}/${name}.html`,{waitUntil:'networkidle'});await reference.evaluate(()=>document.fonts.ready);
  await reference.evaluate(async()=>{for(const i of document.images){i.loading='eager';await i.decode().catch(()=>{})}});
  const proto=await reference.evaluate(measure);
  await reference.screenshot({path:path.join(OUT,`${name}-${w}-prototype.png`),fullPage:true});
  await reference.screenshot({path:path.join(OUT,`${name}-${w}-prototype-top.png`)});
  results.push({name,width:w,site:m,prototype:proto,deltaHeight:m.height-proto.height});
  await p.close();await reference.close();
 }
 await ctx.close();
}
// Complete with scripting disabled: no hidden content or dead copy control.
const nojs=await browser.newContext({javaScriptEnabled:false,viewport:{width:390,height:844}});
for(const [name,url] of pages){const p=await nojs.newPage();await p.goto(SITE+url);check(await p.locator('h1').isVisible(),`${name} M2 heading`);check(await p.locator('[data-copy]:visible').count()===0,`${name} M2 no dead control`);check(await p.locator('.land .stroke').evaluateAll(es=>es.every(e=>getComputedStyle(e).strokeDashoffset==='0px')),`${name} M2 drawn`);await p.close()}
await nojs.close();
const ctx=await browser.newContext({viewport:{width:1440,height:900},permissions:['clipboard-read','clipboard-write']});const p=await ctx.newPage();
await p.goto(SITE+'/');await p.getByRole('button',{name:'Copy',exact:true}).click();check((await p.evaluate(()=>navigator.clipboard.readText())).includes('install.sh | sh'),'clipboard copies entire command');
await p.goto(SITE+'/docs/getting-started/');await p.evaluate(()=>{Object.defineProperty(navigator,'clipboard',{value:{writeText:()=>Promise.reject(Error('denied'))},configurable:true})});await p.getByRole('button',{name:'Copy',exact:true}).click();check(await p.evaluate(()=>getSelection().toString().includes('install.sh | sh')),'clipboard denial selects complete command');
await ctx.close();await browser.close();
fs.writeFileSync(path.join(OUT,'measurements.json'),JSON.stringify(results,null,2));
console.log(`${checks} assertions, ${failures} failures; 36 full-page screenshots plus 36 viewport screenshots in ${OUT}`);
process.exitCode=failures?1:0;
