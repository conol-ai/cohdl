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
  // 3 vertices (vec3 float32): (0,0,0), (2,0,0), (0,2,1) -> 36 bytes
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
  out.writeUInt32LE(0x46546c67, o); o += 4; // 'glTF'
  out.writeUInt32LE(2, o); o += 4; // version 2
  out.writeUInt32LE(totalLen, o); o += 4;
  out.writeUInt32LE(jsonBuf.length, o); o += 4;
  out.writeUInt32LE(0x4e4f534a, o); o += 4; // 'JSON'
  jsonBuf.copy(out, o); o += jsonBuf.length;
  out.writeUInt32LE(binBuf.length, o); o += 4;
  out.writeUInt32LE(0x004e4942, o); o += 4; // 'BIN\0'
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

async function openContext(browser, width = 1440, height = 900, reducedMotion = 'reduce') {
  const context = await browser.newContext({ viewport: { width, height }, reducedMotion });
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
    if (u.origin !== new URL(SITE).origin && !u.protocol.startsWith('data:')) {
      externalRequests.push(req.url());
    }
  });
  return { context, page, pageErrors, consoleErrors, externalRequests };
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
}

// ---- R1: ErrorState §5.15 & failed package h1 geometry -----------------------
block('R1 error alert §5.15 frame/color and failed package h1 geometry', async (browser) => {
  for (const [w, h] of WIDTHS) {
    const { context, page, pageErrors } = await openContext(browser, w, h, 'reduce');
    try {
      await page.route('**/api/packages/missing-pkg', (r) =>
        r.fulfill({ status: 404, contentType: 'application/json', body: JSON.stringify({ error: 'package not found' }) }),
      );
      await page.goto(`${SITE}/package/missing-pkg`, { waitUntil: 'domcontentloaded' });
      await page.waitForSelector('.error[role="alert"]');
      const failedStyle = await page.evaluate(() => {
        const err = document.querySelector('.error[role="alert"]');
        const h2 = err?.querySelector('h2');
        const h1 = document.querySelector('h1');
        const wrap = h1?.closest('.wrap');
        const es = getComputedStyle(err);
        const hs = getComputedStyle(h2);
        const h1s = getComputedStyle(h1);
        const edge = wrap.getBoundingClientRect().left + parseFloat(getComputedStyle(wrap).paddingLeft);
        return {
          shadow: es.boxShadow,
          h2Color: hs.color,
          h2Size: hs.fontSize,
          h1Font: h1s.fontFamily,
          h1Size: h1s.fontSize,
          h1Line: h1s.lineHeight,
          h1LeftDiff: Math.abs(h1.getBoundingClientRect().left - edge),
          overflow: document.documentElement.scrollWidth - innerWidth,
        };
      });
      check(
        failedStyle.shadow.includes('rgb(239, 104, 114)') && failedStyle.shadow.includes('inset') &&
        failedStyle.h2Color === 'rgb(239, 104, 114)' && failedStyle.h2Size === '18px',
        `R1 ${w} ErrorState matches DESIGN.md §5.15 top rule and Sub --bad heading`,
        failedStyle,
      );
      // Compare against loaded package h1 geometry at the same width.
      await page.goto(`${SITE}/package/@contrib/rtc`, { waitUntil: 'domcontentloaded' });
      await page.waitForSelector('.pkghead h1');
      const loadedH1 = await page.evaluate(() => {
        const s = getComputedStyle(document.querySelector('.pkghead h1'));
        return { font: s.fontFamily, size: s.fontSize, line: s.lineHeight };
      });
      check(
        failedStyle.h1Font === loadedH1.font && failedStyle.h1Size === loadedH1.size &&
        failedStyle.h1Line === loadedH1.line && failedStyle.h1LeftDiff <= 0.5 &&
        failedStyle.overflow === 0 && pageErrors.length === 0,
        `R1 ${w} failed package h1 matches loaded .pkghead h1 geometry without overflow`,
        { failedStyle, loadedH1, pageErrors },
      );
      if (w === 1440 || w === 390) {
        await page.goto(`${SITE}/package/missing-pkg`, { waitUntil: 'domcontentloaded' });
        await page.waitForSelector('.error[role="alert"]');
        await page.screenshot({ path: path.join(SHOTS, `r1-failed-pkg-${w}.png`) });
      }
    } finally {
      await context.close();
    }
  }
  // Negative control: removing the §5.15 top rule/color must fail the exact predicate.
  const { context, page } = await openContext(browser, 1440, 900, 'reduce');
  try {
    await page.route('**/api/me', (r) => r.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ error: 'session error' }) }));
    await page.goto(`${SITE}/account`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.error[role="alert"]');
    await page.addStyleTag({ content: '.error { box-shadow: none !important; } .error > h2 { color: var(--tx) !important; }' });
    const broken = await page.evaluate(() => {
      const err = document.querySelector('.error[role="alert"]');
      return { shadow: getComputedStyle(err).boxShadow, color: getComputedStyle(err.querySelector('h2')).color };
    });
    check(
      !broken.shadow.includes('rgb(239, 104, 114)') && broken.color !== 'rgb(239, 104, 114)',
      'R1 negative control: stripped §5.15 alert rule/color is detected',
      broken,
    );
  } finally {
    await context.close();
  }
});

// ---- R2: Pending, empty, missing version/item/land, source, footprint --------
block('R2 pending, empty, missing version/item/land, source excerpt, footprint fallback', async (browser) => {
  const { context, page, pageErrors } = await openContext(browser, 1440, 900, 'reduce');
  const held = [];
  const hold = async (route) => { await new Promise((res) => held.push(res)); await route.abort().catch(() => {}); };
  try {
    // 1. api_docs: false -> settles immediately without spinner.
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
    await page.waitForTimeout(400);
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

    // 2. api_docs: true + /api/apidocs 404 (null) -> neutral empty state.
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

    // 3. SourceExcerpt with no part/file and no dependencies -> settles neutrally (no spinner).
    await page.goto(`${SITE}/package/api-404-pkg`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.ov__main');
    await page.waitForTimeout(400);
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

    // 4. Missing version -> does not silently show newest version.
    await page.goto(`${SITE}/package/@contrib/rtc?version=9.9.9`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.empty');
    const missingVerText = await page.locator('main').innerText();
    check(
      missingVerText.includes('9.9.9 is not published') && !missingVerText.includes('0.2.4 —'),
      'R2 missing version shows explicit not-published state instead of newest version',
      missingVerText.slice(0, 300),
    );

    // 5. Missing item & missing land -> do not silently select an unrelated item.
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

    // 6. Empty LandDrawing (0 pads) -> visible fallback text, not blank SVG.
    await page.goto(`${SITE}/package/@contrib/allkinds?view=api&item=contrib_allkinds%3A%3AFP_EMPTY`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.fp__view');
    const emptyFp = await page.evaluate(() => ({
      viewText: document.querySelector('.fp__view').innerText,
      svgs: document.querySelectorAll('.fp__view svg').length,
      padsText: document.querySelector('.fp__pads').innerText,
      usedByText: document.querySelector('.fp__facts').innerText,
    }));
    check(
      emptyFp.viewText.includes('No pad geometry declared') && emptyFp.svgs === 0 &&
      emptyFp.padsText.includes('No pad placements declared') &&
      emptyFp.usedByText.includes('No parts in this version reference this footprint'),
      'R2 zero-pad footprint shows visible fallback, empty pads, and empty Used by',
      emptyFp,
    );

    // 7. Footprint early return must NOT conceal /api/apidocs failure or treat 3-part projection as exhaustive.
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
    } finally {
      held.splice(0).forEach((fn) => fn());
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
    } finally {
      await cErr.context.close();
    }

    // 8. 413 /api/lands fallback to projectLands(/api/apidocs).
    const c413 = await openContext(browser, 1440, 900, 'reduce');
    try {
      await setupAllKindsRoutes(c413.page, {
        lands: (r) => r.fulfill({ status: 413, contentType: 'application/json', body: JSON.stringify({ error: 'too large' }) }),
      });
      await c413.page.goto(`${SITE}/package/@contrib/allkinds`, { waitUntil: 'domcontentloaded' });
      await c413.page.waitForSelector('.landcell');
      check((await c413.page.locator('.landcell').count()) === 2, 'R2 413 /api/lands falls back to projectLands');
    } finally {
      await c413.context.close();
    }

    // 9. Zero packages index.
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
    } finally {
      await cZero.context.close();
    }

    check(pageErrors.length === 0, 'R2 zero page errors', pageErrors);
  } finally {
    held.splice(0).forEach((fn) => fn());
    await context.close();
  }
});

// ---- R3: Published documents, Markdown styling, relative images/links --------
block('R3 inline documents, Markdown styling, sibling image/link, error/retry, mobile scroll', async (browser) => {
  for (const [w, h] of WIDTHS) {
    const { context, page, pageErrors } = await openContext(browser, w, h, 'reduce');
    try {
      await setupAllKindsRoutes(page);
      // Overview README inline + sibling image + escaped raw HTML.
      await page.goto(`${SITE}/package/@contrib/allkinds`, { waitUntil: 'domcontentloaded' });
      await page.waitForSelector('.doc-article .md');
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
        ov.overflow === 0 && pageErrors.length === 0,
        `R3 ${w} Overview README renders safe Markdown, sibling image, list markers, accessible code/table without overflow`,
        { ov, pageErrors },
      );

      // Documents tab: inline selection, sibling link navigation, plain text, binary download.
      await page.goto(`${SITE}/package/@contrib/allkinds?view=documents`, { waitUntil: 'domcontentloaded' });
      await page.waitForSelector('.doc-article .md');
      if (w === 1440 || w === 390) {
        await page.screenshot({ path: path.join(SHOTS, `r3-documents-${w}.png`) });
      }
      // Click sibling link [the companion guide](guide.md) -> switches inline to docs/guide.md.
      await page.locator('.doc-article a', { hasText: 'the companion guide' }).click();
      await page.waitForFunction(() => document.querySelector('.doc-head h2')?.textContent === 'docs/guide.md');
      check(
        (await page.locator('.doc-article').innerText()).includes('Calibration takes two readings'),
        `R3 ${w} sibling Markdown link switches inline inside Documents tab`,
      );
      // Select plain text doc.
      await page.locator('.doc-pick', { hasText: 'docs/notes.txt' }).click();
      await page.waitForFunction(() => document.querySelector('.doc-head h2')?.textContent === 'docs/notes.txt');
      check(
        (await page.locator('.doc-article pre').innerText()).includes('Plain text errata line 1'),
        `R3 ${w} plain text document renders in preformatted block`,
      );
      // Select binary PDF doc.
      await page.locator('.doc-pick', { hasText: 'docs/datasheet.pdf' }).click();
      await page.waitForFunction(() => document.querySelector('.doc-head h2')?.textContent === 'docs/datasheet.pdf');
      check(
        (await page.locator('a', { hasText: 'Download docs/datasheet.pdf' }).count()) === 1,
        `R3 ${w} binary document offers archive download`,
      );
    } finally {
      await context.close();
    }
  }

  // Document load failure + Retry + empty text + empty docs list.
  const { context, page } = await openContext(browser, 1440, 900, 'reduce');
  try {
    let failReadme = true;
    await setupAllKindsRoutes(page, {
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
    await page.goto(`${SITE}/package/@contrib/allkinds?view=documents`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.detail [role="alert"]', { timeout: 30000 });
    check(
      (await page.locator('.detail [role="alert"]').innerText()).includes('HTTP 500'),
      'R3 document error shows §5.15 alert',
      await page.locator('.detail [role="alert"]').innerText(),
    );
    failReadme = false;
    await page.locator('.detail [role="alert"] button', { hasText: 'Try again' }).click();
    await page.waitForSelector('.doc-article .md');
    check(
      (await page.locator('.doc-article').innerText()).includes('Loaded after retry.'),
      'R3 document Retry recovers inline Markdown',
    );
    await page.locator('.doc-pick', { hasText: 'docs/guide.md' }).click();
    await page.waitForSelector('.detail .empty');
    check(
      (await page.locator('.detail .empty').innerText()).includes('docs/guide.md is empty'),
      'R3 empty text document settles neutrally',
    );
  } finally {
    await context.close();
  }
});

// ---- R4: All 8 API kinds, padFacts inset, optional pins, 3D viewer & tokens --
block('R4 all 8 API kinds, filters, padFacts inset, optional pins, 3D viewer + token tracking', async (browser) => {
  const { context, page, pageErrors } = await openContext(browser, 1440, 900, 'reduce');
  const requests = [];
  page.on('request', (r) => requests.push(r.url()));
  try {
    await setupAllKindsRoutes(page);
    await page.goto(`${SITE}/package/@contrib/allkinds?view=api`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.explorer');

    // Device default with variants & optional dashed pin.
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
    // Switch variant to QFN10 -> pins update to ALERT.
    await page.locator('.detail button', { hasText: 'QFN10' }).click();
    check(
      (await page.locator('.detail').innerText()).includes('ALERT'),
      'R4 device variant button updates pin table and symbol',
    );

    // Filter by q & kind.
    await page.fill('[aria-label="Filter API items"]', 'PAD_INSET');
    await page.waitForFunction(() => document.querySelectorAll('.virtual-explorer a').length === 1);
    check(
      new URL(page.url()).searchParams.get('q') === 'PAD_INSET',
      'R4 API filter updates list and URL q param',
    );

    // Pad item: verify main's inset paste formatter (NO raw JSON).
    await page.locator('.virtual-explorer a', { hasText: 'PAD_INSET' }).click();
    await page.waitForFunction(() => document.querySelector('.detail h2')?.textContent?.trim() === 'PAD_INSET');
    const padText = await page.locator('.detail').innerText();
    check(
      padText.includes('inset (left / top / right / bottom) 0 / 0.1 / 0.2 / 0.3 mm') && !padText.includes('{"inset"'),
      'R4 pad detail uses padFacts with main inset label and no raw JSON',
      padText,
    );

    // Inspect remaining kinds: part, trait, fn, subdesign, design.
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

    // Footprint via ?land=file:name: lazy viewer must NOT download before clicking 3D body.
    requests.length = 0;
    await page.goto(`${SITE}/package/@contrib/allkinds?view=api&land=${encodeURIComponent('src/fp.cohdl:FP_TEST')}`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.fp__view svg');
    check(
      !requests.some((u) => /viewer3d-|model-mesh/.test(u)),
      'R4 Land view loads neither viewer3d chunk nor mesh before clicking 3D body',
    );

    // Click 3D body -> local GLB loads, canvas renders (or WebGL status reported), token colors match --pcb-cu-top & --tx-3.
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

      // Token change test: override CSS tokens and reopen 3D body.
      await page.getByRole('button', { name: 'Land', exact: true }).click();
      await page.addStyleTag({ content: ':root { --pcb-cu-top: #11aa22; --tx-3: #334455; }' });
      await page.getByRole('button', { name: '3D body', exact: true }).click();
      await page.waitForSelector('.viewer3d-facts');
      const mutated = await page.evaluate(() => {
        const c = document.querySelector('.viewer3d-canvas');
        return { copper: c?.dataset.copper, courtyard: c?.dataset.courtyard };
      });
      check(
        mutated.copper === '#11aa22' && mutated.courtyard === '#334455',
        'R4 3D viewer tracks mutated CSS tokens at render initialization',
        mutated,
      );
    } else {
      console.log('NOTE WebGL unavailable in headless Chrome:', viewerState.failedText);
      check(false, 'R4 3D viewer WebGL ready (report if host lacks WebGL)', viewerState);
    }

    // Missing mesh (404 with source_sha256) -> neutral role="status", NOT red alert, Show land drawing works.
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
      check(
        !(await cMiss.page.locator('.fp__view').isHidden()),
        'R4 Show land drawing restores Land from missing mesh',
      );
    } finally {
      await cMiss.context.close();
    }

    // VRML download-only & missing-blob model states.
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
      } finally {
        await cAlt.context.close();
      }
    }

    check(pageErrors.length === 0, 'R4 zero page errors', pageErrors);
  } finally {
    await context.close();
  }
});

// ---- R5 + R0 extra branches: route access, independent paging, filters -------
block('R5 route access (/request, official /admin), independent paging, query validation, extra branches', async (browser) => {
  // 1. Visible /request link in footer + official /admin link on /account (absent for contrib/brand).
  for (const [who, meBody, expectAdmin] of [
    ['official', fx.official, true],
    ['contrib', fx.contrib, false],
    ['brand', fx.brand, false],
  ]) {
    const { context, page, pageErrors } = await openContext(browser, 1440, 900, 'reduce');
    try {
      await page.route('**/api/me', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(meBody) }));
      await page.route('**/api/config', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(fx.config) }));
      await page.goto(`${SITE}/account`, { waitUntil: 'domcontentloaded' });
      await page.waitForSelector('.page__facts');
      const hasAdmin = (await page.locator('main a[href="/admin"]').count()) > 0;
      const hasFooterRequest = (await page.locator('footer.rfoot a[href="/request"]').count()) === 1;
      check(
        hasAdmin === expectAdmin && hasFooterRequest && pageErrors.length === 0,
        `R5 /account (${who}): /admin visible=${expectAdmin}, footer /request visible`,
        { hasAdmin, hasFooterRequest, pageErrors },
      );
      if (who === 'official') {
        await page.screenshot({ path: path.join(SHOTS, 'r5-account-official-1440.png') });
      }
    } finally {
      await context.close();
    }
  }

  // 2. Independent paging for parts and packages + short query validation + 400 vs 503 + repeated class URL.
  const { context, page, pageErrors } = await openContext(browser, 1440, 900, 'reduce');
  try {
    const searchHits = [];
    await page.route((u) => u.pathname === '/search', (r) => {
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

    // Short query (<3 chars) must NOT call /search and must NOT claim E1204.
    await page.goto(`${SITE}/packages?q=ab`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.results .empty');
    const shortTxt = await page.locator('main').innerText();
    check(
      searchHits.length === 0 && shortTxt.includes('at least 3 characters') && !shortTxt.includes('E1204'),
      'R5 short query shows validation message without calling /search or showing E1204',
      { searchHits, shortTxt },
    );

    // 400 validation error from server must NOT claim E1204.
    await page.goto(`${SITE}/packages?q=bad400`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('[role="alert"]');
    const bad400Txt = await page.locator('main').innerText();
    check(
      bad400Txt.includes('The search query was rejected') && !bad400Txt.includes('E1204'),
      'R5 server 400 search error stays distinct from E1204 unreachable',
    );

    // Independent paging: paging parts preserves packages, paging packages preserves parts.
    searchHits.length = 0;
    await page.goto(`${SITE}/packages?q=resistor&supplier=lcsc&class=resistor&class=0402`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.results__packages .list li');
    check(
      searchHits[0]?.includes('supplier=lcsc') && searchHits[0]?.includes('class=resistor') && searchHits[0]?.includes('class=0402'),
      'R5 repeated class and supplier params forward to /search',
      searchHits,
    );

    searchHits.length = 0;
    await page.goto(`${SITE}/packages?q=resistor`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.results__packages .list li');
    await page.getByRole('button', { name: 'Show the next 8 parts', exact: true }).click();
    await page.waitForFunction(() => document.querySelectorAll('.results__packages .list li').length === 16);
    const pkgAfterPartPage = await page.locator('.results__parts .pkgs li').count();
    check(
      pkgAfterPartPage === 2 && searchHits.some((h) => h.includes('kind=part') && h.includes('offset=8')),
      'R5 paging parts keeps existing packages intact',
      { pkgAfterPartPage, searchHits },
    );

    await page.getByRole('button', { name: 'Show the next 8 packages', exact: true }).click();
    await page.waitForFunction(() => document.querySelectorAll('.results__parts .pkgs li').length === 4);
    const partsAfterPkgPage = await page.locator('.results__packages .list li').count();
    check(
      partsAfterPkgPage === 16 && searchHits.some((h) => h.includes('kind=package') && h.includes('offset=2')),
      'R5 paging packages keeps existing parts intact',
      { partsAfterPkgPage, searchHits },
    );

    // Request link inside search results carries ?part=<q>.
    const reqHref = await page.locator('.results a[href^="/request"]').first().getAttribute('href');
    check(reqHref === '/request?part=resistor', 'R5 search results link to /request?part=resistor', reqHref);

    // Tier & sort URL filters on /packages without q.
    await page.goto(`${SITE}/packages?tier=official&sort=name`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.idx__tbl');
    const tierState = await page.evaluate(() => ({
      text: document.querySelector('.idx__bar').innerText,
      orderCurrent: document.querySelector('.idx__bar .seg [aria-current="true"]')?.textContent,
      rows: document.querySelectorAll('.idx__tbl tbody th[scope="row"]').length,
    }));
    check(
      tierState.text.includes('official') && tierState.orderCurrent === 'Name' && tierState.rows > 0 && tierState.rows < 69,
      'R5 /packages?tier=official&sort=name filters tier and orders by name',
      tierState,
    );

    // R0 extra branches: /docs copy fallback ("Selected") when clipboard rejects, /request client validation focus,
    // /account sign-out returns to /, /admin empty & truncated & cancel dialog.
    await page.addInitScript(() => {
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: { writeText: () => Promise.reject(new Error('denied')) },
      });
    });
    await page.goto(`${SITE}/docs`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.cmd button');
    await page.locator('.cmd button').first().click();
    await page.waitForFunction(() => document.querySelector('.cmd button')?.textContent?.trim() === 'Selected');
    check(true, 'R0 /docs Copy button falls back to Selected when clipboard is refused');

    // /request client-side validation + focus on first invalid field.
    await page.route('**/api/config', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(fx.config) }));
    await page.goto(`${SITE}/request`, { waitUntil: 'domcontentloaded' });
    await page.getByRole('button', { name: 'Submit request', exact: true }).click();
    await page.waitForSelector('[role="alert"]');
    const reqFocus = await page.evaluate(() => ({
      activeId: document.activeElement?.id,
      invalidCount: document.querySelectorAll('[aria-invalid="true"]').length,
    }));
    check(
      reqFocus.activeId === 'request-manufacturer' && reqFocus.invalidCount === 3,
      'R0 /request client validation marks invalid fields and moves focus to first',
      reqFocus,
    );

    // /admin empty registry & truncated notice.
    await page.route('**/api/me', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(fx.official) }));
    await page.route('**/api/admin/accounts?*', (r) =>
      r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ accounts: fx.accounts.accounts, truncated: true }) }),
    );
    await page.goto(`${SITE}/admin`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.explorer .list');
    check(
      (await page.locator('.explorer').innerText()).includes('Showing the first 2 accounts.'),
      'R0 /admin displays truncated accounts notice',
    );

    // /admin/requests truncated notice.
    await page.route('**/api/admin/component-requests?*', (r) =>
      r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ requests: fx.requests.requests, truncated: true }) }),
    );
    await page.goto(`${SITE}/admin/requests`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('table.requests');
    check(
      (await page.locator('main').innerText()).includes('Showing the first 2 requests.'),
      'R0 /admin/requests displays truncated requests notice',
    );

    // /account sign-out navigates back to /.
    await page.route('**/api/session', (r) =>
      r.request().method() === 'DELETE'
        ? r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ signed_out: true }) })
        : r.continue(),
    );
    await page.goto(`${SITE}/account`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('.page__facts');
    await page.getByRole('button', { name: 'Sign out', exact: true }).click();
    await page.waitForFunction(() => location.pathname === '/');
    check(true, 'R0 /account sign-out returns to /');

    check(pageErrors.length === 0, 'R5 zero page errors', pageErrors);
  } finally {
    await context.close();
  }
});

// ---- Motion & responsive checks on changed views -----------------------------
block('Responsive and reduced/default motion sweep on changed views', async (browser) => {
  for (const motion of ['no-preference', 'reduce']) {
    for (const [w, h] of WIDTHS) {
      const { context, page, pageErrors } = await openContext(browser, w, h, motion);
      try {
        await setupAllKindsRoutes(page);
        for (const route of [
          '/package/@contrib/allkinds',
          '/package/@contrib/allkinds?view=api',
          '/package/@contrib/allkinds?view=documents',
          '/package/@contrib/allkinds?view=api&item=contrib_allkinds%3A%3AFP_TEST',
        ]) {
          await page.goto(`${SITE}${route}`, { waitUntil: 'domcontentloaded' });
          await page.waitForSelector('main h1');
          await page.waitForTimeout(200);
          const m = await page.evaluate(() => ({
            h1Count: document.querySelectorAll('h1').length,
            overflow: document.documentElement.scrollWidth - innerWidth,
            focusSkip: (() => {
              const s = document.querySelector('.skip');
              return !!s && s.getAttribute('href') === '#main';
            })(),
          }));
          check(
            m.h1Count === 1 && m.overflow === 0 && m.focusSkip && pageErrors.length === 0,
            `Motion=${motion} ${w} ${route}: single h1, no overflow, skip link, no errors`,
            { m, pageErrors },
          );
        }
      } finally {
        await context.close();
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
