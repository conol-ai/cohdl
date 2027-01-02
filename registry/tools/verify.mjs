// Real built registry, frozen fourteen-page reference and real published
// passive document (a byte-preserved public snapshot, never synthetic rows).
import { createRequire } from 'node:module';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const ROOT = fileURLToPath(new URL('../../', import.meta.url));
const INDEPENDENT = process.argv.includes('--independent');
const SWEEP = process.argv.includes('--sweep');
const require = createRequire(import.meta.url);
const SITE = process.env.REGISTRY_URL || 'http://127.0.0.1:15320';
const PROTO = process.env.REGISTRY_PROTOTYPE_URL || 'http://127.0.0.1:15310/design/prototypes/registry';
const OUT = process.env.REVIEW_OUT || '/tmp/cohdl-registry-review';
const PROTOTYPE_SHA256 = 'f160bc8e63d45c9e23f2d21d973234fed788d08cdb981d3549ee3abb6c2f28ff';
const DECLARED_TOTAL = INDEPENDENT ? 3 : 1109;
const routes = {
  'footprint-nobody': '/package/misc?version=0.2.0&view=api&item=misc%3A%3AFP_TEST_POINT_ROUND_1MM',
  'footprint-pending': '/package/@contrib/imu?version=0.2.4&view=api&item=contrib_imu%3A%3ALGA14P50_300X250X86N',
  'footprint-viewer-error': '/package/@contrib/rtc?view=api&item=contrib_rtc%3A%3ASOP8P65X490X110N&body=1',
  footprint: '/package/@contrib/rtc?view=api&item=contrib_rtc%3A%3ASOP8P65X490X110N',
  'home-recent': '/?order=published', home: '/',
  'package-error': '/package/@contrib/rtc?view=api',
  'package-loading': '/package/@contrib/rtc?view=api',
  'package-passive': '/package/passive?version=1.3.4&view=api', package: '/package/@contrib/rtc',
  'search-empty': '/packages?q=pcf85163', 'search-error': '/packages?q=0402', 'search-loading': '/packages?q=0402', search: '/packages?q=0402',
};
const widths = [[1440, 900], [1024, 768], [390, 844]], blocks = [], results = [];
let browser, pinned = false, checks = 0, failures = 0, blocksRun = 0, coverage = false, focusStops = 0;
function check(ok, name, detail) {
  checks++; if (!ok) {
    failures++;
    console.log('FAIL', name, JSON.stringify(detail ?? ''));
  }
}
function block(name, total, run) { blocks.push({ name, total, run }); }
// When a latency line was taken, and what the machine was carrying at that
// moment. A degraded run has to stay legible, not just red.
const machine = () => `${new Date().toISOString()} load ${os.loadavg().map(v => v.toFixed(1)).join('/')}`;
async function runBlock(b) {
  const before = checks; blocksRun++; console.log('CHECK', b.name, new Date().toISOString()); try {
    await b.run();
  }
    catch (e) {
      check(false, b.name + ' threw', e.message);
    }
    finally {
    if (checks - before !== b.total) {
      coverage = true;
      console.log('COVERAGE', b.name, `${checks - before}/${b.total}`);
    }
  }
}
const box = e => {
  if (!e)
    return null; const r = e.getBoundingClientRect(); return { x: r.x, y: r.y, width: r.width, height: r.height };
};
const sameBox = (a, b) => !!a && !!b && ['x', 'y', 'width', 'height'].every(k => Math.abs(a[k] - b[k]) < .1);
async function ready(page, url) {
  const r = await page.goto(url, { waitUntil: "domcontentloaded" }); if (!r?.ok())
    throw new Error(`page ${url} HTTP ${r?.status()}`); await page.waitForSelector('main h1'); await page.evaluate(() => document.fonts.ready);
}
async function frame(page) {
  return page.evaluate(() => {
    const b = e => {
      if (!e)
        return null; const r = e.getBoundingClientRect(); return { x: r.x, y: r.y, width: r.width, height: r.height };
    }; const h = document.querySelector('h1'); return { h1: b(h), main: b(document.querySelector('main .wrap')), bar: b(document.querySelector('.bar')), font: h && { size: getComputedStyle(h).fontSize, line: getComputedStyle(h).lineHeight }, width: document.documentElement.scrollWidth, heading: h?.textContent };
  });
}
block('frozen registry reference pin', 1, async () => {
  const h = createHash('sha256'); for (const name of Object.keys(routes).sort((a, b) => (a + '.html') < (b + '.html') ? -1 : 1)) {
    h.update(name + '.html\0');
    if (INDEPENDENT) h.update(fs.readFileSync(path.join(ROOT, 'design/prototypes/registry', name + '.html')));
    else {
      const r = await fetch(`${PROTO}/${name}.html`);
      if (!r.ok) throw new Error(`${name} HTTP ${r.status}`);
      h.update(Buffer.from(await r.arrayBuffer()));
    }
  } const actual = h.digest('hex'); console.log('PROTOTYPE_SHA256', actual, 'expected', PROTOTYPE_SHA256); pinned = actual === PROTOTYPE_SHA256; check(pinned, 'fourteen frozen registry prototypes', actual);
});
for (const [w, h] of widths)
  for (const motion of ['no-preference', 'reduce'])
    for (const [name, route] of Object.entries(routes))
      block(`${name} ${w} ${motion}`, name === "footprint-viewer-error" ? 11 : 10, async () => {
        if (!pinned)
          throw new Error('unpinned prototype');
        const context = await browser.newContext({ viewport: { width: w, height: h }, reducedMotion: motion });
        const releaseRequests = [];
        const hold = async route => { await new Promise(resolve => releaseRequests.push(resolve)); await route.abort().catch(() => {}); };
        try {
          const page = await context.newPage(), proto = await context.newPage();
          const errors = [], requests = [];
          page.on('request', r => requests.push(r.url()));
          page.on('pageerror', e => errors.push(e.message));
          if (name === 'search-error')
            await page.route(url => url.pathname === '/search', r => r.fulfill({ status: 503, contentType: 'application/json', body: JSON.stringify({ error: 'registry unreachable' }) }));
          if (name === 'search-loading')
            await page.route(url => url.pathname === '/search', hold);
          if (name === 'footprint-viewer-error')
            await page.route('**/api/model-mesh?**', r => r.fulfill({ status: 503, contentType: 'application/json', body: JSON.stringify({ error: 'mesh did not arrive' }) }));
          if (name === 'package-error') {
            await page.route('**/api/apidocs?**', r => r.fulfill({ status: 400, contentType: 'application/json', body: JSON.stringify({ error: 'API document unavailable' }) }));
          }
          if (name === 'package-loading') {
            await page.route('**/api/apidocs?**', hold);
          }
          await ready(page, SITE + route);
          await ready(proto, `${PROTO}/${name}.html`);
          if (name === 'home' || name === 'home-recent')
            await page.waitForSelector('.idx__tbl');
          else if (name.startsWith('package'))
            await page.waitForSelector({ package: '.ov__main .code', 'package-passive': '[data-total="8977"]', 'package-error': '.error', 'package-loading': '.loading' }[name]);
          else if (name.startsWith('footprint'))
          {
            await page.waitForSelector('.fp__view', { state: 'attached' });
            await page.waitForFunction(() => !['', 'checking'].includes(document.querySelector('.fp__state .chip')?.textContent?.trim() ?? ''));
          }
          else if (!name.endsWith('loading'))
            await page.waitForSelector(name === 'search-error' ? '.error' : name === 'search-empty' ? '.empty' : '.results .list');
          if (name === 'footprint-viewer-error') {
            const hidden = await page.locator('.fp__view').isHidden();
            const landControl = await page.getByRole('button', { name: 'Land', exact: true }).count();
            check(hidden && landControl === 1, `${name} Body state hides the land and keeps its control`, { hidden, landControl });
          }
          if (name === 'search-loading') await page.getByRole('status').filter({ hasText: 'Searching 69 packages.' }).waitFor();
          await page.waitForTimeout(350);
          await proto.waitForTimeout(100);
          const a = await frame(page), b = await frame(proto);
          check(await page.locator('main').count() === 1 && errors.length === 0, `${name} page present without exceptions`, errors);
          check(await page.locator('h1').count() === 1, `${name} Y6 heading`);
          check(a.width === w, `${name} G4 no page overflow`, a.width);
          check(a.font?.size === b.font?.size && a.font?.line === b.font?.line, `${name} title type`, { built: a.font, prototype: b.font });
          check(a.main && b.main && Math.abs(a.main.x - b.main.x) < .1 && Math.abs(a.main.width - b.main.width) < .1 && sameBox(a.bar, b.bar), `${name} frame fidelity`, { built: a, prototype: b });
          check(sameBox(a.h1, b.h1), `${name} title box fidelity`, { built: a.h1, prototype: b.h1 });
          await page.locator('h1').evaluate(e => e.style.transform = 'translateX(0.2px)');
          const moved = await frame(page);
          check(!sameBox(moved.h1, b.h1), `${name} title 0.2px displacement control`, { injectedPx: .2, built: moved.h1, prototype: b.h1 });
          await page.locator('h1').evaluate(e => e.style.removeProperty('transform'));
          await page.keyboard.press('Tab');
          const focus = await page.evaluate(() => {
            const first = document.activeElement; let tested = 0; const bad = []; for (const el of document.querySelectorAll('a[href],button,input,select,textarea')) {
              if (!el.getClientRects().length || el.closest('[inert]') || el.disabled)
                continue;
              el.focus({ preventScroll: true });
              const s = getComputedStyle(el);
              tested++;
              if (s.outlineStyle === 'none' || parseFloat(s.outlineWidth) < 2)
                bad.push(el.outerHTML.slice(0, 120));
            } return { skip: first?.classList.contains('skip'), tested, bad };
          });
          focusStops += focus.tested;
          check(focus.skip && focus.tested > 0 && !focus.bad.length, `${name} K2/K3 focus`, focus);
          const drawingCount = await page.locator('.draw').count();
          let motionProof;
          if (drawingCount) {
            const restoreBody = name === 'footprint-viewer-error';
            if (restoreBody)
              await page.getByRole('button', { name: 'Land', exact: true }).click();
            await page.locator('.draw').first().scrollIntoViewIfNeeded();
            // Observe the lifecycle trigger before timing its stagger sequence.
            await page.waitForFunction(() => document.querySelector('.draw')?.classList.contains('is-drawn'));
            await page.waitForTimeout(motion === 'reduce' ? 10 : 3300);
            const finished = await page.locator('.draw').first().evaluate(e => { const strokes = [...e.querySelectorAll('.stroke')]; return strokes.length > 0 && strokes.every(p => getComputedStyle(p).strokeDashoffset === '0px'); });
            await page.evaluate(() => scrollTo(0, document.body.scrollHeight));
            await page.evaluate(() => scrollTo(0, 0));
            motionProof = { drawingCount, finished, once: await page.locator('.draw').first().evaluate(e => e.classList.contains('is-drawn')), motion };
            let invalidated = true;
            if (motion === 'no-preference') {
              invalidated = await page.locator('.draw').first().evaluate(e => { e.classList.remove('is-drawn'); const strokes = [...e.querySelectorAll('.stroke')]; const broken = strokes.length > 0 && strokes.some(p => getComputedStyle(p).strokeDashoffset !== '0px'); e.classList.add('is-drawn'); return broken; });
            }
            check(finished && (motion === 'reduce' || motionProof.once) && invalidated, `${name} M1/M3 finished once with reset control`, { ...motionProof, invalidated });
            if (motion === 'no-preference') await page.waitForTimeout(3300);
            if (restoreBody)
              await page.getByRole('button', { name: '3D body', exact: true }).click();
            if (restoreBody) await page.getByRole('alert').waitFor();
          }
          else {
            const active = await page.evaluate(() => document.getAnimations().filter(a => a.playState === 'running').length);
            check(active === 0, `${name} no decorative motion`, active);
          }
          await page.evaluate(() => scrollTo(0, 0));
          const content = await page.evaluate(() => {
            const tabs = document.querySelector('.pkgtabs'), desc = document.querySelector('.pkgdesc');
            const above = e => !!(tabs && e.compareDocumentPosition(tabs) & Node.DOCUMENT_POSITION_FOLLOWING);
            return { opens: tabs && desc && { drawn: document.querySelectorAll('main svg.land').length, heads: [...document.querySelectorAll('main h2')].filter(above).map(e => e.textContent), desc: desc.getBoundingClientRect().top, tabs: tabs.getBoundingClientRect().bottom }, dimensions: [...document.querySelectorAll('.dim .fig')].map(e => e.textContent), status: document.body.innerText };
          });
          const bodies = requests.filter(url => url.includes('/api/models'));
          if (name.startsWith('package'))
            check(content.opens && content.opens.drawn === 0 && content.opens.heads.length === 0 && content.opens.desc < content.opens.tabs && content.opens.tabs <= h && !bodies.length, `${name} K9 opens on its description and tabs, no lands block`, { ...content.opens, bodies });
          else if (name === 'footprint')
            check(['0.65', '4.35', '1.15', '0.45'].every(n => content.dimensions.includes(n)), `${name} K6 dimensions`, content.dimensions);
          else {
            const noViewer = !requests.some(url => /viewer3d-|model-mesh/.test(url));
            const specific = name === 'home' || name === 'home-recent' ? await page.locator('.idx__tbl tbody th[scope="row"]').count() === 69
              : name === 'search-empty' ? /Nothing matches pcf85163/.test(content.status) && await page.locator('a[href="/packages?q=pcf85063"]').count() === 1
              : name === 'search-error' ? content.status.includes('E1204') && await page.locator('[role="alert"]').count() === 1
              : name === 'search-loading' ? content.status.includes('Searching 69 packages.')
              : name === 'search' ? await page.locator('.results__packages .list li').count() === 8
              : name === 'footprint-nobody' ? content.status.includes('There is no body, and there never will be.')
              : name === 'footprint-pending' ? content.status.includes('body pending')
              : name === 'footprint-viewer-error' ? await page.locator('[role="alert"]').count() === 1 : false;
            check(specific && (name === 'footprint-viewer-error' || noViewer), `${name} exact state and lazy viewer contract`, { specific, noViewer, status: content.status.slice(0, 1000) });
          }
          await page.screenshot({ path: `${OUT}/${name}-${w}-${motion}.png` });
          await proto.screenshot({ path: `${OUT}/prototype-${name}-${w}-${motion}.png` });
          results.push({ name, w, motion, built: a, prototype: b, content, motionProof });
        }
        finally {
          releaseRequests.forEach(release => release());
          await context.close();
        }
      });
async function densitySnapshot(page) {
  return page.evaluate(() => {
    const table = document.querySelector('.virtual-table'), heads = [...table.querySelectorAll('thead th')].filter(e => getComputedStyle(e).display !== 'none');
    const rect = e => e?.getBoundingClientRect();
    const head = rect(heads[0]);
    const stuck = [...table.querySelectorAll('.group[data-stuck]')];
    const label = stuck[0]?.querySelector('th>span'), group = rect(stuck[0]?.querySelector('th')), l = rect(label), frame = rect(table);
    const data = [...table.querySelectorAll('.part-data')];
    const visible = data.filter(e => { const r = rect(e); return r.bottom > (innerWidth <= 752 ? 140 : (head?.bottom ?? 112) + 28) && r.top < innerHeight; });
    const ident = visible[0]?.querySelector('th'), id = rect(ident);
    const labels = data.every(row => [...row.querySelectorAll('td')].filter(e => getComputedStyle(e).display !== 'none').every(e => e.dataset.label && getComputedStyle(e, '::before').content.includes(e.dataset.label)));
    return { labels, total: Number(table.dataset.total), rows: table.querySelectorAll('tr').length, stuck: stuck.length, group: label?.textContent, head: head && { top: head.top, bottom: head.bottom, height: head.height }, groupTop: group?.top, hit: !!l && document.elementFromPoint(Math.max(frame.left, l.left) + 8, l.top + 10) === label, frozen: !!id && Math.abs(id.left - frame.left) < .1, visible: visible.map(e => e.dataset.name), heights: data.map(e => rect(e).height), small: innerWidth <= 752, scrollY, scrollTop: table.scrollTop, scrollLeft: table.scrollLeft, frameTop: frame.top, frameLeft: frame.left };
  });
}
function densityGood(m, expected) { return m.total === 8977 && m.rows <= 150 && m.visible.includes(expected) && (m.small ? m.stuck === 1 && m.hit && m.frozen && m.labels && Math.abs(m.groupTop - 112) < .1 && m.heights.every(h => h <= 147) : m.stuck === 1 && m.hit && m.frozen && Math.abs(m.groupTop - m.head.bottom) < .1 && m.head.top >= 70 && m.head.height === 28); }
// The published passive document, fetched once and shared by every block's
// oracle. Node side on purpose: pulling 5 MB into the page immediately before a
// D3 measurement puts the harness's own work in the reader's keystrokes.
let passiveOracle;
async function passiveGroups() {
  if (!passiveOracle) {
    const response = await fetch(`${SITE}/api/apidocs?pkg=passive&version=1.3.4`);
    if (!response.ok) throw new Error(`passive sidecar HTTP ${response.status}`);
    const raw = await response.json();
    const groups = new Map();
    for (const item of raw.items) {
      if (item.kind !== 'part' || !item.pub)
        continue;
      const key = item.part.device.split('::').at(-1) + (item.part.variant ? ` / ${item.part.variant}` : '');
      const a = groups.get(key) || [];
      a.push(item);
      groups.set(key, a);
    }
    const ordered = [...groups].sort(([a], [b]) => a.localeCompare(b)).map(([name, rows]) => ({ name, rows: rows.sort((a, b) => a.name.localeCompare(b.name)) }));
    // The text each row is searched by, lower-cased once for the whole run.
    // Flat and per row -- no concatenation, no offsets -- so the scan shares no
    // structure with the client's index, only the raw document.
    const scan = [];
    for (const group of ordered)
      for (const item of group.rows)
        scan.push({ name: item.name, text: JSON.stringify(item).toLowerCase() });
    passiveOracle = { ordered, scan };
  }
  return passiveOracle;
}
// Record, per filter commit, both halves of D3: how long the update took, and
// what the reader was shown at that moment -- the filtered total and the
// rendered window in DOM order. Latency alone is not the clause: a build whose
// `partGroups` ignored its filter argument entirely left 8,977 rows after
// `R_10` and still passed this block 18 of 18.
async function instrumentFilter(page) {
  await page.evaluate(() => {
    window.filterLatencies = [];
    document.querySelector('[aria-label="Filter parts"]').addEventListener('input', event => {
      const start = performance.now(), value = event.target.value;
      const table = document.querySelector('.virtual-table');
      const observer = new MutationObserver(() => {
        if (table.dataset.filter !== value) return;
        const ms = performance.now() - start;
        observer.disconnect();
        window.filterLatencies.push({ value, ms, total: Number(table.dataset.total), rows: [...table.querySelectorAll('.part-data')].map(e => e.dataset.name) });
      });
      observer.observe(table, { attributes: true, attributeFilter: ['data-filter'] });
    });
  });
}
// One real key at a time, each awaited to its own commit, and only the updates
// this call produced.
async function typeFilter(page, text) {
  const input = page.locator('[aria-label="Filter parts"]');
  await input.focus();
  const before = await page.evaluate(() => window.filterLatencies.length);
  for (let i = 0; i < text.length; i++) {
    await input.pressSequentially(text[i]);
    await page.waitForFunction(n => window.filterLatencies.length === n, before + i + 1);
  }
  return (await page.evaluate(() => window.filterLatencies)).slice(before);
}
// The rows a query must leave, computed from the raw sidecar by a per-record
// scan in group order -- no shared code with the client's search index.
function matchingRows(oracle, query) {
  const q = query.toLowerCase(), names = [];
  for (const row of oracle.scan)
    if (row.text.includes(q)) names.push(row.name);
  return names;
}
// null when every update filtered to exactly the right rows; otherwise the
// first disagreement, named.
function filterDrift(oracle, updates) {
  for (const update of updates) {
    const want = matchingRows(oracle, update.value);
    if (update.total !== want.length)
      return { query: update.value, total: update.total, expected: want.length };
    if (update.rows.length === 0)
      return { query: update.value, rendered: 0, expected: want.length };
    const head = want.slice(0, update.rows.length);
    const at = update.rows.findIndex((name, i) => name !== head[i]);
    if (at >= 0)
      return { query: update.value, row: at, rendered: update.rows[at], expected: head[at] ?? null };
  }
  return null;
}
for (const [w, h] of widths)
  for (const set of (w === 390 ? ['identity', 'sourcing', 'fab'] : ['identity', 'sourcing', 'fab', 'all']))
    block(`real passive D1–D6 ${w} ${set}`, 20, async () => {
      // The oracle is ready before the page exists. Built after the table
      // appeared, its 5 MB fetch, parse and 8,977 lower-casings sat between
      // "the table is there" and the first key in the first block: a settle
      // nobody wrote down, on the one measurement that is not allowed one.
      const oracle = await passiveGroups(), ordered = oracle.ordered;
      const all = oracle.scan.map(row => row.name);
      const context = await browser.newContext({ viewport: { width: w, height: h } });
      try {
        const page = await context.newPage();
        await ready(page, SITE + `/package/passive?version=1.3.4&view=api&cols=${set}`);
        await page.waitForSelector('[data-total="8977"]');
        // D3 covers the first keystroke a reader can make, so it is measured
        // here: the table has appeared, nothing has settled, and no screenshot,
        // sweep or set switch has run yet. The 300 ms settle this replaces was
        // an undocumented grace period, and it bought nothing measurable --
        // settled, 88 updates read a 15.0 ms median and a 60 ms worst; measured
        // here and after the switch below, 264 updates read 14.2 and 80.2.
        await instrumentFilter(page);
        const firstKeys = await typeFilter(page, 'R_10');
        console.log('FILTER', w, set, 'first', machine(), JSON.stringify(firstKeys.map(u => ({ value: u.value, ms: u.ms, total: u.total, rows: u.rows.length }))));
        check(firstKeys.length === 4 && firstKeys.every(update => update.ms < 100), `D3 ${w} ${set} first available typing, four updates <100ms each`, firstKeys.map(u => ({ value: u.value, ms: u.ms })));
        const firstDrift = filterDrift(oracle, firstKeys);
        check(firstDrift === null, `D3 ${w} ${set} first available typing renders exactly the matching rows, in order`, firstDrift);
        await page.locator('[aria-label="Filter parts"]').fill('');
        await page.waitForSelector('[data-total="8977"]');
        for (const index of [0, 4488, 8976]) {
          let row = 0, y = 0;
          const rowH = w === 390 ? 140 : 35;
          for (const g of ordered) {
            if (index < row + g.rows.length) {
              y += (index - row) * rowH;
              break;
            }
            row += g.rows.length;
            y += 28 + g.rows.length * rowH;
          }
          await page.evaluate(({ y, set, w }) => {
            const f = document.querySelector('.virtual-table'), t = f.querySelector('table'); if (set === 'all')
              f.scrollTop = y;
            else
              scrollTo(0, scrollY + t.getBoundingClientRect().top + y - (w === 390 ? 112 : 70));
          }, { y, set, w });
          await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
          await page.waitForTimeout(100);
          const m = await densitySnapshot(page);
          check(densityGood(m, all[index]), `D2+D6 ${w} ${set} row ${index + 1}: budget AND identifiers/head/current group`, { expected: all[index], ...m });
          await page.addStyleTag({ content: '.virtual-table thead th { transform:translateY(7px)!important } .virtual-table .part-data { height:154px!important }' });
          const broken = await densitySnapshot(page);
          check(!densityGood(broken, all[index]), `D2+D6 ${w} ${set} row ${index + 1}: broken landmark/height control`, broken);
          await page.locator('head style').last().evaluate(e => e.remove());
          await page.evaluate(() => {
            const t = document.querySelector('.virtual-table tbody'); for (let i = 0; i < 151; i++) {
              const r = document.createElement('tr');
              r.dataset.budgetControl = '';
              r.hidden = true;
              t.append(r);
            }
          });
          const over = await densitySnapshot(page);
          check(!densityGood(over, all[index]), `D2+D6 ${w} ${set} row ${index + 1}: budget control`, over.rows);
          await page.evaluate(() => document.querySelectorAll('[data-budget-control]').forEach(e => e.remove()));
          check(m.heights.length > 0 && m.heights.every(v => v === (w === 390 ? rowH : 35)), `G2/D4 ${w} ${set} row ${index + 1}`, m.heights);
          await page.screenshot({ path: `${OUT}/density-${w}-${set}-${index + 1}.png` });
          results.push({ density: true, w, set, index: index + 1, measurement: m });
        }
        // Sample every animation frame during a top-to-bottom sweep; an absent
        // visible data band longer than 100ms fails independently of screenshots.
        const blank = await page.evaluate(async () => {
          const f = document.querySelector('.virtual-table'), all = f.dataset.cols === 'all'; let missing = 0, max = 0, last = performance.now(); for (let i = 0; i <= 50; i++) {
            const now = await new Promise(requestAnimationFrame);
            const delta = now - last;
            last = now;
            const r = f.getBoundingClientRect();
            if (all)
              f.scrollTop = (f.scrollHeight - f.clientHeight) * i / 50;
            else
              scrollTo(0, scrollY + r.top - 70 + (r.height - innerHeight + 70) * i / 50);
            await new Promise(requestAnimationFrame);
            const any = [...f.querySelectorAll('.part-data')].some(e => { const r = e.getBoundingClientRect(); return r.bottom > 140 && r.top < innerHeight; });
            missing = any ? 0 : missing + delta;
            max = Math.max(max, missing);
          } return max;
        });
        console.log('BLANK', w, set, machine(), blank);
        check(blank <= 100, `D2 ${w} ${set} blank band <=100ms`, blank);
        const original = await densitySnapshot(page);
        const other = set === 'identity' ? 'sourcing' : 'identity';
        await page.locator(`.seg .btn[data-cols="${other}"]`).evaluate(e => e.click());
        await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
        const switched = await densitySnapshot(page);
        check(switched.heights.every(v => v === (w === 390 ? 140 : 35)) && (set === 'all' ? switched.visible.includes(original.visible[1] ?? original.visible[0]) : Math.abs(switched.scrollY - original.scrollY) < .1), `D3 ${w} ${set} switching preserves row height and place`, { original, switched });
        await page.locator(`.seg .btn[data-cols="${set}"]`).evaluate(e => e.click());
        // The second half of D3's clause: typing the instant a set switch has
        // committed, with no settle between the two. Nothing waits here either.
        const elapsed = await typeFilter(page, 'R_10');
        console.log('FILTER', w, set, 'switched', machine(), JSON.stringify(elapsed.map(u => ({ value: u.value, ms: u.ms, total: u.total, rows: u.rows.length }))));
        check(elapsed.length === 4 && elapsed.every(update => update.ms < 100), `D3 ${w} ${set} typing immediately after a set switch, four updates <100ms each`, elapsed.map(u => ({ value: u.value, ms: u.ms })));
        const drift = filterDrift(oracle, elapsed);
        check(drift === null, `D3 ${w} ${set} post-switch updates render exactly the matching rows, in order`, drift);
        await page.waitForFunction(set => new URL(location.href).searchParams.get('filter') === 'R_10' && new URL(location.href).searchParams.get('cols') === set, set);
        check(new URL(page.url()).searchParams.get('filter') === 'R_10' && new URL(page.url()).searchParams.get('cols') === set, `D5 ${w} ${set} URL`);
        const filtered = await page.locator('.virtual-table').getAttribute('data-total');
        await page.reload();
        await page.waitForSelector(`[data-filter="R_10"][data-total="${filtered}"]`);
        check(await page.locator('.part-data').count() > 0 && await page.locator('[aria-label="Filter parts"]').inputValue() === 'R_10', `D5 ${w} ${set} link reproduces view`);
      }
      finally {
        await context.close();
      }
    });
for (const [w, h] of widths.filter(([w]) => w > 390))
  block(`All mode history ${w}`, 18, async () => {
    const context = await browser.newContext({ viewport: { width: w, height: h } });
    try {
      const page = await context.newPage();
      await ready(page, SITE + '/package/passive?view=api');
      await page.waitForSelector('[data-total="8977"]');
      for (const y of [0, 300, 700, 1000]) {
        await page.evaluate(y => scrollTo(0, y), y);
        await page.waitForTimeout(300);
        await page.reload();
        await page.waitForSelector('[data-total="8977"]');
        await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
        const actual = await page.evaluate(() => scrollY);
        check(Math.abs(actual - y) <= 35, `D1(f) ${w} reload ${y}`, actual);
      }
      // Deep in the table the place is a row, not a scroll position. One reload
      // used to land a row or two short and every further one lost a row more
      // (3000, 2961, 2926, 2891), which a single reload within 35 px cannot see.
      await page.evaluate(() => scrollTo(0, 3000));
      await page.waitForTimeout(300);
      const places = [];
      for (let i = 0; i < 3; i++) {
        await page.reload();
        await page.waitForSelector('[data-total="8977"]');
        await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
        places.push(await page.evaluate(() => scrollY));
      }
      check(places.every(y => Math.abs(y - 3000) <= 2), `D1(f) ${w} three reloads at 3000 stay there`, places);
      // Write-before-read ordering, which no settle can establish: a second
      // scroll a few milliseconds after the first, then a reload with no
      // settle at all. Each step returns as soon as the page has dispatched
      // the scroll event, so the handler has run and nothing else has waited.
      // A place that is written on a timer restores the FIRST position
      // (measured: 700 restored 300, read 17-21 ms after the preceding write).
      const scrolled = y => page.evaluate(y => new Promise(resolve => {
        addEventListener('scroll', () => resolve(), { once: true });
        scrollTo(0, y);
      }), y);
      await scrolled(300);
      await page.waitForTimeout(20);
      await scrolled(700);
      await page.reload();
      await page.waitForSelector('[data-total="8977"]');
      await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
      const rapid = await page.evaluate(() => scrollY);
      check(Math.abs(rapid - 700) <= 35, `D1(f) ${w} second scroll then immediate reload`, rapid);
      await page.locator('[data-cols="all"].btn').click();
      check(await page.locator('.parts-section').evaluate(e => getComputedStyle(e).position === 'fixed') && await page.locator('.pkghead').evaluate(e => e.inert), `D1(c/e) ${w} pane/inert`);
      await page.keyboard.press('Escape');
      await page.waitForTimeout(100);
      check(new URL(page.url()).pathname === '/package/passive' && await page.locator('.parts-section').getAttribute('data-cols') !== 'all', `D1(b) ${w} Escape stays`);
      await page.goto(SITE + '/package/passive?view=api&cols=all');
      await page.waitForSelector('[data-total="8977"]');
      await page.keyboard.press('Escape');
      await page.waitForTimeout(100);
      check(new URL(page.url()).pathname === '/package/passive' && await page.locator('.parts-section').getAttribute('data-cols') !== 'all', `D1(b) ${w} arrival Escape stays`);
      await page.locator('[data-cols="all"].btn').click();
      await page.goBack();
      await page.waitForTimeout(100);
      check(new URL(page.url()).pathname === '/package/passive' && await page.locator('.parts-section').getAttribute('data-cols') !== 'all', `D1(b) ${w} Back stays`);
      await page.locator('[data-cols="all"].btn').evaluate(e => e.click());
      await page.locator('.bar nav a').last().focus(); await page.keyboard.press('Tab');
      check(await page.evaluate(() => !!document.activeElement.closest('.dense__bar')), `D1(c) ${w} covered stops are inert`);
      await page.locator('.virtual-table').evaluate(e => { e.scrollTop = 150000; e.scrollLeft = 120; });
      await page.waitForTimeout(350); const saved = await densitySnapshot(page);
      await page.reload(); await page.waitForSelector('[data-total="8977"]');
      await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
      const restored = await densitySnapshot(page);
      check(Math.abs(restored.scrollLeft - saved.scrollLeft) < .1 && restored.visible.includes(saved.visible[1] ?? saved.visible[0]), `D1(f) ${w} All reload preserves row and sideways place`, { saved, restored });
      await page.keyboard.press('Escape'); await page.waitForTimeout(100); const exited = await densitySnapshot(page);
      check(exited.visible.includes(restored.visible[1] ?? restored.visible[0]), `D1(a) ${w} pane row survives exit`, { restored, exited });
      await page.locator('[data-cols="all"].btn').evaluate(e => e.click()); await page.goBack(); await page.goForward(); await page.waitForTimeout(100);
      check(await page.locator('.parts-section').getAttribute('data-cols') === 'all', `D1(b) ${w} Forward restores pane`);
      await page.setViewportSize({ width: 390, height: 844 });
      // Wait for the table itself, not for a time: it settles 44-244 ms after
      // the resize, and a fixed 100 ms failed about one run in four.
      const coerced = await page.waitForFunction(() => {
        const e = document.querySelector('.parts-section');
        return !!e && e.dataset.cols !== 'all' && getComputedStyle(e).position !== 'fixed';
      }, null, { timeout: 5000 }).then(() => true, () => false);
      check(coerced, `D1(e) ${w} resize coerces All`);
      await page.goto(SITE + '/package/passive?view=api&cols=all'); await page.waitForSelector('[data-total="8977"]');
      check(await page.locator('.parts-section').getAttribute('data-cols') !== 'all' && new URL(page.url()).searchParams.get('cols') !== 'all', `D1(e) ${w} mobile arrival coerces URL`);
      await page.setViewportSize({ width: w, height: h }); await page.evaluate(() => scrollTo(0, 300)); await page.waitForTimeout(350);
      await page.goto(SITE + '/'); await page.goBack(); await page.waitForSelector('[data-total="8977"]');
      check(Math.abs(await page.evaluate(() => scrollY) - 300) < .1, `D1(f) ${w} document round trip above table`);
      const rowNames = await page.locator('.part-data').evaluateAll(es => es.map(e => e.dataset.name));
      check(rowNames.length > 0 && new Set(rowNames).size === rowNames.length, `D1(f) ${w} restored slice has real unique identities`, rowNames.length);
    }
    finally {
      await context.close();
    }
  });
// D4, gate 5, in the built table: "the cap must hold for any data ... test with
// a five-name list". passive 1.3.4's longest alternates list is two names
// (521 parts carry none, 8,170 one, 286 two), so until gate D the built
// registry met this row by being read, not measured. The published document is
// served unchanged except for the one field under test, written in flight; this
// is the only block in the file that does not show the document as published.
// Same shape as the prototype's repaired block: the baseline is a list no rule
// can shorten, the allowance is the count's own width, and the control writes
// the five names past the rule.
block('D4 a five-name alternates list in the built table', 4, async () => {
  const FIVE = ['Murata', 'Samsung', 'Walsin', 'TDK', 'Taiyo Yuden'];
  const open = async (w, h, set, names) => {
    const context = await browser.newContext({ viewport: { width: w, height: h } });
    const page = await context.newPage();
    await page.route('**/api/apidocs?**', async route => {
      const response = await route.fetch(), doc = await response.json();
      for (const item of doc.items)
        if (item.kind === 'part' && item.pub)
          item.part.alts = names.map(value => ({ fields: [{ name: 'mfr', value }], suppliers: [] }));
      await route.fulfill({ response, body: JSON.stringify(doc) });
    });
    await ready(page, SITE + `/package/passive?version=1.3.4&view=api&cols=${set}`);
    await page.waitForSelector('[data-total="8977"]');
    await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
    return { context, page };
  };
  const read = page => page.evaluate(() => {
    const rows = [...document.querySelectorAll('.part-data')], cell = rows[0]?.querySelector('.c-alts .alts');
    return { rows: rows.length, text: cell?.textContent ?? null, lines: cell ? new Set([...cell.getClientRects()].filter(r => r.width > 0).map(r => Math.round(r.top))).size : 0, tallest: Math.max(...rows.map(r => r.getBoundingClientRect().height)), table: document.querySelector('.virtual-table table').getBoundingClientRect().width, count: cell?.querySelector('.alts__more')?.getBoundingClientRect().width ?? 0 };
  });
  const phone = await open(390, 844, 'sourcing', FIVE);
  let stacked;
  try { stacked = await read(phone.page); } finally { await phone.context.close(); }
  check(stacked.rows > 0 && stacked.text === 'Murata, Samsung +3' && stacked.lines === 1, 'D4 390 sourcing: five names are the first two and a count, on one line', stacked);
  check(stacked.rows > 0 && stacked.tallest <= 147, 'D4 390 sourcing: a row carrying five names is at most 6 lines (147px)', stacked.tallest);
  const two = await open(1440, 900, 'all', FIVE.slice(0, 2));
  let base;
  try { base = await read(two.page); } finally { await two.context.close(); }
  const five = await open(1440, 900, 'all', FIVE);
  let now, full;
  try {
    now = await read(five.page);
    await five.page.evaluate(names => document.querySelectorAll('.c-alts .alts').forEach(e => { e.textContent = names; }), FIVE.join(', '));
    full = await read(five.page);
  } finally { await five.context.close(); }
  const widens = table => table - base.table > now.count + 1;
  check(base.rows > 0 && now.rows > 0 && now.count > 0 && !widens(now.table), 'D4 1440 All is as wide with five alternates as with two, plus the count', { two: base.table, five: now.table, count: now.count });
  check(widens(full.table), 'D4 1440 control: the same five names in full do widen All', { two: base.table, full: full.table });
});
block('body payload and no-script drawing finish', 2, async () => {
  const bytes = fs.readFileSync(path.join(ROOT, 'registry/public/img/SOP8P65X490X110N.webp'));
  check(bytes.length <= 65536 && bytes.includes(Buffer.from('VP8X')) && bytes.includes(Buffer.from('ALPH')), 'body VP8X + ALPH <=65536', bytes.length);
  const { build } = createRequire(new URL('../package.json', import.meta.url))('esbuild');
  const temporary = fs.mkdtempSync(path.join(os.tmpdir(), 'cohdl-drawing-'));
  const output = path.join(temporary, 'drawing.cjs');
  try {
    await build({ stdin: { contents: `import React from 'react'; import {renderToStaticMarkup} from 'react-dom/server'; import {LandDrawing} from './registry/src/ui/land-drawing'; import {padsByFq} from './registry/src/ui/apidocs-model'; import doc from './site/tools/SOP8P65X490X110N.json'; export const markup=renderToStaticMarkup(React.createElement(LandDrawing,{item:doc.items.find(i=>i.kind==='footprint'),pads:padsByFq(doc)}));`, resolveDir: ROOT }, nodePaths: [path.join(ROOT, 'registry/node_modules')], bundle: true, platform: 'node', format: 'cjs', outfile: output });
    const {markup} = require(output);
    const css = ['site/public/css/tokens.css', 'site/public/css/system.css', 'registry/src/ui/registry.css'].map(file => fs.readFileSync(path.join(ROOT, file), 'utf8')).join('\n');
    const nojs = await browser.newContext({ javaScriptEnabled: false });
    try {
      const page = await nojs.newPage();
      await page.setContent(`<style>${css}</style>${markup}`);
      check(await page.locator('.stroke').evaluateAll(es => es.length === 8 && es.every(e => getComputedStyle(e).strokeDashoffset === '0px')), 'M2 drawing CSS without html.js is finished');
    } finally { await nojs.close(); }
  } finally { fs.rmSync(temporary, {recursive: true, force: true}); }
});
if (INDEPENDENT) blocks.splice(1, blocks.length - 2);
// `--sweep`: the Phase 3 sweep and nothing else (DESIGN-CHECKLIST L4). It is
// a mode of its own because its unit is the case, not the assertion: one line
// a case, compared by name with design/tools/phase3-cases.txt.
if (process.argv.some(a => a.startsWith('--sweep-compare='))) {
  const { compare } = await import('./sweep.mjs');
  const [before, after] = process.argv.find(a => a.startsWith('--sweep-compare=')).split('=')[1].split(',');
  process.exit(compare(before, after) ? 0 : 1);
}
if (process.argv.includes('--sweep-controls')) {
  const { controls } = await import('./sweep.mjs');
  const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright-core');
  console.log('MACHINE', `${os.cpus().length} cpus, start`, machine());
  const chrome = await chromium.launch({ channel: 'chrome', headless: true, args: ['--disable-gpu'] });
  let result;
  try { result = await controls(chrome, SITE); } finally { await chrome.close(); }
  console.log(`sweep controls: ${result.good} as wanted, ${result.wrong} wrong`);
  process.exit(result.wrong ? 1 : 0);
}
if (SWEEP) {
  const { sweep } = await import('./sweep.mjs');
  const argument = name => process.argv.find(a => a.startsWith(`--${name}=`))?.split('=')[1];
  const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright-core');
  console.log('MACHINE', `${os.cpus().length} cpus, start`, machine());
  const chrome = await chromium.launch({ channel: 'chrome', headless: true, args: ['--disable-gpu'] });
  let result;
  try {
    result = await sweep(chrome, SITE, { only: argument('only')?.split(','), width: Number(argument('width')) || undefined, shots: process.argv.includes('--shots') ? path.join(OUT, 'sweep') : undefined, capture: argument('capture') });
  } finally { await chrome.close(); }
  for (const line of result.partial ? [] : result.named) console.log('FAIL case list', line);
  console.log('MACHINE', `${os.cpus().length} cpus, end`, machine());
  console.log('ASSET', result.asset);
  for (const [key, n] of result.tally) console.log('COUNT', `${key}: ${n}`);
  const good = result.lines.length - result.failed.length;
  console.log(result.partial
    ? `sweep (partial, not the gate): ${good} of ${result.lines.length} cases run ok`
    : `sweep: ${good} of ${result.wanted} cases ok; ${result.failed.length} failed; case list ${result.named.length ? `differs in ${result.named.length} lines` : 'is the 174 lines of phase3-cases.txt, each once'}`);
  process.exit(result.partial || result.failed.length || result.named.length ? 1 : 0);
}
console.log('REGISTRY PROTOTYPE PIN', PROTOTYPE_SHA256, 'DECLARED', DECLARED_TOTAL, 'REGISTERED', blocks.reduce((n, b) => n + b.total, 0));
// D2's blank band and D3's filter are latency budgets, so the machine is part
// of the measurement. Record what it was: the same commit measured 13-73 ms per
// keystroke at load 10 and 119-324 ms at load 27 on the same ten cores. One
// reading at the start of a run is not enough -- in review three it said 17.6
// and by the sampled measurement the load had reached 33.6 -- so `machine()`
// goes beside every latency line, and the run prints its own start and end.
console.log('MACHINE', `${os.cpus().length} cpus, start`, machine());
try {
  fs.mkdirSync(OUT, { recursive: true });
  const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright-core');
  browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--disable-gpu'] });
  for (const b of blocks)
    await runBlock(b);
}
catch (e) {
  check(false, 'infrastructure', e.message);
}
finally {
  if (browser)
    await browser.close().catch(e => check(false, 'browser close', e.message));
  try {
    fs.writeFileSync(OUT + '/measurements.json', JSON.stringify(results, null, 2));
  }
  catch (e) {
    check(false, 'artifact write', e.message);
  }
}
const registered = blocks.reduce((n, b) => n + b.total, 0);
if (coverage || checks !== DECLARED_TOTAL || registered !== DECLARED_TOTAL || blocksRun !== blocks.length) {
  failures++;
  console.log('FAIL coverage', JSON.stringify({ ran: checks, declared: DECLARED_TOTAL, registered, blocksRun, blocksExist: blocks.length }));
}
console.log('MACHINE', `${os.cpus().length} cpus, end`, machine());
console.log(`${checks}/${DECLARED_TOTAL} assertions ran; ${failures} failures; ${blocksRun}/${blocks.length} blocks ran; focus stops checked: ${focusStops}`);
process.exitCode = failures ? 1 : 0;
