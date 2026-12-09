#!/usr/bin/env node
// Phase 4, in a browser. Three things the static oracles cannot say:
//
//   requests  what the cases actually ask the server for (checklist H5b)
//   tables    whether a table can be read at a width           (E5)
//   headings  whether a link to a heading shows the heading    (E7)
//
//   node design/tools/phase4_browser.mjs requests [--root DIR] [--cases FILE]
//   node design/tools/phase4_browser.mjs tables   [--root DIR] --address /x/ [--viewport 390x844]
//   node design/tools/phase4_browser.mjs headings [--root DIR] --address /x/ [--viewport 1440x900]
//
// DIR is a copy of site/public (default: this checkout's). No server and no
// port: every request the page makes is intercepted, written down, and
// answered from DIR by the Worker's asset rules as phase-four.md section 8
// measured them. A request to any other origin is refused and counted.
// PLAYWRIGHT_MODULE names an installed playwright-core; Chrome is the
// system's. No dependency is added. Exit 0: the claim holds. 1: it does
// not, and each fault is named. 2: the run could not mean anything.
//
// `tablesAtWidth` and `headingLanded` run in the page. The sweep
// (site/tools/verify.mjs) imports them and asserts E5 and E7 with them as
// written; it does not restate them.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(HERE, '..', '..');
export const ORIGIN = 'http://site.test';
export const OLD_SHEETS = ['/css/style.css', '/css/prose.css', '/css/hiring.css', '/css/home.css'];
const MIME = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript',
  '.woff2': 'font/woff2', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.png': 'image/png',
  '.xml': 'application/xml', '.txt': 'text/plain', '.md': 'text/markdown' };

// The Worker's asset rules (html_handling auto-trailing-slash, not_found_handling 404-page).
export function answer(root, pathname) {
  const rel = decodeURIComponent(pathname).replace(/^\/+/, '');
  const file = p => {
    const f = path.resolve(root, p);
    return (f === root || f.startsWith(root + path.sep)) && fs.existsSync(f) && fs.statSync(f).isFile() ? f : null;
  };
  if (rel === 'index.html' || rel.endsWith('/index.html')) {
    if (file(rel)) return { status: 307, location: '/' + rel.slice(0, -'index.html'.length) };
  } else if (rel.endsWith('.html')) {
    if (file(rel)) return { status: 307, location: '/' + rel.slice(0, -'.html'.length) };
  } else if (rel === '' || rel.endsWith('/')) {
    if (file(rel + 'index.html')) return { status: 200, file: file(rel + 'index.html') };
    const bare = rel.replace(/\/+$/, '');
    if (bare && file(bare + '.html')) return { status: 307, location: '/' + bare };
  } else {
    if (file(rel)) return { status: 200, file: file(rel) };
    if (file(rel + '.html')) return { status: 200, file: file(rel + '.html') };
    if (file(rel + '/index.html')) return { status: 307, location: '/' + rel + '/' };
  }
  return { status: 404, file: file('404.html') };
}

export async function open(root) {
  const mod = process.env.PLAYWRIGHT_MODULE;
  if (!mod) {
    console.log('REFUSED: PLAYWRIGHT_MODULE is not set; it names an installed playwright-core');
    process.exit(2);
  }
  const { chromium } = createRequire(import.meta.url)(mod);
  const browser = await chromium.launch({ channel: 'chrome' });
  const context = await browser.newContext();
  const log = [];
  await context.route('**/*', route => {
    const url = new URL(route.request().url());
    if (url.origin !== ORIGIN) {
      log.push({ url: url.href, host: url.host, other: true });
      return route.abort();
    }
    const a = answer(root, url.pathname);
    log.push({ url: url.pathname, status: a.status });
    if (a.location) return route.fulfill({ status: a.status, headers: { location: a.location } });
    return route.fulfill({ status: a.status, body: a.file ? fs.readFileSync(a.file) : '',
      contentType: a.file ? MIME[path.extname(a.file)] ?? 'application/octet-stream' : 'text/plain' });
  });
  return { browser, context, log };
}

// Scrolling is finished when the page has stood still for three frames.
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

// ---- requests: what the cases ask for ---------------------------------------------

async function requests(root, casesFile) {
  const cases = fs.readFileSync(casesFile, 'utf8').trim().split('\n').map(l => l.split('\t'));
  const { browser, context, log } = await open(root);
  const page = await context.newPage();
  const hits = Object.fromEntries(OLD_SHEETS.map(u => [u, 0]));
  const other = {};
  let site = 0, said = 0, unloaded = 0;
  for (const [kind, address, viewport] of cases) {
    const [width, height] = viewport.split('x').map(Number);
    await page.setViewportSize({ width, height });
    const from = log.length;
    const response = await page.goto(ORIGIN + address, { waitUntil: 'load' });
    if (!response) unloaded++;
    // The interactions of this census, all of them: the page is loaded, then
    // scrolled to its end one screen at a time, then back to its top.
    await page.evaluate(async step => {
      for (let y = 0; y < document.documentElement.scrollHeight; y += step) {
        window.scrollTo(0, y);
        await new Promise(r => requestAnimationFrame(r));
      }
      window.scrollTo(0, 0);
    }, height);
    await still(page);
    await page.waitForLoadState('networkidle');
    for (const entry of log.slice(from)) {
      if (entry.other) other[entry.host] = (other[entry.host] ?? 0) + 1;
      else site++;
      if (entry.url in hits) {
        hits[entry.url]++;
        if (said++ < 8) console.log(`FAIL ${kind} ${address} ${viewport}: requested ${entry.url} (answered ${entry.status})`);
      }
    }
  }
  await browser.close();
  const total = Object.values(hits).reduce((a, b) => a + b, 0);
  if (said > 8) console.log(`FAIL and ${said - 8} more requests for an old sheet`);
  if (unloaded) console.log(`FAIL ${unloaded} cases did not load`);
  console.log(`blocked, other origins: ${Object.entries(other).sort().map(([h, n]) => `${h} ${n}`).join(', ') || 'none'}`);
  console.log(`requests: ${cases.length} cases, each loaded, scrolled to its end a screen at a time and back; `
    + `${site} requests to the site; to the four old sheets: ${total} (`
    + OLD_SHEETS.map(u => `${path.basename(u)} ${hits[u]}`).join(', ') + ')');
  return total || unloaded || !cases.length ? 1 : 0;
}

// ---- E5: a table at a width --------------------------------------------------------
// Runs in the page. At every width: no cell's text is clipped and no cell ends
// past the viewport. Above 47rem: the header row is shown. At 47rem and below, a
// labelled table: no header row; each value on its own line under the one
// before; each value shows its column's name; and the value is one flow of
// text - a word or a piece of code inside it is not a box of its own.
export function tablesAtWidth() {
  const faults = [], count = { tables: 0, labelled: 0, cells: 0, values: 0 };
  const narrow = window.matchMedia('(max-width: 47rem)').matches;
  const name = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '')
    + [...el.classList].map(c => '.' + c).join('');
  const shown = el => {
    const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
    return r.width > 1 && r.height > 1 && cs.visibility !== 'hidden' && cs.clipPath === 'none';
  };
  const natural = el => {
    const probe = el.cloneNode(true);
    probe.style.position = 'absolute';
    probe.style.visibility = 'hidden';
    probe.style.whiteSpace = 'nowrap';
    el.parentNode.appendChild(probe);
    const width = probe.getBoundingClientRect().width;
    probe.remove();
    return width;
  };
  for (const table of document.querySelectorAll('main table')) {
    count.tables++;
    const heads = [...table.querySelectorAll('thead th')].map(th => th.textContent.trim().replace(/\s+/g, ' '));
    const which = `table ${count.tables} (${heads.join(', ').slice(0, 48)})`;
    const labelled = table.classList.contains('tbl--labelled');
    const thead = table.querySelector('thead');
    for (const td of table.querySelectorAll('tbody td')) {
      count.cells++;
      if (td.scrollWidth > td.clientWidth + 1) faults.push(`${which}: a cell's text is clipped (${td.scrollWidth} px of text in ${td.clientWidth})`);
      if (td.getBoundingClientRect().right > document.documentElement.clientWidth + 1) faults.push(`${which}: a cell ends past the viewport`);
    }
    if (!narrow) {
      if (!thead || !shown(thead)) faults.push(`${which}: the header row is not shown above 47rem`);
      continue;
    }
    if (!labelled) continue;
    count.labelled++;
    if (thead && shown(thead)) faults.push(`${which}: the header row is shown at 47rem and below, beside the labels`);
    for (const tr of table.querySelectorAll('tbody tr')) {
      let floor = -Infinity;
      [...tr.children].forEach((td, i) => {
        if (td.tagName !== 'TD') { floor = td.getBoundingClientRect().bottom; return; }
        count.values++;
        const box = td.getBoundingClientRect();
        if (box.top < floor - 1) faults.push(`${which}, ${heads[i]}: the value is beside the one before it, not under it`);
        floor = box.bottom;
        const label = getComputedStyle(td, '::before').content;
        if (label !== JSON.stringify(heads[i])) faults.push(`${which}, ${heads[i]}: the value does not show its column's name (it shows ${label})`);
        const value = td.querySelector(':scope > span.tbl__val');
        if (!value) faults.push(`${which}, ${heads[i]}: the value has no span.tbl__val to keep it one flow`);
        for (const el of td.querySelectorAll('*')) {
          if (el === value || !el.textContent.trim()) continue;
          const display = getComputedStyle(el).display, r = el.getBoundingClientRect();
          const lines = Math.round(r.height / parseFloat(getComputedStyle(el).lineHeight || r.height) * 10) / 10;
          if (!display.startsWith('inline')) {
            faults.push(`${which}, ${heads[i]}: <${name(el)}> "${el.textContent.trim().slice(0, 24)}" is laid out as ${display}, `
              + `${Math.round(r.width * 100) / 100} px wide and ${lines} lines tall: a box of its own, not part of the value's line`);
          } else if (!/\s/.test(el.textContent.trim()) && el.getClientRects().length > 1
              && natural(el) <= (value ?? td).getBoundingClientRect().width) {
            faults.push(`${which}, ${heads[i]}: the word "${el.textContent.trim().slice(0, 24)}" is broken across lines and would fit on one`);
          }
        }
      });
    }
  }
  return { faults, count };
}

// ---- E7: a heading a link landed on ------------------------------------------------
// Runs in the page, after the link was followed and the page stood still.
// Position is not visibility: the heading must also be what is painted at
// its own first line.
export function headingLanded(id) {
  const faults = [];
  const name = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '')
    + [...el.classList].map(c => '.' + c).join('');
  const h = document.getElementById(id);
  if (!h) return [`no element has the id ${id}`];
  const ruler = document.createElement('div');
  ruler.style.height = 'var(--lh)';
  ruler.style.position = 'absolute';
  document.body.appendChild(ruler);
  const line = ruler.getBoundingClientRect().height;
  ruler.remove();
  if (location.hash !== '#' + id) faults.push(`the address ends ${location.hash || '(nothing)'}, wants #${id}`);
  const r = h.getBoundingClientRect();
  const atEnd = window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 1;
  if (!(r.top >= -1 && r.top <= line + 1) && !(atEnd && r.top >= 0 && r.bottom <= window.innerHeight)) {
    faults.push(`#${id}: its top is ${Math.round(r.top * 10) / 10} px below the viewport's, wants 0 to ${line} (one line), or the page at its end`);
  }
  const range = document.createRange();
  range.selectNodeContents(h);
  const first = range.getClientRects()[0] ?? r;
  const x = first.left + Math.min(first.width / 2, 8), y = first.top + first.height / 2;
  const at = document.elementFromPoint(x, y);
  if (!at || !(at === h || h.contains(at))) {
    faults.push(`#${id}: what is painted at its own first line (${Math.round(x)}, ${Math.round(y)}) is `
      + `${at ? name(at) : 'nothing: the point is off the screen'}, not the heading`);
  }
  return faults;
}

async function onePage(root, address, viewport) {
  const { browser, context } = await open(root);
  const page = await context.newPage();
  const [width, height] = viewport.split('x').map(Number);
  await page.setViewportSize({ width, height });
  const response = await page.goto(ORIGIN + address, { waitUntil: 'load' });
  if (!response || response.status() !== 200) {
    console.log(`REFUSED: ${address} answered ${response ? response.status() : 'nothing'}`);
    await browser.close();
    process.exit(2);
  }
  await page.evaluate(() => document.fonts.ready);
  return { browser, page };
}

async function tables(root, address, viewport) {
  const { browser, page } = await onePage(root, address, viewport);
  const { faults, count } = await page.evaluate(tablesAtWidth);
  await browser.close();
  for (const fault of faults.slice(0, 10)) console.log(`FAIL ${address} ${viewport}: ${fault}`);
  console.log(`tables: ${address} ${viewport}: ${count.tables} tables, ${count.cells} cells, ${count.labelled} read as labelled lines `
    + `(${count.values} values); ${faults.length} faults`);
  return faults.length || !count.tables ? 1 : 0;
}

async function headings(root, address, viewport) {
  const { browser, page } = await onePage(root, address, viewport);
  const ids = await page.$$eval('nav.aside a[href^="#"]', links => links.map(a => a.getAttribute('href').slice(1)));
  let bad = 0;
  for (const id of ids) {                         // the link, followed
    await page.click(`nav.aside a[href="#${id}"]`);
    await still(page);
    const faults = await page.evaluate(headingLanded, id);
    bad += faults.length;
    for (const fault of faults.slice(0, 2)) console.log(`FAIL ${address} ${viewport}: followed: ${fault}`);
  }
  for (const id of ids) {                         // the address, opened
    await page.goto('about:blank');
    await page.goto(ORIGIN + address + '#' + id, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    await still(page);
    const faults = await page.evaluate(headingLanded, id);
    bad += faults.length;
    for (const fault of faults.slice(0, 2)) console.log(`FAIL ${address} ${viewport}: opened: ${fault}`);
  }
  await browser.close();
  console.log(`headings: ${address} ${viewport}: ${ids.length} links followed, ${ids.length} addresses opened; ${bad} faults`);
  return bad || !ids.length ? 1 : 0;
}

async function main(argv) {
  const value = (flag, fallback) => argv.includes(flag) ? argv[argv.indexOf(flag) + 1] : fallback;
  const root = path.resolve(value('--root', path.join(REPO, 'site', 'public')));
  const command = argv[2];
  if (command === 'requests') return requests(root, path.resolve(value('--cases', path.join(HERE, 'phase4-cases.txt'))));
  if (command === 'tables' && value('--address')) return tables(root, value('--address'), value('--viewport', '390x844'));
  if (command === 'headings' && value('--address')) return headings(root, value('--address'), value('--viewport', '1440x900'));
  console.log(fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').slice(1, 21).join('\n'));
  return 2;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  process.exit(await main(process.argv));
}
