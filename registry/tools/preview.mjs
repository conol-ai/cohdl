// Read-only offline review server: actual Worker for listing/lands, captured
// public responses for other APIs. Never proxies production or accepts writes.
//
// `--states` adds a DEV PREVIEW of the sweep's states (tools/preview-states.mjs):
// a list of them at /states, and `?state=<name>` on a page to see one. It is
// not part of the build, not shipped, and never evidence for a checklist row.
// A request a state answers is answered from the sweep's fixtures, whatever
// its method, and stores nothing. Without the flag nothing here changes, and
// that is what the sweep and the harness are run against.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import { createHash } from 'node:crypto';
import { gunzipSync } from 'node:zlib';
import { DatabaseSync } from 'node:sqlite';
const root = fileURLToPath(new URL('../../', import.meta.url));
const require = createRequire(new URL('../package.json', import.meta.url));
const { build } = require('esbuild'); // already in the Vite toolchain
const temporary = fs.mkdtempSync(path.join(os.tmpdir(), 'cohdl-registry-preview-'));
await build({ entryPoints: [path.join(root, 'registry/src/worker/index.ts')], bundle: true, platform: 'node', format: 'esm', outfile: path.join(temporary, 'worker.mjs') });
const { default: worker, withProductionSecurity } = await import(path.join(temporary, 'worker.mjs'));
const fixtureRoot = new URL('./fixtures/', import.meta.url);
const manifest = JSON.parse(fs.readFileSync(new URL('manifest.json', fixtureRoot)));
function read(entry) {
  const bytes = gunzipSync(fs.readFileSync(new URL(entry.file, fixtureRoot)));
  if (bytes.length !== entry.bytes || createHash('sha256').update(bytes).digest('hex') !== entry.sha256) throw new Error(`Fixture hash mismatch: ${entry.file}`);
  return bytes;
}
const snapshots = new Map(manifest.responses.map(entry => [entry.url, read(entry)]));
const catalogue = JSON.parse(read(manifest.catalogue));
const db = new DatabaseSync(':memory:');
db.exec('CREATE TABLE packages(name TEXT PRIMARY KEY,tier TEXT); CREATE TABLE versions(name TEXT,version TEXT,published_at TEXT,description TEXT,api_docs_size INTEGER,api_docs_r2_key TEXT)');
const objects = new Map();
for (const row of catalogue) {
  const url = '/api/apidocs?' + new URLSearchParams({pkg: row.name, version: row.latest});
  const bytes = snapshots.get(url);
  const key = bytes ? 'sidecar/' + createHash('sha256').update(bytes).digest('hex') : null;
  if (bytes) objects.set(key, bytes);
  db.prepare('INSERT INTO packages VALUES(?,?)').run(row.name, row.tier);
  db.prepare('INSERT INTO versions VALUES(?,?,?,?,?,?)').run(row.name, row.latest, row.updated, row.description, bytes?.length ?? null, key);
}
const env = {
  DB: { prepare(sql) { let args = []; return { bind(...values) { args = values; return this; }, first: async () => db.prepare(sql).get(...args), all: async () => ({results: db.prepare(sql).all(...args)}) }; } },
  PKG: { get: async key => { const bytes = objects.get(key); return bytes ? {body: bytes, json: async () => JSON.parse(bytes)} : null; } },
};
const entries = new Map();
globalThis.caches = { default: { match: async key => entries.get(key.url)?.clone(), put: async (key, response) => { entries.set(key.url, response.clone()); } } };
const mime = {'.html':'text/html','.css':'text/css','.js':'text/javascript','.mjs':'text/javascript','.woff2':'font/woff2','.webp':'image/webp','.svg':'image/svg+xml','.json':'application/json'};
function asset(base, pathname, spa = false) {
  let file = path.resolve(base, '.' + decodeURIComponent(pathname));
  if (file !== base && !file.startsWith(base + path.sep)) return new Response('Forbidden', {status:403});
  if (!fs.existsSync(file) || fs.statSync(file).isDirectory()) {
    if (!spa) return new Response('Not found', {status:404});
    file = path.join(base, 'index.html');
  }
  return new Response(fs.readFileSync(file), {headers:{'Content-Type':mime[path.extname(file)] ?? 'application/octet-stream'}});
}
const states = process.argv.includes('--states') ? await import('./preview-states.mjs') : null;
function server(port, handler, variable, staged = null) {
  const server = http.createServer(async (req, res) => {
    try {
      const url = new URL(req.url, `http://127.0.0.1:${port}`);
      const fixture = staged ? await staged(req, url) : null;
      if (fixture === states?.HELD) return; // never answered: the request stays open
      if (!fixture && req.method !== 'GET') { res.writeHead(405); res.end('Read-only preview'); return; }
      const response = fixture ?? await handler(url);
      res.writeHead(response.status, Object.fromEntries(response.headers));
      res.end(Buffer.from(await response.arrayBuffer()));
    } catch (error) { console.error(error); res.writeHead(500); res.end(String(error)); }
  });
  // A busy port is the one setup failure a reviewer hits on a shared machine.
  // Name the override instead of printing a listen stack trace.
  server.on('error', error => {
    if (error.code !== 'EADDRINUSE') throw error;
    console.error(`127.0.0.1:${port} is already in use. Set ${variable} to a free port, and point the harness at it.`);
    process.exit(1);
  });
  server.listen(port, '127.0.0.1', () => console.log(`http://127.0.0.1:${port}`));
  return server;
}
const port = Number(process.env.REGISTRY_PREVIEW_PORT ?? 15322);
const client = path.join(root, 'registry/dist/client');
const prototypePort = Number(process.env.REGISTRY_REFERENCE_PORT ?? 15323);
const servers = [server(port, async url => {
  let response;
  if (url.pathname === '/api/search' || url.pathname === '/api/lands') response = await worker.fetch(new Request(url), env);
  else if (url.pathname === '/api/me') response = new Response('{}', {status:401});
  else if (url.pathname.startsWith('/api/') || url.pathname === '/search') {
    const bytes = snapshots.get(url.pathname + url.search);
    response = bytes ? new Response(bytes, {headers:{'Content-Type':'application/json'}}) : new Response(JSON.stringify({error:'No captured public response for ' + url.pathname + url.search}), {status:404, headers:{'Content-Type':'application/json'}});
  } else {
    response = asset(client, url.pathname, true);
    if (states && response.headers.get('Content-Type') === 'text/html') response = await states.document(response);
  }
  return withProductionSecurity(response);
}, 'REGISTRY_PREVIEW_PORT', states && (async (req, url) => { const fixture = await states.respond(req, url, client); return fixture && fixture !== states.HELD ? withProductionSecurity(fixture) : fixture; })), server(prototypePort, url => asset(root.replace(/\/$/, ''), url.pathname), 'REGISTRY_REFERENCE_PORT')];
console.log(`Pinned public catalogue: ${catalogue.length}; passive real parts: ${JSON.parse(snapshots.get('/api/apidocs?pkg=passive&version=1.3.4')).items.filter(i => i.kind === 'part' && i.pub).length}`);
console.log('No network or write APIs. Missing fixture URLs return 404. Ctrl-C stops both servers.');
if (states) console.log(`Dev preview of the sweep's states (not the product, not evidence): http://127.0.0.1:${port}/states`);
function close() { for (const server of servers) server.close(); db.close(); fs.rmSync(temporary, {recursive:true, force:true}); }
process.on('SIGINT', () => { close(); process.exit(0); });
process.on('SIGTERM', () => { close(); process.exit(0); });
