// Existing playwright-core + Chrome only; no package dependency is added.
// Fidelity checks cover agreed common title/hero/land geometry. Full article
// height differences are recorded, not represented as exact full-page parity.
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
const require=createRequire(import.meta.url);
const {chromium}=require(process.env.PLAYWRIGHT_MODULE || 'playwright-core');
const SITE=process.env.SITE_URL || 'http://127.0.0.1:15311';
const PROTO=process.env.PROTOTYPE_URL || 'http://127.0.0.1:15310/design/prototypes/site';
const OUT=process.env.REVIEW_OUT || '/tmp/cohdl-site-review/revision';
fs.mkdirSync(OUT,{recursive:true});
const pages=[['home','/'],['docs','/docs/'],['doc-errors','/docs/errors/'],['start','/docs/getting-started/'],['blog','/blog/'],['post','/blog/cohdl-0-11-0/']];
const browser=await chromium.launch({channel:process.env.CHROME_CHANNEL || 'chrome',headless:true,args:['--disable-gpu']});
let failures=0,checks=0;const results=[],contents=new Map();
function check(ok,label,detail=''){
 checks++;
 if(!ok){failures++;console.log('FAIL',label,JSON.stringify(detail));}
}
const sameBox=(a,b)=>['x','y','width','height'].every(k=>Math.abs(a[k]-b[k])<0.1);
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
 const probe=document.createElement('span');
 probe.style.color='var(--cu)';document.body.append(probe);
 const copperColor=getComputedStyle(probe).color;probe.remove();
 const copper=[...document.querySelectorAll('body *')].filter(e=>getComputedStyle(e).backgroundColor===copperColor&&e.getBoundingClientRect().height>0).map(e=>box(e)).filter(r=>r.y>=0);
 let maxCopper=0;for(let y=0;y<document.documentElement.scrollHeight;y+=7)maxCopper=Math.max(maxCopper,copper.filter(r=>r.y<y+innerHeight&&r.y+r.height>y).length);
 const allowed=new Set(['color','background-color','text-decoration-color','text-underline-offset']);
 const transitionFindings=[];let activeTransitions=0;
 for(const e of document.querySelectorAll('body *')){
  const s=getComputedStyle(e),props=s.transitionProperty.split(',').map(v=>v.trim()),durations=s.transitionDuration.split(',').map(parseFloat);
  props.forEach((property,i)=>{if(durations[i%durations.length]>0){activeTransitions++;if(!allowed.has(property))transitionFindings.push(property+' on '+e.tagName);}});
 }
 const title=getComputedStyle(document.querySelector('h1'));
 const h1Style={fontSize:title.fontSize,lineHeight:title.lineHeight,fontWeight:title.fontWeight,letterSpacing:title.letterSpacing};
 const content=document.querySelector('main').textContent.replace(/\s+/g,' ').trim();
 return {content,h1Style,copperColor,activeTransitions,transitionFindings,moving,tableFindings:tables,off,wide:document.documentElement.scrollWidth-innerWidth,small,lines,gaps,maxCopper,height:document.documentElement.scrollHeight,h1:box(document.querySelector('h1')),main:box(document.querySelector('main')),tables:[...document.querySelectorAll('table')].map(box),missingImages:[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.src)};
};
async function ready(page,url){
 await page.goto(url,{waitUntil:'networkidle'});
 await page.evaluate(()=>document.fonts.ready);
 await page.evaluate(async()=>{for(const image of document.images){image.loading='eager';await image.decode().catch(()=>{});}});
}
async function settleCopper(page){
 await page.waitForFunction(()=>{
  const probe=document.createElement('span');probe.style.color='var(--cu)';
  document.body.append(probe);const target=getComputedStyle(probe).color;probe.remove();
  return getComputedStyle(document.querySelector('.btn--primary')).backgroundColor===target;
 },null,{timeout:5000});
}
async function focusAudit(page){
 const count=await page.locator('a[href],button,input,select,textarea,[tabindex]').evaluateAll(es=>es.filter(e=>e.tabIndex>=0&&!e.disabled&&e.getClientRects().length&&getComputedStyle(e).visibility!=='hidden').length);
 const findings=[];let tested=0;
 // K3 has already tested the first Tab. Inspect every subsequent keyboard stop.
 for(let i=1;i<count;i++){
  await page.keyboard.press('Tab');
  const result=await page.evaluate(()=>{
   const e=document.activeElement,s=getComputedStyle(e);
   const probe=document.createElement('span');
   probe.style.color=e.matches('.btn--primary')?'var(--cu-ink)':'var(--cu)';
   document.body.append(probe);const ink=getComputedStyle(probe).color;probe.remove();
   return {element:e.tagName+'.'+e.className,ok:!e.matches('body,.skip')&&s.outlineWidth==='2px'&&s.outlineStyle==='solid'&&s.outlineColor===ink&&s.outlineOffset===(e.matches('.btn--primary')?'-5px':'3px')};
  });
  tested++;if(!result.ok)findings.push(result);
 }
 return {tested,expected:count-1,findings};
}
async function labelCapture(page){
 await page.locator('.parts__draw').scrollIntoViewIfNeeded();
 const label=page.locator('.land .fig').filter({hasText:/^0\.45$/});
 const count=await label.count();
 if(count!==1)return {present:false};
 const rect=await label.boundingBox();
 if(!rect||rect.width<=0||rect.height<=0)return {present:false};
 const clip={x:Math.floor(rect.x),y:Math.floor(rect.y),width:Math.ceil(rect.x+rect.width)-Math.floor(rect.x),height:Math.ceil(rect.y+rect.height)-Math.floor(rect.y)};
 const normal=await page.screenshot({clip});
 await page.locator('.parts__body img').evaluate(e=>{e.style.visibility='hidden';});
 const without=await page.screenshot({clip});
 await page.locator('.parts__body img').evaluate(e=>{e.style.visibility='';e.style.backgroundColor='var(--bg)';});
 const opaque=await page.screenshot({clip});
 await page.locator('.parts__body img').evaluate(e=>{e.style.backgroundColor='';});
 await page.evaluate(()=>scrollTo(0,0));
 return {present:true,visible:normal.equals(without),opaqueControlFails:!opaque.equals(without),normal,without,opaque};
}
for(const motion of ['no-preference','reduce']){
 for(const [w,h] of [[1440,900],[1024,768],[390,844]]){
  const ctx=await browser.newContext({viewport:{width:w,height:h},deviceScaleFactor:1,reducedMotion:motion,permissions:['clipboard-read','clipboard-write']});
  for(const [name,url] of pages){
   const page=await ctx.newPage(),errors=[];
   page.on('pageerror',e=>errors.push(e.message));
   page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
   await ready(page,SITE+url);
   const m=await page.evaluate(measure);contents.set(name,m.content);
   const tag=`${name}@${w}/${motion}`;
   console.log('CHECK',tag);
   if(motion==='reduce')check(!m.moving.length,tag+' M1',m.moving);
   else check(m.activeTransitions>0&&!m.transitionFindings.length,tag+' M5 default motion',m.transitionFindings);
   check(!m.tableFindings.length,tag+' G2',m.tableFindings);
   check(!m.wide,tag+' G4',m.wide);
   check(!m.off.length,tag+' G1',m.off);
   check(!m.small.length,tag+' Y8',m.small);
   if(w>390)check(!m.lines.length,tag+' G5',m.lines);
   check(m.maxCopper<=1,tag+' C1',m.maxCopper);
   if(name==='home'){
    check(m.gaps.every((v,i)=>v>=112&&v<=224&&v%28===0&&(!i||v!==m.gaps[i-1])),tag+' G6',m.gaps);
    await page.evaluate(()=>document.documentElement.style.setProperty('--cu','#123456'));
    await settleCopper(page);
    const changed=await page.evaluate(measure);
    check(changed.maxCopper===1&&changed.copperColor!==m.copperColor,tag+' copper token-change control',changed.maxCopper);
    await page.evaluate(()=>document.documentElement.style.removeProperty('--cu'));
    await settleCopper(page);
   }
   check(!m.missingImages.length,tag+' images',m.missingImages);
   check(!errors.length,tag+' browser/CSP',errors);
   check(await page.locator('h1').count()===1,tag+' Y6');
   await page.keyboard.press('Tab');
   check(await page.evaluate(()=>document.activeElement.matches('.skip')),tag+' K3');
   const focus=await focusAudit(page);
   check(focus.tested>0&&focus.tested===focus.expected&&!focus.findings.length,tag+' K2 all non-skip keyboard stops',focus);
   await page.evaluate(()=>{document.activeElement.blur();scrollTo(0,0);});
   const reference=await ctx.newPage();await ready(reference,`${PROTO}/${name}.html`);
   const proto=await reference.evaluate(measure);
   check(sameBox(m.h1,proto.h1)&&JSON.stringify(m.h1Style)===JSON.stringify(proto.h1Style),tag+' prototype title fidelity',{site:m.h1,prototype:proto.h1});
   await page.locator('h1').evaluate(e=>{e.style.transform='translateY(7px)';});
   const broken=await page.evaluate(measure);
   check(!sameBox(broken.h1,proto.h1),tag+' fidelity negative control: 7px shift');
   await page.locator('h1').evaluate(e=>{e.style.transform='';});
   if(name==='home'){
    const geometry=()=>({hero:document.querySelector('.hero').getBoundingClientRect().toJSON(),land:document.querySelector('.land').getAttribute('viewBox'),pads:[...document.querySelectorAll('.land .pads rect')].map(e=>e.outerHTML)});
    const real=await page.evaluate(geometry),approved=await reference.evaluate(geometry);
    check(sameBox(real.hero,approved.hero)&&real.land===approved.land&&JSON.stringify(real.pads)===JSON.stringify(approved.pads),tag+' prototype hero/land geometry');
    if(w===1440){
     const paint=await labelCapture(page);
     check(paint.present&&paint.visible,tag+' 0.45 survives image overlap');
     check(paint.present&&paint.opaqueControlFails,tag+' opaque-image negative control');
     if(paint.present)for(const key of ['normal','without','opaque'])fs.writeFileSync(path.join(OUT,`label-${motion}-${key}.png`),paint[key]);
    }
   }
   for(const [kind,p] of [['site',page],['prototype',reference]]){
    await p.evaluate(()=>scrollTo(0,0));
    await p.screenshot({path:path.join(OUT,`${name}-${w}-${motion}-${kind}.png`),fullPage:true,animations:'disabled'});
    await p.screenshot({path:path.join(OUT,`${name}-${w}-${motion}-${kind}-top.png`),animations:'disabled'});
   }
   results.push({name,width:w,motion,site:m,prototype:proto,deltaHeight:m.height-proto.height,keyboardStops:focus.tested});
   await page.close();await reference.close();
  }
  await ctx.close();
 }
}
const nojs=await browser.newContext({javaScriptEnabled:false,viewport:{width:390,height:844}});
for(const [name,url] of pages){
 const page=await nojs.newPage();await ready(page,SITE+url);
 check(await page.locator('h1').isVisible(),name+' M2 heading');
 check(await page.locator('[data-copy]:visible').count()===0,name+' M2 no dead control');
 const content=await page.locator('main').textContent();
 check(content.replace(/\s+/g,' ').trim()===contents.get(name),name+' M2 complete source content');
 if(name==='home'){
  const ink=await page.evaluate(()=>{
   const strokes=[...document.querySelectorAll('.land .stroke')],figures=[...document.querySelectorAll('.land .fig')];
   return {strokes:strokes.length,figures:figures.length,pads:document.querySelectorAll('.land .pads rect').length,
    painted:[...strokes,...figures].every(e=>{const s=getComputedStyle(e),r=e.getBoundingClientRect();return s.opacity==='1'&&s.visibility==='visible'&&s.display!=='none'&&(e.matches('path')?(r.width>0||r.height>0):(r.width>0&&r.height>0))&&(e.matches('path')?s.stroke!=='none'&&s.stroke!=='transparent':s.fill!=='none'&&s.fill!=='transparent');})};
  });
  check(ink.strokes===8&&ink.figures===4&&ink.pads===8&&ink.painted,'home M2 actual visible dimension ink',ink);
 }
 await page.close();
}
await nojs.close();
const ctx=await browser.newContext({viewport:{width:1440,height:900},permissions:['clipboard-read','clipboard-write']});
const page=await ctx.newPage();await ready(page,SITE+'/');
await page.locator('#cmd').evaluate(e=>{e.textContent='\n  '+e.textContent+'  \n';});
await page.getByRole('button',{name:'Copy',exact:true}).click();
check(await page.evaluate(()=>navigator.clipboard.readText())==='curl -fsSL https://raw.githubusercontent.com/conol-ai/cohdl/main/install.sh | sh','clipboard trims surrounding whitespace');
await ready(page,SITE+'/docs/getting-started/');
const before=await page.locator('[data-copy]').boundingBox();
await page.evaluate(()=>{Object.defineProperty(navigator,'clipboard',{value:{writeText:()=>Promise.reject(Error('denied'))},configurable:true});});
await page.getByRole('button',{name:'Copy',exact:true}).click();
const after=await page.locator('[data-copy]').boundingBox();
check(sameBox(before,after)&&await page.getByRole('button',{name:'Copy',exact:true}).count()===1,'clipboard denial changes no label or geometry');
await ctx.close();await browser.close();
fs.writeFileSync(path.join(OUT,'measurements.json'),JSON.stringify(results,null,2));
console.log(`${checks} assertions, ${failures} failures; ${results.length} page/width/motion cases; keyboard stops checked: ${results.reduce((n,r)=>n+r.keyboardStops,0)}`);
process.exitCode=failures?1:0;
