// The Phase 3 sweep (DESIGN-CHECKLIST L4, R1-R13; design/phase-three.md
// sections 3, 5 and 6): 58 states at three widths, 174 cases. Each case
// first proves it is on the screen its name says (the state's "Known by"
// facts), then that one stylesheet styles it, then -- on the seven surfaces
// -- the R rows. Session and data states are made by answering requests
// here; nothing leaves the browser for production and no write leaves it at
// all.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as fx from '../test/fixtures/sweep.ts';
import { measure, verdicts, builtAsset } from './sweep-predicates.mjs';

const ROOT = fileURLToPath(new URL('../../', import.meta.url));
const CASES = path.join(ROOT, 'design/tools/phase3-cases.txt');
const OLD_CLASSES = path.join(ROOT, 'design/tools/phase3-old-classes.txt');
export const VIEWPORTS = [[1440, 900], [1024, 768], [390, 844]];
export const HOLD = Symbol('held open');
const ok = body => ({ status: 200, body });
const fail = (status, text) => ({ status, body: fx.failure(text) });
export const TEXT = {
  session: 'fixture: the session store did not answer',
  config: 'fixture: the configuration did not load',
  signIn: 'fixture: wrong email or password',
  token: 'fixture: the token was not created',
  signOut: 'fixture: the session was not ended',
  request: 'fixture: the request was not stored',
  accounts: 'fixture: the accounts did not load',
  revoke: 'fixture: the namespace was not revoked',
  requests: 'fixture: the requests did not load',
  update: 'fixture: the status was not changed',
};
export const TYPED = {
  email: 'reader@example.test', password: 'correct horse battery',
  manufacturer: 'Texas Instruments', part: 'TPS63070RNMR', url: 'https://www.ti.com/lit/ds/symlink/tps63070.pdf', description: 'Buck-boost converter for a single-cell supply.',
};

// ---- what runs inside the page --------------------------------------------
// `S` reads the state body: every child of `main` except the shell's footer.
export function inPage() {
  const S = window.S = {
    parts: () => [...(document.querySelector('main')?.children ?? [])].filter(e => window.__countFooter || !e.matches('footer.rfoot')),
    all: selector => S.parts().flatMap(e => [...(e.matches(selector) ? [e] : []), ...e.querySelectorAll(selector)]),
    text: e => (e?.textContent ?? '').replace(/\s+/g, ' ').trim(),
    says: () => S.parts().map(S.text).join(' '),
    visible: e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; },
    h1: () => S.all('h1').map(S.text),
    h2: () => S.all('h2').map(S.text),
    alerts: () => [...document.querySelectorAll('[role="alert"]')],
    alertSays: text => S.alerts().length === 1 && S.text(S.alerts()[0]).includes(text),
    chips: () => S.all('.chip').map(S.text),
    button: label => S.all('button').find(b => S.text(b) === label),
    links: () => S.all('a').map(a => a.getAttribute('href')),
    primary: () => S.all('.btn--primary').filter(S.visible),
    // G1: the facts line under an h1, item by item. An item either starts a
    // line, and then stands on the h1's left edge, or follows the item before
    // it on the same line by the line's own gap, once.
    facts: () => S.all('.page__facts').map(line => {
      const edge = (S.all('h1')[0] ?? line).getBoundingClientRect().left, gap = parseFloat(getComputedStyle(line).columnGap) || 0;
      const boxes = [...line.children].filter(S.visible).map(e => [S.text(e), e.getBoundingClientRect()]);
      return boxes.map(([item, box], index) => {
        const before = boxes[index - 1]?.[1], starts = !before || box.top >= before.bottom;
        return { item, starts, left: Math.round(box.left * 100) / 100, wanted: Math.round((starts ? edge : before.right + gap) * 100) / 100 };
      });
    }),
    // G2: a table's column of row actions (`td.act`), where its heading is
    // shown as a cell: where the heading's text ends, and where each cell's
    // content ends.
    actions: () => S.all('table').map(table => {
      const cells = [...table.querySelectorAll('tbody td.act')].filter(cell => S.visible(cell) && cell.childNodes.length);
      const head = cells.length ? table.querySelector(`thead tr > :nth-child(${cells[0].cellIndex + 1})`) : null;
      const right = node => { const range = document.createRange(); range.selectNodeContents(node); return Math.round(range.getBoundingClientRect().right * 100) / 100; };
      return { table: table.className, cells: cells.length, heading: head ? S.text(head) : null, shown: !!head && S.visible(head) && getComputedStyle(head).display === 'table-cell', head: head ? right(head) : null, ends: cells.map(right) };
    }).filter(column => column.cells),
    value: id => document.getElementById(id)?.value,
    // What a status region says, beside its chip.
    line: () => S.all('[role="status"] > span:not(.chip)').map(S.text).join('|'),
    rows: selector => S.all(`${selector} tbody tr`).map(row => [...row.children].map(S.text)),
  };
  // 5.14 is a statement about time: nothing for 300 ms, then one line. Each
  // live region is timed from the moment it enters the document.
  window.__loading = new Map();
  new MutationObserver(() => {
    for (const region of document.querySelectorAll('.loading[aria-live="polite"]'))
      if (!window.__loading.has(region)) window.__loading.set(region, performance.now());
  }).observe(document, { subtree: true, childList: true, characterData: true });
  // The live region now in the page: how long it has been there, and what it says.
  S.loading = () => { const region = [...window.__loading.keys()].filter(r => r.isConnected).pop(); return region ? { age: performance.now() - window.__loading.get(region), text: region.textContent.trim() } : null; };
}

// ---- interactions shared by states ------------------------------------------
const fill = async (t, values) => { for (const [id, value] of Object.entries(values)) await t.page.fill('#' + id, value); };
const press = (t, label, within = 'main') => t.page.locator(`${within} button`, { hasText: new RegExp(`^\\s*${label.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&')}\\s*$`) }).first().click();
const signInFields = t => fill(t, { 'account-email': TYPED.email, 'account-password': TYPED.password });
const requestFields = t => fill(t, { 'request-manufacturer': TYPED.manufacturer, 'request-part_number': TYPED.part, 'request-datasheet_url': TYPED.url, 'request-description': TYPED.description });
const sent = (t, method, pathname) => t.log.filter(r => r.method === method && r.pathname === pathname);
/// Pressing `act` sends exactly `want` to the API, and nothing else.
async function sends(t, what, act, want) {
  const from = t.log.length;
  await act();
  await t.page.waitForTimeout(250);
  const got = t.log.slice(from).map(r => ({ method: r.method, path: r.pathname, body: r.body }));
  const same = got.length === 1 && got[0].method === want.method && got[0].path === want.path
    && Object.entries(want.body).every(([key, value]) => JSON.stringify(got[0].body?.[key]) === JSON.stringify(value));
  t.check('R5', same, `${what} sends ${want.method} ${want.path} ${JSON.stringify(want.body)} and nothing else`, got);
}
/// "Try again" asks once more.
async function again(t, method, pathname, label = 'Try again') {
  const before = sent(t, method, pathname).length;
  await press(t, label);
  await t.page.waitForTimeout(250);
  t.check('id', sent(t, method, pathname).length > before, `"${label}" sends another ${method} ${pathname}`, { before, after: sent(t, method, pathname).length });
}
const createToken = t => sends(t, '"Create CLI token"', () => press(t, 'Create CLI token'), { method: 'POST', path: '/api/tokens', body: { scope: 'publish' } });
const submitRequest = async t => {
  await requestFields(t);
  await sends(t, '"Submit request"', () => press(t, 'Submit request'), { method: 'POST', path: '/api/component-requests', body: { manufacturer: TYPED.manufacturer, part_number: TYPED.part, datasheet_url: TYPED.url, description: TYPED.description } });
};
const grant = id => async t => {
  await fill(t, { 'admin-namespace': 'nxp' });
  await sends(t, '"Grant"', () => t.page.locator('main form .btn--primary').click(), { method: 'PUT', path: `/api/admin/accounts/${id}/brands`, body: { brand: 'nxp' } });
};

// ---- the states --------------------------------------------------------------
const me = body => ({ 'GET /api/me': ok(body) });
const accountsApi = (extra = {}) => ({ ...me(fx.official), 'GET /api/admin/accounts': request => ok(request.search.get('q') ? fx.noAccounts : fx.accounts), ...extra });
const byStatus = request => {
  if (request.search.get('q')) return ok(fx.noRequests);
  const status = request.search.get('status');
  return ok({ ...fx.requests, requests: fx.requests.requests.filter(row => status === 'all' || row.status === status) });
};
const requestsApi = (extra = {}) => ({ ...me(fx.official), 'GET /api/admin/component-requests': byStatus, ...extra });
const tokenPrimary = { primary: ['Create CLI token'], after: createToken };
const signedOutAdmin = (heading, url, title) => ({
  url, title, form: 'one-link',
  known: () => ({ 'no tabs': S.all('.tabs').length === 0, 'no list': S.all('.list, table').length === 0, 'one link, to /account': S.links().join() === '/account', 'no alert': S.alerts().length === 0 }),
  then: t => t.check('id', !t.log.some(r => r.pathname.startsWith('/api/admin/')), 'no request to /api/admin/', t.log.map(r => r.pathname)),
});
const deniedAdmin = (url, title) => ({
  url, title, form: 'one-link', api: me(fx.contrib),
  known: F => ({ 'names the account': S.says().includes(F.contrib.account), 'one link, to /account': S.links().join() === '/account', 'no alert': S.alerts().length === 0, 'no tabs': S.all('.tabs').length === 0 }),
  then: t => t.check('id', !t.log.some(r => r.pathname.startsWith('/api/admin/')), 'no request to /api/admin/', t.log.map(r => r.pathname)),
});
const signedIn = (who, facts) => ({ url: '/account', title: 'Account', api: { ...me(fx[who]), 'POST /api/tokens': ok(fx.token) }, known: facts, tables: ['.tbl--read'], ...tokenPrimary });
const A = 'Account — CoHDL registry';

/// What a state's requests are answered with: the two answers every converted
/// surface starts from, then the state's own. A case reads its answers here,
/// and so does the dev preview's state switch (tools/preview-states.mjs), so
/// that a state looked at by hand is the state the sweep measures.
export const answers = spec => ({ ...(spec.regression ? {} : { 'GET /api/config': ok(fx.config), 'GET /api/me': fail(401, 'not signed in') }), ...(spec.api ?? {}) });

export const STATES = {
  'account/checking': { route: '/account', url: '/account', title: 'Account', api: { 'GET /api/me': HOLD }, form: 'loading', loading: 'Loading your account…',
    known: () => ({ 'h1 Account': S.h1().join() === 'Account', 'no form': S.all('form').length === 0, 'no table': S.all('table').length === 0, 'no alert': S.alerts().length === 0 }) },
  'account/check-failed': { route: '/account', url: '/account', title: 'Account', api: { 'GET /api/me': fail(500, TEXT.session) }, form: 'error', error: TEXT.session,
    known: (F, X) => ({ 'one alert with the text': S.alertSays(X.session) }), after: t => again(t, 'GET', '/api/me') },
  'account/sign-in': { route: '/account', url: '/account', title: 'Sign in', api: { 'POST /api/session': fail(401, TEXT.signIn) }, primary: ['Sign in'],
    known: () => ({ 'h1 Sign in': S.h1().join() === 'Sign in', 'current-password': document.getElementById('account-password')?.autocomplete === 'current-password', 'link to /account?mode=signup': S.links().includes('/account?mode=signup') }),
    after: async t => { await signInFields(t); await sends(t, '"Sign in"', () => press(t, 'Sign in'), { method: 'POST', path: '/api/session', body: { email: TYPED.email } }); } },
  'account/create': { route: '/account', url: '/account?mode=signup', title: 'Create an account', api: { 'POST /api/signup': fail(400, TEXT.signIn) }, primary: ['Create account'],
    known: () => { const p = document.getElementById('account-password'); return { 'h1 Create an account': S.h1().join() === 'Create an account', 'new-password': p?.autocomplete === 'new-password', 'minlength 8': p?.minLength === 8, 'help line': S.text(document.getElementById(p?.getAttribute('aria-describedby'))) === 'At least 8 characters.', 'link to /account': S.links().includes('/account') }; },
    after: async t => { await signInFields(t); await sends(t, '"Create account"', () => press(t, 'Create account'), { method: 'POST', path: '/api/signup', body: { email: TYPED.email } }); } },
  'account/submitting': { route: '/account', url: '/account', title: 'Sign in', api: { 'POST /api/session': HOLD }, primary: ['Signing in…'],
    reach: async t => { await signInFields(t); await t.page.press('#account-password', 'Enter'); },
    known: () => { const b = S.primary()[0]; return { 'primary reads Signing in…': S.text(b) === 'Signing in…', 'primary disabled': b?.disabled === true }; },
    then: t => t.check('R5', sent(t, 'POST', '/api/session').length === 1, 'Enter submitted the form once, and the disabled button sends nothing more', sent(t, 'POST', '/api/session').length) },
  'account/sign-in-failed': { route: '/account', url: '/account', title: 'Sign in', api: { 'POST /api/session': fail(401, TEXT.signIn) }, form: 'error', error: TEXT.signIn, primary: ['Sign in'],
    reach: async t => { await signInFields(t); await press(t, 'Sign in'); },
    known: (F, X) => ({ 'one alert with the text': S.alertSays(X.signIn), 'email kept': S.value('account-email') === X.email, 'no Try again': !S.button('Try again') }),
    after: t => sends(t, '"Sign in"', () => press(t, 'Sign in'), { method: 'POST', path: '/api/session', body: { email: TYPED.email } }) },
  'account/unavailable': { route: '/account', url: '/account', title: 'Sign in', api: { 'GET /api/config': fail(500, TEXT.config) }, form: 'error', error: TEXT.config,
    known: (F, X) => ({ 'one alert with the text': S.alertSays(X.config), 'submit disabled': S.all('form button[type="submit"]')[0]?.disabled === true }), after: t => again(t, 'GET', '/api/config') },
  'account/contrib': { route: '/account', ...signedIn('contrib', F => ({ 'the email': S.says().includes(F.contrib.account), 'chip contrib': S.text(S.all('.page__facts .chip')[0]) === 'contrib', 'one row, @contrib/*': S.rows('table').map(r => r[0]).join() === '@contrib/*', 'no Create admin token': !S.button('Create admin token') })) },
  'account/brand': { route: '/account', ...signedIn('brand', F => ({ 'the email': S.says().includes(F.brand.account), 'chip brand': S.text(S.all('.page__facts .chip')[0]) === 'brand', 'two rows, @ti/* then @contrib/*': S.rows('table').map(r => r[0]).join() === '@ti/*,@contrib/*' })) },
  'account/official': { route: '/account', ...signedIn('official', F => ({ 'the email': S.says().includes(F.official.account), 'chip official': S.text(S.all('.page__facts .chip')[0]) === 'official', 'a bare names row': S.rows('table').some(r => r[0] === 'bare names'), 'Create admin token': !!S.button('Create admin token') })) },
  'account/token': { route: '/account', url: '/account', title: 'Account', api: { ...me(fx.contrib), 'POST /api/tokens': ok(fx.token) }, tables: ['.tbl--read'], ...tokenPrimary,
    reach: t => press(t, 'Create CLI token'),
    known: F => { const strips = S.all('.cmd code').map(S.text); return { 'the strip holds the token exactly': strips[0] === F.token.token, 'chip shown once': S.chips().includes('shown once'), 'a second strip, cohdl login': strips[1] === 'cohdl login' }; } },
  'account/token-admin': { route: '/account', url: '/account', title: 'Account', api: { ...me(fx.official), 'POST /api/tokens': request => ok(request.body?.scope === 'admin' ? fx.adminToken : fx.token) }, tables: ['.tbl--read'], ...tokenPrimary,
    reach: t => press(t, 'Create admin token'),
    known: F => ({ 'the strip holds the token': S.text(S.all('.cmd code')[0]) === F.adminToken.token, 'the date is expires_at': S.all('time')[0]?.getAttribute('datetime') === F.adminToken.expires_at && S.text(S.all('time')[0]) === '8 January 2027' }),
    then: t => t.check('id', sent(t, 'POST', '/api/tokens').length === 1 && sent(t, 'POST', '/api/tokens')[0].body?.scope === 'admin', 'POST /api/tokens was sent with { "scope": "admin" }', sent(t, 'POST', '/api/tokens').map(r => r.body)) },
  'account/token-failed': { route: '/account', url: '/account', title: 'Account', api: { ...me(fx.contrib), 'POST /api/tokens': fail(500, TEXT.token) }, form: 'error', error: TEXT.token, tables: ['.tbl--read'], ...tokenPrimary,
    reach: t => press(t, 'Create CLI token'),
    known: (F, X) => ({ 'one alert with the text': S.alertSays(X.token), 'no token strip': S.all('.cmd').length === 0 }) },
  'account/sign-out-failed': { route: '/account', url: '/account', title: 'Account', api: { ...me(fx.contrib), 'DELETE /api/session': fail(500, TEXT.signOut), 'POST /api/tokens': ok(fx.token) }, form: 'error', error: TEXT.signOut, tables: ['.tbl--read'], ...tokenPrimary,
    reach: t => press(t, 'Sign out'),
    known: (F, X) => ({ 'one alert with the text': S.alertSays(X.signOut), 'the email is still shown': S.says().includes(F.contrib.account) }) },

  'docs': { route: '/docs', url: '/docs', title: 'Publishing a package', tables: ['.tbl--read'],
    known: () => ({ 'h1': S.h1().join() === 'Publishing a package', 'six h2': S.h2().length === 6, 'a table of three rows': S.rows('table').length === 3, 'a code block whose bar reads cohdl.toml': S.text(S.all('.code .code__bar')[0]) === 'cohdl.toml', 'three install strips': S.all('.cmd').length === 3 }),
    then: t => t.check('id', t.log.length === 0, 'the page sends no /api/ request', t.log.map(r => r.pathname)) },

  'request/form': { route: '/request', url: '/request', title: 'Request a component', api: { 'POST /api/component-requests': ok(fx.received) }, primary: ['Submit request'],
    known: () => ({ 'h1': S.h1().join() === 'Request a component', 'four empty controls': S.all('input, textarea').length === 4 && S.all('input, textarea').every(c => c.value === ''), 'no alert': S.alerts().length === 0 }), after: submitRequest },
  'request/prefilled': { route: '/request', url: '/request?part=TPS63070RNMR', title: 'Request a component', api: { 'POST /api/component-requests': ok(fx.received) }, primary: ['Submit request'],
    known: () => ({ 'part number filled': S.value('request-part_number') === 'TPS63070RNMR', 'the other three empty': ['request-manufacturer', 'request-datasheet_url', 'request-description'].every(id => S.value(id) === '') }), after: submitRequest },
  'request/invalid': { route: '/request', url: '/request', title: 'Request a component', api: { 'POST /api/component-requests': { status: 400, body: fx.invalid } }, form: 'error', error: fx.invalid.error, primary: ['Submit request'],
    reach: async t => { await requestFields(t); await press(t, 'Submit request'); },
    known: F => { const bad = S.all('[aria-invalid="true"]'); return { 'datasheet_url alone is aria-invalid': bad.length === 1 && bad[0].id === 'request-datasheet_url', 'its description holds the text': S.text(document.getElementById(bad[0]?.getAttribute('aria-describedby'))) === F.invalid.fields.datasheet_url, 'one alert, saying how many': S.alertSays('1 field needs correcting') }; },
    after: t => sends(t, '"Submit request"', () => press(t, 'Submit request'), { method: 'POST', path: '/api/component-requests', body: { manufacturer: TYPED.manufacturer, part_number: TYPED.part, datasheet_url: TYPED.url, description: TYPED.description } }) },
  'request/submitting': { route: '/request', url: '/request', title: 'Request a component', api: { 'POST /api/component-requests': HOLD }, primary: ['Submitting…'],
    reach: async t => { await requestFields(t); await t.page.press('#request-datasheet_url', 'Enter'); },
    known: () => { const b = S.primary()[0]; return { 'primary reads Submitting…': S.text(b) === 'Submitting…', 'primary disabled': b?.disabled === true, 'the form is busy': S.all('form')[0]?.getAttribute('aria-busy') === 'true' }; } },
  'request/failed': { route: '/request', url: '/request', title: 'Request a component', api: { 'POST /api/component-requests': fail(500, TEXT.request) }, form: 'error', error: TEXT.request, primary: ['Submit request'],
    reach: async t => { await requestFields(t); await press(t, 'Submit request'); },
    known: (F, X) => ({ 'one alert with the text': S.alertSays(X.request), 'the four typed values are still there': S.value('request-manufacturer') === X.manufacturer && S.value('request-part_number') === X.part && S.value('request-datasheet_url') === X.url && S.value('request-description') === X.description }),
    after: t => sends(t, '"Submit request"', () => press(t, 'Submit request'), { method: 'POST', path: '/api/component-requests', body: { manufacturer: TYPED.manufacturer, part_number: TYPED.part, datasheet_url: TYPED.url, description: TYPED.description } }) },
  'request/unavailable': { route: '/request', url: '/request', title: 'Request a component', api: { 'GET /api/config': fail(500, TEXT.config) }, form: 'error', error: TEXT.config,
    known: (F, X) => ({ 'one alert with the text': S.alertSays(X.config), 'submit disabled': S.all('form button[type="submit"]')[0]?.disabled === true }), after: t => again(t, 'GET', '/api/config') },
  'request/disabled': { route: '/request', url: '/request', title: 'Request a component', api: { 'GET /api/config': ok(fx.configOff) }, form: 'one-link',
    known: () => ({ 'no form': S.all('form').length === 0, 'no alert': S.alerts().length === 0, 'one link, to /': S.links().join() === '/' }) },
  'request/received': { route: '/request', url: '/request', title: 'Request a component', api: { 'POST /api/component-requests': ok(fx.received) },
    reach: async t => { await requestFields(t); await press(t, 'Submit request'); },
    known: (F, X) => ({ 'the typed manufacturer and part number': S.says().includes(X.manufacturer) && S.says().includes(X.part), 'chip received': S.chips().join() === 'received', 'no form': S.all('form').length === 0 }) },
  'request/duplicate': { route: '/request', url: '/request', title: 'Request a component', api: { 'POST /api/component-requests': ok(fx.duplicate) },
    reach: async t => { await requestFields(t); await press(t, 'Submit request'); },
    known: () => ({ 'chip already requested': S.chips().join() === 'already requested', 'no form': S.all('form').length === 0 }) },

  'admin/checking': { route: '/admin', url: '/admin', title: 'Registry administration', api: { 'GET /api/me': HOLD }, form: 'loading', loading: 'Loading your session…',
    known: () => ({ 'h1': S.h1().join() === 'Registry administration', 'no tabs': S.all('.tabs').length === 0, 'no list': S.all('.list').length === 0, 'no alert': S.alerts().length === 0 }) },
  'admin/check-failed': { route: '/admin', url: '/admin', title: 'Registry administration', api: { 'GET /api/me': fail(500, TEXT.session) }, form: 'error', error: TEXT.session,
    known: (F, X) => ({ 'one alert with the text': S.alertSays(X.session) }), after: t => again(t, 'GET', '/api/me') },
  'admin/signed-out': { route: '/admin', ...signedOutAdmin('Registry administration', '/admin', 'Registry administration') },
  'admin/denied': { route: '/admin', ...deniedAdmin('/admin', 'Registry administration') },
  'admin/loading': { route: '/admin', url: '/admin', title: 'Registry administration', api: { ...me(fx.official), 'GET /api/admin/accounts': HOLD }, form: 'loading', loading: 'Loading accounts…',
    known: () => ({ 'Publishers is the current tab': S.all('.tabs [aria-current="page"]').map(S.text).join() === 'Publishers', 'no list items': S.all('.list li').length === 0 }) },
  'admin/load-failed': { route: '/admin', url: '/admin', title: 'Registry administration', api: { ...me(fx.official), 'GET /api/admin/accounts': fail(500, TEXT.accounts) }, form: 'error', error: TEXT.accounts,
    known: (F, X) => ({ 'one alert with the text': S.alertSays(X.accounts), 'inside the list column': !!S.alerts()[0]?.closest('.explorer') }) },
  'admin/none-selected': { route: '/admin', url: '/admin', title: 'Registry administration', api: accountsApi(),
    known: F => ({ 'two list items, ada then grace': S.all('.list li').map(S.text).join() === F.accounts.accounts.map(a => a.email).join(), 'none is current': S.all('.list [aria-current]').length === 0, 'no table': S.all('table').length === 0 }) },
  'admin/no-match': { route: '/admin', url: '/admin', title: 'Registry administration', api: accountsApi(),
    reach: async t => { await t.page.fill('#admin-search', 'zz'); await t.page.press('#admin-search', 'Enter'); },
    known: () => ({ 'the sentence holds zz': S.text(S.all('.explorer .empty')[0]).includes('zz'), 'no list items': S.all('.list li').length === 0 }) },
  'admin/selected': { route: '/admin', url: '/admin?account=11', title: 'Registry administration', api: accountsApi({ 'PUT /api/admin/accounts/11/brands': ok(fx.granted) }), primary: ['Grant'], tables: ['.tbl--data'],
    known: F => ({ 'h2 is the email': S.h2().join() === 'ada@example.test', 'ada is the current item': S.all('.list [aria-current="true"]').map(S.text).join() === 'ada@example.test', 'two rows, as the claims are': JSON.stringify(S.rows('table')) === JSON.stringify([['@ti/*', 'verified', 'Revoke'], ['@st/*', 'reserved', 'Grant']]) }),
    after: grant(11) },
  'admin/selected-empty': { route: '/admin', url: '/admin?account=12', title: 'Registry administration', api: accountsApi({ 'PUT /api/admin/accounts/12/brands': ok({ ...fx.granted, account_id: 12 }) }), primary: ['Grant'],
    known: () => ({ 'h2 is the email': S.h2().join() === 'grace@example.test', 'no table': S.all('table').length === 0, 'says there is none': S.says().includes('This account has no manufacturer namespace.') }),
    after: grant(12) },
  'admin/confirm': { route: '/admin', url: '/admin?account=11', title: 'Registry administration', api: accountsApi({ 'DELETE /api/admin/accounts/11/brands': ok(fx.revoked) }), tables: ['.tbl--data'], dialog: true,
    reach: t => press(t, 'Revoke'),
    known: () => { const d = document.querySelector('dialog[open]'); return { 'an open dialog': !!d && d.matches(':modal'), 'its h2 holds @ti/* and the email': S.text(d?.querySelector('h2')).includes('@ti/*') && S.text(d?.querySelector('h2')).includes('ada@example.test'), 'focus is on Cancel': S.text(document.activeElement) === 'Cancel' }; },
    after: async t => {
      // R12: neither button is primary; Escape closes it and returns focus.
      t.check('R12', await t.page.evaluate(() => document.querySelectorAll('dialog[open] .btn--primary').length === 0 && document.querySelectorAll('dialog[open] button').length === 2), 'the dialog has two buttons and neither is primary');
      await t.page.keyboard.press('Escape');
      await t.page.waitForTimeout(100);
      t.check('R12', await t.page.evaluate(() => !document.querySelector('dialog[open]') && S.text(document.activeElement) === 'Revoke'), 'Escape closes the dialog and focus returns to "Revoke"', await t.page.evaluate(() => S.text(document.activeElement)));
      await press(t, 'Revoke');
      await sends(t, '"Revoke @ti/*"', () => press(t, 'Revoke @ti/*'), { method: 'DELETE', path: '/api/admin/accounts/11/brands', body: { brand: 'ti' } });
    } },
  'admin/revoke-failed': { route: '/admin', url: '/admin?account=11', title: 'Registry administration', api: accountsApi({ 'DELETE /api/admin/accounts/11/brands': fail(500, TEXT.revoke) }), form: 'error', error: TEXT.revoke, tables: ['.tbl--data'], dialog: true,
    reach: async t => { await press(t, 'Revoke'); await press(t, 'Revoke @ti/*'); },
    known: (F, X) => ({ 'one alert with the text': S.alertSays(X.revoke), 'inside the still-open dialog': !!S.alerts()[0]?.closest('dialog[open]') }) },
  'admin/updated': { route: '/admin', url: '/admin?account=11', title: 'Registry administration', api: accountsApi({ 'PUT /api/admin/accounts/11/brands': ok(fx.granted) }), primary: ['Grant'], tables: ['.tbl--data'],
    reach: async t => { await t.page.fill('#admin-namespace', 'nxp'); await t.page.press('#admin-namespace', 'Enter'); },
    known: () => ({ 'the line': S.line() === '@nxp/* is verified for ada@example.test.', 'chip updated': S.all('[role="status"] .chip').map(S.text).join() === 'updated' }),
    then: t => t.check('id', sent(t, 'PUT', '/api/admin/accounts/11/brands').length === 1 && sent(t, 'PUT', '/api/admin/accounts/11/brands')[0].body?.brand === 'nxp', 'nxp was granted to id 11', t.log.filter(r => r.method !== 'GET')),
    after: grant(11) },
  'admin/unchanged': { route: '/admin', url: '/admin?account=11', title: 'Registry administration', api: accountsApi({ 'PUT /api/admin/accounts/11/brands': ok(fx.grantedAlready) }), primary: ['Grant'], tables: ['.tbl--data'],
    reach: async t => { await t.page.fill('#admin-namespace', 'nxp'); await t.page.press('#admin-namespace', 'Enter'); },
    known: () => ({ 'the line': S.line() === '@nxp/* was already verified for ada@example.test. Nothing changed.', 'chip unchanged': S.all('[role="status"] .chip').map(S.text).join() === 'unchanged' }),
    after: grant(11) },

  'admin-requests/checking': { route: '/admin/requests', url: '/admin/requests', title: 'Component requests', api: { 'GET /api/me': HOLD }, form: 'loading', loading: 'Loading your session…',
    known: () => ({ 'h1': S.h1().join() === 'Component requests', 'no tabs': S.all('.tabs').length === 0, 'no table': S.all('table').length === 0 }) },
  'admin-requests/check-failed': { route: '/admin/requests', url: '/admin/requests', title: 'Component requests', api: { 'GET /api/me': fail(500, TEXT.session) }, form: 'error', error: TEXT.session,
    known: (F, X) => ({ 'one alert with the text': S.alertSays(X.session) }) },
  'admin-requests/signed-out': { route: '/admin/requests', ...signedOutAdmin('Component requests', '/admin/requests', 'Component requests') },
  'admin-requests/denied': { route: '/admin/requests', ...deniedAdmin('/admin/requests', 'Component requests') },
  'admin-requests/loading': { route: '/admin/requests', url: '/admin/requests', title: 'Component requests', api: { ...me(fx.official), 'GET /api/admin/component-requests': HOLD }, form: 'loading', loading: 'Loading requests…',
    known: () => ({ 'Component requests is the current tab': S.all('.tabs [aria-current="page"]').map(S.text).join() === 'Component requests', 'no table': S.all('table').length === 0 }) },
  'admin-requests/load-failed': { route: '/admin/requests', url: '/admin/requests', title: 'Component requests', api: { ...me(fx.official), 'GET /api/admin/component-requests': fail(500, TEXT.requests) }, form: 'error', error: TEXT.requests,
    known: (F, X) => ({ 'one alert with the text': S.alertSays(X.requests) }) },
  'admin-requests/empty-open': { route: '/admin/requests', url: '/admin/requests', title: 'Component requests', api: { ...me(fx.official), 'GET /api/admin/component-requests': ok(fx.noRequests) },
    known: () => ({ 'the sentence': S.says().includes('No open component requests.'), 'no table': S.all('table').length === 0 }) },
  'admin-requests/empty-filter': { route: '/admin/requests', url: '/admin/requests', title: 'Component requests', api: requestsApi(),
    reach: async t => { await t.page.fill('#requests-search', 'zz'); await t.page.press('#requests-search', 'Enter'); },
    known: () => ({ 'the sentence': S.says().includes('No request matches these filters.'), 'Clear filters': !!S.button('Clear filters'), 'no table': S.all('table').length === 0 }),
    after: async t => { await press(t, 'Clear filters'); await t.page.waitForTimeout(100); t.check('id', await t.page.evaluate(() => S.value('requests-search') === ''), '"Clear filters" empties the search field'); } },
  'admin-requests/list': { route: '/admin/requests', url: '/admin/requests', title: 'Component requests', api: requestsApi({ 'PUT /api/admin/component-requests/21': ok(fx.resolved) }), tables: ['.tbl--data'],
    reach: t => press(t, 'All'),
    known: () => { const rows = S.rows('table'); return { 'two rows': rows.length === 2, 'TPS63070RNMR, Texas Instruments, 3, open, Resolve': rows[0]?.[0] === 'TPS63070RNMR' && rows[0][1] === 'Texas Instruments' && rows[0][4] === '3' && rows[0][6] === 'open' && rows[0][7] === 'Resolve', 'W25Q128JVSIQ, Winbond, resolved, Reopen': rows[1]?.[0] === 'W25Q128JVSIQ' && rows[1][1] === 'Winbond' && rows[1][6] === 'resolved' && rows[1][7] === 'Reopen' }; },
    after: t => sends(t, '"Resolve" on the TPS63070RNMR row', () => t.page.locator('main tbody tr', { hasText: 'TPS63070RNMR' }).locator('button').click(), { method: 'PUT', path: '/api/admin/component-requests/21', body: { status: 'resolved' } }) },
  'admin-requests/update-failed': { route: '/admin/requests', url: '/admin/requests', title: 'Component requests', api: requestsApi({ 'PUT /api/admin/component-requests/21': fail(500, TEXT.update) }), form: 'error', error: TEXT.update, tables: ['.tbl--data'],
    reach: async t => { await press(t, 'All'); await t.page.locator('main tbody tr', { hasText: 'TPS63070RNMR' }).locator('button').click(); },
    known: (F, X) => ({ 'one alert with the text': S.alertSays(X.update), 'both rows still there': S.rows('table').map(r => r[0]).join() === 'TPS63070RNMR,W25Q128JVSIQ' }) },
  'admin-requests/updated': { route: '/admin/requests', url: '/admin/requests', title: 'Component requests', api: requestsApi({ 'PUT /api/admin/component-requests/21': ok(fx.resolved) }), tables: ['.tbl--data'],
    reach: async t => { await press(t, 'All'); await t.page.locator('main tbody tr', { hasText: 'TPS63070RNMR' }).locator('button').click(); },
    known: () => ({ 'the line': S.line() === 'TPS63070RNMR is resolved.', 'chip updated': S.all('[role="status"] .chip').map(S.text).join() === 'updated' }),
    then: t => t.check('id', sent(t, 'PUT', '/api/admin/component-requests/21').length === 1 && sent(t, 'PUT', '/api/admin/component-requests/21')[0].body?.status === 'resolved', 'id 21 was resolved', t.log.filter(r => r.method !== 'GET')) },
  'admin-requests/unchanged': { route: '/admin/requests', url: '/admin/requests', title: 'Component requests', api: requestsApi({ 'PUT /api/admin/component-requests/21': ok(fx.resolvedAlready) }), tables: ['.tbl--data'],
    reach: async t => { await press(t, 'All'); await t.page.locator('main tbody tr', { hasText: 'TPS63070RNMR' }).locator('button').click(); },
    known: () => ({ 'the line': S.line() === 'TPS63070RNMR was already resolved. Nothing changed.', 'chip unchanged': S.all('[role="status"] .chip').map(S.text).join() === 'unchanged' }) },

  'not-found': { route: '(not found)', url: '/login', title: 'Not found', form: 'one-link',
    known: () => ({ 'h1': S.h1().join() === 'Page not found', 'the sentence holds /login': S.says().includes('/login is not a page on the registry.'), 'one link, to /': S.links().join() === '/', 'title': document.title === 'Not found — CoHDL registry' }) },
  'route-error': { route: '(route error)', url: '/account', title: 'Error', api: { 'GET /api/me': ok(fx.meWithoutBrands) }, form: 'error', error: null,
    known: () => ({ 'one alert headed This page failed to render': S.alerts().length === 1 && S.text(S.alerts()[0].querySelector('h2')) === 'This page failed to render', 'a Reload button': !!S.button('Reload'), 'the shell is still there': !!document.querySelector('.bar') && !!document.querySelector('.rfoot') }) },

  // Section 6: the converted routes, as regression. L4 only.
  'index': { route: '/', url: '/', regression: true,
    known: () => ({ 'title is exactly CoHDL registry': document.title === 'CoHDL registry', '69 package links': new Set(S.all('a[href^="/package/"]').map(a => a.getAttribute('href'))).size === 69 }) },
  'search': { route: '/packages', url: '/packages?q=0402', regression: true,
    known: () => ({ 'title': document.title === '0402 — CoHDL registry', 'h1 Results for 0402': S.h1().join() === 'Results for 0402', '8 package links': S.all('a[href^="/package/"]').length === 8 }) },
  'package/overview': { route: '/package/$', url: '/package/passive', regression: true,
    known: () => ({ 'h1 passive': S.h1().join() === 'passive', 'title': document.title === 'passive 1.3.4 — CoHDL registry', 'four tabs': S.all('.tabs > *').length === 4 }) },
  'package/parts': { route: '/package/$', url: '/package/passive?version=1.3.4&view=api', regression: true,
    known: () => ({ 'the parts table reports 8,977 parts': /8,977 parts/.test(S.says()) }) },
  'package/footprint': { route: '/package/$', url: '/package/@contrib/rtc?view=api&item=contrib_rtc%3A%3ASOP8P65X490X110N', regression: true,
    known: () => ({ 'h1 SOP8P65X490X110N': S.h1().join() === 'SOP8P65X490X110N' }) },
  'package/failed': { route: '/package/$', url: '/package/qfn', regression: true,
    known: () => ({ 'h1 qfn': S.h1().join() === 'qfn', 'one alert': S.alerts().length === 1 }) },
};

// ---- the R rows, read off the page -------------------------------------------
// Runs in the page; returns [row, what, detail] for everything that fails.
function rRows(spec) {
  const out = [], bad = (row, what, detail) => out.push([row, what, detail ?? '']);
  const name = e => e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/).join('.') : '');
  const px = value => parseFloat(value) || 0;
  const body = S.all('*');
  const ownText = e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim() !== '');

  // R1: one h1, Plex Sans, Section step, on the wrap's content edge; nothing centred.
  const h1 = S.all('h1');
  if (h1.length !== 1) bad('R1', 'exactly one h1', h1.length);
  else {
    const style = getComputedStyle(h1[0]), step = Math.min(44, Math.max(29.6, innerWidth * 0.035));
    if (!/^"?IBM Plex Sans"?/.test(style.fontFamily)) bad('R1', 'the h1 is in Plex Sans', style.fontFamily);
    if (Math.abs(px(style.fontSize) - step) > 0.1) bad('R1', 'the h1 is at the Section step', { size: style.fontSize, step });
    const wrap = h1[0].closest('.wrap');
    const edge = wrap ? wrap.getBoundingClientRect().left + px(getComputedStyle(wrap).paddingLeft) : NaN;
    if (!(Math.abs(h1[0].getBoundingClientRect().left - edge) <= 0.5)) bad('R1', "the h1's left edge is the wrap's content edge", { h1: h1[0].getBoundingClientRect().left, edge });
  }
  for (const e of body) {
    const style = getComputedStyle(e);
    if (style.textAlign === 'center' || style.textAlign === '-webkit-center') bad('R1', 'no text-align: center', name(e));
    // A block narrower than its column, with the same space either side. The
    // wrap is the column; an open dialog is placed by the top layer.
    const parent = e.parentElement, flow = getComputedStyle(parent).display;
    if (e.matches('.wrap, dialog') || /flex|grid|inline|contents|table/.test(flow) || /inline|none|contents|table/.test(style.display) || style.position !== 'static') continue;
    const a = e.getBoundingClientRect(), b = parent.getBoundingClientRect(), ps = getComputedStyle(parent);
    const left = a.left - (b.left + px(ps.paddingLeft) + px(ps.borderLeftWidth)), right = (b.right - px(ps.paddingRight) - px(ps.borderRightWidth)) - a.right;
    if (a.width > 0 && left > 1 && Math.abs(left - right) < 0.5) bad('R1', 'no block centred in its column', { element: name(e), left, right });
  }

  // R2: nothing boxes the content. A ground or an edge belongs to a field, a
  // button, a chip, a code block, an install strip, a row, or the dialog; the
  // system's table, tab and §5.15 error rules are rules of those components.
  const badProbe = document.body.appendChild(document.createElement('span'));
  badProbe.style.color = 'var(--bad)';
  const badRgb = getComputedStyle(badProbe).color;
  badProbe.remove();
  const isErrorTopRuleOnly = (e, style, ground, border) => {
    if (!e.matches('.error[role="alert"]') || ground || border) return false;
    const layers = style.boxShadow.split(/,(?![^(]*\))/).map(s => s.trim());
    if (layers.length !== 1) return false;
    const l = layers[0];
    return l === `${badRgb} 0px 2px 0px 0px inset` || l === `inset 0px 2px 0px 0px ${badRgb}`;
  };
  const allowed = '.field, .field *, .area, .btn, .chip, .code, .code *, code, .cmd, .cmd *, .tbl, .tbl *, .tabs, .tabs *, .list li, .list a, dialog';
  for (const e of body) {
    const style = getComputedStyle(e);
    const ground = style.backgroundColor !== 'rgba(0, 0, 0, 0)' && style.backgroundColor !== 'transparent';
    const border = ['Top', 'Right', 'Bottom', 'Left'].some(side => px(style[`border${side}Width`]) > 0 && style[`border${side}Style`] !== 'none');
    const edge = style.boxShadow !== 'none' || border;
    if ((ground || edge) && !e.matches(allowed) && !isErrorTopRuleOnly(e, style, ground, border)) bad('R2', 'a ground or an edge on something that is not a control', { element: name(e), ground: style.backgroundColor, shadow: style.boxShadow });
  }

  // R3: no label above a heading.
  if (S.all('.eyebrow, .kicker').length) bad('R3', 'no eyebrow');
  for (const heading of S.all('h1, h2')) {
    const before = heading.previousElementSibling;
    if (before && !(before.matches('nav') && [...before.children].every(child => child.matches('a')))) bad('R3', 'nothing stands above a heading', { heading: S.text(heading), before: name(before) });
  }

  // R4: the form of the state.
  const alerts = S.alerts();
  if (spec.form === 'error') {
    if (alerts.length !== 1) bad('R4', 'an error state is one role="alert"', alerts.length);
    else if (spec.error !== null && !S.text(alerts[0]).includes(spec.error)) bad('R4', "the alert holds the fixture's text verbatim", S.text(alerts[0]));
  } else if (alerts.length) bad('R4', 'a state that is not an error has no role="alert"', alerts.map(S.text));
  if (spec.form === 'one-link') {
    const probe = document.body.appendChild(document.createElement('span')); probe.style.color = 'var(--bad)';
    const red = getComputedStyle(probe).color; probe.remove();
    const inRed = body.filter(e => ownText(e) && getComputedStyle(e).color === red);
    if (inRed.length) bad('R4', 'nothing in --bad', inRed.map(name));
    if (S.all('a').length !== 1) bad('R4', 'exactly one link in the state body', S.links());
  }

  // R5: the one primary button.
  const primary = S.primary();
  if (JSON.stringify(primary.map(S.text)) !== JSON.stringify(spec.primary ?? [])) bad('R5', 'the visible primary buttons are the ones named', { found: primary.map(S.text), named: spec.primary ?? [] });
  if (S.all('dialog .btn--primary, tr .btn--primary').length) bad('R5', 'no primary in a dialog or a table row');

  // R6: fields.
  if (S.all('.field--sm').length) bad('R6', 'no field--sm');
  const labelStep = e => !!e && S.visible(e) && Math.abs(px(getComputedStyle(e).fontSize) - 13) <= 0.1;
  for (const control of S.all('input, textarea')) {
    if (control.type === 'hidden') continue;
    const label = control.id ? document.querySelector(`label[for="${control.id}"]`) : null;
    if (!labelStep(label) || !S.text(label)) bad('R6', 'a visible label in the Label step, bound by for/id', control.id || name(control));
    const height = control.getBoundingClientRect().height;
    if (control.tagName === 'TEXTAREA') {
      if (Math.abs(height - 154) > 0.5 || getComputedStyle(control).resize !== 'vertical') bad('R6', 'a text area is 154 px at rest and resizes vertically', { height, resize: getComputedStyle(control).resize });
    } else if (Math.abs(height - 42) > 0.5) bad('R6', 'a single-line input is 42 px', { id: control.id, height });
    if (control.getAttribute('aria-invalid') === 'true' && !S.text(document.getElementById(control.getAttribute('aria-describedby')))) bad('R6', 'a field in error describes itself', control.id);
  }
  for (const button of S.all('button').filter(S.visible)) {
    const height = button.getBoundingClientRect().height;
    if (button.matches('.cmd--wrap .btn')) {
      const strip = button.closest('.cmd').getBoundingClientRect().height;
      if (height < 41.5 || Math.abs(height - strip) > 0.5) bad('R6', 'the Copy button of a wrapped strip is as tall as its strip and not under 42 px', { height, strip });
    } else if (Math.abs(height - 42) > 0.5) bad('R6', 'a button is 42 px', { button: S.text(button), height });
  }
  for (const segmented of S.all('.seg')) {
    const group = segmented.closest('[role="group"][aria-labelledby]'), label = group && document.getElementById(group.getAttribute('aria-labelledby'));
    if (!labelStep(label) || ![...segmented.querySelectorAll('button')].every(b => b.hasAttribute('aria-pressed'))) bad('R6', 'a segmented control is aria-pressed buttons in a labelled group', S.text(segmented));
  }

  // R7: no pictogram.
  if (S.all('svg, img, picture, canvas').length) bad('R7', 'no svg or img in the state body', S.all('svg, img, picture, canvas').map(name));
  const symbol = S.says().match(/[\u{1F000}-\u{1FAFF}\u{2190}-\u{21FF}\u{2600}-\u{27BF}\u{2B00}-\u{2BFF}]/u);
  if (symbol) bad('R7', 'no symbol standing for a word', symbol[0]);

  // R9: the title.
  if (document.title !== `${spec.title} — CoHDL registry`) bad('R9', 'the title is <what the page is> — CoHDL registry', document.title);

  // R10: the words are facts.
  for (const phrase of ['Welcome back.', 'Start publishing hardware libraries.', 'Ship a trusted hardware library.', 'Tell us what’s missing', 'Access your account', 'Create your identity', 'may now publish every package', 'claim is preserved'])
    if (S.says().includes(phrase)) bad('R10', 'a phrase that is not a fact', phrase);
  if (spec.id === 'docs' && S.all('h2').some(h => /^\s*\d/.test(h.textContent) || /^\s*\d+\s*$/.test(h.previousElementSibling?.textContent ?? ''))) bad('R10', 'no numeral beside a heading');

  // R11: tables, not boxes.
  for (const selector of spec.tables ?? []) {
    const table = S.all(`table${selector}`)[0];
    if (!table) { bad('R11', 'a table', selector); continue; }
    if (![...table.querySelectorAll('thead th')].every(th => th.scope === 'col') || ![...table.querySelectorAll('tbody tr')].every(row => row.firstElementChild?.matches('th[scope="row"]')))
      bad('R11', 'a table with th scope', selector);
  }
  if (!(spec.tables ?? []).length && S.all('table').length) bad('R11', 'a table this state does not name', S.all('table').length);

  // G1 and G2 are not rows of the checklist. They are the two faults the final
  // gate found by eye, which no R row measures: R1 reads the h1 alone, and no
  // row reads a column heading against its cells.
  // G1: nothing on the facts line is pushed in from the edge the h1 stands on,
  // and nothing on it is spaced twice.
  for (const line of S.facts()) for (const { item, starts, left, wanted } of line)
    if (Math.abs(left - wanted) > 0.5) bad('G1', starts ? "an item that starts a facts line stands on the h1's left edge" : 'an item of the facts line follows the one before it by the gap, once', { item, left, wanted });
  // G2: the heading of an action column ends where its buttons end.
  for (const { table, heading, shown, head, ends } of S.actions()) if (shown)
    ends.forEach((end, row) => { if (Math.abs(end - head) > 0.5) bad('G2', "an action cell ends where its column's heading ends", { table, heading, row, heading_ends: head, cell_ends: end }); });
  return out;
}

/// What the R rows had in front of them in one case, so that a green line is
/// known not to be an empty one. Counted apart from the checks: this adds no
/// assertion and removes none.
function tallied(spec) {
  const at = (e, height) => Math.abs(e.getBoundingClientRect().height - height) <= 0.5;
  const inputs = S.all('input').filter(e => e.type !== 'hidden'), areas = S.all('textarea');
  const buttons = S.all('button').filter(S.visible), wrapped = buttons.filter(b => b.matches('.cmd--wrap .btn'));
  const oneLink = spec.form === 'one-link', failed = spec.form === 'error';
  const facts = S.facts(), actions = S.actions();
  return {
    'R4 states that must hold exactly one link': oneLink ? 1 : 0,
    'R4 links in those state bodies': oneLink ? S.all('a').length : 0,
    'R4 links in footer.rfoot beside them, not counted': oneLink ? document.querySelectorAll('footer.rfoot a').length : 0,
    'R4 error states': failed ? 1 : 0,
    'R4 role="alert" elements in them': failed ? S.alerts().length : 0,
    'R5 cases whose row names a primary': spec.primary.length ? 1 : 0,
    'R5 cases whose row names none': spec.primary.length ? 0 : 1,
    'R5 visible primaries in the state body': S.primary().length,
    'R6 single-line inputs': inputs.length,
    'R6 single-line inputs at 42 px': inputs.filter(e => at(e, 42)).length,
    'R6 buttons outside a wrapped strip': buttons.length - wrapped.length,
    'R6 buttons outside a wrapped strip at 42 px': buttons.filter(b => !wrapped.includes(b) && at(b, 42)).length,
    'R6 exception 1, text areas': areas.length,
    'R6 exception 1, text areas at 154 px that resize vertically': areas.filter(e => at(e, 154) && getComputedStyle(e).resize === 'vertical').length,
    'R6 exception 2, Copy buttons of a wrapped strip': wrapped.length,
    'R6 exception 2, as tall as their strip and not under 42 px': wrapped.filter(b => { const h = b.getBoundingClientRect().height; return h >= 41.5 && Math.abs(h - b.closest('.cmd').getBoundingClientRect().height) <= 0.5; }).length,
    'R6 elements with field--sm': S.all('.field--sm').length,
    'R9 titles of the form "<what the page is> — CoHDL registry"': document.title === `${spec.title} — CoHDL registry` ? 1 : 0,
    'G1 facts lines': facts.length,
    'G1 items on them': facts.flat().length,
    "G1 items that start a line, on the h1's left edge": facts.flat().filter(item => item.starts && Math.abs(item.left - item.wanted) <= 0.5).length,
    'G1 items that follow another, one gap after it': facts.flat().filter(item => !item.starts && Math.abs(item.left - item.wanted) <= 0.5).length,
    'G2 tables with a column of row actions': actions.length,
    'G2 of them, with its heading shown as a cell': actions.filter(column => column.shown).length,
    'G2 action cells under those headings': actions.filter(column => column.shown).flatMap(column => column.ends).length,
    'G2 action cells ending where their heading ends': actions.filter(column => column.shown).flatMap(column => column.ends.filter(end => Math.abs(end - column.head) <= 0.5)).length,
  };
}
/// R8 (iii), counted: the elements that carry a class, and the old sheets'
/// names among the classes they carry.
function carried(old) {
  const wanted = new Set(old), names = new Set();
  const elements = [...document.querySelectorAll('[class]')].filter(e => e.classList.length);
  for (const e of elements) for (const cls of e.classList) if (wanted.has(cls)) names.add(cls);
  return { 'R8 (iii) elements carrying a class': elements.length, 'R8 (iii) names of the old sheets among them, each selected by the built sheet': names.size };
}

/// R8 (iii): no element carries a class the old sheets styled and the one
/// built sheet does not.
function orphanClasses(old) {
  const built = new Set();
  for (const sheet of document.styleSheets) {
    let rules = []; try { rules = [...sheet.cssRules]; } catch { continue; }
    const walk = rule => { if (rule.selectorText) for (const m of rule.selectorText.matchAll(/\.(-?[A-Za-z_][\w-]*)/g)) built.add(m[1]); for (const inner of rule.cssRules ?? []) walk(inner); };
    rules.forEach(walk);
  }
  const wanted = new Set(old), found = new Set();
  for (const e of document.querySelectorAll('*')) for (const cls of e.classList) if (wanted.has(cls) && !built.has(cls)) found.add(cls);
  return [...found].sort();
}

/// The whole page, or -- where the browser cannot capture a page that tall
/// (the stacked parts list at 390 is over a million pixels) -- the viewport.
export async function picture(page, file) {
  try { return { whole: true, bytes: await page.screenshot({ path: file, fullPage: true }) }; }
  catch { return { whole: false, bytes: await page.screenshot({ path: file }) }; }
}

/// L6 (1) and (2): every element under `main`, by its path from `main`, with
/// its box and the computed properties the row lists.
function seen() {
  const properties = ['display', 'visibility', 'opacity', 'color', 'backgroundColor', 'fontFamily', 'fontSize', 'fontWeight', 'lineHeight',
    'borderTopWidth', 'borderRightWidth', 'borderBottomWidth', 'borderLeftWidth', 'borderTopColor', 'borderRightColor', 'borderBottomColor', 'borderLeftColor',
    'boxShadow', 'textDecorationLine', 'textTransform'];
  const main = document.querySelector('main'), out = {};
  const walk = (element, trail) => {
    [...element.children].forEach((child, index) => {
      const here = `${trail}/${child.tagName.toLowerCase()}:${index}`, style = getComputedStyle(child), box = child.getBoundingClientRect();
      out[here] = [[box.x, box.y, box.width, box.height].map(n => Math.round(n * 100) / 100).join(' '), ...properties.map(name => style[name])].join(' | ');
      walk(child, here);
    });
  };
  walk(main, 'main');
  return out;
}

// ---- one case -----------------------------------------------------------------
async function runCase(browser, site, asset, id, [width, height], options) {
  const spec = STATES[id], failures = [], log = [];
  const check = (row, pass, what, detail) => { if (!pass) failures.push([row, what, detail ?? '']); };
  const context = await browser.newContext({ viewport: { width, height }, reducedMotion: 'reduce' });
  const hits = new Map();
  try {
    await context.addInitScript(inPage);
    await context.route(url => new URL(url).pathname.startsWith('/api/'), async route => {
      const request = route.request(), url = new URL(request.url());
      let body = null; try { body = request.postDataJSON(); } catch { /* not JSON */ }
      const seen = { method: request.method(), pathname: url.pathname, search: url.searchParams, body };
      const key = `${seen.method} ${seen.pathname}`;
      const api = { ...answers(spec), ...(options.api?.(id, width) ?? {}) };
      if (!(key in api)) {
        if (spec.regression) return route.continue();
        log.push(seen); check('id', false, 'a request the state has no fixture for', key);
        return route.fulfill({ status: 404, contentType: 'application/json', body: JSON.stringify({ error: `sweep: no fixture for ${key}` }) });
      }
      if (!spec.regression) log.push(seen);
      hits.set(key, (hits.get(key) ?? 0) + 1);
      const answer = typeof api[key] === 'function' ? api[key](seen, hits.get(key)) : api[key];
      if (answer === HOLD) return; // never answered: the request stays open
      return route.fulfill({ status: answer.status, contentType: 'application/json', body: JSON.stringify(answer.body) });
    });
    const page = await context.newPage();
    const t = { page, log, check, spec, width };
    // A loading state is a statement about time (5.14), so its case runs on
    // the page's own clock, stopped and moved by the harness: the machine's
    // timers do not enter into it. Measured here, a 300 ms timer on an idle
    // page of this headless browser fired after 404-493 ms.
    const clocked = !!spec.loading;
    if (clocked) { await page.clock.install({ time: new Date('2026-12-09T00:00:00Z') }); await page.clock.pauseAt(new Date('2026-12-09T00:00:01Z')); }
    const pause = () => clocked ? page.clock.runFor(5) : page.waitForTimeout(50);
    const response = await page.goto(site + spec.url, { waitUntil: 'domcontentloaded' });
    check('id', !!response?.ok(), 'the document loads', response?.status());
    if (clocked) { for (let step = 0; step < 400 && !await page.evaluate(() => !!document.querySelector('main h1')); step++) await pause(); }
    await page.waitForSelector('main h1', { timeout: 20000 }).catch(() => check('id', false, 'a page with an h1 appears'));
    if (spec.reach) await spec.reach(t).catch(error => check('id', false, 'the state can be reached', error.message.split('\n')[0]));

    // (id) its identity, before anything else. Polled: a state arrives.
    const facts = { F: JSON.parse(JSON.stringify(fx)), X: { ...TEXT, ...TYPED } };
    const known = `(${spec.known.toString()})`;
    let wrong = ['never evaluated'];
    for (const deadline = Date.now() + 20000; ;) {
      wrong = await page.evaluate(([source, F, X]) => Object.entries((0, eval)(source)(F, X)).filter(([, holds]) => !holds).map(([fact]) => fact), [known, facts.F, facts.X]).catch(error => [`threw: ${error.message.split('\n')[0]}`]);
      if (!wrong.length || Date.now() > deadline) break;
      await pause();
    }
    for (const fact of wrong) check('id', false, fact);
    if (spec.then) await spec.then(t);
    if (clocked) {
      // R4: empty at 250 ms, its one line at 400 ms, in an aria-live region.
      const first = await page.evaluate(() => S.loading());
      check('R4', !!first && first.age < 250, 'the state is reached before its live region is 250 ms old', first);
      if (first && first.age < 250) {
        await page.clock.runFor(250 - first.age);
        const early = await page.evaluate(() => S.loading());
        check('R4', early?.text === '', 'the live region is empty at 250 ms', early);
        await page.clock.runFor(150);
        // The clock is stopped at 400 ms; React commits in real time.
        let late = null;
        for (let tries = 0; tries < 80 && !(late = await page.evaluate(() => S.loading()))?.text; tries++) await new Promise(resolve => setTimeout(resolve, 25));
        check('R4', late?.text === spec.loading && Math.abs(late.age - 400) < 1, `the live region reads "${spec.loading}" at 400 ms`, late);
      }
      await page.clock.resume();
    }
    await page.evaluate(() => document.fonts.ready);
    if (options.before) await options.before(t, id);

    // (a)-(e): one stylesheet, and the bans.
    const m = await page.evaluate(measure, asset), v = verdicts(m);
    check('a', v.a, 'one stylesheet, by identity, and it is the built asset', { identities: m.identities, anonymous: m.anonymous, adopted: m.adopted });
    check('b1', v.b1, 'no .legacy-page element', m.legacy);
    check('b2', v.b2, 'no rule naming legacy-page or @scope', m.seamRules);
    check('c', v.c, 'every element with text in main is in Plex', m.notPlex.slice(0, 5));
    check('d', v.d, 'no text-transform: uppercase', m.uppercase.slice(0, 5));
    check('e', v.e, 'no background image, backdrop filter, radius or outer shadow', { image: m.image.slice(0, 5), radius: m.radius.slice(0, 5), shadow: m.shadow.slice(0, 5) });
    const orphans = await page.evaluate(orphanClasses, options.oldClasses);
    check('R8', orphans.length === 0, 'no class of the old sheets is left unstyled', orphans);
    const count = counts => { if (options.tally) for (const [key, n] of Object.entries(counts)) options.tally.set(key, (options.tally.get(key) ?? 0) + n); };
    count({ ...await page.evaluate(carried, options.oldClasses), 'R8 (iii) names left unstyled': orphans.length });
    if (!spec.regression) count(await page.evaluate(tallied, { form: spec.form ?? null, primary: spec.primary ?? [], title: spec.title }));
    if (clocked) count({ 'R4 loading states, read on the page clock at 250 and 400 ms': 1 });

    if (!spec.regression) {
      for (const [row, what, detail] of await page.evaluate(rRows, { id, form: spec.form ?? null, error: spec.error ?? null, primary: spec.primary ?? [], title: spec.title, tables: spec.tables ?? [] })) check(row, false, what, detail);
    }
    if (options.shots) { fs.mkdirSync(options.shots, { recursive: true }); await picture(page, path.join(options.shots, `${id.replace(/\//g, '_')}@${width}.png`)); }
    if (options.capture) {
      // L6: what a reader can see of this case, to be compared with the same
      // case on another tree.
      fs.mkdirSync(options.capture, { recursive: true });
      const file = path.join(options.capture, `${id.replace(/\//g, '_')}@${width}`);
      // Two captures of one build have to agree before two builds can be
      // compared. Three things made them differ: the pointer, left where the
      // last click was, keeps a row in :hover or not by a race; a field that
      // took focus leaves the page scrolled while the picture is stitched; and
      // a late paint. So the pointer leaves the page, the page goes to its
      // top, and the picture is retaken until two in a row are the same.
      await page.mouse.move(0, 0);
      const top = () => page.evaluate(() => new Promise(done => { scrollTo(0, 0); requestAnimationFrame(() => requestAnimationFrame(done)); }));
      await top();
      // A page taller than the browser's largest texture is not pictured
      // whole: at 390 px Chrome refuses the 315,798 px parts table, and at
      // 1024 px two pictures of one build differed in 47,241 pixels with
      // every element the same. Such a page is pictured down to TALLEST px,
      // by its height and so the same way on both sides; (1) and (2) still
      // read every element of it.
      const tall = await page.evaluate(() => document.documentElement.scrollHeight);
      let shot = tall <= TALLEST ? 'whole page' : `first ${TALLEST} px`, png = null, settled = false;
      const take = () => page.screenshot({ animations: 'disabled', ...(shot === 'viewport' ? {} : { fullPage: true }), ...(shot.startsWith('first') ? { clip: { x: 0, y: 0, width, height: TALLEST } } : {}) });
      try { png = await take(); } catch { shot = 'viewport'; await top(); await page.waitForTimeout(300); png = await take(); }
      for (let tries = 0; tries < 8 && !settled; tries++) { await page.waitForTimeout(150); await top(); const again = await take(); settled = again.equals(png); png = again; }
      const elements = await page.evaluate(seen);
      fs.writeFileSync(`${file}.png`, png);
      fs.writeFileSync(`${file}.json`, JSON.stringify({ case: `${spec.route}\t${id}\t${width}x${height}`, shot, tall, settled, elements }));
    }
    if (spec.after) await spec.after(t).catch(error => check('R5', false, 'the action can be taken', error.message.split('\n')[0]));
  } catch (error) {
    check('id', false, 'the case ran', error.message.split('\n')[0]);
  } finally {
    await context.close();
  }
  return failures;
}

/// DESIGN-CHECKLIST L6 (3): a page is pictured whole up to this height, and
/// down to it above. The capture cuts by it and the comparison holds every
/// capture to it.
export const TALLEST = 16384;

// ---- the sweep -----------------------------------------------------------------
export async function sweep(browser, site, options = {}) {
  const asset = await builtAsset(site);
  options.oldClasses = fs.readFileSync(OLD_CLASSES, 'utf8').split('\n').map(line => line.trim()).filter(line => line && !line.startsWith('#'));
  const wanted = fs.readFileSync(CASES, 'utf8').split('\n').filter(Boolean);
  const lines = [], failed = [];
  options.tally = new Map();
  const print = options.print ?? (line => console.log(line));
  for (const [id, spec] of Object.entries(STATES)) {
    if (options.only && !options.only.some(part => id.includes(part))) continue;
    for (const viewport of VIEWPORTS) {
      if (options.width && viewport[0] !== options.width) continue;
      const failures = await runCase(browser, site, asset, id, viewport, options);
      const line = `${spec.route}\t${id}\t${viewport[0]}x${viewport[1]}`;
      lines.push(line);
      print(`${line}\t${failures.length ? 'FAIL' : 'ok'}`);
      for (const [row, what, detail] of failures) print(`    (${row}) ${what} ${JSON.stringify(detail)}`);
      if (failures.length) failed.push(line);
    }
  }
  // (ii) the cases are the named ones: each line of the file once, no other.
  const reported = lines;
  const named = [
    ...wanted.filter(line => !reported.includes(line)).map(line => `missing: ${line}`),
    ...[...new Set(reported)].filter(line => !wanted.includes(line)).map(line => `extra: ${line}`),
    ...[...new Set(reported)].filter(line => reported.filter(other => other === line).length > 1).map(line => `repeated: ${line}`),
  ];
  return { asset, lines: reported, failed, named, partial: !!(options.only || options.width), wanted: wanted.length, tally: [...options.tally].sort(([a], [b]) => a < b ? -1 : 1) };
}

// ---- the controls ---------------------------------------------------------------
// Each one breaks a single thing inside the harness and names the assertion
// that must then fail (DESIGN-CHECKLIST L5 (b), (c), (e), (f); the controls
// of R4, R5, R6 and R8). A control that passes when it should fail is the
// finding. L5 (a) is the run on BASE3 and L5 (d) the route test's own
// control; both are in registry/phase-three.md.
const rewritePath = (from, to) => t => t.page.evaluate(([a, b]) => { const real = window.fetch; window.fetch = (url, init) => real(String(url).replace(a, b), init); }, [from, to]);
export const CONTROLS = [
  { name: 'L5 (b) a second stylesheet link to a different URL fails (a), there and nowhere else',
    cases: ['account/sign-in', 'docs'],
    before: (t, id) => id === 'account/sign-in' ? t.page.evaluate(() => { const link = document.createElement('link'); link.rel = 'stylesheet'; link.href = 'data:text/css,'; document.head.append(link); }) : null,
    wanted: r => r['account/sign-in'].join() === 'a' && r.docs.length === 0 },
  { name: 'L5 (b) a second link to the same asset is one identity and passes',
    cases: ['account/sign-in'],
    before: t => t.page.evaluate(() => { const link = document.createElement('link'); link.rel = 'stylesheet'; link.href = document.querySelector('link[rel~="stylesheet"]').href; document.head.append(link); }),
    wanted: r => r['account/sign-in'].length === 0 },
  { name: 'L5 (c) one uppercase element above an h1 fails (d)',
    cases: ['docs'],
    before: t => t.page.evaluate(() => { const label = document.createElement('p'); label.textContent = 'Publisher documentation'; label.style.textTransform = 'uppercase'; document.querySelector('main h1').before(label); }),
    wanted: r => r.docs.includes('d') && r.docs.includes('R3') },
  { name: 'L5 (e) account/brand served the contributor fails (id)',
    cases: ['account/brand'], api: () => ({ 'GET /api/me': ok(fx.contrib) }),
    wanted: r => r['account/brand'].includes('id') },
  { name: "L5 (e) admin/selected with the two accounts' claims exchanged fails (id)",
    cases: ['admin/selected'], api: () => ({ 'GET /api/admin/accounts': ok(fx.accountsExchanged) }),
    wanted: r => r['admin/selected'].includes('id') },
  { name: 'L5 (e) admin-requests/list served other part numbers fails (id)',
    cases: ['admin-requests/list'], api: () => ({ 'GET /api/admin/component-requests': ok(fx.requestsOther) }),
    wanted: r => r['admin-requests/list'].includes('id') },
  { name: "R4 with the footer's links counted, every exactly-one-link state fails",
    cases: Object.keys(STATES).filter(id => STATES[id].form === 'one-link'),
    before: t => t.page.evaluate(() => { window.__countFooter = true; }),
    wanted: r => Object.keys(r).length === 6 && Object.values(r).every(rows => rows.includes('R4')) },
  { name: 'R5 a primary whose handler sends nothing fails',
    cases: ['account/sign-in'],
    before: t => t.page.evaluate(() => document.addEventListener('submit', event => { event.preventDefault(); event.stopImmediatePropagation(); }, true)),
    wanted: r => r['account/sign-in'].join() === 'R5' },
  { name: 'R5 a second primary in a state fails',
    cases: ['account/contrib'],
    before: t => t.page.evaluate(() => S.button('Sign out').classList.add('btn--primary')),
    wanted: r => r['account/contrib'].includes('R5') },
  { name: "R5 a row action that sends the other row's id (22) fails",
    cases: ['admin-requests/list'], before: rewritePath('/component-requests/21', '/component-requests/22'),
    wanted: r => r['admin-requests/list'].includes('R5') },
  { name: "R5 a grant that sends the other account's id (12) fails",
    cases: ['admin/selected'], before: rewritePath('/accounts/11/', '/accounts/12/'),
    wanted: r => r['admin/selected'].includes('R5') },
  { name: 'R6 a search field given field--sm fails, on the class and on 35 px',
    cases: ['admin/none-selected'],
    before: t => t.page.evaluate(() => document.getElementById('admin-search').closest('.field').classList.add('field--sm')),
    wanted: (r, d) => r['admin/none-selected'].filter(row => row === 'R6').length === 2 && d['admin/none-selected'].some(text => text.includes('no field--sm')) && d['admin/none-selected'].some(text => text.includes('"height":35')) },
  { name: 'R6 a text area of 42 px fails',
    cases: ['request/form'],
    before: t => t.page.evaluate(() => { document.getElementById('request-description').style.height = '42px'; }),
    wanted: r => r['request/form'].join() === 'R6' },
  { name: 'G1 a button on the facts line given a margin beside the gap fails, by its left edge',
    cases: ['account/contrib'], before: t => t.page.evaluate(() => { document.querySelector('.page__facts .btn').style.marginLeft = '0.75rem'; }),
    wanted: (r, d) => r['account/contrib'].join() === 'G1' && d['account/contrib'][0].includes('Sign out') },
  { name: "G1 the same margin on a facts line made to wrap fails, by the h1's left edge",
    cases: ['account/contrib'],
    before: t => t.page.evaluate(() => { const line = document.querySelector('.page__facts'); line.style.maxWidth = '16rem'; line.querySelector('.btn').style.marginLeft = '0.75rem'; }),
    wanted: (r, d) => r['account/contrib'].join() === 'G1' && d['account/contrib'][0].includes('starts a facts line') && d['account/contrib'][0].includes('"left":132,"wanted":120') },
  { name: 'G2 an Action heading left where its cells are right fails, once for each row',
    cases: ['admin/selected'], before: t => t.page.evaluate(() => { document.querySelector('.claims thead th:last-child').style.textAlign = 'left'; }),
    wanted: (r, d) => r['admin/selected'].length > 0 && r['admin/selected'].every(row => row === 'G2') && d['admin/selected'][0].includes('"heading":"Action"') },
  { name: 'R8 a StatePanel left in a converted state fails by its class names',
    cases: ['not-found'],
    before: t => t.page.evaluate(() => { const panel = document.createElement('div'); panel.className = 'state-panel state-info'; panel.innerHTML = '<div class="state-copy"><p>Check the URL.</p></div>'; document.querySelector('main .page').append(panel); }),
    wanted: (r, d) => r['not-found'].includes('R8') && d['not-found'].some(text => text.includes('state-panel') && text.includes('state-copy')) },
];

export async function controls(browser, site, print = line => console.log(line)) {
  const asset = await builtAsset(site);
  const oldClasses = fs.readFileSync(OLD_CLASSES, 'utf8').split('\n').map(line => line.trim()).filter(line => line && !line.startsWith('#'));
  let good = 0, wrong = 0;
  const tally = (pass, name, evidence) => { pass ? good++ : wrong++; print(`${pass ? 'as wanted' : 'WRONG'}\t${name}`); for (const line of evidence) print(`    ${line}`); };
  for (const control of CONTROLS) {
    const rows = {}, details = {}, evidence = [];
    for (const id of control.cases) {
      const failures = await runCase(browser, site, asset, id, VIEWPORTS[0], { oldClasses, api: control.api, before: control.before });
      rows[id] = failures.map(([row]) => row); details[id] = failures.map(([row, what, detail]) => `(${row}) ${what} ${JSON.stringify(detail)}`);
      evidence.push(`${id} 1440x900 ${failures.length ? 'FAIL' : 'ok'}${failures.length ? ': ' + details[id].join('; ').slice(0, 260) : ''}`);
    }
    tally(control.wanted(rows, details), control.name, evidence);
  }
  // L5 (f): a case list that does not match. The real list of one run, with
  // one line dropped, one added and one printed twice.
  const wanted = fs.readFileSync(CASES, 'utf8').split('\n').filter(Boolean);
  const compare = reported => [
    ...wanted.filter(line => !reported.includes(line)).map(line => `missing: ${line}`),
    ...[...new Set(reported)].filter(line => !wanted.includes(line)).map(line => `extra: ${line}`),
    ...[...new Set(reported)].filter(line => reported.filter(other => other === line).length > 1).map(line => `repeated: ${line}`),
  ];
  const victim = wanted[40], stranger = '/ninth\tninth\t1440x900';
  for (const [name, reported, want] of [
    ['L5 (f) the case list as it is passes', wanted, ''],
    ['L5 (f) one line dropped is named', wanted.filter(line => line !== victim), `missing: ${victim}`],
    ['L5 (f) one line added is named', [...wanted, stranger], `extra: ${stranger}`],
    ['L5 (f) one line printed twice is named', [...wanted, victim], `repeated: ${victim}`],
  ]) { const named = compare(reported); tally(named.join('|') === want, name, [named.length ? named.join(' | ').replace(/\t/g, ' ') : 'no line named']); }
  return { good, wrong };
}

// ---- L6: two captures of the 174 cases, compared ------------------------------
export function compare(before, after, print = line => console.log(line)) {
  const wanted = fs.readFileSync(CASES, 'utf8').split('\n').filter(Boolean);
  const read = directory => new Map(fs.readdirSync(directory).filter(name => name.endsWith('.json')).map(name => { const record = JSON.parse(fs.readFileSync(path.join(directory, name), 'utf8')); return [record.case, { ...record, png: fs.readFileSync(path.join(directory, name.replace(/\.json$/, '.png'))) }]; }));
  const a = read(before), b = read(after);
  // L6's rule for a picture is a rule of the page's height, so every capture
  // is held to it here. This is a guard: the capture decides by height alone
  // and cannot cut a short page today, and this is what says so, by name, if a
  // later capture can. It reads three things. The height the capture measured,
  // which is what it decided by. The picture's own height. And, because that
  // measurement is taken before the picture settles and a page can still move
  // (one did, by 21 px), what was measured after: a whole picture is the page
  // as pictured, and a picture in part must have an element reaching below the
  // cut.
  const tallOf = png => png.readUInt32BE(20);
  const reach = record => Object.values(record.elements).reduce((low, value) => { const [, y, , h] = value.split(' | ')[0].split(' ').map(Number); return Math.max(low, y + h); }, 0);
  const against = record => {
    const tall = record.tall, pictured = tallOf(record.png);
    if (!Number.isFinite(tall)) return 'no page height was recorded';
    if (record.shot === 'whole page') return tall > TALLEST ? `pictured whole though its page was measured at ${tall} px, over ${TALLEST}` : pictured > TALLEST ? `pictured whole at ${pictured} px, over ${TALLEST}` : null;
    if (record.shot === `first ${TALLEST} px`) return tall <= TALLEST ? `pictured in part though its page is ${tall} px, not over ${TALLEST}` : pictured !== TALLEST ? `pictured to ${pictured} px, not ${TALLEST}` : reach(record) <= TALLEST ? `pictured in part though its lowest element ends at ${reach(record)} px, not below ${TALLEST}` : null;
    return `pictured as "${record.shot}", which is neither the whole page nor its first ${TALLEST} px`;
  };
  let cases = 0, elements = 0, differing = 0, pictures = 0, identities = 0, empty = 0, unsettled = 0, unruly = 0;
  const part = [];
  for (const name of wanted) {
    const one = a.get(name), two = b.get(name);
    if (!one || !two) { print(`FAIL not captured on both sides: ${name.replace(/\t/g, ' ')}`); identities++; continue; }
    cases++;
    const paths = Object.keys(one.elements), other = Object.keys(two.elements);
    if (!paths.length || !other.length) { empty++; print(`FAIL no element: ${name.replace(/\t/g, ' ')}`); }
    const gone = paths.filter(key => !(key in two.elements)), came = other.filter(key => !(key in one.elements));
    if (gone.length || came.length) { identities++; print(`FAIL element identities differ: ${name.replace(/\t/g, ' ')} ${JSON.stringify({ gone: gone.slice(0, 3), came: came.slice(0, 3) })}`); }
    for (const key of paths) {
      if (!(key in two.elements)) continue;
      elements++;
      if (one.elements[key] !== two.elements[key]) { differing++; if (differing <= 8) print(`DIFF ${name.replace(/\t/g, ' ')} ${key}\n    before ${one.elements[key]}\n    after  ${two.elements[key]}`); }
    }
    const said = name.replace(/\t/g, ' ');
    let broke = false;
    for (const [side, record] of [['before', one], ['after', two]]) { const why = against(record); if (why) { broke = true; print(`FAIL picture against the height rule (${side}): ${said}: ${why}`); } }
    if (one.shot !== two.shot) { broke = true; print(`FAIL the two sides were not pictured by one rule: ${said}: before "${one.shot}" at ${one.tall} px, after "${two.shot}" at ${two.tall} px`); }
    if (broke) unruly++;
    else if (one.shot === 'whole page') { for (const [side, record] of [['before', one], ['after', two]]) if (tallOf(record.png) !== record.tall) print(`NOTE ${said} (${side}): measured at ${record.tall} px before its picture and pictured whole at ${tallOf(record.png)} px; the page moved while the picture settled`); }
    else part.push(`PART ${said}: page ${two.tall} px tall, pictured to its first ${TALLEST} px; ${paths.length} elements, all compared`);
    if (!one.settled || !two.settled) { unsettled++; print(`FAIL a picture that never came out the same twice: ${name.replace(/\t/g, ' ')}`); }
    if (!one.png.equals(two.png)) { pictures++; if (pictures <= 8) print(`DIFF screenshot ${name.replace(/\t/g, ' ')}`); }
  }
  for (const line of part) print(line);
  print(`compared: ${cases} cases, ${elements} elements; ${identities} cases whose element identities differ, ${empty} cases with no element; ${differing} elements differing in box or computed property; ${pictures} pictures differing; ${cases - part.length - unruly} cases pictured whole, ${part.length} in part (named above, each taller than ${TALLEST} px), ${unruly} against the height rule; ${unsettled} pictures that never settled`);
  return cases === wanted.length && elements > 0 && !identities && !empty && !differing && !pictures && !unsettled && !unruly;
}
