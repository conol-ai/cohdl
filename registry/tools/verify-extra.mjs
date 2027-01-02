// Supplemental browser verification suite for PLAN.md §4 (R0–R5).
// Exercises all new and previously uncovered branches across 1440×900, 1024×768,
// and 390×844 (plus default/reduced motion on changed views) using local
// fixtures only, keeping the historical 174-case sweep and 1,107-assertion
// verify.mjs contracts completely intact.
import { createRequire } from 'node:module';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import * as fx from '../test/fixtures/sweep.ts';

const require = createRequire(import.meta.url);
const SITE = process.env.REGISTRY_URL || 'http://127.0.0.1:15422';
const OUT = process.env.REVIEW_OUT || '/tmp/cohdl-registry-extra';
const SHOTS = path.join(OUT, 'extra');
const WIDTHS = [[1440, 900], [1024, 768], [390, 844]];

let checks = 0;
let failures = 0;
let blocksRun = 0;
const blocks = [];
const report = [];

function check(ok, name, detail) {
  checks++;
  if (!ok) {
    failures++;
    console.log('FAIL', name, JSON.stringify(detail ?? ''));
  }
  report.push({ name, ok: !!ok, detail: ok ? undefined : detail });
}

function block(name, run) {
  blocks.push({ name, run });
}

// 1x1 valid PNG bytes (local fixture for sibling Markdown image test).
const TINY_PNG = Buffer.from(
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+X2dIAAAAASUVORK5CYII=',
  'base64',
);

// Build a minimal valid binary GLB (glTF 2.0) containing one triangle mesh and
// provenance in asset.extras. Zero external assets or network needed.
function buildTinyGlb() {
  const positions = new Float32Array([0, 0, 0, 2, 0, 0, 0, 2, 1]);
  const binRaw = Buffer.from(positions.buffer);
  const binPad = (4 - (binRaw.length % 4)) % 4;
  const binBuf = Buffer.concat([binRaw, Buffer.alloc(binPad)]);
  const gltf = {
    asset: {
      version: '2.0',
      extras: {
        source_sha256: '0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef',
        converter: 'cohdl-test-glb',
        converter_version: '1.0.0',
        triangles: 1,
      },
    },
    scene: 0,
    scenes: [{ nodes: [0] }],
    nodes: [{ mesh: 0 }],
    meshes: [{ primitives: [{ attributes: { POSITION: 0 } }] }],
    buffers: [{ byteLength: binRaw.length }],
    bufferViews: [{ buffer: 0, byteOffset: 0, byteLength: binRaw.length, target: 34962 }],
    accessors: [{
      bufferView: 0,
      componentType: 5126,
      count: 3,
      type: 'VEC3',
      min: [0, 0, 0],
      max: [2, 2, 1],
    }],
  };
  const jsonRaw = Buffer.from(JSON.stringify(gltf), 'utf8');
  const jsonPad = (4 - (jsonRaw.length % 4)) % 4;
  const jsonBuf = Buffer.concat([jsonRaw, Buffer.alloc(jsonPad, 0x20)]);
  const totalLen = 12 + 8 + jsonBuf.length + 8 + binBuf.length;
  const out = Buffer.alloc(totalLen);
  let o = 0;
  out.writeUInt32LE(0x46546c67, o); o += 4;
  out.writeUInt32LE(2, o); o += 4;
  out.writeUInt32LE(totalLen, o); o += 4;
  out.writeUInt32LE(jsonBuf.length, o); o += 4;
  out.writeUInt32LE(0x4e4f534a, o); o += 4;
  jsonBuf.copy(out, o); o += jsonBuf.length;
  out.writeUInt32LE(binBuf.length, o); o += 4;
  out.writeUInt32LE(0x004e4942, o); o += 4;
  binBuf.copy(out, o);
  return out;
}

const TINY_GLB = buildTinyGlb();

// Local fixture package containing all 8 ApiDocsItem kinds + multi-doc Markdown.
const ALL_KINDS_PKG = {
  name: '@contrib/allkinds',
  tier: 'contrib',
  created_at: '2026-11-01T00:00:00Z',
  versions: [
    {
      version: '1.0.0',
      hash: 'sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',
      size: 4096,
      published_at: '2026-11-10T12:00:00Z',
      description: 'Fixture package exercising every API kind, document, and body state.',
      license: 'MIT',
      repository: 'https://github.com/conol-ai/cohdl',
      docs: ['docs/README.md', 'docs/guide.md', 'docs/notes.txt', 'docs/datasheet.pdf'],
      api_docs: true,
    },
  ],
};

const ALL_KINDS_API = {
  schema_version: 2,
  generator: 'cohdl 0.11.0',
  package: {
    name: '@contrib/allkinds',
    version: '1.0.0',
    root: 'contrib_allkinds',
  },
  dependencies: [{ name: 'std', version: '0.3.0', root: 'std' }],
  items: [
    {
      fq: 'contrib_allkinds::SensorTrait',
      name: 'SensorTrait',
      kind: 'trait',
      pub: true,
      module: 'contrib_allkinds',
      file: 'src/lib.cohdl',
      line: 4,
      intent: 'Common I2C sensor interface.',
      trait: {
        designator_prefix: 'U',
        pins: [{ name: 'SDA', obligation: 'required' }, { name: 'INT', obligation: 'optional' }],
        specs: [{ name: 'supply_v', type: 'Voltage' }],
      },
    },
    {
      fq: 'contrib_allkinds::DualSensor',
      name: 'DualSensor',
      kind: 'device',
      pub: true,
      module: 'contrib_allkinds',
      file: 'src/lib.cohdl',
      line: 18,
      intent: 'Dual-variant sensor with an optional interrupt pin.',
      device: {
        designator_prefix: 'U',
        variants: ['SOIC8', 'QFN10'],
        generics: [{ name: 'ADDR', bound: { const: 'Int' }, default: 1 }],
        pins: [
          {
            variant: 'SOIC8',
            pins: [
              { name: 'VDD', obligation: 'required', numbers: ['1'], role: 'power_in' },
              { name: 'GND', obligation: 'required', numbers: ['2'], role: 'power_in' },
              { name: 'SDA', obligation: 'required', numbers: ['3'], role: 'bidirectional' },
              { name: 'INT', obligation: 'optional', numbers: ['4'], role: 'output' },
            ],
          },
          {
            variant: 'QFN10',
            pins: [
              { name: 'VDD', obligation: 'required', numbers: ['1', '10'], role: 'power_in' },
              { name: 'GND', obligation: 'required', numbers: ['5'], role: 'power_in' },
              { name: 'SDA', obligation: 'required', numbers: ['6'], role: 'bidirectional' },
              { name: 'ALERT', obligation: 'optional', numbers: ['9'], role: 'output' },
            ],
          },
        ],
        specs: [
          { variant: 'SOIC8', fields: [{ name: 'supply_v', value: '3.3V' }] },
          { variant: 'QFN10', fields: [{ name: 'supply_v', value: '1.8V' }] },
        ],
      },
    },
    {
      fq: 'contrib_allkinds::SENSOR_A',
      name: 'SENSOR_A',
      kind: 'part',
      pub: true,
      module: 'contrib_allkinds',
      file: 'src/lib.cohdl',
      line: 42,
      part: {
        device: 'contrib_allkinds::DualSensor',
        args: ['3.3V'],
        variant: 'SOIC8',
        primary: {
          fields: [
            { name: 'mfr', value: 'Acme Semi' },
            { name: 'mpn', value: 'ACM-1000' },
          ],
          footprint: 'contrib_allkinds::FP_TEST',
          suppliers: [{ supplier: 'lcsc', pn: 'C12345', at: ['0mm', '0mm'], rotate: 0 }],
        },
        alts: [
          {
            fields: [
              { name: 'mfr', value: 'Beta Corp' },
              { name: 'mpn', value: 'BTA-1000' },
            ],
            footprint: 'contrib_allkinds::FP_TEST',
            suppliers: [],
          },
        ],
      },
    },
    {
      fq: 'contrib_allkinds::PAD_INSET',
      name: 'PAD_INSET',
      kind: 'pad',
      pub: true,
      module: 'contrib_allkinds',
      file: 'src/pads.cohdl',
      line: 3,
      pad: {
        shape: 'rect',
        size: ['1.20', '0.60'],
        layer: 'top',
        plating: 'smd',
        paste: { inset: ['0', '0.1', '0.2', '0.3'] },
      },
    },
    {
      fq: 'contrib_allkinds::FP_TEST',
      name: 'FP_TEST',
      kind: 'footprint',
      pub: true,
      module: 'contrib_allkinds',
      file: 'src/fp.cohdl',
      line: 10,
      footprint: {
        placeholder: false,
        pads: [
          { number: '1', pad: 'contrib_allkinds::PAD_INSET', x: '-1.5', y: '-0.65' },
          { number: '2', pad: 'contrib_allkinds::PAD_INSET', x: '-1.5', y: '0.65' },
          { number: '3', pad: 'contrib_allkinds::PAD_INSET', x: '1.5', y: '0.65' },
          { number: '4', pad: 'contrib_allkinds::PAD_INSET', x: '1.5', y: '-0.65' },
        ],
        courtyard: { shape: 'rect', at: ['0', '0'], size: ['4.60', '2.40'] },
      },
    },
    {
      fq: 'contrib_allkinds::FP_EMPTY',
      name: 'FP_EMPTY',
      kind: 'footprint',
      pub: true,
      module: 'contrib_allkinds',
      file: 'src/fp.cohdl',
      line: 30,
      footprint: { placeholder: true, pads: [] },
    },
    {
      fq: 'contrib_allkinds::wire_bus',
      name: 'wire_bus',
      kind: 'fn',
      pub: true,
      module: 'contrib_allkinds',
      file: 'src/lib.cohdl',
      line: 60,
      fn: {
        generics: [{ name: 'N', bound: { const: 'Int' }, default: 2 }],
        params: [{ name: 'bus', type: { kind: 'pin' } }],
      },
      body_source: 'for i in 0..N {\n  net _: bus\n}',
    },
    {
      fq: 'contrib_allkinds::SensorBank',
      name: 'SensorBank',
      kind: 'subdesign',
      pub: true,
      module: 'contrib_allkinds',
      file: 'src/lib.cohdl',
      line: 72,
      subdesign: {
        generics: [{ name: 'N', bound: { const: 'Int' }, default: 2 }],
        ports: [
          { name: 'VCC', obligation: 'required' },
          { name: 'INT', obligation: 'optional' },
        ],
      },
      body_source: 'inst s: DualSensor\nnet _: VCC -- s.VDD',
    },
    {
      fq: 'DemoBoard',
      name: 'DemoBoard',
      kind: 'design',
      pub: true,
      module: 'contrib_allkinds',
      file: 'src/lib.cohdl',
      line: 90,
      design: {},
      body_source: 'inst bank: SensorBank<2>',
    },
  ],
  impls: [
    {
      trait: 'contrib_allkinds::SensorTrait',
      device: 'contrib_allkinds::DualSensor',
      file: 'src/lib.cohdl',
      line: 35,
    },
  ],
  foreign: [],
};

const ALL_KINDS_MODELS = {
  package: '@contrib/allkinds',
  version: '1.0.0',
  source: 'api-docs',
  status_document: null,
  lands: [
    {
      file: 'src/fp.cohdl',
      name: 'FP_TEST',
      state: 'model',
      path: 'models/fp_test.step',
      transform: { at: [0, 0, 0], rotate: [0, 0, 0] },
      blob: { offset: 512, size: 1234 },
      viewable: true,
    },
    {
      file: 'src/fp.cohdl',
      name: 'FP_EMPTY',
      state: 'none',
    },
  ],
};

const LONG_README = `# AllKinds Package

A long technical README exercising Markdown headings, lists, blockquotes, tables, code blocks, sibling links, and images.

## Wiring notes

- Connect \`VDD\` with a 100 nF decoupling capacitor.
- Pull \`SDA\` up with 4.7 kOhm.

1. Verify footprint courtyard clearance.
2. Check 3D body placement.

> Publisher raw HTML must never execute: <script>window.__xss = 1</script><b>literal</b>

See [the companion guide](guide.md) for calibration steps.

![Pinout diagram](img/pinout.png)

\`\`\`cohdl
inst sensor_with_a_deliberately_long_identifier_name_that_forces_horizontal_scroll_inside_the_bounded_code_block_at_390px: DualSensor
\`\`\`

| Parameter | Minimum | Typical | Maximum | Conditions and measurement notes for wide mobile table scrolling |
| --- | --- | --- | --- | --- |
| Supply voltage | 1.71 V | 3.30 V | 3.60 V | Measured across full industrial temperature range |
| I2C clock | 10 kHz | 400 kHz | 1000 kHz | Fast-mode plus with 100 pF bus capacitance |
`;

const GUIDE_MD = `# Companion Guide\n\nCalibration takes two readings at ambient temperature.\n`;

const LIB_SOURCE = `// Fixture CoHDL source\npart SENSOR_A {\n  device: DualSensor\n}\n`;

// Exact DESIGN.md §5.15 alert frame + Sub heading predicate matching tools/sweep.mjs.
async function inspectAlert515(page, selector = '.error[role="alert"]') {
  return page.evaluate((sel) => {
    const el = document.querySelector(sel);
    if (!el) return { found: false, ok: false };
    const probe = document.body.appendChild(document.createElement('span'));
    probe.style.color = 'var(--bad)';
    const badRgb = getComputedStyle(probe).color;
    probe.style.color = 'var(--tx)';
    const txRgb = getComputedStyle(probe).color;
    probe.remove();

    const style = getComputedStyle(el);
    const ground = style.backgroundColor !== 'rgba(0, 0, 0, 0)' && style.backgroundColor !== 'transparent';
    const border = ['Top', 'Right', 'Bottom', 'Left'].some(
      (side) => parseFloat(style[`border${side}Width`]) > 0 && style[`border${side}Style`] !== 'none',
    );
    const layers = style.boxShadow === 'none'
      ? []
      : style.boxShadow.split(/,(?![^(]*\))/).map((s) => s.trim());
    const topRuleOnly =
      el.matches('.error[role="alert"]') &&
      !ground &&
      !border &&
      layers.length === 1 &&
      (layers[0] === `${badRgb} 0px 2px 0px 0px inset` || layers[0] === `inset 0px 2px 0px 0px ${badRgb}`);

    const h2 = el.querySelector('h2');
    const hs = h2 ? getComputedStyle(h2) : null;
    const h2Ok = !!hs && hs.color === badRgb && hs.fontSize === '18px' && hs.fontWeight === '600';

    const bodySize = getComputedStyle(document.body).fontSize;
    const p = el.querySelector('p');
    const ps = p ? getComputedStyle(p) : null;
    const pOk = !!ps && ps.color === txRgb && ps.fontSize === bodySize;

    return {
      found: true,
      ok: topRuleOnly && h2Ok,
      topRuleOnly,
      h2Ok,
      pOk,
      badRgb,
      txRgb,
      ground,
      border,
      layers,
      h2Color: hs?.color ?? null,
      h2Size: hs?.fontSize ?? null,
      h2Weight: hs?.fontWeight ?? null,
      pColor: ps?.color ?? null,
      pSize: ps?.fontSize ?? null,
      pText: p?.textContent ?? null,
    };
  }, selector);
}

async function openContext(browser, width = 1440, height = 900, reducedMotion = 'reduce') {
  const context = await browser.newContext({ viewport: { width, height }, reducedMotion });
  await context.addInitScript(() => {
    window.__cspViolations = [];
    document.addEventListener('securitypolicyviolation', (e) => {
      window.__cspViolations.push({
        directive: e.violatedDirective,
        blocked: e.blockedURI,
      });
    });
  });
  // Stub pre-existing GA script/beacon from index.html so offline tests stay local
  // while still failing on any other external network request.
  await context.route(/^https:\/\/www\.(googletagmanager|google-analytics)\.com\//, (r) =>
    r.fulfill({ status: 200, contentType: 'application/javascript', body: '' }),
  );
  const page = await context.newPage();
  const pageErrors = [];
  const consoleErrors = [];
  const externalRequests = [];
  page.on('pageerror', (e) => pageErrors.push(e.message));
  page.on('console', (msg) => {
    if (msg.type() === 'error') consoleErrors.push(msg.text());
  });
  page.on('request', (req) => {
    const u = new URL(req.url());
    const isGa = u.hostname === 'www.googletagmanager.com' || u.hostname === 'www.google-analytics.com';
    if (u.origin !== new URL(SITE).origin && !u.protocol.startsWith('data:') && !isGa) {
      externalRequests.push(req.url());
    }
  });
  return { context, page, pageErrors, consoleErrors, externalRequests };
}

// Measure a delayed polite status on a paused Playwright clock (DESIGN.md §5.14):
// empty at 250 ms after mount, expected text at 400 ms after mount.
async function checkDelayedStatus(page, url, selector, expectedText, label) {
  await page.clock.install({ time: new Date('2026-12-09T00:00:00Z') });
  await page.clock.pauseAt(new Date('2026-12-09T00:00:01Z'));
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  let mounted = false;
  for (let step = 0; step < 400; step++) {
    if ((await page.locator(selector).count()) > 0) {
      mounted = true;
      break;
    }
    await page.clock.runFor(5);
  }
  if (mounted) await page.clock.runFor(240);
  const at250 = mounted ? ((await page.locator(selector).first().textContent())?.trim() ?? '') : '<missing>';
  if (mounted) await page.clock.runFor(165);
  let at400 = '';
  for (let tries = 0; tries < 40; tries++) {
    at400 = (await page.locator(selector).first().textContent())?.trim() ?? '';
    if (at400.includes(expectedText)) break;
    await new Promise((res) => setTimeout(res, 25));
  }
  await page.clock.resume();
  check(
    mounted && at250 === '' && at400.includes(expectedText),
    label,
    { mounted, at250, at400 },
  );
}

async function assertClean(ctx, label, { allowHttpStatus = false } = {}) {
  const csp = await ctx.page.evaluate(() => window.__cspViolations || []).catch(() => []);
  const unexpectedConsole = allowHttpStatus
    ? ctx.consoleErrors.filter((m) => !/^Failed to load resource: the server responded with a status of \d+/.test(m))
    : ctx.consoleErrors;
  check(
    ctx.pageErrors.length === 0 &&
    unexpectedConsole.length === 0 &&
    csp.length === 0 &&
    ctx.externalRequests.length === 0,
    `${label}: zero page/console/CSP/external-network errors`,
    {
      pageErrors: ctx.pageErrors,
      unexpectedConsole,
      csp,
      externalRequests: ctx.externalRequests,
    },
  );
}

async function setupAllKindsRoutes(page, overrides = {}) {
  await page.route('**/api/packages/%40contrib%2Fallkinds', (r) =>
    r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(overrides.pkg ?? ALL_KINDS_PKG) }),
  );
  await page.route('**/api/lands?*', (r) => {
    if (overrides.lands) return overrides.lands(r);
    const url = new URL(r.request().url());
    if (url.searchParams.get('pkg') === '@contrib/allkinds') {
      return r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(overrides.api ?? ALL_KINDS_API) });
    }
    return r.continue();
  });
  await page.route('**/api/apidocs?*', (r) => {
    if (overrides.apidocs) return overrides.apidocs(r);
    const url = new URL(r.request().url());
    if (url.searchParams.get('pkg') === '@contrib/allkinds') {
      return r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(overrides.api ?? ALL_KINDS_API) });
    }
    return r.continue();
  });
  await page.route('**/api/models?*', (r) => {
    if (overrides.models) return overrides.models(r);
    const url = new URL(r.request().url());
    if (url.searchParams.get('pkg') === '@contrib/allkinds') {
      return r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(overrides.modelsBody ?? ALL_KINDS_MODELS) });
    }
    return r.continue();
  });
  await page.route('**/api/doc?*', (r) => {
    if (overrides.doc) return overrides.doc(r);
    const url = new URL(r.request().url());
    if (url.searchParams.get('pkg') !== '@contrib/allkinds') return r.continue();
    const p = url.searchParams.get('path');
    if (p === 'docs/README.md') return r.fulfill({ status: 200, contentType: 'text/markdown; charset=utf-8', body: LONG_README });
    if (p === 'docs/guide.md') return r.fulfill({ status: 200, contentType: 'text/markdown; charset=utf-8', body: GUIDE_MD });
    if (p === 'docs/notes.txt') return r.fulfill({ status: 200, contentType: 'text/plain; charset=utf-8', body: 'Plain text errata line 1\nLine 2\n' });
    if (p === 'docs/img/pinout.png') return r.fulfill({ status: 200, contentType: 'image/png', body: TINY_PNG });
    if (p === 'src/lib.cohdl') return r.fulfill({ status: 200, contentType: 'text/plain; charset=utf-8', body: LIB_SOURCE });
    return r.fulfill({ status: 404, contentType: 'application/json', body: JSON.stringify({ error: `not found: ${p}` }) });
  });
  await page.route('**/api/model-mesh?*', (r) => {
    if (overrides.mesh) return overrides.mesh(r);
    return r.fulfill({ status: 200, contentType: 'model/gltf-binary', body: TINY_GLB });
  });
  await page.route((u) => u.pathname === '/search', (r) =>
    r.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ query: '', parts: { results: [], has_more: false }, packages: { results: [], has_more: false } }),
    }),
  );
}

// ---- R1: ErrorState §5.15, negative controls, failed package h1, index retry -
block('R1 error alert §5.15 frame/color, negative controls, failed package h1, index failure/retry', async (browser) => {
  for (const [w, h] of WIDTHS) {
    const ctx = await openContext(browser, w, h, 'reduce');
    const { page } = ctx;
    try {
      await page.route('**/api/packages/missing-pkg', (r) =>
        r.fulfill({ status: 404, contentType: 'application/json', body: JSON.stringify({ error: 'package not found' }) }),
      );
      await page.goto(`${SITE}/package/missing-pkg`, { waitUntil: 'domcontentloaded' });
      await page.waitForSelector('.error[role="alert"]');
      const alertCheck = await inspectAlert515(page);
      check(
        alertCheck.ok && alertCheck.pOk,
        `R1 ${w} ErrorState matches exact §5.15 single top rule, Sub --bad heading, and Body message`,
        alertCheck,
      );
      const failedStyle = await page.evaluate(() => {
        const h1 = document.querySelector('h1');
        const wrap = h1?.closest('.wrap');
        const h1s = getComputedStyle(h1);
        const edge = wrap.getBoundingClientRect().left + parseFloat(getComputedStyle(wrap).paddingLeft);
        return {
          h1Font: h1s.fontFamily,
          h1Size: h1s.fontSize,
          h1Line: h1s.lineHeight,
          h1LeftDiff: Math.abs(h1.getBoundingClientRect().left - edge),
          overflow: document.documentElement.scrollWidth - innerWidth,
        };
      });
      await page.goto(`${SITE}/package/@contrib/rtc`, { waitUntil: 'domcontentloaded' });
      await page.waitForSelector('.pkghead h1');
      const loadedH1 = await page.evaluate(() => {
        const s = getComputedStyle(document.querySelector('.pkghead h1'));
        return { font: s.fontFamily, size: s.fontSize, line: s.lineHeight };
      });
      check(
        failedStyle.h1Font === loadedH1.font && failedStyle.h1Size === loadedH1.size &&
        failedStyle.h1Line === loadedH1.line && failedStyle.h1LeftDiff <= 0.5 &&
        failedStyle.overflow === 0,
        `R1 ${w} failed package h1 matches loaded .pkghead h1 geometry without overflow`,
        { failedStyle, loadedH1 },
      );
      if (w === 1440 || w === 390) {
        await page.goto(`${SITE}/package/missing-pkg`, { waitUntil: 'domcontentloaded' });
        await page.waitForSelector('.error[role="alert"]');
        await page.screenshot({ path: path.join(SHOTS, `r1-failed-pkg-${w}.png`) });
      }
      await assertClean(ctx, `R1 failed package ${w}`, { allowHttpStatus: true });
    } finally {
      await ctx.context.close();
    }
  }

  // Exact §5.15 negative controls: missing shadow, side stripe, extra outer shadow, wrong heading.
  const negCases = [
    ['missing shadow', '.error { box-shadow: none !important; }'],
    ['side stripe', '.error { box-shadow: inset 2px 0 0 var(--bad) !important; }'],
    ['extra outer shadow', '.error { box-shadow: inset 0 2px 0 var(--bad), 0 8px 20px rgba(0, 0, 0, 0.4) !important; }'],
    ['wrong heading color/size', '.error > h2 { color: var(--tx) !important; font-size: 15px !important; }'],
  ];
  for (const [label, css] of negCases) {
    const ctx = await openContext(browser, 1440, 900, 'reduce');
    try {
      await ctx.page.route('**/api/me', (r) =>
        r.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ error: 'session error' }) }),
      );
      await ctx.page.goto(`${SITE}/account`, { waitUntil: 'domcontentloaded' });
      await ctx.page.waitForSelector('.error[role="alert"]');
      const baseline = await inspectAlert515(ctx.page);
      await ctx.page.addStyleTag({ content: css });
      const mutated = await inspectAlert515(ctx.page);
      check(
        baseline.ok && !mutated.ok,
        `R1 §5.15 negative control rejects ${label}`,
        { baseline, mutated },
      );
      await assertClean(ctx, `R1 negative control (${label})`, { allowHttpStatus: true });
    } finally {
      await ctx.context.close();
    }
  }

  // Index failure (500 on /api/search) + §5.15 alert + Retry recovery.
  const idxCtx = await openContext(browser, 1440, 900, 'reduce');
  try {
    let failIndex = true;
    await idxCtx.page.route('**/api/search?*', (r) => {
      if (failIndex) {
        return r.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ error: 'index unavailable' }) });
      }
      return r.continue();
    });
    await idxCtx.page.goto(`${SITE}/`, { waitUntil: 'domcontentloaded' });
    await idxCtx.page.waitForSelector('.idx .error[role="alert"]');
    const idxAlert = await inspectAlert515(idxCtx.page, '.idx .error[role="alert"]');
    check(
      idxAlert.ok && idxAlert.pOk && idxAlert.pText?.includes('index unavailable'),
      'R1 / index failure renders §5.15 alert with retry',
      idxAlert,
    );
    failIndex = false;
    await idxCtx.page.locator('.idx .error button', { hasText: 'Try again' }).click();
    await idxCtx.page.waitForSelector('.idx__tbl');
    const rowCount = await idxCtx.page.locator('.idx__tbl tbody th[scope="row"]').count();
    check(rowCount === 69, 'R1 / index Retry recovers all 69 packages', { rowCount });
    await assertClean(idxCtx, 'R1 index failure/retry', { allowHttpStatus: true });
  } finally {
    await idxCtx.context.close();
  }
});

// ---- R2: Pending, delayed status, model lookup states, empty/missing/fallback -
block('R2 pending, 250/400ms model/geometry status, unmatched model unknown, failure/retry, empty/missing', async (browser) => {
  const hold = () => {};

  // 1. Held /api/lands (geometry) -> delayed polite status empty at 250ms, visible at 400ms.
  const cGeom = await openContext(browser, 1440, 900, 'reduce');
  try {
    await setupAllKindsRoutes(cGeom.page, { lands: hold });
    await checkDelayedStatus(
      cGeom.page,
      `${SITE}/package/@contrib/allkinds`,
      '.ov__main [role="status"][aria-live="polite"]',
      'Loading package overview',
      'R2 held /api/lands delays polite status (empty at 250ms, shown at 400ms)',
    );
    await assertClean(cGeom, 'R2 held geometry');
  } finally {
    await cGeom.context.close();
  }

  // 2. Held /api/models -> a footprint's page says "checking" and still draws.
  const cModHold = await openContext(browser, 1440, 900, 'reduce');
  try {
    await setupAllKindsRoutes(cModHold.page, { models: hold });
    await cModHold.page.goto(`${SITE}/package/@contrib/allkinds?view=api&item=contrib_allkinds%3A%3AFP_TEST`, { waitUntil: 'domcontentloaded' });
    await cModHold.page.waitForSelector('.fp__view svg');
    const held = await cModHold.page.evaluate(() => ({
      chip: document.querySelector('.fp__state .chip')?.textContent?.trim(),
      pads: document.querySelectorAll('.fp__view svg .pads > *').length,
    }));
    check(held.chip === 'checking' && held.pads > 0, 'R2 held /api/models: FootprintPage says checking and keeps its drawing', held);
    await assertClean(cModHold, 'R2 held models');
  } finally {
    await cModHold.context.close();
  }

  // 3. Completed /api/models (HTTP 200, source-scan, lands: []) -> "unknown" (NEVER "checking"!).
  const cUnmatched = await openContext(browser, 1440, 900, 'reduce');
  try {
    await setupAllKindsRoutes(cUnmatched.page, {
      modelsBody: {
        package: '@contrib/allkinds',
        version: '1.0.0',
        source: 'source-scan',
        status_document: null,
        lands: [],
      },
    });
    await cUnmatched.page.goto(`${SITE}/package/@contrib/allkinds?view=api&item=contrib_allkinds%3A%3AFP_TEST`, { waitUntil: 'domcontentloaded' });
    await cUnmatched.page.waitForFunction(() => !['', 'checking'].includes(document.querySelector('.fp__state .chip')?.textContent?.trim() ?? ''));
    const fpUnmatched = await cUnmatched.page.evaluate(() => ({
      chip: document.querySelector('.fp__state .chip')?.textContent?.trim() ?? '',
      stateDd: document.querySelector('.fp__facts dl dd')?.textContent?.trim() ?? '',
      reason: document.querySelector('.reason')?.innerText ?? '',
      alerts: document.querySelectorAll('[role="alert"]').length,
    }));
    check(
      fpUnmatched.chip === 'unknown' &&
      fpUnmatched.stateDd === 'unknown' &&
      fpUnmatched.reason.includes('Body state is unknown') &&
      fpUnmatched.alerts === 0,
      'R2 completed /api/models with lands:[] renders neutral unknown (not checking) on FootprintPage',
      fpUnmatched,
    );
    await assertClean(cUnmatched, 'R2 completed unmatched models');
  } finally {
    await cUnmatched.context.close();
  }

  // 4. Failed /api/models (500): no business of a package page; Retry recovery on FootprintPage.
  const cModErr = await openContext(browser, 1440, 900, 'reduce');
  try {
    let failModels = true, modelRequests = 0;
    await setupAllKindsRoutes(cModErr.page, {
      models: (r) => {
        modelRequests++;
        if (failModels) {
          return r.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ error: 'models unavailable' }) });
        }
        return r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(ALL_KINDS_MODELS) });
      },
    });
    // A package page shows no body states, so it neither asks for them nor
    // reports that they failed.
    await cModErr.page.goto(`${SITE}/package/@contrib/allkinds`, { waitUntil: 'domcontentloaded' });
    await cModErr.page.waitForSelector('.doc-article .md');
    const ovAlerts = await cModErr.page.locator('[role="alert"]').count();
    check(ovAlerts === 0 && modelRequests === 0, 'R2 a package page does not ask for body states', { ovAlerts, modelRequests });

    // FootprintPage failed /api/models -> Retry recovery.
    failModels = true;
    await cModErr.page.goto(`${SITE}/package/@contrib/allkinds?view=api&item=contrib_allkinds%3A%3AFP_TEST`, { waitUntil: 'domcontentloaded' });
    await cModErr.page.waitForSelector('.error[role="alert"]');
    const fpAlert = await inspectAlert515(cModErr.page);
    check(fpAlert.ok && fpAlert.pText?.includes('models unavailable'), 'R2 failed /api/models on FootprintPage shows §5.15 alert', fpAlert);
    failModels = false;
    await cModErr.page.locator('.error button', { hasText: 'Try again' }).click();
    await cModErr.page.waitForFunction(() => document.querySelector('.fp__state .chip')?.textContent?.trim() === '3D body');
    check(
      (await cModErr.page.locator('.fp__facts dl dd').first().textContent())?.trim() === 'model',
      'R2 failed /api/models Retry on FootprintPage recovers model state',
    );
    await assertClean(cModErr, 'R2 failed models retry', { allowHttpStatus: true });
  } finally {
    await cModErr.context.close();
  }

  // 5. api_docs:false, /api/apidocs 404 (null), SourceExcerpt empty, missing version/item/land, zero-pad footprint.
  const ctx = await openContext(browser, 1440, 900, 'reduce');
  const { page } = ctx;
  try {
    const noApiPkg = {
      ...ALL_KINDS_PKG,
      name: 'no-api-pkg',
      versions: [{ ...ALL_KINDS_PKG.versions[0], api_docs: false, docs: [] }],
    };
    await page.route('**/api/packages/no-api-pkg', (r) =>
      r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(noApiPkg) }),
    );
    await page.route('**/api/models?*', (r) =>
      new URL(r.request().url()).searchParams.get('pkg') === 'no-api-pkg'
        ? r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ package: 'no-api-pkg', version: '1.0.0', source: 'source-scan', status_document: null, lands: [] }) })
        : r.continue(),
    );
    await page.goto(`${SITE}/package/no-api-pkg?view=api`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.empty');
    await page.waitForTimeout(350);
    const noApiState = await page.evaluate(() => ({
      text: document.querySelector('main').innerText,
      loading: document.querySelectorAll('.loading').length,
      alerts: document.querySelectorAll('[role="alert"]').length,
    }));
    check(
      noApiState.text.includes('No API documentation was published') && noApiState.loading === 0 && noApiState.alerts === 0,
      'R2 api_docs:false settles with neutral empty state and no perpetual loading',
      noApiState,
    );

    // Empty docs list on ?view=documents.
    await page.goto(`${SITE}/package/no-api-pkg?view=documents`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.empty');
    check(
      (await page.locator('main').innerText()).includes('No reference documents were published'),
      'R3 empty docs list on ?view=documents settles neutrally',
    );

    // /api/apidocs 404 (null).
    const api404Pkg = {
      ...ALL_KINDS_PKG,
      name: 'api-404-pkg',
      versions: [{ ...ALL_KINDS_PKG.versions[0], api_docs: true, docs: [] }],
    };
    await page.route('**/api/packages/api-404-pkg', (r) =>
      r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(api404Pkg) }),
    );
    await page.route('**/api/apidocs?*', (r) =>
      new URL(r.request().url()).searchParams.get('pkg') === 'api-404-pkg'
        ? r.fulfill({ status: 404, contentType: 'application/json', body: JSON.stringify({ error: 'no apidocs' }) })
        : r.continue(),
    );
    await page.route('**/api/lands?*', (r) =>
      new URL(r.request().url()).searchParams.get('pkg') === 'api-404-pkg'
        ? r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ ...ALL_KINDS_API, items: [], dependencies: [] }) })
        : r.continue(),
    );
    await page.route('**/api/models?*', (r) =>
      new URL(r.request().url()).searchParams.get('pkg') === 'api-404-pkg'
        ? r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ package: 'api-404-pkg', version: '1.0.0', source: 'source-scan', status_document: null, lands: [] }) })
        : r.continue(),
    );
    await page.goto(`${SITE}/package/api-404-pkg?view=api`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.empty');
    check(
      (await page.locator('main').innerText()).includes('No API documentation is available'),
      'R2 /api/apidocs 404 (null) renders neutral empty state instead of blank pane',
    );

    // SourceExcerpt with no part/file and no dependencies.
    await page.goto(`${SITE}/package/api-404-pkg`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.ov__main');
    await page.waitForTimeout(350);
    const noSourceState = await page.evaluate(() => ({
      text: document.querySelector('.ov__main').innerText,
      loading: document.querySelectorAll('.ov__main .loading').length,
      tables: document.querySelectorAll('.ov__main table').length,
    }));
    check(
      noSourceState.text.includes('No part source file is indexed') &&
      noSourceState.text.includes('No package dependencies.') &&
      noSourceState.loading === 0 && noSourceState.tables === 0,
      'R2 SourceExcerpt without parts/dependencies settles cleanly with no spinner or empty table',
      noSourceState,
    );

    // Missing version.
    await page.goto(`${SITE}/package/@contrib/rtc?version=9.9.9`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.empty');
    const missingVerText = await page.locator('main').innerText();
    check(
      missingVerText.includes('9.9.9 is not published') && !missingVerText.includes('0.2.4 —'),
      'R2 missing version shows explicit not-published state instead of newest version',
      missingVerText.slice(0, 300),
    );

    // Missing item & missing land.
    await setupAllKindsRoutes(page);
    await page.goto(`${SITE}/package/@contrib/allkinds?view=api&item=contrib_allkinds%3A%3ANO_SUCH_ITEM`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.detail .empty');
    check(
      (await page.locator('.detail').innerText()).includes('contrib_allkinds::NO_SUCH_ITEM is not a declaration'),
      'R2 missing item param renders not-found declaration message',
    );
    await page.goto(`${SITE}/package/@contrib/allkinds?view=api&land=src%2Fnone.cohdl%3ANOPE`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.detail .empty');
    check(
      (await page.locator('.detail').innerText()).includes('src/none.cohdl:NOPE is not a declaration'),
      'R2 missing land param renders not-found declaration message',
    );

    // Empty LandDrawing (0 pads) + declared state: "none" ("not declared" distinct from "unknown").
    await page.goto(`${SITE}/package/@contrib/allkinds?view=api&item=contrib_allkinds%3A%3AFP_EMPTY`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.fp__view');
    await page.waitForFunction(() => !['', 'checking'].includes(document.querySelector('.fp__state .chip')?.textContent?.trim() ?? ''));
    const emptyFp = await page.evaluate(() => ({
      viewText: document.querySelector('.fp__view').innerText,
      svgs: document.querySelectorAll('.fp__view svg').length,
      padsText: document.querySelector('.fp__pads').innerText,
      usedByText: document.querySelector('.fp__facts').innerText,
      chip: document.querySelector('.fp__state .chip')?.textContent?.trim(),
      stateDd: document.querySelector('.fp__facts dl dd')?.textContent?.trim(),
    }));
    check(
      emptyFp.viewText.includes('No pad geometry declared') && emptyFp.svgs === 0 &&
      emptyFp.padsText.includes('No pad placements declared') &&
      emptyFp.usedByText.includes('No parts in this version reference this footprint') &&
      emptyFp.chip === 'not declared' && emptyFp.stateDd === 'none',
      'R2 zero-pad footprint shows visible fallback, empty pads, empty Used by, and declared none',
      emptyFp,
    );
    await assertClean(ctx, 'R2 empty/missing states', { allowHttpStatus: true });
  } finally {
    await ctx.context.close();
  }

  // 6. Footprint pending /api/apidocs & failed /api/apidocs & 413 /api/lands fallback & zero-package index.
  const cHeld = await openContext(browser, 1440, 900, 'reduce');
  try {
    await setupAllKindsRoutes(cHeld.page, { apidocs: hold });
    await cHeld.page.goto(`${SITE}/package/@contrib/allkinds?view=api&item=contrib_allkinds%3A%3AFP_TEST`, { waitUntil: 'domcontentloaded' });
    await cHeld.page.waitForSelector('.fp__facts');
    await cHeld.page.waitForTimeout(400);
    const heldUsedBy = await cHeld.page.locator('.fp__facts').innerText();
    check(
      heldUsedBy.includes('Loading referencing parts') && !heldUsedBy.includes('SENSOR_A'),
      'R2 footprint with pending /api/apidocs shows loading instead of /api/lands sample',
      heldUsedBy,
    );
    await assertClean(cHeld, 'R2 footprint pending apidocs');
  } finally {
    await cHeld.context.close();
  }

  const cErr = await openContext(browser, 1440, 900, 'reduce');
  try {
    await setupAllKindsRoutes(cErr.page, {
      apidocs: (r) => r.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ error: 'sidecar failed' }) }),
    });
    await cErr.page.goto(`${SITE}/package/@contrib/allkinds?view=api&item=contrib_allkinds%3A%3AFP_TEST`, { waitUntil: 'domcontentloaded' });
    await cErr.page.waitForSelector('.fp__facts [role="alert"]');
    const errUsedBy = await cErr.page.locator('.fp__facts [role="alert"]').innerText();
    check(
      errUsedBy.includes('sidecar failed'),
      'R2 footprint with failed /api/apidocs surfaces error alert in Used by',
      errUsedBy,
    );
    await assertClean(cErr, 'R2 footprint failed apidocs', { allowHttpStatus: true });
  } finally {
    await cErr.context.close();
  }

  const c413 = await openContext(browser, 1440, 900, 'reduce');
  try {
    await setupAllKindsRoutes(c413.page, {
      lands: (r) => r.fulfill({ status: 413, contentType: 'application/json', body: JSON.stringify({ error: 'too large' }) }),
    });
    await c413.page.goto(`${SITE}/package/@contrib/allkinds`, { waitUntil: 'domcontentloaded' });
    await c413.page.waitForSelector('.ov__main .code');
    check((await c413.page.locator('.ov__main h2').first().textContent())?.trim() === '1 parts, 1 devices', 'R2 413 /api/lands falls back to the full document and the Overview still renders');
    await assertClean(c413, 'R2 413 fallback', { allowHttpStatus: true });
  } finally {
    await c413.context.close();
  }

  // 6b. Failed /api/lands on Overview -> one §5.15 alert, Retry brings the excerpt.
  const cLandsErr = await openContext(browser, 1440, 900, 'reduce');
  try {
    let failLands = true;
    await setupAllKindsRoutes(cLandsErr.page, {
      lands: (r) => failLands
        ? r.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ error: 'projection failed' }) })
        : r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(ALL_KINDS_API) }),
    });
    await cLandsErr.page.goto(`${SITE}/package/@contrib/allkinds`, { waitUntil: 'domcontentloaded' });
    await cLandsErr.page.waitForSelector('.error[role="alert"]', { timeout: 30000 });
    const landsAlert = await inspectAlert515(cLandsErr.page);
    check(landsAlert.ok && landsAlert.pText?.includes('projection failed'), 'R2 failed /api/lands on Overview shows §5.15 alert', landsAlert);
    failLands = false;
    await cLandsErr.page.locator('.error button', { hasText: 'Try again' }).click();
    await cLandsErr.page.waitForSelector('.ov__main .code');
    check(await cLandsErr.page.locator('[role="alert"]').count() === 0, 'R2 failed /api/lands Retry on Overview recovers the source excerpt');
    await assertClean(cLandsErr, 'R2 failed lands retry', { allowHttpStatus: true });
  } finally {
    await cLandsErr.context.close();
  }

  // 7. Held /api/search on / (index pending delayed status) & zero-package index.
  const cIdxHold = await openContext(browser, 1440, 900, 'reduce');
  try {
    await cIdxHold.page.route('**/api/search?*', hold);
    await checkDelayedStatus(
      cIdxHold.page,
      `${SITE}/`,
      '.idx [role="status"]',
      'Loading the package index.',
      'R2 held /api/search on / delays polite status (empty at 250ms, shown at 400ms)',
    );
    await assertClean(cIdxHold, 'R2 held index');
  } finally {
    await cIdxHold.context.close();
  }

  const cZero = await openContext(browser, 1440, 900, 'reduce');
  try {
    await cZero.page.route('**/api/search?*', (r) =>
      r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ results: [], total: 0, truncated: false }) }),
    );
    await cZero.page.goto(`${SITE}/`, { waitUntil: 'domcontentloaded' });
    await cZero.page.waitForSelector('.idx .empty');
    check(
      (await cZero.page.locator('.idx .empty').innerText()).includes('No packages have been published yet'),
      'R2 zero-package index renders neutral empty state',
    );
    await assertClean(cZero, 'R2 zero-package index');
  } finally {
    await cZero.context.close();
  }
});

// ---- R3: Published documents, delayed loading, Markdown, sibling links -------
block('R3 inline documents, 250/400ms doc loading, Markdown styling, sibling image/link, error/retry', async (browser) => {
  for (const [w, h] of WIDTHS) {
    const ctx = await openContext(browser, w, h, 'reduce');
    const { page } = ctx;
    try {
      await setupAllKindsRoutes(page);
      await page.goto(`${SITE}/package/@contrib/allkinds`, { waitUntil: 'domcontentloaded' });
      await page.waitForSelector('.doc-article .md');
      // Markdown images use loading="lazy" decoding="async"; scroll into view
      // and wait for load/decode before sampling naturalWidth (a broken/missing
      // image still resolves with naturalWidth === 0 and fails the assertion).
      const mdImg = page.locator('.doc-article .md img').first();
      await mdImg.scrollIntoViewIfNeeded();
      await mdImg.evaluate(async (img) => {
        if (!img.complete) {
          await new Promise((resolve) => {
            const done = () => {
              img.removeEventListener('load', done);
              img.removeEventListener('error', done);
              resolve();
            };
            img.addEventListener('load', done, { once: true });
            img.addEventListener('error', done, { once: true });
            setTimeout(done, 5000);
          });
        }
        if (img.naturalWidth > 0 && typeof img.decode === 'function') {
          await img.decode().catch(() => {});
        }
      });
      const ov = await page.evaluate(() => {
        const md = document.querySelector('.doc-article .md');
        const img = md.querySelector('img');
        const ul = md.querySelector('ul');
        const code = md.querySelector('.md-code');
        const tbl = md.querySelector('.md-table');
        return {
          xss: Boolean(window.__xss),
          hasLiteralScript: md.innerText.includes('<script>'),
          imgSrc: img?.getAttribute('src'),
          imgLoaded: img ? img.complete && img.naturalWidth > 0 : false,
          listStyle: ul ? getComputedStyle(ul).listStyleType : '',
          codeTab: code?.getAttribute('tabindex'),
          codeLabel: code?.getAttribute('aria-label'),
          tblTab: tbl?.getAttribute('tabindex'),
          tblRole: tbl?.getAttribute('role'),
          overflow: document.documentElement.scrollWidth - innerWidth,
        };
      });
      check(
        !ov.xss && ov.hasLiteralScript && ov.imgSrc?.includes('docs%2Fimg%2Fpinout.png') &&
        ov.imgLoaded && ov.listStyle === 'disc' && ov.codeTab === '0' &&
        ov.codeLabel && ov.tblTab === '0' && ov.tblRole === 'region' &&
        ov.overflow === 0,
        `R3 ${w} Overview README renders safe Markdown, sibling image, list markers, accessible code/table without overflow`,
        ov,
      );

      await page.goto(`${SITE}/package/@contrib/allkinds?view=documents`, { waitUntil: 'domcontentloaded' });
      await page.waitForSelector('.doc-article .md');
      if (w === 1440 || w === 390) {
        await page.screenshot({ path: path.join(SHOTS, `r3-documents-${w}.png`) });
      }
      await page.locator('.doc-article a', { hasText: 'the companion guide' }).click();
      await page.waitForFunction(() => document.querySelector('.doc-head h2')?.textContent === 'docs/guide.md');
      check(
        (await page.locator('.doc-article').innerText()).includes('Calibration takes two readings'),
        `R3 ${w} sibling Markdown link switches inline inside Documents tab`,
      );
      await page.locator('.doc-pick', { hasText: 'docs/notes.txt' }).click();
      await page.waitForFunction(() => document.querySelector('.doc-head h2')?.textContent === 'docs/notes.txt');
      check(
        (await page.locator('.doc-article pre').innerText()).includes('Plain text errata line 1'),
        `R3 ${w} plain text document renders in preformatted block`,
      );
      await page.locator('.doc-pick', { hasText: 'docs/datasheet.pdf' }).click();
      await page.waitForFunction(() => document.querySelector('.doc-head h2')?.textContent === 'docs/datasheet.pdf');
      check(
        (await page.locator('a', { hasText: 'Download docs/datasheet.pdf' }).count()) === 1,
        `R3 ${w} binary document offers archive download`,
      );
      await assertClean(ctx, `R3 documents ${w}`);
    } finally {
      await ctx.context.close();
    }
  }

  // Held /api/doc fetch -> delayed polite status at 250ms / 400ms.
  const cDocHold = await openContext(browser, 1440, 900, 'reduce');
  try {
    await setupAllKindsRoutes(cDocHold.page, { doc: () => {} });
    await checkDelayedStatus(
      cDocHold.page,
      `${SITE}/package/@contrib/allkinds?view=documents`,
      '.detail [role="status"]',
      'Loading docs/README.md',
      'R3 held /api/doc delays polite status (empty at 250ms, shown at 400ms)',
    );
    await assertClean(cDocHold, 'R3 held doc');
  } finally {
    await cDocHold.context.close();
  }

  // Document load failure + Retry + empty text.
  const ctx = await openContext(browser, 1440, 900, 'reduce');
  try {
    let failReadme = true;
    await setupAllKindsRoutes(ctx.page, {
      doc: (r) => {
        const p = new URL(r.request().url()).searchParams.get('path');
        if (p === 'docs/README.md') {
          if (failReadme) return r.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ error: 'doc read failed' }) });
          return r.fulfill({ status: 200, contentType: 'text/markdown', body: '# Recovered\n\nLoaded after retry.' });
        }
        if (p === 'docs/guide.md') return r.fulfill({ status: 200, contentType: 'text/markdown', body: '' });
        return r.continue();
      },
    });
    await ctx.page.goto(`${SITE}/package/@contrib/allkinds?view=documents`, { waitUntil: 'domcontentloaded' });
    await ctx.page.waitForSelector('.detail [role="alert"]', { timeout: 30000 });
    const docAlert = await inspectAlert515(ctx.page, '.detail .error[role="alert"]');
    check(
      docAlert.ok && (await ctx.page.locator('.detail [role="alert"]').innerText()).includes('HTTP 500'),
      'R3 document error shows exact §5.15 alert',
      docAlert,
    );
    failReadme = false;
    await ctx.page.locator('.detail [role="alert"] button', { hasText: 'Try again' }).click();
    await ctx.page.waitForSelector('.doc-article .md');
    check(
      (await ctx.page.locator('.doc-article').innerText()).includes('Loaded after retry.'),
      'R3 document Retry recovers inline Markdown',
    );
    await ctx.page.locator('.doc-pick', { hasText: 'docs/guide.md' }).click();
    await ctx.page.waitForSelector('.detail .empty');
    check(
      (await ctx.page.locator('.detail .empty').innerText()).includes('docs/guide.md is empty'),
      'R3 empty text document settles neutrally',
    );
    await assertClean(ctx, 'R3 doc error/retry', { allowHttpStatus: true });
  } finally {
    await ctx.context.close();
  }
});

// ---- R4: Scrolled API list, all 8 API kinds, 3D viewer, tokens & quoted error -
block('R4 scrolled 9k API explorer, all 8 API kinds, padFacts, 3D viewer + tokens + failure typography', async (browser) => {
  // 1. Scrolled 9,000-item API list: narrowing by q and kind must keep result immediately visible & focusable.
  const cBig = await openContext(browser, 1440, 900, 'reduce');
  try {
    const template = ALL_KINDS_API.items[0];
    const largeItems = [
      ...ALL_KINDS_API.items,
      ...Array.from({ length: 9000 }, (_, i) => ({
        ...template,
        fq: `contrib_allkinds::FillerTrait_${i}`,
        name: `FillerTrait_${i}`,
      })),
    ];
    const largeApi = { ...ALL_KINDS_API, items: largeItems };
    await setupAllKindsRoutes(cBig.page, { api: largeApi });
    await cBig.page.goto(`${SITE}/package/@contrib/allkinds?view=api`, { waitUntil: 'domcontentloaded' });
    await cBig.page.waitForSelector('.virtual-explorer a');

    // Deeply scroll the virtualized list, then filter by query q="SENSOR_A".
    const scrolledTop = await cBig.page.evaluate(() => {
      const ul = document.querySelector('.virtual-explorer');
      ul.scrollTop = 320000;
      ul.dispatchEvent(new Event('scroll'));
      return ul.scrollTop;
    });
    await cBig.page.fill('[aria-label="Filter API items"]', 'SENSOR_A');
    const afterQ = await cBig.page.evaluate(() => {
      const ul = document.querySelector('.virtual-explorer');
      const links = [...ul.querySelectorAll('a')];
      const ur = ul.getBoundingClientRect();
      const lr = links[0]?.getBoundingClientRect();
      return {
        count: links.length,
        text: links[0]?.textContent?.trim() ?? '',
        scrollTop: ul.scrollTop,
        scrollHeight: ul.scrollHeight,
        visible: !!lr && lr.bottom > ur.top && lr.top < ur.bottom && lr.height > 0,
      };
    });
    check(
      scrolledTop > 200000 && afterQ.count === 1 && afterQ.text.includes('SENSOR_A') &&
      afterQ.scrollTop === 0 && afterQ.visible,
      'R4 deeply scrolled 9k API list immediately shows single match on q filter',
      { scrolledTop, afterQ },
    );

    // Keyboard select the single result via focus + Enter.
    await cBig.page.locator('.virtual-explorer a').first().focus();
    await cBig.page.keyboard.press('Enter');
    await cBig.page.waitForFunction(() => document.querySelector('.detail h2')?.textContent?.trim() === 'SENSOR_A');
    check(
      new URL(cBig.page.url()).searchParams.get('q') === 'SENSOR_A',
      'R4 keyboard Enter activates filtered item and preserves q in URL',
    );

    // Clear query, scroll deeply again, narrow by kind="part".
    await cBig.page.fill('[aria-label="Filter API items"]', '');
    await cBig.page.waitForFunction(() => document.querySelector('.explorer h2')?.textContent?.includes('9,009'));
    await cBig.page.evaluate(() => {
      const ul = document.querySelector('.virtual-explorer');
      ul.scrollTop = 320000;
      ul.dispatchEvent(new Event('scroll'));
    });
    await cBig.page.locator('.api-kinds button', { hasText: 'part (1)' }).click();
    const afterKind = await cBig.page.evaluate(() => {
      const ul = document.querySelector('.virtual-explorer');
      const links = [...ul.querySelectorAll('a')];
      const ur = ul.getBoundingClientRect();
      const lr = links[0]?.getBoundingClientRect();
      return {
        count: links.length,
        text: links[0]?.textContent?.trim() ?? '',
        scrollTop: ul.scrollTop,
        visible: !!lr && lr.bottom > ur.top && lr.top < ur.bottom && lr.height > 0,
        urlKind: new URL(location.href).searchParams.get('kind'),
      };
    });
    check(
      afterKind.count === 1 && afterKind.text.includes('SENSOR_A') &&
      afterKind.scrollTop === 0 && afterKind.visible && afterKind.urlKind === 'part',
      'R4 deeply scrolled 9k API list immediately shows single match on kind filter',
      afterKind,
    );

    // Reload preserves ?kind=part and renders the visible match.
    await cBig.page.reload({ waitUntil: 'domcontentloaded' });
    await cBig.page.waitForSelector('.virtual-explorer a');
    const afterReload = await cBig.page.evaluate(() => ({
      count: document.querySelectorAll('.virtual-explorer a').length,
      urlKind: new URL(location.href).searchParams.get('kind'),
      text: document.querySelector('.virtual-explorer a')?.textContent?.trim() ?? '',
    }));
    check(
      afterReload.count === 1 && afterReload.urlKind === 'part' && afterReload.text.includes('SENSOR_A'),
      'R4 API kind filter survives page reload',
      afterReload,
    );

    // Non-matching filter shows Clear filters; clicking it restores all 9,009 items and clears URL params.
    await cBig.page.fill('[aria-label="Filter API items"]', 'NO_MATCH_XYZ');
    await cBig.page.waitForSelector('.explorer .empty button');
    await cBig.page.locator('.explorer .empty button', { hasText: 'Clear filters' }).click();
    await cBig.page.waitForFunction(() => document.querySelector('.explorer h2')?.textContent?.includes('9,009 of 9,009'));
    const afterClear = await cBig.page.evaluate(() => ({
      q: new URL(location.href).searchParams.get('q'),
      kind: new URL(location.href).searchParams.get('kind'),
      links: document.querySelectorAll('.virtual-explorer a').length,
    }));
    check(
      afterClear.q === null && afterClear.kind === null && afterClear.links > 0,
      'R4 API Clear filters resets q, kind, and restores full virtualized list',
      afterClear,
    );
    await assertClean(cBig, 'R4 scrolled 9k API explorer');
  } finally {
    await cBig.context.close();
  }

  // 2. All 8 API kinds, padFacts inset, optional pins, lazy 3D viewer, live token tracking.
  const ctx = await openContext(browser, 1440, 900, 'reduce');
  const { page } = ctx;
  const requests = [];
  page.on('request', (r) => requests.push(r.url()));
  try {
    await setupAllKindsRoutes(page);
    await page.goto(`${SITE}/package/@contrib/allkinds?view=api`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.explorer');

    const devCheck = await page.evaluate(() => {
      const opt = document.querySelector('.sym-optional .sym-pin');
      return {
        heading: document.querySelector('.detail h2')?.textContent?.trim(),
        dash: opt ? getComputedStyle(opt).strokeDasharray : 'missing',
        pins: document.querySelector('.detail').innerText,
      };
    });
    check(
      devCheck.heading === 'DualSensor' && devCheck.dash !== 'none' && devCheck.dash !== 'missing' &&
      devCheck.pins.includes('SOIC8') && devCheck.pins.includes('INT'),
      'R4 device view shows variant selector and dashed .sym-optional pin',
      devCheck,
    );
    await page.locator('.detail button', { hasText: 'QFN10' }).click();
    check(
      (await page.locator('.detail').innerText()).includes('ALERT'),
      'R4 device variant button updates pin table and symbol',
    );

    await page.locator('.api-kinds button', { hasText: 'pad (1)' }).click();
    await page.waitForFunction(() => document.querySelectorAll('.virtual-explorer a').length === 1);
    await page.locator('.virtual-explorer a', { hasText: 'PAD_INSET' }).click();
    await page.waitForFunction(() => document.querySelector('.detail h2')?.textContent?.trim() === 'PAD_INSET');
    const padText = await page.locator('.detail').innerText();
    check(
      padText.includes('inset (left / top / right / bottom) 0 / 0.1 / 0.2 / 0.3 mm') && !padText.includes('{"inset"'),
      'R4 pad detail uses padFacts with main inset label and no raw JSON',
      padText,
    );

    for (const [fq, mustContain] of [
      ['contrib_allkinds::SENSOR_A', ['Acme Semi', 'ACM-1000', 'Beta Corp', 'BTA-1000', 'lcsc', 'C12345']],
      ['contrib_allkinds::SensorTrait', ['Common I2C sensor interface', 'SDA', 'supply_v', 'DualSensor']],
      ['contrib_allkinds::wire_bus', ['fn wire_bus<const N: Int = 2>(bus: Pin)', 'for i in 0..N']],
      ['contrib_allkinds::SensorBank', ['subdesign SensorBank<const N: Int = 2>', 'VCC', 'inst s: DualSensor']],
      ['DemoBoard', ['design DemoBoard', 'inst bank: SensorBank<2>']],
    ]) {
      await page.goto(`${SITE}/package/@contrib/allkinds?view=api&item=${encodeURIComponent(fq)}`, { waitUntil: 'domcontentloaded' });
      await page.waitForSelector('.detail h2');
      const txt = await page.locator('.detail').innerText();
      check(
        mustContain.every((needle) => txt.includes(needle)),
        `R4 API kind detail for ${fq} shows expected formatted facts`,
        { fq, missing: mustContain.filter((n) => !txt.includes(n)) },
      );
    }

    requests.length = 0;
    await page.goto(`${SITE}/package/@contrib/allkinds?view=api&land=${encodeURIComponent('src/fp.cohdl:FP_TEST')}`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.fp__view svg');
    check(
      !requests.some((u) => /viewer3d-|model-mesh/.test(u)),
      'R4 Land view loads neither viewer3d chunk nor mesh before clicking 3D body',
    );

    await page.getByRole('button', { name: '3D body', exact: true }).click();
    await page.waitForSelector('.viewer3d-facts, .viewer3d-failed, .viewer3d-missing', { timeout: 45000 });
    const viewerState = await page.evaluate(() => {
      const canvas = document.querySelector('.viewer3d-canvas');
      const failed = document.querySelector('.viewer3d-failed');
      const facts = document.querySelector('.viewer3d-facts');
      return {
        ready: !!facts,
        failedText: failed?.innerText ?? null,
        copper: canvas?.dataset.copper ?? null,
        courtyard: canvas?.dataset.courtyard ?? null,
        credit: document.querySelector('.viewer3d-credit')?.innerText ?? null,
      };
    });
    if (viewerState.ready) {
      check(
        viewerState.copper === '#c98b55' && viewerState.courtyard === '#77766f' &&
        viewerState.credit?.includes('cohdl-test-glb'),
        'R4 3D viewer ready: uses --pcb-cu-top (#c98b55) and --tx-3 (#77766f) with styled attribution',
        viewerState,
      );
      await page.screenshot({ path: path.join(SHOTS, 'r4-viewer3d-ready-1440.png') });

      await page.getByRole('button', { name: 'Land', exact: true }).click();
      await page.addStyleTag({ content: ':root { --pcb-cu-top: #11aa22; --tx-3: #334455; }' });
      await page.getByRole('button', { name: '3D body', exact: true }).click();
      await page.waitForSelector('.viewer3d-facts');
      const mutated = await page.evaluate(() => {
        const c = document.querySelector('.viewer3d-canvas');
        return { copper: c?.dataset.copper, courtyard: c?.dataset.courtyard };
      });
      console.log(
        'WEBGL_READY=true',
        `initial=(${viewerState.copper},${viewerState.courtyard})`,
        `mutated=(${mutated.copper},${mutated.courtyard})`,
      );
      check(
        mutated.copper === '#11aa22' && mutated.courtyard === '#334455',
        'R4 3D viewer tracks mutated CSS tokens at render initialization',
        mutated,
      );
    } else {
      console.log('WEBGL_READY=false', viewerState.failedText);
      check(false, 'R4 3D viewer WebGL ready (report if host lacks WebGL)', viewerState);
    }
    await assertClean(ctx, 'R4 API kinds and ready 3D viewer');
  } finally {
    await ctx.context.close();
  }

  // 3. Viewer failure: shared §5.15 heading/frame typography, verbatim quoted diagnostic, Retry, download & Land.
  const cFail = await openContext(browser, 1440, 900, 'reduce');
  try {
    let failMesh = true;
    const quotedDiag = 'mesh "corrupt" header.';
    await setupAllKindsRoutes(cFail.page, {
      mesh: (r) => {
        if (failMesh) {
          return r.fulfill({ status: 503, contentType: 'application/json', body: JSON.stringify({ error: quotedDiag }) });
        }
        return r.fulfill({ status: 200, contentType: 'model/gltf-binary', body: TINY_GLB });
      },
    });
    await cFail.page.goto(`${SITE}/package/@contrib/allkinds?view=api&item=contrib_allkinds%3A%3AFP_TEST&body=1`, { waitUntil: 'domcontentloaded' });
    await cFail.page.waitForSelector('.viewer3d-failed.error[role="alert"]');
    const vAlert = await inspectAlert515(cFail.page, '.viewer3d-failed.error[role="alert"]');
    const vDownload = await cFail.page.locator('.viewer3d-failed a', { hasText: 'download models/fp_test.step' }).count();
    check(
      vAlert.ok && vAlert.pOk && vAlert.pText?.includes(quotedDiag) && vDownload === 1,
      'R4 viewer failure uses §5.15 Sub heading, single top rule, verbatim quoted diagnostic, and STEP download',
      { vAlert, vDownload },
    );
    await cFail.page.screenshot({ path: path.join(SHOTS, 'r4-viewer3d-failed-1440.png') });

    // Retry recovers to ready 3D viewer.
    failMesh = false;
    await cFail.page.locator('.viewer3d-failed button', { hasText: 'Try again' }).click();
    await cFail.page.waitForSelector('.viewer3d-facts', { timeout: 45000 });
    check(true, 'R4 viewer failure Retry recovers ready 3D viewer');

    // Also verify Show land drawing from viewer failure.
    failMesh = true;
    await cFail.page.goto(`${SITE}/package/@contrib/allkinds?view=api&item=contrib_allkinds%3A%3AFP_TEST&body=1`, { waitUntil: 'domcontentloaded' });
    await cFail.page.waitForSelector('.viewer3d-failed.error[role="alert"]');
    await cFail.page.locator('.viewer3d-failed button', { hasText: 'Show land drawing' }).click();
    check(!(await cFail.page.locator('.fp__view').isHidden()), 'R4 viewer failure Show land drawing restores Land');
    await assertClean(cFail, 'R4 viewer failure', { allowHttpStatus: true });
  } finally {
    await cFail.context.close();
  }

  // 4. Missing mesh (404 with source_sha256) -> neutral role="status", NOT alert.
  const cMiss = await openContext(browser, 1440, 900, 'reduce');
  try {
    await setupAllKindsRoutes(cMiss.page, {
      mesh: (r) => r.fulfill({ status: 404, contentType: 'application/json', body: JSON.stringify({ error: 'mesh missing', source_sha256: 'deadbeef1234567890' }) }),
    });
    await cMiss.page.goto(`${SITE}/package/@contrib/allkinds?view=api&item=contrib_allkinds%3A%3AFP_TEST&body=1`, { waitUntil: 'domcontentloaded' });
    await cMiss.page.waitForSelector('.viewer3d-missing[role="status"]');
    const miss = await cMiss.page.evaluate(() => {
      const el = document.querySelector('.viewer3d-missing');
      return {
        role: el.getAttribute('role'),
        shadow: getComputedStyle(el).boxShadow,
        alerts: document.querySelectorAll('[role="alert"]').length,
      };
    });
    check(
      miss.role === 'status' && miss.shadow === 'none' && miss.alerts === 0,
      'R4 missing mesh renders neutral status (no alert, no --bad border)',
      miss,
    );
    await cMiss.page.getByRole('button', { name: 'Show land drawing', exact: true }).click();
    check(!(await cMiss.page.locator('.fp__view').isHidden()), 'R4 Show land drawing restores Land from missing mesh');
    await assertClean(cMiss, 'R4 missing mesh', { allowHttpStatus: true });
  } finally {
    await cMiss.context.close();
  }

  // 5. VRML download-only & missing-blob model states.
  for (const [label, landOverride, expectedText] of [
    ['VRML download-only', { ...ALL_KINDS_MODELS.lands[0], viewable: false, path: 'models/fp_test.wrl' }, 'Download-only 3D body'],
    ['missing blob', { ...ALL_KINDS_MODELS.lands[0], blob: null }, 'The body file is not in this archive'],
  ]) {
    const cAlt = await openContext(browser, 1440, 900, 'reduce');
    try {
      await setupAllKindsRoutes(cAlt.page, {
        modelsBody: { ...ALL_KINDS_MODELS, lands: [landOverride] },
      });
      await cAlt.page.goto(`${SITE}/package/@contrib/allkinds?view=api&item=contrib_allkinds%3A%3AFP_TEST`, { waitUntil: 'domcontentloaded' });
      await cAlt.page.waitForSelector('.reason');
      check(
        (await cAlt.page.locator('.reason').innerText()).includes(expectedText),
        `R4 footprint alternate model state: ${label}`,
      );
      await assertClean(cAlt, `R4 alternate model state (${label})`);
    } finally {
      await cAlt.context.close();
    }
  }
});

// ---- R5 + R0 extra branches: route access, search filters, account/request/admin transitions -
block('R5 route access, search filter preservation, paging, account/request/admin transitions', async (browser) => {
  // 1. Visible /request link in footer + official /admin link on /account (absent for contrib/brand).
  for (const [who, meBody, expectAdmin] of [
    ['official', fx.official, true],
    ['contrib', fx.contrib, false],
    ['brand', fx.brand, false],
  ]) {
    const ctx = await openContext(browser, 1440, 900, 'reduce');
    try {
      await ctx.page.route('**/api/me', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(meBody) }));
      await ctx.page.route('**/api/config', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(fx.config) }));
      await ctx.page.goto(`${SITE}/account`, { waitUntil: 'domcontentloaded' });
      await ctx.page.waitForSelector('.page__facts');
      const hasAdmin = (await ctx.page.locator('main a[href="/admin"]').count()) > 0;
      const hasFooterRequest = (await ctx.page.locator('footer.rfoot a[href="/request"]').count()) === 1;
      check(
        hasAdmin === expectAdmin && hasFooterRequest,
        `R5 /account (${who}): /admin visible=${expectAdmin}, footer /request visible`,
        { hasAdmin, hasFooterRequest },
      );
      if (who === 'official') {
        await ctx.page.screenshot({ path: path.join(SHOTS, 'r5-account-official-1440.png') });
      }
      await assertClean(ctx, `R5 /account (${who})`);
    } finally {
      await ctx.context.close();
    }
  }

  // 2. Search validation, 400 vs 503, repeated class + supplier preservation on resubmission, paging, tier/sort.
  const cSearch = await openContext(browser, 1440, 900, 'reduce');
  try {
    const searchHits = [];
    await cSearch.page.route((u) => u.pathname === '/search', (r) => {
      const u = new URL(r.request().url());
      searchHits.push(u.pathname + u.search);
      const q = u.searchParams.get('q');
      const kind = u.searchParams.get('kind') ?? 'all';
      const offset = Number(u.searchParams.get('offset') ?? '0');
      if (q === 'bad400') {
        return r.fulfill({ status: 400, contentType: 'application/json', body: JSON.stringify({ error: 'q must not contain control characters' }) });
      }
      const makePart = (i) => ({
        package: 'passive',
        tier: 'official',
        version: '1.3.4',
        fq: `passive::R_${i}`,
        name: `R_${i}`,
        device: 'passive::Resistor',
        intent: null,
        manufacturer: 'Yageo',
        mpn: `RC0402-${i}`,
        primary: true,
      });
      const makePkg = (i) => ({
        name: `pkg-${i}`,
        version: '1.0.0',
        description: `Package ${i}`,
      });
      return r.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          query: q,
          parts: {
            results: kind === 'package' ? [] : Array.from({ length: 8 }, (_, i) => makePart(offset + i)),
            has_more: offset === 0,
          },
          packages: {
            results: kind === 'part' ? [] : Array.from({ length: 2 }, (_, i) => makePkg(offset + i)),
            has_more: offset === 0,
          },
        }),
      });
    });

    await cSearch.page.goto(`${SITE}/packages?q=ab`, { waitUntil: 'domcontentloaded' });
    await cSearch.page.waitForSelector('.results .empty');
    const shortTxt = await cSearch.page.locator('main').innerText();
    check(
      searchHits.length === 0 && shortTxt.includes('at least 3 characters') && !shortTxt.includes('E1204'),
      'R5 short query shows validation message without calling /search or showing E1204',
      { searchHits, shortTxt },
    );

    await cSearch.page.goto(`${SITE}/packages?q=bad400`, { waitUntil: 'domcontentloaded' });
    await cSearch.page.waitForSelector('[role="alert"]');
    const bad400Txt = await cSearch.page.locator('main').innerText();
    check(
      bad400Txt.includes('The search query was rejected') && !bad400Txt.includes('E1204'),
      'R5 server 400 search error stays distinct from E1204 unreachable',
    );

    // Filtered search resubmission preserves supplier + repeated class params across edit & reload, and Clear filters removes them.
    searchHits.length = 0;
    await cSearch.page.goto(`${SITE}/packages?q=resistor&supplier=lcsc&class=resistor&class=0402`, { waitUntil: 'domcontentloaded' });
    await cSearch.page.waitForSelector('.results__packages .list li');
    check(
      searchHits[0]?.includes('supplier=lcsc') && searchHits[0]?.includes('class=resistor') && searchHits[0]?.includes('class=0402'),
      'R5 repeated class and supplier params forward to /search',
      searchHits,
    );
    const input = cSearch.page.locator('.srch__field input[aria-label="Search packages and parts"]');
    await input.fill('capacitor');
    await input.press('Enter');
    await cSearch.page.waitForFunction(() => new URL(location.href).searchParams.get('q') === 'capacitor');
    await cSearch.page.waitForSelector('.results__packages .list li');
    const resubUrl = new URL(cSearch.page.url());
    check(
      resubUrl.searchParams.get('q') === 'capacitor' &&
      resubUrl.searchParams.get('supplier') === 'lcsc' &&
      JSON.stringify(resubUrl.searchParams.getAll('class')) === JSON.stringify(['resistor', '0402']),
      'R5 editing a filtered search preserves supplier and repeated class params',
      resubUrl.search,
    );
    await cSearch.page.reload({ waitUntil: 'domcontentloaded' });
    await cSearch.page.waitForSelector('.results__packages .list li');
    const reloadUrl = new URL(cSearch.page.url());
    check(
      reloadUrl.searchParams.get('supplier') === 'lcsc' &&
      JSON.stringify(reloadUrl.searchParams.getAll('class')) === JSON.stringify(['resistor', '0402']),
      'R5 filtered search params survive reload',
      reloadUrl.search,
    );
    await cSearch.page.locator('a', { hasText: 'Clear filters' }).click();
    await cSearch.page.waitForFunction(() => !new URL(location.href).searchParams.has('supplier'));
    const clearedUrl = new URL(cSearch.page.url());
    check(
      clearedUrl.searchParams.get('q') === 'capacitor' &&
      !clearedUrl.searchParams.has('supplier') &&
      clearedUrl.searchParams.getAll('class').length === 0,
      'R5 Clear filters removes supplier and class while keeping query',
      clearedUrl.search,
    );

    // Independent paging.
    searchHits.length = 0;
    await cSearch.page.goto(`${SITE}/packages?q=resistor`, { waitUntil: 'domcontentloaded' });
    await cSearch.page.waitForSelector('.results__packages .list li');
    await cSearch.page.getByRole('button', { name: 'Show the next 8 parts', exact: true }).click();
    await cSearch.page.waitForFunction(() => document.querySelectorAll('.results__packages .list li').length === 16);
    const pkgAfterPartPage = await cSearch.page.locator('.results__parts .pkgs li').count();
    check(
      pkgAfterPartPage === 2 && searchHits.some((h) => h.includes('kind=part') && h.includes('offset=8')),
      'R5 paging parts keeps existing packages intact',
      { pkgAfterPartPage, searchHits },
    );
    await cSearch.page.getByRole('button', { name: 'Show the next 8 packages', exact: true }).click();
    await cSearch.page.waitForFunction(() => document.querySelectorAll('.results__parts .pkgs li').length === 4);
    const partsAfterPkgPage = await cSearch.page.locator('.results__packages .list li').count();
    check(
      partsAfterPkgPage === 16 && searchHits.some((h) => h.includes('kind=package') && h.includes('offset=2')),
      'R5 paging packages keeps existing parts intact',
      { partsAfterPkgPage, searchHits },
    );

    const reqHref = await cSearch.page.locator('.results a[href^="/request"]').first().getAttribute('href');
    check(reqHref === '/request?part=resistor', 'R5 search results link to /request?part=resistor', reqHref);

    await cSearch.page.goto(`${SITE}/packages?tier=official&sort=name`, { waitUntil: 'domcontentloaded' });
    await cSearch.page.waitForSelector('.idx__tbl');
    const tierState = await cSearch.page.evaluate(() => ({
      text: document.querySelector('.idx__bar').innerText,
      orderCurrent: document.querySelector('.idx__bar .seg [aria-current="true"]')?.textContent,
      rows: document.querySelectorAll('.idx__tbl tbody th[scope="row"]').length,
    }));
    check(
      tierState.text.includes('official') && tierState.orderCurrent === 'Name' && tierState.rows > 0 && tierState.rows < 69,
      'R5 /packages?tier=official&sort=name filters tier and orders by name',
      tierState,
    );
    await assertClean(cSearch, 'R5 search & catalogue', { allowHttpStatus: true });
  } finally {
    await cSearch.context.close();
  }

  // 3. /docs Copy button: Copied (resolved clipboard) & Selected (rejected clipboard).
  for (const [mode, expectedLabel] of [['resolve', 'Copied'], ['reject', 'Selected']]) {
    const cDocCopy = await openContext(browser, 1440, 900, 'reduce');
    try {
      await cDocCopy.page.addInitScript((m) => {
        Object.defineProperty(navigator, 'clipboard', {
          configurable: true,
          value: {
            writeText: () => (m === 'resolve' ? Promise.resolve() : Promise.reject(new Error('denied'))),
          },
        });
      }, mode);
      await cDocCopy.page.goto(`${SITE}/docs`, { waitUntil: 'domcontentloaded' });
      await cDocCopy.page.waitForSelector('.cmd button');
      await cDocCopy.page.locator('.cmd button').first().click();
      await cDocCopy.page.waitForFunction(
        (exp) => document.querySelector('.cmd button')?.textContent?.trim() === exp,
        expectedLabel,
      );
      check(true, `R0 /docs Copy button reports ${expectedLabel} when clipboard ${mode}s`);
      await assertClean(cDocCopy, `R0 /docs copy (${mode})`);
    } finally {
      await cDocCopy.context.close();
    }
  }

  // 4. /account: config pending disables submit, signup failure retains email, token mint busy + copy, sign out.
  const cAcctCfg = await openContext(browser, 1440, 900, 'reduce');
  const acctHeld = [];
  try {
    await cAcctCfg.page.route('**/api/me', (r) => r.fulfill({ status: 401, contentType: 'application/json', body: JSON.stringify({ error: 'unauthorized' }) }));
    await cAcctCfg.page.route('**/api/config', async (r) => {
      await new Promise((res) => acctHeld.push(res));
      await r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(fx.config) }).catch(() => {});
    });
    await cAcctCfg.page.route('**/api/signup', (r) =>
      r.fulfill({ status: 400, contentType: 'application/json', body: JSON.stringify({ error: 'email already registered' }) }),
    );
    await cAcctCfg.page.goto(`${SITE}/account?mode=signup`, { waitUntil: 'domcontentloaded' });
    await cAcctCfg.page.waitForSelector('button[type="submit"]');
    const disabledWhilePending = await cAcctCfg.page.locator('button[type="submit"]').isDisabled();
    check(disabledWhilePending, 'R0 /account config pending disables submit button');
    acctHeld.splice(0).forEach((fn) => fn());
    await cAcctCfg.page.waitForFunction(() => !document.querySelector('button[type="submit"]')?.disabled);
    await cAcctCfg.page.fill('#account-email', 'alice@example.org');
    await cAcctCfg.page.fill('#account-password', 'correct-horse-battery');
    await cAcctCfg.page.locator('button[type="submit"]').click();
    await cAcctCfg.page.waitForSelector('.error[role="alert"]');
    const signupAlert = await inspectAlert515(cAcctCfg.page);
    const retainedEmail = await cAcctCfg.page.locator('#account-email').inputValue();
    check(
      signupAlert.ok && retainedEmail === 'alice@example.org' && signupAlert.pText?.includes('email already registered'),
      'R0 /account signup failure shows §5.15 alert and retains email',
      { signupAlert, retainedEmail },
    );
    await assertClean(cAcctCfg, 'R0 /account config pending & signup failure', { allowHttpStatus: true });
  } finally {
    acctHeld.splice(0).forEach((fn) => fn());
    await cAcctCfg.context.close();
  }

  // /account token mint busy -> shown once -> Copy -> Sign out to /.
  const cAcctMint = await openContext(browser, 1440, 900, 'reduce');
  const mintHeld = [];
  try {
    await cAcctMint.page.addInitScript(() => {
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: { writeText: () => Promise.resolve() },
      });
    });
    await cAcctMint.page.route('**/api/me', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(fx.official) }));
    await cAcctMint.page.route('**/api/tokens', async (r) => {
      await new Promise((res) => mintHeld.push(res));
      await r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(fx.token) }).catch(() => {});
    });
    await cAcctMint.page.route('**/api/session', (r) =>
      r.request().method() === 'DELETE'
        ? r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ signed_out: true }) })
        : r.continue(),
    );
    await cAcctMint.page.goto(`${SITE}/account`, { waitUntil: 'domcontentloaded' });
    await cAcctMint.page.waitForSelector('.page__facts');
    await cAcctMint.page.getByRole('button', { name: 'Create CLI token', exact: true }).click();
    await cAcctMint.page.waitForFunction(() => document.querySelector('button.btn--primary')?.disabled === true);
    const busyDisabled = await cAcctMint.page.evaluate(() => ({
      cli: document.querySelector('button.btn--primary')?.disabled ?? false,
      admin: [...document.querySelectorAll('button')].find((b) => b.textContent?.trim() === 'Create admin token')?.disabled ?? false,
    }));
    check(busyDisabled.cli && busyDisabled.admin, 'R0 /account token mint busy disables mint buttons', busyDisabled);
    mintHeld.splice(0).forEach((fn) => fn());
    await cAcctMint.page.waitForSelector('.chip--warn');
    await cAcctMint.page.locator('[role="status"] .cmd button').first().click();
    await cAcctMint.page.waitForFunction(() => document.querySelector('[role="status"] .cmd button')?.textContent?.trim() === 'Copied');
    check(true, 'R0 /account minted token renders shown-once strip and Copy succeeds');
    await cAcctMint.page.getByRole('button', { name: 'Sign out', exact: true }).click();
    await cAcctMint.page.waitForFunction(() => location.pathname === '/');
    check(true, 'R0 /account sign-out returns to /');
    await assertClean(cAcctMint, 'R0 /account token mint & sign out');
  } finally {
    mintHeld.splice(0).forEach((fn) => fn());
    await cAcctMint.context.close();
  }

  // 5. /request: config pending disables submit + client validation moves focus to first invalid field.
  const cReq = await openContext(browser, 1440, 900, 'reduce');
  const reqHeld = [];
  try {
    await cReq.page.route('**/api/config', async (r) => {
      await new Promise((res) => reqHeld.push(res));
      await r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(fx.config) }).catch(() => {});
    });
    await cReq.page.goto(`${SITE}/request`, { waitUntil: 'domcontentloaded' });
    await cReq.page.waitForSelector('button[type="submit"]');
    check(await cReq.page.locator('button[type="submit"]').isDisabled(), 'R0 /request config pending disables submit button');
    reqHeld.splice(0).forEach((fn) => fn());
    await cReq.page.waitForFunction(() => !document.querySelector('button[type="submit"]')?.disabled);
    await cReq.page.getByRole('button', { name: 'Submit request', exact: true }).click();
    await cReq.page.waitForSelector('[role="alert"]');
    await cReq.page.waitForFunction(() => document.activeElement?.id === 'request-manufacturer');
    const reqFocus = await cReq.page.evaluate(() => ({
      activeId: document.activeElement?.id,
      invalidCount: document.querySelectorAll('[aria-invalid="true"]').length,
    }));
    check(
      reqFocus.activeId === 'request-manufacturer' && reqFocus.invalidCount === 3,
      'R0 /request client validation marks invalid fields and moves focus to first',
      reqFocus,
    );
    await assertClean(cReq, 'R0 /request config pending & validation');
  } finally {
    reqHeld.splice(0).forEach((fn) => fn());
    await cReq.context.close();
  }

  // 6. /admin: empty registry, truncated notice, grant busy/failure, re-enable reserved @st/*, revoke cancel focus & busy/success.
  const cAdminEmpty = await openContext(browser, 1440, 900, 'reduce');
  try {
    await cAdminEmpty.page.route('**/api/me', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(fx.official) }));
    await cAdminEmpty.page.route('**/api/admin/accounts?*', (r) =>
      r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ accounts: [], truncated: false }) }),
    );
    await cAdminEmpty.page.goto(`${SITE}/admin`, { waitUntil: 'domcontentloaded' });
    await cAdminEmpty.page.waitForSelector('.explorer .empty');
    check(
      (await cAdminEmpty.page.locator('.explorer .empty').innerText()).includes('There are no accounts.'),
      'R0 /admin empty registry renders neutral empty state',
    );
    await assertClean(cAdminEmpty, 'R0 /admin empty');
  } finally {
    await cAdminEmpty.context.close();
  }

  const cAdmin = await openContext(browser, 1440, 900, 'reduce');
  const adminHeld = [];
  try {
    let brandPutMode = 'fail';
    await cAdmin.page.route('**/api/me', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(fx.official) }));
    await cAdmin.page.route('**/api/admin/accounts?*', (r) =>
      r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ accounts: fx.accounts.accounts, truncated: true }) }),
    );
    await cAdmin.page.route('**/api/admin/accounts/*/brands', async (r) => {
      const method = r.request().method();
      const body = r.request().postDataJSON();
      await new Promise((res) => adminHeld.push(res));
      if (method === 'PUT' && brandPutMode === 'fail') {
        return r.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ error: 'grant backend error' }) }).catch(() => {});
      }
      if (method === 'PUT') {
        return r.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify({ account_id: 11, brand: body.brand, verified: true, changed: true }),
        }).catch(() => {});
      }
      if (method === 'DELETE') {
        return r.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify({ account_id: 11, brand: body.brand, verified: false, changed: true }),
        }).catch(() => {});
      }
      return r.continue();
    });
    await cAdmin.page.goto(`${SITE}/admin?account=11`, { waitUntil: 'domcontentloaded' });
    await cAdmin.page.waitForSelector('table.claims');
    check(
      (await cAdmin.page.locator('.explorer').innerText()).includes('Showing the first 2 accounts.'),
      'R0 /admin displays truncated accounts notice',
    );

    // Grant busy disables submit -> failure renders §5.15 alert.
    await cAdmin.page.fill('#admin-namespace', 'nxp');
    await cAdmin.page.locator('.detail form button[type="submit"]').click();
    check(
      await cAdmin.page.locator('.detail form button[type="submit"]').isDisabled(),
      'R0 /admin grant busy disables Grant button',
    );
    adminHeld.splice(0).forEach((fn) => fn());
    await cAdmin.page.waitForSelector('.detail .error[role="alert"]');
    const grantAlert = await inspectAlert515(cAdmin.page, '.detail .error[role="alert"]');
    check(grantAlert.ok && grantAlert.pText?.includes('grant backend error'), 'R0 /admin grant failure shows §5.15 alert', grantAlert);

    // Re-enable reserved @st/* claim via row Grant button: busy disables row button, 503 surfaces alert, retry succeeds.
    const stRow = cAdmin.page.locator('table.claims tbody tr', { hasText: '@st/*' });
    const stBtn = stRow.getByRole('button', { name: 'Grant', exact: true });
    await stBtn.click();
    await cAdmin.page.waitForFunction(() => {
      const rows = [...document.querySelectorAll('table.claims tbody tr')];
      const st = rows.find((r) => r.textContent?.includes('@st/*'));
      return st?.querySelector('button')?.disabled === true;
    });
    check(await stBtn.isDisabled(), 'R0 /admin reserved @st/* Grant disables button while PUT is pending');
    adminHeld.splice(0).forEach((fn) => fn());
    await cAdmin.page.waitForSelector('.detail .error[role="alert"]');
    brandPutMode = 'ok';
    await stBtn.click();
    adminHeld.splice(0).forEach((fn) => fn());
    await cAdmin.page.waitForFunction(() => document.querySelector('.detail .notice')?.textContent?.includes('@st/* is verified'));
    check(
      (await stRow.locator('.chip').textContent())?.trim() === 'verified',
      'R0 /admin re-enabling reserved @st/* claim updates chip to verified and announces updated',
    );

    // Revoke dialog: Cancel returns focus to Revoke button; confirming holds DELETE (busy) then closes & updates.
    const tiRow = cAdmin.page.locator('table.claims tbody tr', { hasText: '@ti/*' });
    await tiRow.getByRole('button', { name: 'Revoke', exact: true }).click();
    await cAdmin.page.waitForSelector('dialog.dlg[open]');
    await cAdmin.page.locator('dialog.dlg button', { hasText: 'Cancel' }).click();
    await cAdmin.page.waitForFunction(() => !document.querySelector('dialog.dlg[open]'));
    const focusAfterCancel = await cAdmin.page.evaluate(() => document.activeElement?.textContent?.trim());
    check(focusAfterCancel === 'Revoke', 'R0 /admin Revoke dialog Cancel returns focus to Revoke button', focusAfterCancel);

    await tiRow.getByRole('button', { name: 'Revoke', exact: true }).click();
    await cAdmin.page.waitForSelector('dialog.dlg[open]');
    await cAdmin.page.locator('dialog.dlg button', { hasText: 'Revoke @ti/*' }).click();
    check(
      await cAdmin.page.locator('dialog.dlg button', { hasText: 'Revoke @ti/*' }).isDisabled(),
      'R0 /admin Revoke dialog disables confirm button while DELETE is pending',
    );
    adminHeld.splice(0).forEach((fn) => fn());
    await cAdmin.page.waitForFunction(() => !document.querySelector('dialog.dlg[open]'));
    check(
      (await cAdmin.page.locator('.detail .notice').innerText()).includes('@ti/* is no longer verified'),
      'R0 /admin Revoke success closes dialog and announces updated',
    );
    await assertClean(cAdmin, 'R0 /admin grant/re-enable/revoke', { allowHttpStatus: true });
  } finally {
    adminHeld.splice(0).forEach((fn) => fn());
    await cAdmin.context.close();
  }

  // 7. /admin/requests at mobile width 390×844: truncated notice, status switching, Resolve & Reopen busy.
  const cReqAdmin = await openContext(browser, 390, 844, 'reduce');
  const reqAdminHeld = [];
  const reqPuts = [];
  try {
    await cReqAdmin.page.route('**/api/me', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(fx.official) }));
    await cReqAdmin.page.route('**/api/admin/component-requests?*', (r) => {
      const status = new URL(r.request().url()).searchParams.get('status') || 'open';
      const rows = status === 'resolved'
        ? [{ ...fx.requests.requests[1], status: 'resolved' }]
        : fx.requests.requests;
      return r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ requests: rows, truncated: true }) });
    });
    await cReqAdmin.page.route('**/api/admin/component-requests/*', async (r) => {
      const id = Number(new URL(r.request().url()).pathname.split('/').pop());
      const body = r.request().postDataJSON();
      reqPuts.push({ id, status: body.status });
      const baseRow = fx.requests.requests.find((row) => row.id === id) ?? fx.requests.requests[0];
      await new Promise((res) => reqAdminHeld.push(res));
      return r.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          changed: true,
          request: { ...baseRow, status: body.status },
        }),
      }).catch(() => {});
    });
    await cReqAdmin.page.goto(`${SITE}/admin/requests`, { waitUntil: 'domcontentloaded' });
    await cReqAdmin.page.waitForSelector('table.requests');
    check(
      (await cReqAdmin.page.locator('main').innerText()).includes('Showing the first 2 requests.'),
      'R0 /admin/requests displays truncated requests notice',
    );
    // Switch to Resolved and exercise Reopen busy + completion at 390px.
    await cReqAdmin.page.getByRole('button', { name: 'Resolved', exact: true }).click();
    await cReqAdmin.page.waitForFunction(() => document.querySelector('table.requests')?.textContent?.includes('W25Q128JVSIQ'));
    const reopenBtn = cReqAdmin.page.locator('table.requests button', { hasText: 'Reopen' }).first();
    await reopenBtn.click();
    await cReqAdmin.page.waitForFunction(() => document.querySelector('table.requests button')?.disabled === true);
    check(await reopenBtn.isDisabled(), 'R0 /admin/requests mobile Reopen disables action button while PUT is pending');
    reqAdminHeld.splice(0).forEach((fn) => fn());
    await cReqAdmin.page.waitForFunction(() => document.querySelector('.notice')?.textContent?.includes('W25Q128JVSIQ is open again.'));
    const reopenOverflow = await cReqAdmin.page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    check(
      reqPuts.some((p) => p.id === 22 && p.status === 'open') && reopenOverflow === 0,
      'R0 /admin/requests mobile 390px Reopen sends status=open and completes with zero overflow',
      { reqPuts, reopenOverflow },
    );

    // Switch back to Open and exercise Resolve busy + completion at 390px.
    await cReqAdmin.page.getByRole('button', { name: 'Open', exact: true }).click();
    await cReqAdmin.page.waitForFunction(() => document.querySelector('table.requests')?.textContent?.includes('TPS63070RNMR'));
    const resolveBtn = cReqAdmin.page.locator('table.requests button', { hasText: 'Resolve' }).first();
    await resolveBtn.click();
    await cReqAdmin.page.waitForFunction(() => document.querySelector('table.requests button')?.disabled === true);
    check(await resolveBtn.isDisabled(), 'R0 /admin/requests mobile Resolve disables action button while PUT is pending');
    reqAdminHeld.splice(0).forEach((fn) => fn());
    await cReqAdmin.page.waitForFunction(() => document.querySelector('.notice')?.textContent?.includes('is resolved'));
    const mobileOverflow = await cReqAdmin.page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    check(mobileOverflow === 0, 'R0 /admin/requests mobile 390px Resolve completes with zero overflow', mobileOverflow);
    await assertClean(cReqAdmin, 'R0 /admin/requests mobile');
  } finally {
    reqAdminHeld.splice(0).forEach((fn) => fn());
    await cReqAdmin.context.close();
  }
});

// ---- Responsive & motion sweep on changed views (loaded DOM + ready 3D viewer) -
block('R6 a device and its parts: steps of 100, a reset on another device, no sideways page', async (browser) => {
  const device = (name) => ({
    fq: `contrib_allkinds::${name}`, name, kind: 'device', pub: true, module: 'contrib_allkinds', file: 'src/lib.cohdl', line: 1,
    device: { designator_prefix: 'U', variants: [], generics: [], pins: [], specs: [] },
  });
  const parts = (of, n) => Array.from({ length: n }, (_, i) => ({
    fq: `contrib_allkinds::${of}_P${i}`, name: `${of}_P${i}`, kind: 'part', pub: true, module: 'contrib_allkinds', file: 'src/lib.cohdl', line: 1,
    part: { device: `contrib_allkinds::${of}`, args: [], primary: { fields: [{ name: 'mfr', value: 'Acme' }, { name: 'mpn', value: `${of}-${i}` }], footprint: 'contrib_allkinds::FP_TEST' }, alts: [] },
  }));
  const api = { ...ALL_KINDS_API, items: [device('Many'), device('Other'), ...parts('Many', 230), ...parts('Other', 140)] };
  const address = (name) => `/package/@contrib/allkinds?view=api&item=contrib_allkinds%3A%3A${name}`;
  const ctx = await openContext(browser, 1440, 900, 'no-preference');
  try {
    const { page } = ctx;
    await setupAllKindsRoutes(page, { api });
    await page.goto(`${SITE}${address('Many')}`, { waitUntil: 'domcontentloaded' });
    const rows = page.locator('.dense--device-parts tbody tr');
    const more = page.getByRole('button', { name: /^Show \d+ more/ });
    const settle = (first, n) => page.waitForFunction(([first, n]) => {
      const all = document.querySelectorAll('.dense--device-parts tbody tr');
      return all.length === n && all[0].querySelector('th').textContent === first;
    }, [first, n], { timeout: 10000 }).then(() => true, () => false);
    check(await settle('Many_P0', 25) && await more.textContent() === 'Show 100 more (205 left)', 'R6 a device with 230 parts shows 25 and offers 100 more', { rows: await rows.count() });
    await more.click();
    check(await settle('Many_P0', 125) && await more.textContent() === 'Show 100 more (105 left)', 'R6 one press shows 125', { rows: await rows.count() });
    await more.click();
    check(await settle('Many_P0', 225) && await more.textContent() === 'Show 5 more (5 left)', 'R6 the last step names what is left', { rows: await rows.count() });
    await more.click();
    check(await settle('Many_P0', 230) && await more.count() === 0 && (await rows.last().locator('th').textContent()) === 'Many_P229', 'R6 the last press shows all 230 and removes the button', { rows: await rows.count() });
    // Another device without a new document: the count must not carry over.
    await page.evaluate((to) => { window.sameDocument = true; history.pushState({}, '', to); dispatchEvent(new PopStateEvent('popstate')); }, address('Other'));
    check(await settle('Other_P0', 25) && await more.textContent() === 'Show 100 more (115 left)' && await page.evaluate(() => window.sameDocument === true), 'R6 another device starts at 25 again', { rows: await rows.count() });
    await assertClean(ctx, 'R6 device parts');
  } finally {
    await ctx.context.close();
  }
  // Real names, from the captured package: 753 is the first width above the phone layout.
  for (const w of [390, 753, 768, 835, 1024, 1440]) {
    const real = await openContext(browser, w, 900, 'no-preference');
    try {
      await real.page.goto(`${SITE}/package/@contrib/rtc?version=0.2.4&view=api&item=contrib_rtc%3A%3APCF85063A`, { waitUntil: 'domcontentloaded' });
      await real.page.locator('.dense--device-parts tbody tr').first().waitFor();
      await real.page.evaluate(() => document.fonts.ready);
      const m = await real.page.evaluate(() => {
        const box = document.querySelector('.dense--device-parts');
        return { page: document.documentElement.scrollWidth - innerWidth, table: box.querySelector('table').getBoundingClientRect().right - box.getBoundingClientRect().right };
      });
      check(m.page === 0 && m.table <= 0.5, `R6 ${w} a device's parts table stays in its column`, m);
      await assertClean(real, `R6 ${w}`);
    } finally {
      await real.context.close();
    }
  }
});

// Owner, 2 January 2027 (cohdl#16): a package page has no lands block, whatever
// it declares; a footprint is drawn on its own page. One and two footprints are
// the counts where the old block was tallest; @contrib/rtc is a captured
// package with three.
block('R7 no lands block on a package page; a footprint page keeps its drawing and body', async (browser) => {
  const footprint = ALL_KINDS_API.items.find((i) => i.name === 'FP_TEST');
  const rest = ALL_KINDS_API.items.filter((i) => i.kind !== 'footprint');
  const withFootprints = (n) => ({
    ...ALL_KINDS_API,
    items: [...rest, ...Array.from({ length: n }, (_, i) => (i ? { ...footprint, name: `FP_TEST_${i}`, fq: `contrib_allkinds::FP_TEST_${i}` } : footprint))],
  });
  const opening = (page) => page.evaluate(() => {
    const tabs = document.querySelector('.pkgtabs');
    const above = (e) => !!(e.compareDocumentPosition(tabs) & Node.DOCUMENT_POSITION_FOLLOWING);
    return {
      // A selected part or pad draws its own preview in the API tab's detail
      // column. Anywhere else on a package page, above or below the tabs, is a block.
      drawn: [...document.querySelectorAll('main svg.land')].filter((e) => !e.closest('.detail .pad-preview')).length,
      heads: [...document.querySelectorAll('main h2')].filter(above).map((e) => e.textContent),
      desc: document.querySelector('.pkgdesc').getBoundingClientRect().top,
      tabs: tabs.getBoundingClientRect().bottom,
      fold: innerHeight,
    };
  });
  const opens = (m) => m.drawn === 0 && m.heads.length === 0 && m.desc < m.tabs && m.tabs <= m.fold;
  const ready = { '': '.ov__main .code', api: '.detail h2', versions: '.tbl--data', documents: '.doc-article .md' };
  for (const [w, h] of WIDTHS) {
    for (const [pkg, n] of [['@contrib/allkinds', 1], ['@contrib/allkinds', 2], ['@contrib/rtc', 3]]) {
      const ctx = await openContext(browser, w, h, 'reduce');
      try {
        await setupAllKindsRoutes(ctx.page, { api: withFootprints(n) });
        const seen = {};
        for (const [view, selector] of Object.entries(ready)) {
          if (pkg === '@contrib/rtc' && view === 'documents') continue; // its README is not captured
          await ctx.page.goto(`${SITE}/package/${pkg}${view ? `?view=${view}` : ''}`, { waitUntil: 'domcontentloaded' });
          await ctx.page.waitForSelector(selector);
          seen[view || 'overview'] = await opening(ctx.page);
        }
        check(Object.values(seen).every(opens), `R7 ${w} ${pkg} with ${n} footprint(s): every tab opens on description and tabs`, seen);
        if (n === 1) {
          for (const where of ['above', 'below']) {
            await ctx.page.evaluate((where) => {
              const e = document.createElement('section');
              e.id = 'control';
              e.innerHTML = '<h2>Lands</h2><svg class="land" viewBox="0 0 10 6"></svg>';
              if (where === 'above') document.querySelector('.pkgdesc').before(e);
              else document.querySelector('main').append(e);
            }, where);
            const back = await opening(ctx.page);
            await ctx.page.evaluate(() => document.querySelector('#control').remove());
            check(back.drawn === 1 && !opens(back), `R7 ${w} control: a lands block put back ${where} the tabs is seen`, back);
          }
        }
        if (pkg === '@contrib/rtc') {
          const asked = [];
          const note = (r) => r.url().includes('/api/models') && asked.push(r.url());
          ctx.page.on('request', note);
          await ctx.page.goto(`${SITE}/package/@contrib/rtc?view=api&item=contrib_rtc%3A%3ARTC_PCF85063ATT`, { waitUntil: 'domcontentloaded' });
          await ctx.page.waitForSelector('.detail .pad-preview svg.land');
          const part = await opening(ctx.page);
          check(opens(part) && asked.length === 0, `R7 ${w} a selected part has no lands block and asks for no body states`, { part, asked });
          ctx.page.off('request', note);
          await ctx.page.goto(`${SITE}/package/@contrib/rtc?view=api&item=contrib_rtc%3A%3ASOP8P65X490X110N`, { waitUntil: 'domcontentloaded' });
          await ctx.page.waitForFunction(() => document.querySelector('.fp__state .chip')?.textContent?.trim() === '3D body');
          const fp = await ctx.page.evaluate(() => ({
            h1: document.querySelector('h1').textContent.replaceAll('\u200b', ''),
            pads: document.querySelectorAll('.fp__view svg.land .pads > *').length,
            width: document.querySelector('.fp__view svg.land').getBoundingClientRect().width,
            body: [...document.querySelectorAll('.fp__state button')].map((e) => e.textContent.trim()),
          }));
          check(fp.h1 === 'SOP8P65X490X110N' && fp.pads === 8 && fp.width > 200 && fp.body.includes('3D body'), `R7 ${w} a footprint's own page keeps its drawing and 3D body control`, fp);
        }
        await assertClean(ctx, `R7 ${w} ${pkg} ${n}`);
      } finally {
        await ctx.context.close();
      }
    }
  }
});

block('Responsive and reduced/default motion sweep on changed views including ready 3D viewer', async (browser) => {
  const viewSpecs = [
    {
      name: 'overview',
      route: '/package/@contrib/allkinds',
      ready: async (p) => {
        await p.waitForSelector('.doc-article .md');
        await p.waitForSelector('.ov__main .code');
      },
    },
    {
      name: 'api',
      route: '/package/@contrib/allkinds?view=api',
      ready: async (p) => {
        await p.waitForSelector('.virtual-explorer a');
        await p.waitForSelector('.detail h2');
      },
    },
    {
      name: 'documents',
      route: '/package/@contrib/allkinds?view=documents',
      ready: async (p) => {
        await p.waitForSelector('.doc-head h2');
        await p.waitForSelector('.doc-article .md');
      },
    },
    {
      name: 'footprint-land',
      route: '/package/@contrib/allkinds?view=api&item=contrib_allkinds%3A%3AFP_TEST',
      ready: async (p) => {
        await p.waitForSelector('.fp__view svg');
        await p.waitForSelector('.fp__pads tbody tr');
      },
    },
    {
      name: 'footprint-3d-ready',
      route: '/package/@contrib/allkinds?view=api&item=contrib_allkinds%3A%3AFP_TEST&body=1',
      ready: async (p) => {
        await p.waitForSelector('.viewer3d-facts', { timeout: 45000 });
        await p.waitForSelector('.viewer3d-canvas');
      },
      extraCheck: async (p, w, motion) => {
        const c = await p.evaluate(() => {
          const el = document.querySelector('.viewer3d-canvas');
          return { copper: el?.dataset.copper, courtyard: el?.dataset.courtyard };
        });
        await p.screenshot({ path: path.join(SHOTS, `r4-viewer3d-${w}-${motion}.png`) });
        return c.copper === '#c98b55' && c.courtyard === '#77766f';
      },
    },
  ];

  for (const motion of ['no-preference', 'reduce']) {
    for (const [w, h] of WIDTHS) {
      const ctx = await openContext(browser, w, h, motion);
      try {
        await setupAllKindsRoutes(ctx.page);
        for (const spec of viewSpecs) {
          await ctx.page.goto(`${SITE}${spec.route}`, { waitUntil: 'domcontentloaded' });
          await spec.ready(ctx.page);
          const m = await ctx.page.evaluate(() => ({
            h1Count: document.querySelectorAll('h1').length,
            overflow: document.documentElement.scrollWidth - innerWidth,
            focusSkip: (() => {
              const s = document.querySelector('.skip');
              return !!s && s.getAttribute('href') === '#main';
            })(),
          }));
          const extraOk = spec.extraCheck ? await spec.extraCheck(ctx.page, w, motion) : true;
          check(
            m.h1Count === 1 && m.overflow === 0 && m.focusSkip && extraOk,
            `Motion=${motion} ${w} ${spec.name}: loaded view, single h1, no overflow, skip link`,
            { m, extraOk },
          );
        }
        await assertClean(ctx, `Motion=${motion} ${w}`);
      } finally {
        await ctx.context.close();
      }
    }
  }
});

async function main() {
  fs.mkdirSync(SHOTS, { recursive: true });
  const only = process.argv.find((a) => a.startsWith('--only='))?.split('=')[1];
  const selected = only ? blocks.filter((b) => b.name.includes(only)) : blocks;
  console.log('VERIFY-EXTRA', `cpus=${os.cpus().length}`, new Date().toISOString(), 'SITE', SITE, only ? `only=${only}` : '');
  const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright-core');
  // Do NOT pass --disable-gpu unconditionally so WebGL software/hardware context works for 3D viewer.
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  try {
    for (const b of selected) {
      blocksRun++;
      console.log('BLOCK', b.name, new Date().toISOString());
      try {
        await b.run(browser);
      } catch (e) {
        check(false, `${b.name} threw`, e.stack || e.message);
      }
    }
  } finally {
    await browser.close();
  }
  fs.writeFileSync(path.join(OUT, 'verify-extra.json'), JSON.stringify({ checks, failures, blocksRun, report }, null, 2));
  console.log(`verify-extra: ${checks} checks ran; ${failures} failures; ${blocksRun}/${selected.length} blocks ran`);
  process.exitCode = failures ? 1 : 0;
}

await main();
