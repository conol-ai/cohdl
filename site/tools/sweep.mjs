// The Phase 4 sweep: every case of design/tools/phase4-cases.txt in a
// browser, against site/tools/preview.mjs (checklist rows E1-E11, H9, and
// E2's share of H5b). Run as `node site/tools/verify.mjs --sweep`:
//
//   node site/tools/preview.mjs --log --port 15312     # a preview for the sweep alone
//   SITE_URL=http://127.0.0.1:15312 PLAYWRIGHT_MODULE=… node site/tools/verify.mjs --sweep
//
// It prints the served block, one line a case (`kind<TAB>address<TAB>viewport
// <TAB>ok|FAIL`, so that sorted and without the verdict they are the pin's
// lines), the faults under a failing case, the COUNT lines, and a closing
// line. Exit 0 only if every case is ok, the thirteen addresses are answered
// as the Worker answers them, and the case lines are the list's, each once.
//
// E5's and E7's predicates are the design's (design/tools/phase4_browser.mjs)
// and are imported, not restated. SITE_ROOT names the tree the server serves
// (default: this checkout's site/dist); the sweep's controls serve others.
// SWEEP_CASES names another case list (the controls run a few cases).
import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import { tablesAtWidth, headingLanded, OLD_SHEETS } from '../../design/tools/phase4_browser.mjs';
import { workerPolicy, LOG_PATH } from './preview.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(HERE, '..', '..');
const PIN = path.join(REPO, 'design', 'tools', 'phase4-cases.txt');
const WORDS = path.join(REPO, 'design', 'tools', 'phase4-words.txt');
const NEW_SHEETS = ['/css/tokens.css', '/css/system.css', '/css/site.css'];
const ANALYTICS = /(^|\.)(googletagmanager\.com|google-analytics\.com|analytics\.google\.com)$/;
const sha = data => createHash('sha256').update(data).digest('hex');

// The thirteen addresses, as the real Worker answered them at BASE4
// (design/phase-four.md section 8).
const SERVED = [
  ['/docs/cli/', 200, { file: 'docs/cli/index.html', type: 'text/html' }],
  ['/docs/cli', 307, { location: '/docs/cli/' }],
  ['/docs/cli/index.html', 307, { location: '/docs/cli/' }],
  ['/hiring', 200, { file: 'hiring.html', type: 'text/html' }],
  ['/hiring.html', 307, { location: '/hiring' }],
  ['/hiring/', 307, { location: '/hiring' }],
  ['/404', 200, { file: '404.html', type: 'text/html' }],
  ['/404.html', 307, { location: '/404' }],
  ['/nope', 404, { file: '404.html', type: 'text/html' }],
  ['/docs/nope/nothing', 404, { file: '404.html', type: 'text/html' }],
  ['/docs/nope/nothing/', 404, { file: '404.html', type: 'text/html' }],
  ['/css/nope.css', 404, { file: '404.html', type: 'text/html' }],
  ['/blog/feed.xml', 200, { file: 'blog/feed.xml', type: 'application/xml' }],
];

async function served(site, root) {
  const csp = workerPolicy();
  let good = 0;
  for (const [address, status, want] of SERVED) {
    const faults = [];
    let r;
    try { r = await fetch(site + address, { redirect: 'manual' }); }
    catch (error) { faults.push(`no answer: ${error.message}`); }
    if (r) {
      if (r.status !== status) faults.push(`answered ${r.status}, the Worker answers ${status}`);
      if (want.location) {
        const to = r.headers.get('location');
        if (!to || new URL(to, site + address).pathname !== want.location) faults.push(`location ${to}, wants ${want.location}`);
      }
      if (want.file) {
        const body = Buffer.from(await r.arrayBuffer());
        if (!body.equals(fs.readFileSync(path.join(root, want.file)))) faults.push(`the body is not ${want.file}'s bytes`);
        if (!(r.headers.get('content-type') ?? '').startsWith(want.type)) faults.push(`content-type ${r.headers.get('content-type')}, wants ${want.type}`);
      }
      if (r.headers.get('content-security-policy') !== csp) {
        faults.push(`content-security-policy is ${JSON.stringify(r.headers.get('content-security-policy'))}, not site/src/worker.ts's`);
      }
    }
    if (faults.length) console.log(`FAIL served ${address}: ${faults.join('; ')}`);
    else good++;
  }
  console.log(`served: ${good} of ${SERVED.length} as the Worker answers`);
  return good === SERVED.length;
}

// The pinned title of each page: the h1's text, as phase4_oracles.py reads it.
function titles() {
  const out = new Map();
  for (const line of fs.readFileSync(WORDS, 'utf8').trim().split('\n')) {
    const [page, slot, digest, length] = line.split('\t');
    if (slot === 'title') out.set(page, { digest, length: Number(length) });
  }
  return out;
}
const pageOf = address => address === '/nope' || address.startsWith('/docs/nope/') ? '404.html'
  : address.endsWith('/') ? address.slice(1) + 'index.html' : address.slice(1) + '.html';

// ---- in the page ------------------------------------------------------------

function inPage() {
  const faults = {}, say = (row, text) => (faults[row] ??= []).push(text);
  const name = el => el.tagName.toLowerCase() + [...el.classList].map(c => '.' + c).join('');
  const probe = v => { const s = document.createElement('span'); s.style.color = v; document.body.append(s); const c = getComputedStyle(s).color; s.remove(); return c; };
  const vw = document.documentElement.clientWidth;

  // E2: three sheets by identity, in order; nothing else styles the page.
  const hrefs = [];
  for (const sheet of document.styleSheets) {
    if (!sheet.href) { say('E2', `a stylesheet without an href (${sheet.ownerNode ? name(sheet.ownerNode) : 'no owner'})`); continue; }
    const u = new URL(sheet.href); hrefs.push(u.origin === location.origin ? u.pathname : u.href);
  }
  for (const l of document.querySelectorAll('link[rel~="stylesheet"]')) {
    const u = new URL(l.href, location.href); hrefs.push(u.origin === location.origin ? u.pathname : u.href);
  }
  const distinct = [...new Set(hrefs)];
  if (JSON.stringify(distinct) !== JSON.stringify(['/css/tokens.css', '/css/system.css', '/css/site.css'])) {
    say('E2', `the stylesheets are ${JSON.stringify(distinct)}, wants tokens, system, site`);
  }
  if (document.adoptedStyleSheets.length) say('E2', `${document.adoptedStyleSheets.length} adopted stylesheets`);
  const styled = [...document.querySelectorAll('[style]')];
  if (styled.length) say('E2', `an element has a style attribute: ${name(styled[0])} style="${styled[0].getAttribute('style')}"`);
  for (const v of window.__csp ?? []) say('E2', `securitypolicyviolation: ${v}`);

  // E3: nothing sideways.
  const de = document.documentElement;
  if (de.scrollWidth > de.clientWidth) say('E3', `the page is ${de.scrollWidth} px wide in a ${de.clientWidth} px viewport`);
  const scroller = el => { for (let a = el.parentElement; a; a = a.parentElement) { const o = getComputedStyle(a).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden') return true; } return false; };
  const main = document.querySelector('main');
  for (const el of main.querySelectorAll('*')) {
    const r = el.getBoundingClientRect();
    if (r.width && r.right > vw + 0.5 && !scroller(el)) { say('E3', `${name(el)} ends at ${Math.round(r.right)} px, past the viewport (${vw})`); break; }
  }
  const walker = document.createTreeWalker(main, NodeFilter.SHOW_TEXT);
  for (let n; (n = walker.nextNode());) {
    if (!n.textContent.trim() || scroller(n.parentElement)) continue;
    const g = document.createRange(); g.selectNodeContents(n);
    const over = [...g.getClientRects()].find(r => r.right > vw + 0.5);
    if (over) { say('E3', `text "${n.textContent.trim().slice(0, 40)}" ends at ${Math.round(over.right)} px, past the viewport (${vw})`); break; }
  }

  // E4: code to the end of its line.
  const pres = [...main.querySelectorAll('pre')];
  const code = { pre: pres.length, fit: 0, scroll: 0 };
  const grid = document.querySelector('main .page');
  const gridRight = grid ? grid.getBoundingClientRect().right - parseFloat(getComputedStyle(grid).paddingRight) : vw;
  const gutter = parseFloat(getComputedStyle(document.querySelector('main .wrap')).paddingLeft);
  for (const pre of pres) {
    const over = pre.scrollWidth - pre.clientWidth;
    const figure = pre.closest('figure');
    const post = !!pre.closest('.page--post');
    if (figure) {
      const f = figure.getBoundingClientRect(), art = pre.closest('article')?.getBoundingClientRect();
      // On a post the facts hold the last columns; on one column they are under the article.
      const facts = post && grid.querySelector(':scope > .postmeta')?.getBoundingClientRect();
      const end = facts && art && facts.left > art.left + 0.5 ? facts.left - parseFloat(getComputedStyle(grid).columnGap) : gridRight;
      if (f.right > end + 0.5) say('E4', `a code figure ends at ${Math.round(f.right)} px, past what site.css allows (${Math.round(end)})`);
      if (f.width > vw - 2 * gutter + 0.5) say('E4', `a code figure is ${Math.round(f.width)} px wide, wider than the viewport less its gutters`);
    }
    if (over <= 1) { code.fit++; continue; }
    code.scroll++;
    const label = pre.getAttribute('aria-label');
    if (pre.getAttribute('tabindex') !== '0' || !label) say('E4', `a pre scrolls ${over} px and is not a named keyboard stop (tabindex ${pre.getAttribute('tabindex')}, aria-label ${JSON.stringify(label)})`);
    const ox = getComputedStyle(pre).overflowX;
    if (ox !== 'auto' && ox !== 'scroll') say('E4', `a pre does not fit and cannot be scrolled (overflow-x: ${ox})`);
    // Headless Chrome draws no scrollbar, so its rule is read: 7 px high, never an overlay, its thumb in the token's colour.
    const bar = getComputedStyle(pre, '::-webkit-scrollbar').height, thumb = getComputedStyle(pre, '::-webkit-scrollbar-thumb').backgroundColor;
    const own = getComputedStyle(pre).scrollbarColor === 'auto' && getComputedStyle(pre).scrollbarWidth === 'auto';
    if (pre.closest('.page') && !(own && bar === '7px' && thumb === 'rgb(52, 53, 58)')) say('E4', `a pre scrolls ${over} px and its scrollbar does not show (height ${bar}, thumb ${thumb}, ${own ? 'styled' : 'left to the system'})`);
    // Scrolled to its end, the last character of its longest line is shown.
    const lines = pre.textContent.split('\n');
    let at = 0, longest = 0;
    lines.forEach((l, i) => { if (l.length > lines[longest].length) longest = i; });
    for (let i = 0; i < longest; i++) at += lines[i].length + 1;
    const end = at + lines[longest].length - 1;
    const tw = document.createTreeWalker(pre, NodeFilter.SHOW_TEXT);
    let seen = 0, node = null, offset = 0;
    for (let n; (n = tw.nextNode());) { if (seen + n.length > end) { node = n; offset = end - seen; break; } seen += n.length; }
    const before = pre.scrollLeft;
    pre.scrollLeft = pre.scrollWidth;
    if (node) {
      const g = document.createRange(); g.setStart(node, offset); g.setEnd(node, offset + 1);
      const c = g.getBoundingClientRect(), box = pre.getBoundingClientRect();
      if (!(c.right <= box.right + 0.5 && c.left >= box.left - 0.5)) say('E4', `scrolled to its end, a pre does not show the last character of its longest line (${lines[longest].length} characters)`);
    }
    pre.scrollLeft = before;
  }

  // E5 is the design's predicate, run on its own (page.evaluate(tablesAtWidth)).
  // In an article (the 43 pages held 46 at BASE4), and an index's table apart:
  // the record index became one in this phase (5.19).
  const tables = [...main.querySelectorAll('table')].map(tb => ({ columns: tb.querySelectorAll('thead th').length, index: !!tb.closest('.index') }));

  // E6: content lists keep their shape; navigation lists have no markers.
  const muted = probe('var(--tx-3)');
  const article = main.querySelector('article');
  const lists = article ? [...article.querySelectorAll('ul, ol')] : [];
  const top = [];
  for (const list of lists) {
    const want = list.tagName === 'OL' ? 'decimal' : 'disc';
    for (const li of list.children) {
      const s = getComputedStyle(li);
      if (s.listStyleType !== want) say('E6', `a ${list.tagName.toLowerCase()} item's marker is ${s.listStyleType}, wants ${want}`);
      if (getComputedStyle(li, '::marker').color !== muted) say('E6', `a ${list.tagName.toLowerCase()} item's marker is ${getComputedStyle(li, '::marker').color}, wants --tx-3 (${muted})`);
      const parent = list.parentElement.closest('li');
      if (!parent) top.push(li.getBoundingClientRect().left);
      else {
        const step = li.getBoundingClientRect().left - parent.getBoundingClientRect().left;
        const indent = parent.getBoundingClientRect().left - (parent.parentElement.parentElement.closest('li') ?? article).getBoundingClientRect().left;
        if (Math.abs(step - indent) > 0.5) say('E6', `a list inside an item starts ${Math.round(step * 10) / 10} px right of its parent's text, wants one indent step (${Math.round(indent * 10) / 10})`);
      }
    }
  }
  if (top.length && Math.max(...top) - Math.min(...top) > 0.5) say('E6', `content list items start at ${[...new Set(top.map(Math.round))].join(', ')} px; an ol item's text starts where a ul item's does`);
  if (top.length && article && Math.min(...top) <= article.getBoundingClientRect().left + 0.5) say('E6', 'a content list is not indented');
  for (const li of document.querySelectorAll('nav li')) {
    if (getComputedStyle(li).listStyleType !== 'none') { say('E6', `a navigation item has a marker (${getComputedStyle(li).listStyleType})`); break; }
  }

  // E10: the article is no wider than the measure.
  const rootStyle = getComputedStyle(document.documentElement);
  const measure = parseFloat(rootStyle.getPropertyValue('--measure')) * parseFloat(rootStyle.fontSize);
  for (const art of main.querySelectorAll('article')) {
    const w = art.getBoundingClientRect().width;
    if (w > measure + 0.5) say('E10', `the article is ${Math.round(w * 10) / 10} px wide, wider than --measure (${measure})`);
    const title = document.querySelector('h1').getBoundingClientRect().left, left = art.getBoundingClientRect().left;
    if (art.closest('.page--post') && Math.abs(left - title) > 0.5) say('E10', `a post's article starts at ${Math.round(left)} px and its title at ${Math.round(title)}`);
  }

  // E9 (the parts a single case can see): the 404's links, nothing centred, no icon.
  const links = [...document.querySelectorAll('header a, main a, footer a')].map(a => a.href);
  return { faults, code, tables, links, h1: [...document.querySelectorAll('h1')].map(h => h.textContent) };
}

// E8: the sidebar. Runs in the page, freshly loaded and at the top.
function sidebar() {
  const faults = [], aside = document.querySelector('nav.aside'), article = document.querySelector('main article');
  if (!aside || !article) return faults;
  const wide = !matchMedia('(max-width: 47rem)').matches;
  const a = aside.getBoundingClientRect(), art = article.getBoundingClientRect();
  const current = aside.querySelector('[aria-current="true"]');
  const docs = [...aside.querySelectorAll('a')].some(x => x.getAttribute('href').startsWith('/docs/'));
  if (docs && !current) faults.push("the current page's link is not marked aria-current=\"true\"");
  if (wide) {
    const grid = aside.parentElement, s = getComputedStyle(grid);
    const tracks = s.gridTemplateColumns.split(' ').map(parseFloat), gap = parseFloat(s.columnGap);
    const origin = grid.getBoundingClientRect().left + parseFloat(s.paddingLeft);
    const end3 = origin + tracks.slice(0, 3).reduce((x, y) => x + y, 0) + 2 * gap;
    if (a.left < origin - 0.5 || a.right > end3 + 0.5) faults.push(`the sidebar is at ${Math.round(a.left)}-${Math.round(a.right)} px, not in columns 1-3 (${Math.round(origin)}-${Math.round(end3)})`);
    if (a.right > art.left) faults.push('the sidebar is not to the left of the article');
    if (Math.abs(a.top - art.top) > 1) faults.push(`the sidebar's first line is at ${Math.round(a.top)} px and the article's at ${Math.round(art.top)}`);
    if (current) {
      const c = current.getBoundingClientRect();
      if (getComputedStyle(current).fontWeight !== '600') faults.push(`the current page's link is weight ${getComputedStyle(current).fontWeight}, wants 600`);
      if (c.top < 0 || c.bottom > innerHeight || c.bottom > a.bottom + 0.5) faults.push("the current page's link is not in view on load");
    }
  } else {
    if (getComputedStyle(aside).position !== 'static') faults.push(`at 390 the sidebar is ${getComputedStyle(aside).position}, wants static`);
    if (a.bottom > art.top + 0.5) faults.push('at 390 the sidebar is not above the article');
    if (a.height > innerHeight) faults.push(`at 390 the sidebar is ${Math.round(a.height)} px tall, taller than the viewport (${innerHeight})`);
  }
  return faults;
}

// ---- the sweep --------------------------------------------------------------

export async function sweep() {
  const site = (process.env.SITE_URL || 'http://127.0.0.1:15311').replace(/\/$/, '');
  const root = path.resolve(process.env.SITE_ROOT || path.join(REPO, 'site', 'dist'));
  const casesFile = path.resolve(process.env.SWEEP_CASES || PIN);
  const out = path.join(process.env.REVIEW_OUT || '/tmp/cohdl-site-review/revision', 'sweep');
  if (!fs.existsSync(path.join(root, '404.html'))) {
    console.log(`REFUSED: ${root} has no 404.html; it is not a built site. Run \`npm run build --prefix site\` first.`);
    return 2;
  }
  fs.mkdirSync(out, { recursive: true });
  const listed = fs.readFileSync(casesFile, 'utf8').trim().split('\n');
  const cases = listed.map(l => l.split('\t'));
  const pinned = titles();
  console.log(`sweep: ${cases.length} cases from ${path.relative(REPO, casesFile)} (sha256 ${sha(fs.readFileSync(casesFile)).slice(0, 16)}) against ${site}; pictures in ${out}`);

  // The count is taken at the server (preview.mjs --log), which receives every
  // request whatever the page is doing, unloading included; a browser-side log
  // cannot see a pagehide keepalive fetch or a beacon (the final gate's probe).
  const serverLog = async from => {
    const r = await fetch(`${site}${LOG_PATH}?from=${from}`);
    if (!r.ok) throw new Error(`${LOG_PATH} answered ${r.status}`);
    return r.json();
  };
  let seq;
  try { seq = (await serverLog(0)).next; }
  catch (error) {
    console.log(`REFUSED: the preview at ${site} keeps no request log (${error.message}). Run it with --log: `
      + 'node site/tools/preview.mjs --log. The sweep counts requests at the server.');
    return 2;
  }
  // A thrown promise nobody awaits (a route answered after its page closed)
  // must not end the run before its report: it is a fault, written down.
  let unhandled = 0;
  const onUnhandled = error => { unhandled++; console.log(`FAIL the sweep met an error it did not expect: ${String(error?.message ?? error).split('\n')[0]}`); };
  process.on('unhandledRejection', onUnhandled);
  process.on('uncaughtException', onUnhandled);
  const servedOk = await served(site, root);
  const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT_MODULE || 'playwright-core');
  const browser = await chromium.launch({ channel: process.env.CHROME_CHANNEL || 'chrome', headless: true, args: ['--disable-gpu'] });
  // Every request the server receives while a case runs is that case's. It
  // cannot be told apart by user agent: a keepalive request sent after its
  // page is gone leaves without the page's user-agent override. So the sweep
  // wants a preview of its own (`--log`, a port nobody else is clicking);
  // the served block's and the log's own fetches are not in the log.
  seq = (await serverLog(0)).next;
  const firstFrom = seq;
  let serverOnly = 0, browserOnly = 0;
  const printed = [], blocked = {}, counts = {}, notFound = {}, atServer = Object.fromEntries(OLD_SHEETS.map(u => [u, 0])), atBrowser = Object.fromEntries(OLD_SHEETS.map(u => [u, 0]));
  let failed = 0, mine = 0;
  const byViewport = new Map();
  for (const c of cases) byViewport.set(c[2], [...(byViewport.get(c[2]) ?? []), c]);
  try {
    for (const [viewport, group] of byViewport) {
      const [width, height] = viewport.split('x').map(Number);
      const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 1 });
      await context.addInitScript(() => {
        window.__csp = [];
        addEventListener('securitypolicyviolation', e => window.__csp.push(`${e.violatedDirective} blocked ${e.blockedURI || 'inline'}`));
      });
      let log = [];
      const answered = new WeakMap();
      await context.route('**/*', async route => {
        const u = new URL(route.request().url());
        if (u.origin === site) {
          // The server's answer, written down before the browser judges it
          // (it refuses a 404 page offered as a stylesheet, and then no
          // response event says what the server said). Redirects are the
          // browser's to follow, through this route again.
          // A popup closed while its request is in flight takes the route
          // with it: fetch, fulfil and abort may each throw, and none of them
          // may end the run.
          try {
            const response = await route.fetch({ maxRedirects: 0 });
            answered.set(route.request(), response.status());
            await route.fulfill({ response });
          } catch (error) {
            answered.set(route.request(), `no answer (${error.message.split('\n')[0]})`);
            await route.abort().catch(() => {});
          }
          return;
        }
        blocked[u.host] = (blocked[u.host] ?? 0) + 1;
        log.push({ other: u.host });
        await route.abort().catch(() => {});
      });
      const page = await context.newPage();
      // Every request is written down when it is made: a blocked or failed
      // answer (a 404 stylesheet under nosniff) fires no response event, and
      // H5b's set must hold it all the same.
      // On the CONTEXT, where routing is, not on the page: a popup the page
      // opens is another page of the same context, routed and answered by
      // the route above, and its requests belong to the case that opened it
      // (the review's probe: nine heading clicks, nine window.open()s at
      // style.css, all answered by the server and none in a page-scoped log).
      const entries = new Map();
      context.on('request', r => {
        const u = new URL(r.url());
        if (u.origin !== site) return;
        let popup = false;
        try { popup = r.frame().page() !== page; } catch { popup = true; }
        const entry = { url: u.pathname, status: 'no answer', document: r.resourceType() === 'document' && !popup, popup };
        entries.set(r, entry); log.push(entry);
      });
      const settle = r => { const e = entries.get(r); if (e && answered.has(r)) e.status = answered.get(r); };
      // Finished, and the route never forwarded it: the browser answered it
      // itself (a service worker), and the server never saw it.
      context.on('requestfinished', r => { settle(r); const e = entries.get(r); if (e && e.status === 'no answer') e.status = 'in the browser, not by the server'; });
      context.on('requestfailed', r => { settle(r); const e = entries.get(r); if (e && e.status === 'no answer') e.status = `failed: ${r.failure()?.errorText}`; });
      const count = counts[viewport] = { pre: 0, fit: 0, scroll: 0, refPre: 0, tables: 0, index: 0, four: 0, seven: 0, links: 0 };
      for (const [kind, address] of group) {
        const faults = {}, say = (row, text) => (faults[row] ??= []).push(text);
        log = [];
        const from = seq;
        try {
          const response = await page.goto(site + address, { waitUntil: 'load' });
          await page.evaluate(() => document.fonts.ready);
          // E1: the case is the page it says.
          const status = response?.status();
          const want = kind === 'not-found' ? 404 : 200;
          if (status !== want) say('E1', `the document answered ${status}, wants ${want}`);
          if (new URL(page.url()).pathname !== address) say('E1', `the address after loading is ${new URL(page.url()).pathname}, not ${address}`);
          const m = await page.evaluate(inPage);
          const title = pinned.get(pageOf(address));
          if (m.h1.length !== 1) say('E1', `${m.h1.length} h1 elements`);
          else {
            const text = m.h1[0].replace(/→/g, '›').replace(/\s+/g, ' ').trim();
            if (!title || sha(text).slice(0, 16) !== title.digest) say('E1', `the h1 is "${text.slice(0, 60)}", not ${pageOf(address)}'s pinned title`);
          }
          for (const [row, list] of Object.entries(m.faults)) for (const f of list) say(row, f);
          for (const f of (await page.evaluate(tablesAtWidth)).faults) say('E5', f);
          if (kind === 'reference') count.refPre += m.code.pre;
          else if (address !== '/docs/nope/nothing') { count.pre += m.code.pre; count.fit += m.code.fit; count.scroll += m.code.scroll; }
          if (kind !== 'reference') {
            const prose = m.tables.filter(t => !t.index);
            count.tables += prose.length; count.index += m.tables.length - prose.length;
            count.four += prose.filter(t => t.columns >= 4).length; count.seven += prose.filter(t => t.columns === 7).length;
          }
          if (address === '/docs/packages/' && !m.code.scroll) say('E4', 'the named case: no pre scrolls on /docs/packages/ (its longest line is 223 characters)');
          // E9: the 404 where it is served.
          if (kind === 'not-found') {
            const lede = await page.$$eval('main .head__lede a', as => as.map(a => new URL(a.href).pathname));
            if (JSON.stringify(lede) !== JSON.stringify(['/docs/', '/blog/', '/'])) say('E9', `the sentence's links resolve to ${JSON.stringify(lede)}, wants /docs/, /blog/, /`);
            const h1 = await page.$eval('h1', h => h.textContent.trim());
            if (h1 !== 'Nothing routes here.') say('E9', `the h1 is "${h1}"`);
            const look = await page.evaluate(() => ({
              centred: [...document.querySelectorAll('main *')].filter(e => /center/.test(getComputedStyle(e).textAlign)).map(e => e.tagName),
              icons: document.querySelectorAll('main img, main svg, main [class*="icon"]').length,
            }));
            if (look.centred.length) say('E9', `centred: ${look.centred.join(', ')}`);
            if (look.icons) say('E9', `${look.icons} icons in main`);
            (notFound[viewport] ??= {})[address] = m.links;
            const other = Object.entries(notFound[viewport]).find(([a]) => a !== address);
            if (other && JSON.stringify(other[1]) !== JSON.stringify(m.links)) {
              const i = m.links.findIndex((l, k) => l !== other[1][k]);
              say('E9', `a link resolves to ${m.links[i]} here and to ${other[1][i]} at ${other[0]}`);
            }
          }
          // E8: the sidebar, on load and scrolled.
          for (const f of await page.evaluate(sidebar)) say('E8', f);
          if (width > 390 && await page.$('nav.aside')) {
            await page.evaluate(() => scrollTo(0, Math.min(2000, document.documentElement.scrollHeight - innerHeight)));
            await page.waitForTimeout(50);
            const inView = await page.$eval('nav.aside', a => { const r = a.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight; });
            if (!inView) say('E8', 'scrolled 2,000 px, the sidebar is out of the viewport');
            const unreachable = await page.$$eval('nav.aside a', as => as.filter(a => {
              a.scrollIntoView({ block: 'nearest', inline: 'nearest' });
              const r = a.getBoundingClientRect(), at = document.elementFromPoint(r.left + Math.min(r.width / 2, 8), r.top + r.height / 2);
              return !(r.top >= 0 && r.bottom <= innerHeight && at && (at === a || a.contains(at)));
            }).map(a => a.getAttribute('href')));
            if (unreachable.length) say('E8', `${unreachable.length} sidebar links cannot be brought into the viewport: ${unreachable.slice(0, 3).join(', ')}`);
            await page.evaluate(() => { scrollTo(0, 0); const a = document.querySelector('nav.aside'); if (a) a.scrollTop = 0; });
          }
          // E11: a picture of the case.
          const file = path.join(out, `${kind}${address.replace(/\//g, '_')}-${viewport}.png`);
          const tall = await page.evaluate(() => document.documentElement.scrollHeight);
          await page.screenshot({ path: file, fullPage: tall <= 16000, animations: 'disabled' });
          // E7: every link of On this page, followed and opened (the design's predicate).
          const ids = await page.$$eval('nav.aside a[href^="#"]', as => as.map(a => a.getAttribute('href').slice(1)));
          for (const id of ids) {
            await page.click(`nav.aside a[href="#${id}"]`);
            await still(page);
            for (const f of await page.evaluate(headingLanded, id)) say('E7', `followed: ${f}`);
          }
          for (const id of ids) {
            await page.goto('about:blank');
            await page.goto(site + address + '#' + id, { waitUntil: 'load' });
            await page.evaluate(() => document.fonts.ready);
            await still(page);
            for (const f of await page.evaluate(headingLanded, id)) say('E7', `opened: ${f}`);
          }
          count.links += ids.length;
        } catch (error) {
          say('E1', `the case could not be run: ${error.message.split('\n')[0]}`);
        }
        // A window the case opened is let finish loading and is closed; the
        // case's page is unloaded (whatever it sends on pagehide is sent now);
        // then the server is read once it has been quiet for 300 ms, so every
        // request of the case is in this case and not the next one's.
        for (const other of context.pages().filter(p => p !== page)) {
          await other.waitForLoadState('load', { timeout: 5000 }).catch(() => {});
          await other.close().catch(() => {});
        }
        await page.goto('about:blank').catch(() => {});
        let atCase = [];
        try {
          let quiet = 0, last = -1;
          for (let t = 0; t < 60 && quiet < 3; t++) {
            await new Promise(r => setTimeout(r, 100));
            const { next } = await serverLog(seq);
            quiet = next === last ? quiet + 1 : 0;
            last = next;
          }
          const { next, entries } = await serverLog(from);
          seq = next;
          atCase = entries;
        } catch (error) {
          say('E2', `the server's request log could not be read: ${error.message}`);
        }
        mine += atCase.length;
        // E2 and H5b: every request of the case, as the server received it,
        // from any of its windows, whatever the sweep or the page was doing.
        const popups = new Set(log.filter(r => r.popup).map(r => r.url));
        for (const r of atCase) {
          const where = popups.has(r.path) ? ' in a popup' : '';
          if (OLD_SHEETS.includes(r.path)) {
            atServer[r.path]++;
            say('E2', `requested ${r.path} (answered ${r.status ?? 'nothing yet'})${where}`);
          } else if (r.status !== null && r.status >= 400 && !(kind === 'not-found' && r.path === address && r.status === 404)) {
            say('E2', `${r.path} answered ${r.status}${where}`);
          }
        }
        // And the browser's log: E2 and H5b judge BOTH. The server sees what a
        // page sends as it unloads and the browser does not; the browser sees
        // what it answers itself (a service worker) and the server does not.
        // A request either one saw is the case's.
        const bySide = (list, key) => list.reduce((m, r) => m.set(r[key], (m.get(r[key]) ?? 0) + 1), new Map());
        const sawServer = bySide(atCase, 'path'), sawBrowser = bySide(log.filter(r => !r.other), 'url');
        for (const [url, n] of sawBrowser) {
          const extra = n - (sawServer.get(url) ?? 0);
          if (extra <= 0) continue;
          browserOnly += extra;
          if (!OLD_SHEETS.includes(url)) continue;
          atBrowser[url] += extra;
          const seen = log.find(x => x.url === url && typeof x.status !== 'number');
          const how = !seen || seen.status === 'in the browser, not by the server' ? 'in the browser, not by the server'
            : `in the browser, not by the server: ${seen.status}`;
          for (let k = 0; k < extra; k++) say('E2', `requested ${url} (answered ${how})${popups.has(url) ? ' in a popup' : ''}`);
        }
        for (const [url, n] of sawServer) serverOnly += Math.max(0, n - (sawBrowser.get(url) ?? 0));
        for (const r of log) if (r.other && !ANALYTICS.test(r.other)) say('E2', `a request to another origin: ${r.other}`);
        const bad = Object.keys(faults).length > 0;
        failed += bad;
        printed.push(`${kind}\t${address}\t${viewport}`);
        console.log(`${kind}\t${address}\t${viewport}\t${bad ? 'FAIL' : 'ok'}`);
        for (const [row, list] of Object.entries(faults).sort()) for (const f of list.slice(0, 4)) console.log(`  FAIL ${row} ${f}`);
        // A request this harness lost on its way to the server (the route above
        // aborts it) leaves a page without a sheet or a font, and faults that
        // read as the page's. It changes no verdict; it is named beside them.
        for (const r of log) if (/^no answer \(/.test(r.status)) console.log(`  LOST ${r.url}: ${r.status}`);
      }
      await context.close().catch(() => {});
    }
  } catch (error) {
    // Whatever stopped the cases, the report is still written: the cases not
    // run are missing from the lines, and the closing line says so.
    unhandled++;
    console.log(`FAIL the sweep stopped early: ${error.message.split('\n')[0]}`);
  } finally {
    await browser.close().catch(() => {});
  }
  for (const [viewport, c] of Object.entries(counts)) {
    console.log(`COUNT E4 pre: ${c.pre} at ${viewport} (${c.fit} fit, ${c.scroll} scroll; the 43 pages; the three reference pages add ${c.refPre})`);
    console.log(`COUNT E5 tables: ${c.tables} at ${viewport}; of four or more columns: ${c.four}; of seven: ${c.seven} (the 43 pages' articles; and ${c.index} index table)`);
    console.log(`COUNT E7 links followed: ${c.links} at ${viewport}`);
  }
  console.log(`blocked, other origins: ${Object.entries(blocked).sort().map(([h, n]) => `${h} ${n}`).join(', ') || 'none'}`);
  const toOld = Object.values(atServer).reduce((a, b) => a + b, 0);
  console.log(`at the server: ${mine} requests while the cases ran; to the four old sheets: ${toOld} (`
    + OLD_SHEETS.map(u => `${path.basename(u)} ${atServer[u]}`).join(', ') + ')');
  const inBrowser = Object.values(atBrowser).reduce((a, b) => a + b, 0);
  console.log(`in the browser only: ${browserOnly} requests the browser made and the server never received (answered in the browser, `
    + `or abandoned before they were sent); to the four old sheets: ${inBrowser} (`
    + OLD_SHEETS.map(u => `${path.basename(u)} ${atBrowser[u]}`).join(', ') + ')');
  console.log(`at the server only: ${serverOnly} requests in the cases' windows that this run's browser did not report (sent as a page `
    + `unloaded, or by someone else using the preview). The server's count can only be wrong upward, and this is how far: `
    + (serverOnly ? 'the preview was shared, or pages sent requests as they unloaded' : 'the preview was the sweep\'s alone'));
  // Outside every case window the preview received only what someone else
  // asked it (and the served block's thirteen, before the first case). An
  // old sheet there is still an old sheet the preview was asked for while
  // this run held it: it fails the run, by name, and is counted on the line,
  // so no line reads "0 to the old sheets" beside one it shows.
  let outsideOld = 0;
  try {
    const { entries } = await serverLog(0);
    const before = entries.filter(e => e.seq < firstFrom), after = entries.filter(e => e.seq >= seq);
    const show = list => list.slice(0, 5).map(e => `${e.method} ${e.path} ${e.status}`).join(', ') + (list.length > 5 ? ', …' : '');
    const old = list => list.filter(e => OLD_SHEETS.includes(e.path));
    const outside = old(before).concat(old(after));
    outsideOld = outside.length;
    console.log(`outside any case window: ${before.length} received before the first case (${show(before) || 'none'}); `
      + `${after.length} after the last (${show(after) || 'none'}); to the four old sheets: ${outsideOld} (`
      + OLD_SHEETS.map(u => `${path.basename(u)} ${outside.filter(e => e.path === u).length}`).join(', ') + ')');
    for (const [when, list] of [['before the first case', before], ['after the last', after]])
      for (const e of old(list)) console.log(`FAIL E2 ${e.method} ${e.path} (answered ${e.status ?? 'nothing yet'}) reached the preview outside any case window, ${when}`);
  } catch (error) {
    console.log(`FAIL the server's log could not be read at the end: ${error.message}`);
    unhandled++;
  }
  if (unhandled) console.log(`FAIL ${unhandled} errors the sweep did not expect (above)`);
  const want = [...listed].sort(), got = [...printed].sort();
  const once = new Set(got).size === got.length;
  const same = once && JSON.stringify(want) === JSON.stringify(got);
  if (!same) console.log(`FAIL the case lines are not the ${listed.length} lines of ${path.basename(casesFile)}, each once`);
  console.log(`sweep: ${printed.length - failed} of ${printed.length} cases ok; ${failed} failed; case list ${same ? 'is' : 'is NOT'} the ${listed.length} lines of ${path.basename(casesFile)}, each once`
    + (outsideOld ? `; ${outsideOld} old-sheet ${outsideOld === 1 ? 'request' : 'requests'} outside any case window` : ''));
  process.off('unhandledRejection', onUnhandled);
  process.off('uncaughtException', onUnhandled);
  return servedOk && !failed && same && !unhandled && !outsideOld ? 0 : 1;
}

async function still(page) {
  await page.evaluate(async () => {
    let last = -1, same = 0;
    for (let i = 0; i < 240 && same < 3; i++) {
      await new Promise(r => requestAnimationFrame(r));
      same = window.scrollY === last ? same + 1 : 0;
      last = window.scrollY;
    }
  });
}
