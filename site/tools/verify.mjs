// Existing playwright-core + Chrome only; no package dependency is added.
// Fidelity checks cover agreed common frame/title/hero/land geometry. Full article
// height differences are recorded, not represented as exact full-page parity.
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
const require=createRequire(import.meta.url);
// The Phase 4 sweep: 141 cases against site/tools/preview.mjs (site/tools/sweep.mjs).
if(process.argv.includes('--sweep')){const {sweep}=await import('./sweep.mjs');process.exit(await sweep());}
let chromium;
const SITE=process.env.SITE_URL || 'http://127.0.0.1:15311';
const PROTO=process.env.PROTOTYPE_URL || 'http://127.0.0.1:15310/design/prototypes/site';
const OUT=process.env.REVIEW_OUT || '/tmp/cohdl-site-review/revision';
// CHECKLIST A10: every post is a page of the harness. The nine converted in
// Phase 3 are checked against the one post prototype (`post.html`, the third
// field); the prototype set itself is still the six frozen files.
const converted=['ai-native-programming-language-for-hardware','cohdl-0-5-0','cohdl-0-6-0','cohdl-0-7-0','cohdl-0-7-1','cohdl-0-8-0','cohdl-0-8-1','cohdl-0-9-0','cohdl-0-10-0'];
const prototyped=[['home','/'],['docs','/docs/'],['doc-errors','/docs/errors/'],['start','/docs/getting-started/'],['blog','/blog/'],['post','/blog/cohdl-0-11-0/'],
 ...converted.map(slug=>['post-'+slug,`/blog/${slug}/`,'post'])];
const prototypes=[...new Set(prototyped.map(([name,,like])=>like??name))];
// CHECKLIST E10: every per-page block runs on every page of the tree, found by
// walking it, not on a list of some. The 43 converted in Phase 4 have no
// prototype (design/phase-four.md section 10: none is added); they run every
// assertion of the block but the three that compare with one.
// SITE_ROOT is the tree the server serves (default: this checkout's site/dist).
const ROOT=path.resolve(process.env.SITE_ROOT || path.join(path.dirname(new URL(import.meta.url).pathname),'..','dist'));
if(!fs.existsSync(path.join(ROOT,'404.html'))){console.log(`REFUSED: ${ROOT} is not a built site. Run \`npm run build --prefix site\` first.`);process.exit(2);}
const walk=dir=>fs.readdirSync(dir,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(path.join(dir,e.name)):e.name.endsWith('.html')?[path.join(dir,e.name)]:[]);
const urlOf=rel=>rel==='404.html'?'/404':rel.endsWith('index.html')?'/'+rel.slice(0,-'index.html'.length):'/'+rel.slice(0,-'.html'.length);
const known=new Set(prototyped.map(([,url])=>url));
const unprototyped=walk(ROOT).map(f=>path.relative(ROOT,f).split(path.sep).join('/')).sort().map(urlOf).filter(u=>!known.has(u))
 .map(url=>['page'+(url==='/'?'':url.replace(/\/$/,'').replace(/\//g,'-')),url,null,true]);
const pages=[...prototyped,...unprototyped];
// A post published after the ten of Phase 3 has no line in `converted`. It is
// found by the walk, runs the per-page blocks like any page without its own
// prototype, and joins the article checks below. The declared total stays the
// ten posts' and 58 pages'; what a new page adds is counted beside it.
const POST_URL=/^\/blog\/[^/]+\/$/;
const addedPosts=unprototyped.filter(([,url])=>POST_URL.test(url));
const PROTOTYPE_SHA256='be4661acf8b724bb1e693a0b2e5ce9862f4c77dfce3c38c37e4d004544e1c59e';
// Declared here, not counted from the blocks: 4589 for the 58 pages of Phase 4
// (4575, and for the post layout of 1 January 2027 one more check on each of
// the ten posts and four more controls), and for a page added since, 2 motions
// x (12 + 12 + 11) and 3 without JavaScript; an added post is also in the five
// article checks.
const BASELINE_TOTAL=4589,BASELINE_PAGES=58,PER_ADDED_PAGE=73,PER_ADDED_POST=5;
const DECLARED_TOTAL=BASELINE_TOTAL+PER_ADDED_PAGE*Math.max(0,pages.length-BASELINE_PAGES)+PER_ADDED_POST*addedPosts.length;
// --shard K/N runs one part of the blocks (a page's blocks stay together: its
// no-JavaScript block reads what its first block saw) and leaves a part file;
// --merge N adds the parts up, and fails unless every block ran in exactly one
// part and the assertions come to the declared total. Without either, all of
// it runs here, as it always did.
const option=name=>process.argv.includes(name)?process.argv[process.argv.indexOf(name)+1]:null;
const [SHARD,SHARDS]=option('--shard')?option('--shard').split('/').map(Number):[1,1];
const MERGE=Number(option('--merge')??0);
if(!(Number.isInteger(SHARD)&&Number.isInteger(SHARDS)&&SHARD>=1&&SHARD<=SHARDS)||!Number.isInteger(MERGE)||MERGE<0){console.log('REFUSED: --shard K/N with 1 <= K <= N, or --merge N');process.exit(2);}
// What was judged: every file of the tree, by name and content. Parts of two
// builds do not add up, though both were served from one path and port.
const BUILD=(()=>{
 const files=dir=>fs.readdirSync(dir,{withFileTypes:true}).flatMap(e=>e.isDirectory()?files(path.join(dir,e.name)):[path.join(dir,e.name)]);
 const all=createHash('sha256');
 for(const file of files(ROOT).sort())all.update(path.relative(ROOT,file)+'\0'+createHash('sha256').update(fs.readFileSync(file)).digest('hex')+'\n');
 return all.digest('hex');
})();
const partFile=(k,n)=>path.join(OUT,`part-${k}-of-${n}.json`);
let browser,referencePinned=false,failures=0,checks=0,blocksRun=0,matrixCasesRun=0,coverageMismatch=false;
const results=[],contents=new Map(),blocks=[];
function check(ok,label,detail=''){
 checks++;
 if(!ok){failures++;console.log('FAIL',label,JSON.stringify(detail));}
}
let turn=0;const turns=new Map();
function block(name,total,run,matrix=false,page=name){
 if(!turns.has(page))turns.set(page,turn++);
 blocks.push({name,total,run,matrix,part:turns.get(page)%SHARDS+1});
}
// The site's pages carry the real Google Analytics tags. In a review its two
// approved origins are answered here, with an empty success, so a run neither
// reports itself as a visitor nor waits on, or fails with, a third party. The
// page's own policy still judges each request first. Any other origin is not
// answered: it is written down and fails the page that asked.
// REVIEW_ANALYTICS=live lets the real ones through.
const ANALYTICS=/^https:\/\/(www\.googletagmanager\.com|([a-z0-9-]+\.)*google-analytics\.com|([a-z0-9-]+\.)*analytics\.google\.com)\//;
const LOCAL=[new URL(SITE).origin,new URL(PROTO).origin];
const strangers=new WeakMap();
async function reviewContext(options){
 const ctx=await browser.newContext(options);strangers.set(ctx,[]);
 await ctx.route(url=>!LOCAL.includes(url.origin)&&/^https?:$/.test(url.protocol),route=>{
  const url=route.request().url();
  if(ANALYTICS.test(url))return process.env.REVIEW_ANALYTICS==='live'?route.continue():route.fulfill({status:200,contentType:'text/javascript',body:''});
  strangers.get(ctx).push(url);return route.abort();
 });
 return ctx;
}
async function runBlock(item){
 blocksRun++;const before=checks;
 if(item.matrix){matrixCasesRun++;console.log('CHECK',item.name);}
 else console.log('BLOCK',item.name);
 try {await item.run();}
 catch(error){check(false,item.name+' threw',error.message);}
 finally{if(checks-before!==item.total){coverageMismatch=true;console.log('COVERAGE',item.name,{ran:checks-before,declared:item.total});}}
}
const sameBox=(a,b)=>!!a&&!!b&&['x','y','width','height'].every(k=>Math.abs(a[k]-b[k])<0.1);
const wholeLines=(height,style)=>{const line=parseFloat(style?.lineHeight),n=height/line;return line>0&&n>=1&&Math.abs(n-Math.round(n))<0.01;};
const sameFrame=(a,b)=>!!a&&!!b&&Math.abs(a.x-b.x)<0.1&&Math.abs(a.width-b.width)<0.1;
const measure=()=>{
 const main=document.querySelector('main');
 if(!document.body||!main)return {there:false};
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
 const box=e=>{if(!e)return null;const r=e.getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}};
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
 const heading=document.querySelector('h1');
 const title=heading?getComputedStyle(heading):null;
 const h1Style=title?{fontSize:title.fontSize,lineHeight:title.lineHeight,fontWeight:title.fontWeight,letterSpacing:title.letterSpacing}:null;
 const content=main.textContent.replace(/\s+/g,' ').trim();
 return {there:true,content,h1Style,copperColor,activeTransitions,transitionFindings,moving,tableFindings:tables,off,wide:document.documentElement.scrollWidth-innerWidth,small,lines,gaps,maxCopper,height:document.documentElement.scrollHeight,h1:box(document.querySelector('h1')),main:box(main),mast:box(document.querySelector('.mast')),tables:[...document.querySelectorAll('table')].map(box),missingImages:[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.src)};
};
async function ready(page,url){
 const response=await page.goto(url,{waitUntil:'networkidle'});
 if(!response?.ok()||new URL(page.url()).pathname!==new URL(url).pathname)throw new Error('Expected page unavailable: '+url);
 const bodies=await page.locator('body').count(),mains=await page.locator('main').count();
 if(bodies!==1||mains!==1){
  // Seen once, at a load average over 50, and never explained: keep what there was to see.
  const stem=path.join(OUT,`not-ready-${new URL(url).pathname.replace(/\W+/g,'-')}-${Date.now()}`);
  const seen={url,status:response.status(),served:(await response.text().catch(()=>'')).length,bodies,mains,readyState:await page.evaluate(()=>document.readyState).catch(e=>e.message)};
  fs.writeFileSync(stem+'.json',JSON.stringify(seen,null,2));
  fs.writeFileSync(stem+'.html',await page.content().catch(e=>e.message));
  await page.screenshot({path:stem+'.png',timeout:5000}).catch(()=>{});
  throw new Error(`Expected body/main missing: ${url} (${bodies} body, ${mains} main; kept at ${stem}.*)`);
 }
 await page.evaluate(()=>document.fonts.ready);
 await page.evaluate(async()=>{for(const image of document.images){image.loading='eager';await image.decode().catch(()=>{});}});
}
async function settleCopper(page){
 const count=await page.locator('.btn--primary').count();
 if(count!==1)return {ok:false,reason:`expected one .btn--primary, found ${count}`};
 try {
  await page.waitForFunction(()=>{
   const button=document.querySelector('.btn--primary');if(!button)return false;
   const probe=document.createElement('span');probe.style.color='var(--cu)';
   document.body.append(probe);const target=getComputedStyle(probe).color;probe.remove();
   return getComputedStyle(button).backgroundColor===target;
  },null,{timeout:5000});
  return {ok:true};
 }catch(error){return {ok:false,reason:error.message};}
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
 const drawing=page.locator('.parts__draw'),image=page.locator('.parts__body img');
 if(await drawing.count()!==1||await image.count()!==1)return {present:false,reason:'missing .parts__draw or .parts__body img'};
 const label=page.locator('.land .fig').filter({hasText:/^0\.45$/});
 if(await label.count()!==1)return {present:false,reason:'missing unique 0.45 label'};
 await drawing.scrollIntoViewIfNeeded();
 const rect=await label.boundingBox();
 if(!rect||rect.width<=0||rect.height<=0)return {present:false,reason:'0.45 has no visible box'};
 const clip={x:Math.floor(rect.x),y:Math.floor(rect.y),width:Math.ceil(rect.x+rect.width)-Math.floor(rect.x),height:Math.ceil(rect.y+rect.height)-Math.floor(rect.y)};
 try {
  const normal=await page.screenshot({clip});
  await image.evaluate(e=>{e.style.visibility='hidden';});
  const without=await page.screenshot({clip});
  await image.evaluate(e=>{e.style.visibility='';e.style.backgroundColor='var(--bg)';});
  const opaque=await page.screenshot({clip});
  return {present:true,visible:normal.equals(without),opaqueControlFails:!opaque.equals(without),normal,without,opaque};
 }finally{
  if(await image.count()===1)await image.evaluate(e=>{e.style.visibility='';e.style.backgroundColor='';});
  await page.evaluate(()=>scrollTo(0,0));
 }
}
block('frozen prototype hash',1,async()=>{
 const hash=createHash('sha256');
 for(const name of prototypes){
  const response=await fetch(`${PROTO}/${name}.html`);
  if(!response.ok)throw new Error(`prototype unavailable: ${name} (${response.status})`);
  hash.update(name+'.html\0');hash.update(Buffer.from(await response.arrayBuffer()));
 }
 const actual=hash.digest('hex');
 console.log(`PROTOTYPE sha256=${actual} expected=${PROTOTYPE_SHA256} (six HTML files: f4430728, with post.html's title as checklist row A3 gives it)`);
 referencePinned=actual===PROTOTYPE_SHA256;
 check(referencePinned,'prototype matches frozen hash',{actual,expected:PROTOTYPE_SHA256});
});
for(const motion of ['no-preference','reduce']){
 for(const [w,h] of [[1440,900],[1024,768],[390,844]]){
  for(const [name,url,like,unproto] of pages){
   const tag=`${name}@${w}/${motion}`;
   const total=(w>390?15:14)+(name==='home'?3+(w===1440?2:0):0)-(unproto?3:0);
   block(tag,total,async()=>{
    if(!referencePinned)throw new Error('Refusing an unpinned prototype');
    const ctx=await reviewContext({viewport:{width:w,height:h},deviceScaleFactor:1,reducedMotion:motion,permissions:['clipboard-read','clipboard-write']});
    try {
   const page=await ctx.newPage(),errors=[];
   page.on('pageerror',e=>errors.push(e.message));
   page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
   await ready(page,SITE+url);
   check(await page.locator('h1').count()===1,tag+' Y6');
   const m=await page.evaluate(measure);
   if(!m.there)throw new Error('Expected site main disappeared');
   contents.set(name,m.content);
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
    const settled=await settleCopper(page);
    const changed=await page.evaluate(measure);
    check(settled.ok&&changed.maxCopper===1&&changed.copperColor!==m.copperColor,tag+' copper token-change control',{...settled,maxCopper:changed.maxCopper});
    await page.evaluate(()=>document.documentElement.style.removeProperty('--cu'));
    const restored=await settleCopper(page);
    if(settled.ok&&!restored.ok)throw new Error('Copper restoration: '+restored.reason);
   }
   check(!m.missingImages.length,tag+' images',m.missingImages);
   errors.push(...strangers.get(ctx).map(url=>'a request to another origin: '+url));
   check(!errors.length,tag+' browser/CSP',errors);
   await page.keyboard.press('Tab');
   check(await page.evaluate(()=>document.activeElement.matches('.skip')),tag+' K3');
   const focus=await focusAudit(page);
   check(focus.tested>0&&focus.tested===focus.expected&&!focus.findings.length,tag+' K2 all non-skip keyboard stops',focus);
   await page.evaluate(()=>{document.activeElement.blur();scrollTo(0,0);});
   if(unproto){
    if(process.env.REVIEW_SCREENSHOTS!=='0'){await page.evaluate(()=>scrollTo(0,0));await page.screenshot({path:path.join(OUT,`${name}-${w}-${motion}-site-top.png`),animations:'disabled'});}
    results.push({name,width:w,motion,site:m,prototype:null,deltaHeight:null,keyboardStops:focus.tested});
    return;
   }
   const reference=await ctx.newPage();await ready(reference,`${PROTO}/${like??name}.html`);
   const proto=await reference.evaluate(measure);
   if(!proto.there)throw new Error('Expected prototype main disappeared');
   // A post measured against the one post prototype has that prototype's
   // title frame and type, and its own number of whole title lines: the
   // prototype's words are another post's, and a longer title is two lines.
   const titled=like?sameFrame(m.h1,proto.h1)&&Math.abs(m.h1.y-proto.h1.y)<0.1&&wholeLines(m.h1.height,m.h1Style):sameBox(m.h1,proto.h1);
   check(titled&&JSON.stringify(m.h1Style)===JSON.stringify(proto.h1Style),tag+' prototype title fidelity',{site:m.h1,prototype:proto.h1});
   check(sameFrame(m.main,proto.main)&&sameBox(m.mast,proto.mast),tag+' prototype main/masthead frame fidelity',{site:{main:m.main,mast:m.mast},prototype:{main:proto.main,mast:proto.mast}});
   if(await page.locator('h1').count()===1&&proto.h1){
    try {
     await page.locator('h1').evaluate(e=>{e.style.transform='translateY(0.2px)';});
     const broken=await page.evaluate(measure);
     check(like?Math.abs(broken.h1.y-proto.h1.y)>=0.1:!sameBox(broken.h1,proto.h1),tag+' fidelity negative control: 0.2px shift',{injectedPx:0.2,site:broken.h1,prototype:proto.h1});
    }finally{if(await page.locator('h1').count()===1)await page.locator('h1').evaluate(e=>{e.style.transform='';});}
   }else check(false,tag+' fidelity negative control: 0.2px shift','missing unique h1');
   if(name==='home'){
    const geometry=()=>{const hero=document.querySelector('.hero'),land=document.querySelector('.land');return {there:!!hero&&!!land,hero:hero?.getBoundingClientRect().toJSON(),land:land?.getAttribute('viewBox'),pads:[...document.querySelectorAll('.land .pads rect')].map(e=>e.outerHTML)};};
    const real=await page.evaluate(geometry),approved=await reference.evaluate(geometry);
    check(real.there&&approved.there&&sameBox(real.hero,approved.hero)&&real.land===approved.land&&JSON.stringify(real.pads)===JSON.stringify(approved.pads),tag+' prototype hero/land geometry');
    if(w===1440){
     const paint=await labelCapture(page);
     check(paint.present&&paint.visible,tag+' 0.45 survives image overlap',paint.reason);
     check(paint.present&&paint.opaqueControlFails,tag+' opaque-image negative control',paint.reason);
     if(paint.present)for(const key of ['normal','without','opaque'])fs.writeFileSync(path.join(OUT,`label-${motion}-${key}.png`),paint[key]);
    }
   }
   if(process.env.REVIEW_SCREENSHOTS!=='0')for(const [kind,p] of [['site',page],['prototype',reference]]){
    await p.evaluate(()=>scrollTo(0,0));
    await p.screenshot({path:path.join(OUT,`${name}-${w}-${motion}-${kind}.png`),fullPage:true,animations:'disabled'});
    await p.screenshot({path:path.join(OUT,`${name}-${w}-${motion}-${kind}-top.png`),animations:'disabled'});
   }
   results.push({name,width:w,motion,site:m,prototype:proto,deltaHeight:m.height-proto.height,keyboardStops:focus.tested});
    }finally{await ctx.close();}
   },true,name);
  }
 }
}
for(const [name,url] of pages){
 block(name+' without JavaScript',name==='home'?4:3,async()=>{
  const nojs=await reviewContext({javaScriptEnabled:false,viewport:{width:390,height:844}});
  try {
 const page=await nojs.newPage();await ready(page,SITE+url);
 check(await page.locator('h1').count()===1&&await page.locator('h1').first().isVisible(),name+' M2 heading');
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
  }finally{await nojs.close();}
 },false,name);
}
block('clipboard controls',2,async()=>{
const ctx=await reviewContext({viewport:{width:1440,height:900},permissions:['clipboard-read','clipboard-write']});
try {
const page=await ctx.newPage();await ready(page,SITE+'/');
if(await page.locator('#cmd').count()!==1)throw new Error('Missing command #cmd');
await page.locator('#cmd').evaluate(e=>{e.textContent='\n  '+e.textContent+'  \n';});
await page.getByRole('button',{name:'Copy',exact:true}).click();
check(await page.evaluate(()=>navigator.clipboard.readText())==='curl -fsSL https://raw.githubusercontent.com/conol-ai/cohdl/main/install.sh | sh','clipboard trims surrounding whitespace');
await ready(page,SITE+'/docs/getting-started/');
const before=await page.locator('[data-copy]').boundingBox();
await page.evaluate(()=>{Object.defineProperty(navigator,'clipboard',{value:{writeText:()=>Promise.reject(Error('denied'))},configurable:true});});
await page.getByRole('button',{name:'Copy',exact:true}).click();
const after=await page.locator('[data-copy]').boundingBox();
check(sameBox(before,after)&&await page.getByRole('button',{name:'Copy',exact:true}).count()===1,'clipboard denial changes no label or geometry');
}finally{await ctx.close();}
});
// Gate D, 5.8: at 1440 a code figure in an article shows its longest line.
// Seven of the ten sat 512px wide with up to 362 of 874px out of view; the
// frozen prototype has the same boxes, so no fidelity assertion could see it.
// The control puts the figures back on the measure and must fail the predicate.
block('code figures at 1440',3,async()=>{
const ctx=await reviewContext({viewport:{width:1440,height:900}});
try {
const page=await ctx.newPage();
const read=()=>page.evaluate(()=>{
 const grid=document.querySelector('.page'),edge=grid?grid.getBoundingClientRect().right-parseFloat(getComputedStyle(grid).paddingRight):0;
 const pres=[...document.querySelectorAll('.prose > .code pre')];
 return {count:pres.length,hidden:pres.map(e=>e.scrollWidth-e.clientWidth),past:pres.map(e=>e.getBoundingClientRect().right-edge),text:[...document.querySelectorAll('.prose > p')].map(e=>e.getBoundingClientRect().width)};
});
const whole=m=>m.count>0&&m.hidden.every(v=>v<=1)&&m.past.every(v=>v<=.5);
const seen=[];
for(const [url,count] of [['/docs/errors/',1],['/docs/getting-started/',9]]){
 await ready(page,SITE+url);const m=await read();seen.push({url,...m,expected:count});
}
check(seen.every(m=>m.count===m.expected&&whole(m)),'5.8 every article code figure shows its longest line inside the grid at 1440',seen.map(m=>({url:m.url,count:m.count,hidden:m.hidden,past:m.past})));
check(seen.every(m=>m.text.length>0&&m.text.every(v=>v<=512.5)),'G5 article text stays on the 32rem measure beside the wider figures',seen.map(m=>({url:m.url,widest:Math.max(...m.text)})));
await page.evaluate(()=>{for(const e of document.querySelectorAll('.prose > .code'))e.style.maxWidth='32rem';});
const broken=await read();
check(broken.count>0&&!whole(broken),'5.8 control: the figures put back on the measure hide their lines',{hidden:broken.hidden});
}finally{await ctx.close();}
});
// CHECKLIST A5, A6: a post is laid out as a post at 1440, its figures end clear
// of its facts at 1024, and at every width a code block that does not fit can
// be reached from the keyboard, has a name and shows its scrollbar. The six
// controls spoil a real post and must fail the predicate that passed it.
// The posts are the pages at a post's address, not the pages with a post's name
// here: one published since is named by the walk and is a post all the same.
const everyPost=pages.filter(([,url])=>POST_URL.test(url));
block('posts as posts',everyPost.length*5+6,async()=>{
const readPost=()=>{
 const grid=document.querySelector('.page--post'),article=grid?.querySelector(':scope > article.prose'),facts=grid?.querySelector(':scope > dl.postmeta');
 if(!grid||!article||!facts)return {there:false};
 const style=getComputedStyle(grid),tracks=style.gridTemplateColumns.split(' ').map(parseFloat),gap=parseFloat(style.columnGap);
 const origin=grid.getBoundingClientRect().left+parseFloat(style.paddingLeft);
 const start=k=>origin+tracks.slice(0,k-1).reduce((a,b)=>a+b,0)+(k-1)*gap,end=k=>start(k)+tracks[k-1];
 const a=article.getBoundingClientRect(),f=facts.getBoundingClientRect(),root=getComputedStyle(document.documentElement);
 const terms=[...facts.querySelectorAll('dt')].map(e=>e.textContent.trim());
 return {there:true,columns:tracks.length,article:{left:a.left,width:a.width},column1:start(1),column9:end(9),gap,title1:document.querySelector('h1').getBoundingClientRect().left,
  text:[...article.querySelectorAll(':scope > :is(p,h2,h3,ul,ol,blockquote)')].map(e=>e.getBoundingClientRect().width),measure:parseFloat(root.getPropertyValue('--measure'))*parseFloat(root.fontSize),
  leftOf:[...grid.children].filter(e=>e!==article&&e.getBoundingClientRect().left<a.left-.5).map(e=>e.tagName),
  figures:[...article.querySelectorAll('figure')].map(e=>{const r=e.getBoundingClientRect(),p=e.querySelector('pre');return {right:r.right,width:r.width,over:p?p.scrollWidth-p.clientWidth:null};}),
  facts:{left:f.left,right:f.right,from:start(11),to:end(12)},terms,
  release:terms.includes('Release')?facts.querySelectorAll('dd')[terms.indexOf('Release')].textContent.trim():null,
  title:document.querySelector('h1').textContent,
  foreign:[...document.querySelectorAll('main aside, main .prose--wide, main button, main [role="tablist"], main .tabs')].map(e=>e.tagName+'.'+e.className),
  pres:[...article.querySelectorAll('pre')].map(e=>({over:e.scrollWidth-e.clientWidth,stop:e.getAttribute('tabindex'),name:e.getAttribute('aria-label'),
   // Headless Chrome draws no scrollbar, so its rule is read: a styled one does not overlay or hide,
   // and its thumb has the token's colour (--scrollbar), not the track's.
   bar:getComputedStyle(e).scrollbarColor==='auto'&&getComputedStyle(e).scrollbarWidth==='auto'&&getComputedStyle(e,'::-webkit-scrollbar').height==='7px'&&getComputedStyle(e,'::-webkit-scrollbar-thumb').backgroundColor==='rgb(52, 53, 58)'}))};
};
const reachable=m=>m.there&&m.pres.length>0&&m.pres.every(p=>p.over<=1||(p.stop==='0'&&!!p.name&&p.bar));
const clear=m=>m.there&&m.figures.length>0&&m.figures.every(f=>f.right<=m.facts.left-m.gap+.5);
const asPost=(m,url)=>{
 const version=/cohdl-(\d+)-(\d+)-(\d+)/.exec(url)?.slice(1).join('.');
 return m.there&&m.columns===12&&Math.abs(m.article.left-m.column1)<=.5&&Math.abs(m.article.left-m.title1)<=.5&&m.article.width<=m.measure+.5&&!m.leftOf.length
  &&m.text.every(v=>v<=m.measure+.5)&&m.figures.every(f=>f.right<=m.column9+.5&&(!(f.over>1)||f.right>=m.column9-.5))&&clear(m)&&Math.abs(m.facts.left-m.facts.from)<=.5&&Math.abs(m.facts.right-m.facts.to)<=.5
  &&m.terms[0]==='Published'&&m.terms[1]==='Author'&&(version?m.release==='v'+version&&m.title.includes(version):m.release===null)&&!m.foreign.length;
};
let scrolling=null;
for(const [w,h] of [[1440,900],[1024,768],[390,844]]){
 const ctx=await reviewContext({viewport:{width:w,height:h}});
 try {
  const page=await ctx.newPage();
  for(const [name,url] of everyPost){
   await ready(page,SITE+url);const m=await page.evaluate(readPost);
   check(reachable(m),`${name}@${w} A6 a code block fits, or is a named keyboard stop with its scrollbar shown`,m.pres);
   if(w===1440)check(asPost(m,url),`${name}@1440 A5 laid out as a post`,{...m,pres:undefined});
   if(w===1024)check(clear(m),`${name}@1024 A5 every figure ends a gap or more before the facts`,{figures:m.figures,facts:m.facts});
   if(w===390&&!scrolling&&m.there&&m.pres.some(p=>p.over>1))scrolling=url;
  }
  if(w===1440){
   await ready(page,SITE+everyPost[0][1]);
   await page.locator('article.prose').evaluate(e=>e.classList.add('prose--wide'));
   check(!asPost(await page.evaluate(readPost),everyPost[0][1]),'A5 control: the article widened past the measure is not a post');
   await page.locator('article.prose').evaluate(e=>{e.classList.remove('prose--wide');e.style.gridColumn='4 / span 6';});
   check(!asPost(await page.evaluate(readPost),everyPost[0][1]),'A5 control: the article put back at column 4 is not a post');
   await page.locator('article.prose').evaluate(e=>{e.style.gridColumn='';e.querySelector('figure').style.cssText='width:1100px;max-width:none';});
   check(!clear(await page.evaluate(readPost)),'A5 control: a figure that runs into the facts');
  }
  if(w===390){
   if(!scrolling)check(false,'A6 control: no post has a code block that scrolls at 390');
   else{
    await ready(page,SITE+scrolling);
    await page.evaluate(()=>{for(const e of document.querySelectorAll('article pre'))if(e.scrollWidth-e.clientWidth>1){e.removeAttribute('aria-label');break;}});
    check(!reachable(await page.evaluate(readPost)),'A6 control: a scrolling block with no name fails',scrolling);
    await ready(page,SITE+scrolling);
    await page.evaluate(()=>{for(const e of document.querySelectorAll('article pre'))e.style.scrollbarWidth='thin';});
    check(!reachable(await page.evaluate(readPost)),'A6 control: a scrolling block whose scrollbar can hide fails',scrolling);
    await ready(page,SITE+scrolling);
    await page.evaluate(()=>{for(const sheet of document.styleSheets)if(sheet.href?.endsWith('/css/site.css'))sheet.insertRule('.page .code pre::-webkit-scrollbar-thumb { background: transparent; }',sheet.cssRules.length);});
    check(!reachable(await page.evaluate(readPost)),'A6 control: a scrolling block whose scrollbar has no visible thumb fails',scrolling);
   }
  }
 }finally{await ctx.close();}
}
});
const registered=blocks.reduce((sum,item)=>sum+item.total,0);
const HASH_BLOCK=blocks[0];
const mine=blocks.filter(item=>item.part===SHARD);
console.log(`DECLARED ${DECLARED_TOTAL} assertions in ${blocks.length} blocks`+(DECLARED_TOTAL===BASELINE_TOTAL?'':` (${BASELINE_TOTAL} for the ${BASELINE_PAGES} baseline pages; ${pages.length-BASELINE_PAGES} pages added since, ${addedPosts.length} of them posts)`));
console.log(`PROTOTYPE pinned sha256=${PROTOTYPE_SHA256} (six HTML files: f4430728, with post.html's title as checklist row A3 gives it)`);
const report=(ran,failed,done,matrix,stops)=>console.log(`${ran}/${DECLARED_TOTAL} assertions ran; ${failed} failures; ${done}/${blocks.length} blocks ran; ${matrix}/${pages.length*6} case blocks; keyboard stops checked: ${stops}`);
const stopsOf=list=>list.reduce((n,r)=>n+r.keyboardStops,0);
// --registration opens no browser: it says what would run, and fails unless the
// blocks add up to the declared total (site/tools/test_collections.py asks it
// of a tree with a post more).
if(process.argv.includes('--registration')){
 console.log(`REGISTERED ${registered} assertions; posts checked as posts: ${everyPost.map(([,url])=>url).join(' ')}`);
 process.exit(registered===DECLARED_TOTAL?0:1);
}
if(MERGE)merge();else await run();
function merge(){
 const ran=new Map(),all=[];let assertions=0,failed=0,matrix=0;
 for(let k=1;k<=MERGE;k++){
  let part;
  try {part=JSON.parse(fs.readFileSync(partFile(k,MERGE),'utf8'));}
  catch(error){failed++;console.log(`FAIL part ${k} of ${MERGE}: ${error.message}`);continue;}
  if(part.site!==SITE||part.root!==ROOT||part.build!==BUILD||part.declared!==DECLARED_TOTAL){failed++;console.log(`FAIL part ${k} of ${MERGE} judged another tree`,JSON.stringify({site:part.site,root:part.root,build:part.build,declared:part.declared}));}
  assertions+=part.checks;failed+=part.failures;matrix+=part.matrix;all.push(...part.results);
  for(const name of part.blocks)ran.set(name,(ran.get(name)??0)+1);
 }
 const wrong=blocks.filter(item=>ran.get(item.name)!==1).map(item=>item.name),unknown=[...ran.keys()].filter(name=>!blocks.some(item=>item.name===name));
 if(wrong.length||unknown.length||assertions!==DECLARED_TOTAL||registered!==DECLARED_TOTAL){
  failed++;console.log('FAIL assertion coverage',{ran:assertions,declared:DECLARED_TOTAL,registered,notRunOnce:wrong.slice(0,5),unknown:unknown.slice(0,5)});
 }
 fs.writeFileSync(path.join(OUT,'measurements.json'),JSON.stringify(all,null,2));
 report(assertions,failed,ran.size,matrix,stopsOf(all));
 process.exitCode=failed?1:0;
}
async function run(){
 try {
  fs.mkdirSync(OUT,{recursive:true});
  ({chromium}=require(process.env.PLAYWRIGHT_MODULE || 'playwright-core'));
  browser=await chromium.launch({channel:process.env.CHROME_CHANNEL || 'chrome',headless:true,args:['--disable-gpu']});
  // Every part refuses an unpinned prototype for itself; the part that owns the block counts it.
  if(!mine.includes(HASH_BLOCK)){await runBlock(HASH_BLOCK);blocksRun=0;checks=0;}
  for(const item of mine)await runBlock(item);
 }catch(error){failures++;console.log('FAIL suite infrastructure',error.message);}
 finally{
  try {if(browser)await browser.close();}catch(error){failures++;console.log('FAIL browser cleanup',error.message);}
  const due=SHARDS===1?DECLARED_TOTAL:mine.reduce((sum,item)=>sum+item.total,0);
  if(coverageMismatch||checks!==due||registered!==DECLARED_TOTAL||blocksRun!==mine.length){
   failures++;console.log('FAIL assertion coverage',{ran:checks,declared:due,registered,blocksRun,blocksDeclared:mine.length});
  }
  try {
   if(SHARDS===1)fs.writeFileSync(path.join(OUT,'measurements.json'),JSON.stringify(results,null,2));
   else fs.writeFileSync(partFile(SHARD,SHARDS),JSON.stringify({site:SITE,root:ROOT,build:BUILD,declared:DECLARED_TOTAL,checks,failures,matrix:matrixCasesRun,blocks:mine.slice(0,blocksRun).map(item=>item.name),results}));
  }catch(error){failures++;console.log('FAIL artifact write',error.message);}
  if(SHARDS>1)console.log(`PART ${SHARD}/${SHARDS}: ${checks}/${due} assertions ran; ${failures} failures; ${blocksRun}/${mine.length} blocks ran; the verdict is --merge ${SHARDS}'s`);
  else report(checks,failures,blocksRun,matrixCasesRun,stopsOf(results));
  process.exitCode=failures?1:0;
 }
}
