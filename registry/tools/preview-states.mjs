// DEV PREVIEW ONLY: the sweep's 58 states, looked at by hand.
//
// What this is. `node registry/tools/preview.mjs --states` loads this file, and
// the preview then (1) lists every state of tools/sweep.mjs at /states, each a
// link, and (2) shows a state when a page is opened with `?state=<its name>`:
// the page's /api/ requests are answered as the sweep answers them, and the
// interaction the sweep makes to reach the state is replayed in the page.
//
// What this is not. It is not part of the build, it is not shipped, and it is
// never evidence for a row of DESIGN-CHECKLIST.md: the rows read the sweep
// (`verify.mjs --sweep`), which drives its own browser and injects nothing.
// A page opened here carries one script the product does not have
// (/__preview/client.js), so nothing measured here is a measurement of the
// product. Without `--states` the preview serves exactly what it served
// before, and that is what the sweep and the harness are run against.
//
// One source. The states, their answers and their interactions are read from
// sweep.mjs (`STATES`, `answers`, `HOLD`), whose fixtures are
// test/fixtures/sweep.ts. Nothing is restated here: a state changed there is
// changed here.
//
// `node registry/tools/preview-states.mjs --check [URL]` opens every state in
// a headless browser and reads the state's own "Known by" facts off the page.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as fx from '../test/fixtures/sweep.ts';
import { STATES, HOLD, TEXT, TYPED, answers, inPage } from './sweep.mjs';

/// A request that is never answered: the state is the waiting.
export const HELD = Symbol('held open');
const HEADER = 'x-preview-state';

/// The address that shows a state: the state's own URL, and its name.
export const link = id => `${STATES[id].url}${STATES[id].url.includes('?') ? '&' : '?'}state=${id}`;

// ---- the interaction that reaches a state, written down ----------------------
// A state's `reach` is written against a Playwright page. It is run here once
// against a page that only writes down what it is asked to do, and the list is
// replayed in the reader's browser. Only what the sweep's states use is known;
// anything else stops the server at start, so a state cannot silently be shown
// without its interaction.
function recorded(id) {
  const steps = [], spec = STATES[id];
  const refuse = (what, known) => new Proxy(known, { get: (target, name) => { if (name in target || typeof name === 'symbol' || name === 'then') return target[name]; throw new Error(`preview-states: ${id} uses ${what}.${String(name)}, which the preview cannot replay`); } });
  const text = hasText => hasText instanceof RegExp ? { source: hasText.source, flags: hasText.flags } : hasText ?? null;
  const locator = chain => refuse('locator', {
    locator: (selector, options = {}) => locator([...chain, { selector, hasText: text(options.hasText) }]),
    first: () => locator(chain),
    click: async () => { steps.push({ do: 'click', chain }); },
  });
  const page = refuse('page', {
    fill: async (selector, value) => { steps.push({ do: 'fill', selector, value }); },
    press: async (selector, key) => { steps.push({ do: 'press', selector, key }); },
    locator: (selector, options = {}) => locator([{ selector, hasText: text(options.hasText) }]),
  });
  return spec.reach ? Promise.resolve(spec.reach(refuse('t', { page }))).then(() => steps) : Promise.resolve(steps);
}
const REACH = Object.fromEntries(await Promise.all(Object.keys(STATES).map(async id => [id, await recorded(id)])));

// ---- what runs in the reader's page -------------------------------------------
// Served as /__preview/client.js and loaded before the application. On arrival
// (`?state=` in the address) it takes the parameter out again, so that the
// application sees the URL the sweep opens; marks this tab's /api/ requests
// with the state's name; and replays the state's interaction. The tab stays in
// the state until /states is opened: a reload keeps the answers and does not
// repeat the interaction.
function client(REACH, HEADER) {
  const KEY = 'cohdl-preview-state';
  if (location.pathname === '/states') { sessionStorage.removeItem(KEY); return; }
  const found = location.search.match(/[?&]state=([^&]*)/);
  if (found) {
    const rest = location.search.replace(/([?&])state=[^&]*(&?)/, (all, lead, more) => more ? lead : '');
    history.replaceState(history.state, '', location.pathname + rest + location.hash);
    if (found[1]) sessionStorage.setItem(KEY, decodeURIComponent(found[1])); else sessionStorage.removeItem(KEY);
  }
  const state = sessionStorage.getItem(KEY);
  if (!state) return;
  const real = window.fetch;
  window.fetch = (input, init) => {
    const url = new URL(typeof input === 'string' || input instanceof URL ? input : input.url, location.href);
    if (url.origin !== location.origin || !url.pathname.startsWith('/api/')) return real(input, init);
    const headers = new Headers(init?.headers ?? (input instanceof Request ? input.headers : undefined));
    headers.set(HEADER, state);
    return real(input, { ...init, headers });
  };
  const status = window.__previewState = { state, steps: found ? REACH[state] ?? [] : [], done: 0, finished: false, error: REACH[state] ? null : 'the sweep has no state of this name' };
  const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
  const shown = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const says = e => (e.textContent ?? '').replace(/\s+/g, ' ').trim();
  const within = chain => chain.reduce((scopes, { selector, hasText }) => scopes.flatMap(scope => [...scope.querySelectorAll(selector)])
    .filter(e => !hasText || (hasText.source ? new RegExp(hasText.source, hasText.flags).test(e.textContent ?? '') : says(e).toLowerCase().includes(hasText.toLowerCase()))), [document]);
  const awaited = async (what, find) => { for (let tries = 0; tries < 300; tries++) { const e = find(); if (e) return e; await sleep(50); } throw new Error(`nothing to ${what}`); };
  const act = {
    fill: async ({ selector, value }) => {
      const field = await awaited(`fill at ${selector}`, () => [...document.querySelectorAll(selector)].find(e => shown(e) && !e.disabled));
      field.focus();
      Object.getOwnPropertyDescriptor(field instanceof HTMLTextAreaElement ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype, 'value').set.call(field, value);
      field.dispatchEvent(new Event('input', { bubbles: true }));
      field.dispatchEvent(new Event('change', { bubbles: true }));
    },
    // A key pressed by a script does what a handler makes of it and no more,
    // so Enter in a field also does what the browser would do: submit the
    // form by its submit button, once that button can be pressed.
    press: async ({ selector, key }) => {
      const field = await awaited(`press ${key} at ${selector}`, () => [...document.querySelectorAll(selector)].find(shown));
      field.focus();
      const went = field.dispatchEvent(new KeyboardEvent('keydown', { key, bubbles: true, cancelable: true }));
      if (went && key === 'Enter' && field.form) {
        const submit = field.form.querySelector('button[type="submit"], button:not([type]), input[type="submit"]');
        if (submit) await awaited('submit the form with', () => submit.disabled ? null : submit);
        field.form.requestSubmit(submit ?? undefined);
      }
      field.dispatchEvent(new KeyboardEvent('keyup', { key, bubbles: true }));
    },
    click: async ({ chain }) => {
      const target = await awaited(`click at ${chain.map(part => part.selector).join(' ')}`, () => within(chain).find(e => shown(e) && !e.disabled));
      target.focus();
      target.click();
    },
  };
  const replay = async () => {
    try { for (const step of status.steps) { await act[step.do](step); status.done++; await sleep(60); } }
    catch (error) { status.error = `step ${status.done + 1} of ${status.steps.length}: ${error.message}`; console.error(`preview state ${state}: ${status.error}`); }
    status.finished = true;
  };
  if (document.readyState === 'loading') addEventListener('DOMContentLoaded', replay); else replay();
}
const CLIENT = `(${client.toString()})(${JSON.stringify(REACH)}, ${JSON.stringify(HEADER)});\n`;

// ---- the list -------------------------------------------------------------------
const escape = text => String(text).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const answered = spec => {
  if (spec.regression) return ['the preview’s own captured answers'];
  return Object.entries(answers(spec)).map(([key, answer]) => `${key}: ${answer === HOLD ? 'never answered' : typeof answer === 'function' ? 'by what is asked' : answer.status}`);
};
const told = step => step.do === 'fill' ? `fill ${step.selector}` : step.do === 'press' ? `${step.key} in ${step.selector}`
  : `click ${step.chain.map(part => part.selector + (part.hasText ? ` “${(part.hasText.source ?? part.hasText).replace(/^\^\\s\*|\\s\*\$$/g, '').replace(/\\(.)/g, '$1')}”` : '')).join(' › ')}`;
function list(sheet) {
  const groups = new Map();
  for (const [id, spec] of Object.entries(STATES)) groups.set(spec.route, [...(groups.get(spec.route) ?? []), id]);
  const held = Object.entries(STATES).filter(([, spec]) => !spec.regression && Object.values(answers(spec)).includes(HOLD)).length;
  const table = ids => `<table class="tbl tbl--data tbl--read"><thead><tr><th scope="col">State</th><th scope="col">Opens</th><th scope="col">Answered with</th><th scope="col">Then, in the page</th></tr></thead><tbody>${ids.map(id => `<tr>
<th scope="row"><a href="${escape(link(id))}">${escape(id)}</a></th>
<td data-label="Opens"><span class="mono">${escape(STATES[id].url)}</span></td>
<td data-label="Answered with">${answered(STATES[id]).map(escape).join('<br>')}</td>
<td data-label="Then, in the page">${REACH[id].map(told).map(escape).join('<br>')}</td>
</tr>`).join('')}</tbody></table>`;
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex">
<title>States — CoHDL registry, dev preview</title>
<link rel="stylesheet" href="${escape(sheet)}">
<script src="/__preview/client.js"></script>
</head>
<body>
<main>
<div class="wrap page">
<h1>States</h1>
<p class="page__lead">A dev preview, not the product and not evidence: the ${Object.keys(STATES).length} states the sweep measures, each answered from the sweep’s own fixtures.</p>
<div class="sections" style="margin-top: var(--space-block)">
<section class="flow">
<p>A link opens the state’s page and takes <span class="mono">?state=</span> out of the address again, so the page is at the URL the sweep opens. The tab then stays in that state: its requests to <span class="mono">/api/</span> are answered as listed, and a reload keeps them but does not repeat the interaction. Opening this list ends it.</p>
<p>${held} states wait on a request that is never answered. Each holds one connection for as long as its tab is open, and a browser allows six to one host: close such a tab when you have seen it.</p>
<p>Nothing is stored and nothing leaves this machine. A form that is submitted is answered by a fixture.</p>
</section>
${[...groups].map(([route, ids]) => `<section class="flow"><h2 class="t-sub">${escape(route)} <span class="chip">${ids.length}</span></h2>${table(ids)}</section>`).join('\n')}
</div>
</div>
</main>
</body>
</html>
`;
}

// ---- what the preview server asks ----------------------------------------------
const text = (body, type) => new Response(body, { headers: { 'Content-Type': type, 'Cache-Control': 'no-store' } });
const hits = new Map();
const sent = request => new Promise(done => { const chunks = []; request.on('data', chunk => chunks.push(chunk)); request.on('end', () => { try { done(JSON.parse(Buffer.concat(chunks).toString('utf8'))); } catch { done(null); } }); });

/// The built document, with the one script of this preview ahead of the
/// application's own.
export async function document(response) {
  const html = await response.text();
  if (!html.includes('<head>')) throw new Error('preview-states: the built document has no <head> to load the client from');
  return text(html.replace('<head>', '<head>\n    <script src="/__preview/client.js"></script>'), 'text/html');
}

/// A response for what this preview adds, `HELD` for a request a state leaves
/// open, or null for a request that is the plain preview's to answer.
export async function respond(request, url, client) {
  if (request.method === 'GET' && url.pathname === '/states') {
    const sheet = fs.readFileSync(path.join(client, 'index.html'), 'utf8').match(/href="(\/assets\/[^"]+\.css)"/)?.[1];
    if (!sheet) throw new Error('preview-states: the built document names no stylesheet; run `npm run build` first');
    return text(list(sheet), 'text/html');
  }
  if (request.method === 'GET' && url.pathname === '/__preview/client.js') return text(CLIENT, 'text/javascript');
  const id = decodeURIComponent(request.headers[HEADER] ?? ''), spec = STATES[id];
  if (!spec || !url.pathname.startsWith('/api/')) return null;
  const api = answers(spec), key = `${request.method} ${url.pathname}`;
  if (!(key in api)) {
    // A request the state does not make. The sweep fails a case that sends
    // one; here a reader has walked on from the state, and a GET is the plain
    // preview's to answer. Anything else is refused: nothing is written.
    return request.method === 'GET' ? null : new Response(JSON.stringify({ error: `preview: the state ${id} has no fixture for ${key}` }), { status: 404, headers: { 'Content-Type': 'application/json' } });
  }
  hits.set(`${id} ${key}`, (hits.get(`${id} ${key}`) ?? 0) + 1);
  const seen = { method: request.method, pathname: url.pathname, search: url.searchParams, body: request.method === 'GET' ? null : await sent(request) };
  const answer = typeof api[key] === 'function' ? api[key](seen, hits.get(`${id} ${key}`)) : api[key];
  if (answer === HOLD) return HELD;
  return new Response(JSON.stringify(answer.body), { status: answer.status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
}

// ---- --check: every state, opened and read ---------------------------------------
// Each state is opened by its link in a fresh page with nothing intercepted,
// and the state's own "Known by" facts (the sweep's `known`) are read off the
// page. A state is shown when every fact holds, the address no longer carries
// `?state=`, and the interaction replayed to its end.
async function check(site) {
  const { createRequire } = await import('node:module');
  const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT_MODULE || 'playwright-core');
  const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--disable-gpu'] });
  const F = JSON.parse(JSON.stringify(fx)), X = { ...TEXT, ...TYPED };
  let shownCount = 0;
  const missing = [];
  for (const [id, spec] of Object.entries(STATES)) {
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce' });
    await context.addInitScript(inPage);
    const page = await context.newPage();
    let wrong = ['never read'], seen = {};
    try {
      await page.goto(site + link(id), { waitUntil: 'domcontentloaded' });
      for (const deadline = Date.now() + 20000; ;) {
        wrong = await page.evaluate(([source, F, X, loading]) => {
          const facts = Object.entries((0, eval)(source)(F, X)).filter(([, holds]) => !holds).map(([fact]) => fact);
          const status = window.__previewState;
          if (!status || !status.finished) facts.push('the interaction has not finished');
          else if (status.error) facts.push(`the interaction stopped: ${status.error}`);
          if (/[?&]state=/.test(location.search)) facts.push('?state= is still in the address');
          if (loading !== null && S.loading()?.text !== loading) facts.push(`the live region reads "${loading}"`);
          return facts;
        }, [`(${spec.known.toString()})`, F, X, spec.loading ?? null]).catch(error => [`threw: ${error.message.split('\n')[0]}`]);
        if (!wrong.length || Date.now() > deadline) break;
        await page.waitForTimeout(100);
      }
      seen = await page.evaluate(() => ({ at: location.pathname + location.search, title: document.title, h1: [...document.querySelectorAll('h1')].map(e => e.textContent.trim()).join(' / '), steps: window.__previewState?.done ?? 0 }));
    } catch (error) { wrong = [`the page did not open: ${error.message.split('\n')[0]}`]; }
    await context.close();
    if (wrong.length) missing.push(id); else shownCount++;
    console.log(`${wrong.length ? 'NOT SHOWN' : 'shown'}\t${id}\t${seen.at ?? ''}\th1 "${seen.h1 ?? ''}"\t${seen.steps ?? 0} of ${REACH[id].length} steps`);
    for (const fact of wrong) console.log(`    does not hold: ${fact}`);
  }
  await browser.close();
  console.log(`states shown: ${shownCount} of ${Object.keys(STATES).length}${missing.length ? `; not shown: ${missing.join(', ')}` : ''}`);
  process.exit(missing.length ? 1 : 0);
}
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  if (process.argv[2] !== '--check') { console.error('usage: node registry/tools/preview-states.mjs --check [URL of a preview started with --states]'); process.exit(2); }
  await check(process.argv[3] ?? `http://127.0.0.1:${process.env.REGISTRY_PREVIEW_PORT ?? 15322}`);
}
