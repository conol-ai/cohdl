#!/usr/bin/env node
// The site, served on this machine the way its Worker serves it.
//
//   node site/tools/preview.mjs [--root DIR] [--port N]      # default 15311
//
// Node's standard library only; loopback only; read-only. It answers the
// rules the site's real Worker was measured to answer on BASE4 (design/phase-
// four.md section 8): `html_handling: auto-trailing-slash` and
// `not_found_handling: 404-page`, with every response carrying the Worker's
// own content-security-policy, read from site/src/worker.ts at start. If that
// value cannot be read the preview refuses to start: a page that would be
// blocked when deployed must be blocked here too.
//
// What it cannot do, said plainly: HTTPS, HSTS and the redirect to https are
// the Worker's (`cd site && npm run dev` runs the real one); POST /api/waitlist
// needs D1 and answers 501; the Registry link in the masthead is an absolute
// production address; analytics is a third party the browser will contact.
//
// The sweep (site/tools/verify.mjs) runs against this server and nothing else.
// Its controls import `createSite` and spoil one answer at a time.
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
export const SITE = path.resolve(HERE, '..');
export const PORT = 15311;

export const MIME = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8', '.json': 'application/json',
  '.xml': 'application/xml', '.txt': 'text/plain; charset=utf-8', '.md': 'text/markdown; charset=utf-8',
  '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
  '.webp': 'image/webp', '.ico': 'image/x-icon', '.woff2': 'font/woff2', '.pdf': 'application/pdf',
};

/** The content-security-policy the Worker sends, read from its source. Throws if it cannot be read. */
export function workerPolicy(file = path.join(SITE, 'src', 'worker.ts')) {
  const source = fs.readFileSync(file, 'utf8');
  const block = /"content-security-policy":\s*\[([\s\S]*?)\]\.join\("; "\)/.exec(source);
  if (!block) throw new Error(`${file}: no "content-security-policy": [...].join("; ") to read`);
  const parts = [...block[1].matchAll(/"([^"\\]*)"/g)].map(m => m[1]);
  if (!parts.length || !parts.some(p => p.startsWith('default-src'))) {
    throw new Error(`${file}: the content-security-policy has no default-src`);
  }
  return parts.join('; ');
}

/** The other headers the Worker sets on every answer. HSTS is the Worker's and is
 *  not sent: the Worker itself exempts loopback hosts from it. */
export const SECURITY = {
  'x-content-type-options': 'nosniff',
  'referrer-policy': 'strict-origin-when-cross-origin',
  'x-frame-options': 'DENY',
  'permissions-policy': 'geolocation=(), microphone=(), camera=(), interest-cohort=()',
};

/** Workers Assets: auto-trailing-slash, and the root 404.html for anything not owned. */
export function answer(root, pathname) {
  let rel;
  try { rel = decodeURIComponent(pathname).replace(/^\/+/, ''); }
  catch { rel = '\0'; }
  const file = p => {
    if (p.includes('\0')) return null;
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

/** A server for `root`. `spoil(request, reply)` may change a reply (the controls do). */
export function createSite({ root = path.join(SITE, 'public'), csp = workerPolicy(), spoil = null } = {}) {
  root = path.resolve(root);
  return http.createServer((req, res) => {
    const url = new URL(req.url, 'http://preview.local');
    let reply;
    if (url.pathname === '/api/waitlist') {
      reply = { status: 501, type: 'text/plain; charset=utf-8',
        body: 'POST /api/waitlist needs the Worker and D1; the preview does not store anything. Run `cd site && npm run dev`.\n' };
    } else if (req.method !== 'GET' && req.method !== 'HEAD') {
      reply = { status: 405, type: 'text/plain; charset=utf-8', body: 'The preview is read-only.\n', allow: 'GET, HEAD' };
    } else {
      const a = answer(root, url.pathname);
      if (a.location) reply = { status: a.status, location: a.location + url.search, body: '' };
      else if (a.file) reply = { status: a.status, type: MIME[path.extname(a.file)] ?? 'application/octet-stream', body: fs.readFileSync(a.file) };
      else reply = { status: 404, type: 'text/plain; charset=utf-8', body: 'Not found, and there is no 404.html.\n' };
    }
    reply.headers = { ...SECURITY, 'content-security-policy': csp, 'cache-control': 'no-store' };
    if (spoil) spoil(req, reply);
    if (reply.type) reply.headers['content-type'] = reply.type;
    if (reply.location) reply.headers.location = reply.location;
    if (reply.allow) reply.headers.allow = reply.allow;
    for (const [k, v] of Object.entries(reply.headers)) if (v == null) delete reply.headers[k];
    res.writeHead(reply.status, reply.headers);
    res.end(req.method === 'HEAD' ? undefined : reply.body);
  });
}

async function main(argv) {
  const value = (flag, fallback) => argv.includes(flag) ? argv[argv.indexOf(flag) + 1] : fallback;
  const root = path.resolve(value('--root', path.join(SITE, 'public')));
  const port = Number(value('--port', process.env.SITE_PREVIEW_PORT ?? PORT));
  let csp;
  try { csp = workerPolicy(); }
  catch (error) {
    console.error(`REFUSED: the Worker's content-security-policy cannot be read (${error.message}); `
      + 'the preview will not serve pages under a policy the site does not have.');
    process.exit(2);
  }
  if (!fs.existsSync(path.join(root, '404.html'))) {
    console.error(`REFUSED: ${root} has no 404.html; it is not a copy of site/public`);
    process.exit(2);
  }
  const server = createSite({ root, csp });
  server.on('error', error => {
    console.error(error.code === 'EADDRINUSE'
      ? `REFUSED: 127.0.0.1:${port} is in use. Stop what holds it, or pass --port N (and SITE_URL to the sweep).`
      : `REFUSED: ${error.message}`);
    process.exit(2);
  });
  server.listen(port, '127.0.0.1', () => {
    console.log(`site preview: http://127.0.0.1:${port}/ serving ${root}`);
    console.log(`content-security-policy (from site/src/worker.ts): ${csp}`);
    console.log('read-only; POST /api/waitlist answers 501; the Registry link leaves the preview. Ctrl-C stops it.');
  });
  for (const signal of ['SIGINT', 'SIGTERM']) process.on(signal, () => server.close(() => process.exit(0)));
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) await main(process.argv);
