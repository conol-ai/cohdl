#!/usr/bin/env node
// The sweep's controls: each spoils a copy of the tree, or the preview's
// answers, one way, runs the sweep (verify.mjs --sweep) on a few cases
// against a preview of that copy, and wants the sweep to fail for the reason
// written beside it — or, for a passing control, to pass.
//
//   PLAYWRIGHT_MODULE=… node site/tools/sweep-controls.mjs [--write]
//
// The standard is checklist H8's: a control that wants a failure is as wanted
// only if the sweep exits non-zero AND prints a line matching its reason; what
// ran is compared, entry for entry, with the committed manifest
// site/tools/sweep-controls.txt, so a control dropped, renamed, added, turned
// from fail to pass or given a looser reason fails the run by name. Nothing in
// the checkout is written (but the manifest, with --write).
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { createSite, workerPolicy } from './preview.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const DIST = path.join(HERE, '..', 'dist');
const MANIFEST = path.join(HERE, 'sweep-controls.txt');
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'sweep-controls-'));
if (!fs.existsSync(path.join(DIST, '404.html'))) {
  console.log(`REFUSED: ${DIST} is not a built site. Run \`npm run build --prefix site\` first.`);
  process.exit(2);
}
const ran = new Map();
const tally = { wanted: 0, wrong: 0, failing: 0, passing: 0 };

function tree() {
  const root = path.join(TMP, 'dist-' + ran.size);
  fs.cpSync(DIST, root, { recursive: true });
  return root;
}
function edit(root, page, from, to) {
  const file = path.join(root, page);
  const text = fs.readFileSync(file, 'utf8');
  if (!text.includes(from)) throw new Error(`a control cannot be built: ${page} does not hold ${JSON.stringify(from)}`);
  fs.writeFileSync(file, text.replace(from, to));
  return root;
}
const css = (root, rule) => { fs.appendFileSync(path.join(root, 'css/site.css'), '\n' + rule + '\n'); return root; };
const article = (root, page, html) => edit(root, page, '<article class="prose">', '<article class="prose">' + html);

async function sweep(root, cases, spoil) {
  const server = createSite({ root, csp: workerPolicy(), spoil, log: true });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const list = path.join(TMP, `cases-${ran.size}.txt`);
  fs.writeFileSync(list, cases.map(c => c.join('\t')).join('\n') + '\n');
  const run = await new Promise(resolve => {
    const env = { ...process.env, SITE_URL: `http://127.0.0.1:${server.address().port}`, SITE_ROOT: root,
      SWEEP_CASES: list, REVIEW_OUT: path.join(TMP, 'out-' + ran.size) };
    // spawnSync would block the server this process hosts; run the sweep async.
    import('node:child_process').then(({ spawn }) => {
      const child = spawn(process.execPath, [path.join(HERE, 'verify.mjs'), '--sweep'], { env });
      let out = '';
      child.stdout.on('data', d => { out += d; });
      child.stderr.on('data', d => { out += d; });
      child.on('close', code => resolve({ code, lines: out.trim().split('\n') }));
    });
  });
  server.close();
  return run;
}

async function control(name, want, because, root, cases, spoil = null) {
  const ident = name.split(' ').slice(0, 2).join(' ');
  if (ran.has(ident)) throw new Error(`two controls are called ${ident}`);
  const { code, lines } = await sweep(root, cases, spoil);
  const said = because ? lines.find(l => new RegExp(because).test(l)) : null;
  const ok = want === 'pass' ? code === 0 : code !== 0 && !!said;
  ran.set(ident, [want, because ?? '']);
  tally[ok ? 'wanted' : 'wrong']++;
  if (ok) tally[want === 'fail' ? 'failing' : 'passing']++;
  console.log(`${name}: wants ${want}, exit ${code} [${ok ? 'as wanted' : 'WRONG'}]`);
  for (const line of [said, lines.at(-1)].filter(Boolean)) console.log('     ', line.slice(0, 170));
  if (want === 'pass' && !ok) for (const line of lines.slice(-4)) console.log('       ', line.slice(0, 170));
  if (want === 'fail' && code !== 0 && !said) {
    console.log(`      it failed, and not for the reason written: no line matches ${JSON.stringify(because)}`);
    for (const line of lines.filter(l => /FAIL/.test(l)).slice(0, 4)) console.log('       ', line.slice(0, 170));
  }
}

const G = ['guide', '/docs/cli/', '1440x900'];
const PKG = ['guide', '/docs/packages/', '390x844'];
const SPEC = ['spec', '/docs/spec/', '1440x900'];
const CASE = ['case', '/use-cases/openmicrokbd/', '1440x900'];
const DEEP = ['not-found', '/docs/nope/nothing', '390x844'];
const SHALLOW = ['not-found', '/nope', '390x844'];
const CLI = 'docs/cli/index.html';
const PROBE = "const s = document['create'+'Element']('link'); s.rel = 'stylesheet'; s.href = ['/c','ss/st','yle.c','ss'].join(''); document.head.append(s);";

await control('sweep base the tree as it is: a guide, the spec, the 404 at both depths', 'pass', null,
  tree(), [G, SPEC, DEEP, SHALLOW]);

// H9: the preview answers as the Worker does.
await control('served c1 a preview that answers /nope 200', 'fail', String.raw`FAIL served /nope: answered 200, the Worker answers 404`,
  tree(), [G], (req, reply) => { if (req.url === '/nope') reply.status = 200; });
await control('served c2 a preview that answers /docs/cli 200 without the redirect', 'fail',
  String.raw`FAIL served /docs/cli: answered 200, the Worker answers 307`, tree(), [G], (req, reply) => {
    if (req.url === '/docs/cli') Object.assign(reply, { status: 200, location: null, type: 'text/html; charset=utf-8', body: fs.readFileSync(path.join(DIST, CLI)) });
  });
await control('served c3 a preview that omits the policy', 'fail',
  String.raw`content-security-policy is null, not site/src/worker\.ts's`, tree(), [G], (req, reply) => { reply.headers['content-security-policy'] = null; });

// E1: each case is the page it says.
await control("E1 c1 a page served with another's h1", 'fail',
  String.raw`FAIL E1 the h1 is "Editor support", not docs/cli/index\.html's pinned title`,
  edit(tree(), CLI, '<h1 class="t-title">CLI reference</h1>', '<h1 class="t-title">Editor support</h1>'), [G]);

// E2: three sheets, nothing else, no request for an old sheet.
await control('E2 c1 a style attribute added to a served page', 'fail', 'FAIL E2 an element has a style attribute',
  article(tree(), CLI, '<p style="color:red">x</p>'), [G]);
await control('E2 c2 a fourth link', 'fail', String.raw`FAIL E2 the stylesheets are .*/css/extra\.css`,
  (r => { fs.writeFileSync(path.join(r, 'css/extra.css'), 'p {}\n'); return edit(r, CLI, '</head>', '<link rel="stylesheet" href="/css/extra.css" /></head>'); })(tree()), [G]);
await control('E2 c3 an inline <style>: the policy blocks it and the event is counted', 'fail', 'FAIL E2 securitypolicyviolation: style-src',
  edit(tree(), CLI, '</head>', '<style>p { color: red; }</style></head>'), [G]);
await control("E2 c4 a script that builds style.css's address when the page loads", 'fail', String.raw`FAIL E2 requested /css/style\.css \(answered (200|404)\)`,
  (r => { fs.writeFileSync(path.join(r, 'js/probe.js'), PROBE); return edit(r, CLI, '</head>', '<script src="/js/probe.js" defer></script></head>'); })(tree()), [G]);

// The review's probe (2026-12-10): a heading link that opens a popup at the
// old sheet's address, built so no file names it. The popup's requests are
// the sweep's to see too: it must fail on that request, in the popup.
let popupHits = 0;
const POPUP = "document.addEventListener('click', e => { if (e.target.closest('nav.aside a[href^=\"#\"]')) "
  + "window.open(['/c','ss/st','yle.c','ss'].join(''), 'reviewPopup'); });";
await control('E2 c5 a heading click that opens a popup at style.css', 'fail',
  String.raw`FAIL E2 requested /css/style\.css \(answered (200|404)\) in a popup`,
  (r => { fs.writeFileSync(path.join(r, 'js/probe.js'), POPUP); return edit(r, CLI, '</head>', '<script src="/js/probe.js" defer></script></head>'); })(tree()), [G],
  req => { if (req.url === '/css/style.css') popupHits++; });
console.log(`      the preview answered /css/style.css ${popupHits} times during E2 c5`);

// The final gate's probe (2026-12-10): a request made while the page
// unloads. A keepalive fetch on pagehide reaches the server and no browser-
// side log; the sweep counts at the server, so it must fail on it.
let unloadHits = 0, swHits = 0;
const UNLOAD = "addEventListener('pagehide', () => { fetch(['/c','ss/st','yle.c','ss'].join(''), { keepalive: true }); });";
await control('E2 c6 a keepalive fetch of style.css when the page unloads', 'fail',
  String.raw`FAIL E2 requested /css/style\.css \(answered (200|404)\)`,
  (r => { fs.writeFileSync(path.join(r, 'js/probe.js'), UNLOAD); return edit(r, CLI, '</head>', '<script src="/js/probe.js" defer></script></head>'); })(tree()), [G],
  req => { if (req.url === '/css/style.css') unloadHits++; });
console.log(`      the preview answered /css/style.css ${unloadHits} times during E2 c6`);

// The worker is at the root (/sw.js): a worker controls only its own
// directory and below, so one at /js/ would never answer for /docs/cli/.
// The final gate's last probe (2026-12-10): a request the browser answers
// itself. A service worker answers style.css's address from inside the
// browser; the server never sees it, the browser does. The case fails on it.
const SW = "self.addEventListener('install', () => self.skipWaiting());\n"
  + "self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));\n"
  + "self.addEventListener('fetch', e => { if (new URL(e.request.url).pathname === ['/c','ss/st','yle.c','ss'].join('')) "
  + "e.respondWith(new Response('', { headers: { 'content-type': 'text/css' } })); });\n";
const SW_PAGE = "const ask = () => fetch(['/c','ss/st','yle.c','ss'].join(''));\n"
  + "if (navigator.serviceWorker.controller) ask();\n"
  + "else { navigator.serviceWorker.addEventListener('controllerchange', ask, { once: true }); navigator.serviceWorker.register('/sw.js'); }\n";
await control('E2 c8 a service worker answers style.css itself; the server never sees it', 'fail',
  String.raw`FAIL E2 requested /css/style\.css \(answered in the browser`,
  (r => { fs.writeFileSync(path.join(r, 'sw.js'), SW); fs.writeFileSync(path.join(r, 'js/probe.js'), SW_PAGE);
    return edit(r, CLI, '</head>', '<script src="/js/probe.js" defer></script></head>'); })(tree()), [G],
  req => { if (req.url === '/css/style.css') swHits++; });
console.log(`      the preview answered /css/style.css ${swHits} times during E2 c8`);

// A popup whose answer is slower than the sweep waits: it is closed while its
// request is in flight. The case is otherwise clean; the sweep must finish
// its report (its closing line) and pass.
const SLOW = "document.addEventListener('click', e => { if (e.target.closest('nav.aside a[href^=\"#\"]')) "
  + "window.open('/docs/?slow=1', 'slowPopup'); });";
await control('E2 c7 a slow popup closed while its request is in flight: the sweep finishes its report', 'pass', null,
  (r => { fs.writeFileSync(path.join(r, 'js/probe.js'), SLOW); return edit(r, CLI, '</head>', '<script src="/js/probe.js" defer></script></head>'); })(tree()), [G],
  async req => { if (req.url.includes('slow=1')) await new Promise(r => setTimeout(r, 8000)); });

// E3: nothing sideways.
const WORD = '<p><span class="mono">' + 'W'.repeat(240) + '</span></p>';
await control('E3 c1 a 2,000 px unbroken word in a paragraph, with prose word-breaking removed', 'fail', 'FAIL E3 .*past the viewport',
  css(article(tree(), CLI, WORD), '.prose { overflow-wrap: normal; }'), [G]);
await control('E3 c2 the same word under site.css as it is: it breaks', 'pass', null, article(tree(), CLI, WORD), [G]);

// E4: code to the end of its line.
await control('E4 c1 a scrolling pre without tabindex', 'fail', 'FAIL E4 a pre scrolls .* is not a named keyboard stop',
  (r => { const f = path.join(r, 'docs/packages/index.html'); fs.writeFileSync(f, fs.readFileSync(f, 'utf8').replaceAll(' tabindex="0"', '')); return r; })(tree()), [PKG]);
await control('E4 c2 a pre given overflow: hidden', 'fail', String.raw`FAIL E4 a pre does not fit and cannot be scrolled \(overflow-x: hidden\)`,
  css(tree(), '.code pre { overflow: hidden; }'), [PKG]);
await control('E4 c4 a docs page whose scrollbars have no visible thumb', 'fail', 'FAIL E4 a pre scrolls .* px and its scrollbar does not show',
  css(tree(), '.page .code pre::-webkit-scrollbar-thumb { background: transparent; }'), [PKG]);

// E6: content lists keep their shape; navigation has no markers.
const NESTED = '<ul><li>outer<ul><li>inner</li></ul></li><li>two<ol><li>first</li></ol></li></ul><ol><li>one</li></ol>';
await control('E6 c1 a nested list injected into an article', 'pass', null, article(tree(), CLI, NESTED), [G]);
await control('E6 c2 the same with the nested indent removed', 'fail', "FAIL E6 a list inside an item starts .* wants one indent step",
  css(article(tree(), CLI, NESTED), '.prose li > ul, .prose li > ol { padding-left: 0; }'), [G]);
await control('E6 c3 the sidebar given bullets', 'fail', 'FAIL E6 a navigation item has a marker',
  css(tree(), '.aside li { list-style: disc; }'), [G]);

// E8: the sidebar is where the reader left it.
await control('E8 c1 a sidebar taller than the viewport with no scroll of its own', 'fail', 'FAIL E8 .* sidebar links cannot be brought into the viewport',
  css(tree(), '.aside { max-height: none; overflow: visible; }'), [SPEC]);
await control('E8 c2 aria-current removed', 'fail', String.raw`FAIL E8 the current page's link is not marked aria-current="true"`,
  edit(tree(), CLI, '<a href="/docs/cli/" aria-current="true">', '<a href="/docs/cli/">'), [G]);

// E10: the article is no wider than the measure.
await control('E10 c1 the article let out to its grid columns', 'fail', 'FAIL E10 the article is .* wider than --measure',
  css(tree(), '.page:not(.page--post) > .prose { max-width: none; }'), [G]);

// The case study has the post's layout: column 1, and figures clear of the facts.
await control('E4 c3 a code figure on the case study let out into the facts', 'fail', 'FAIL E4 a code figure ends at .* past what site.css allows',
  css(tree(), '.page--post > .prose > .code { width: 1100px; max-width: none; }'), [CASE]);
await control('E10 c2 the case study put back at column 4', 'fail', "FAIL E10 a post's article starts at .* and its title at",
  css(tree(), '.page--post > .prose { grid-column: 4 / span 6; }'), [CASE]);
await control('E10 c3 the case study as it is', 'pass', null, tree(), [CASE]);

// E9: the 404 where it is served.
const relative = () => edit(tree(), '404.html', 'Try <a href="/docs/">', 'Try <a href="docs/">');
await control('E9 c1 one href in the 404 made relative: the deep case', 'fail',
  String.raw`FAIL E9 the sentence's links resolve to \["/docs/nope/docs/"`, relative(), [DEEP]);
await control('E9 c2 the same page: the shallow case', 'pass', null, relative(), [SHALLOW]);

fs.rmSync(TMP, { recursive: true, force: true });
const lines = [...ran].sort(([a], [b]) => a < b ? -1 : 1).map(([id, [want, because]]) => `${id}\t${want}\t${because}\n`).join('');
if (process.argv.includes('--write')) fs.writeFileSync(MANIFEST, lines);
const kept = fs.existsSync(MANIFEST) ? fs.readFileSync(MANIFEST, 'utf8') : '';
if (kept !== lines) {
  const have = new Set(lines.split('\n')), want = new Set(kept.split('\n'));
  for (const l of [...want].filter(l => l && !have.has(l))) console.log(`FAIL in sweep-controls.txt and not run as written: ${l.split('\t')[0]}`);
  for (const l of [...have].filter(l => l && !want.has(l))) console.log(`FAIL run and not in sweep-controls.txt as written: ${l.split('\t')[0]}`);
}
console.log(`sweep controls: ${tally.wanted} as wanted, ${tally.wrong} wrong; ${tally.failing} shown failing for the reason written, `
  + `${tally.passing} shown passing; manifest sha256 ${createHash('sha256').update(lines).digest('hex').slice(0, 16)}`);
process.exit(tally.wrong || kept !== lines ? 1 : 0);
