// registry.cohdl.org — the RFC-030 registry Worker.
//
// External contract endpoints (the shapes the cohdl CLI speaks):
//   GET  /packages/{name}                → { name, versions: ["X.Y.Z", …] }
//   GET  /packages/{name}/{ver}          → { name, version, hash, size, published_at,
//                                            description, license, repository, docs }
//   GET  /packages/{name}/{ver}.tar      → the package content (from R2)
//   GET  /search?q=...                   → stable package + public-part discovery
//   POST /packages/{name}/{ver}          → publish (Bearer token; server recomputes
//                                          the RFC-029 hash — authoritative)
//   PUT  /packages/{name}/{ver}/docs     → api-docs sidecar upload (Bearer token,
//                                          owner only; docs/apidocs.md)
//   POST /login                          → token verify → { account, official, brands }
//
// Web-UI endpoints (/api/*): signup/session/tokens/search/recent/package/doc/apidocs.
// Everything else falls through to Workers Assets (the SPA).

import {
  ADMIN_TOKEN_TTL_MS,
  Env,
  TOKEN_PREFIX,
  accountForSession,
  accountForToken,
  createSession,
  hashPassword,
  parseTokenRequest,
  sessionIdForRequest,
  sha256Hex,
  verifiedBrands,
  verifyPassword,
} from "./auth";
import { adminApi, hasJsonContentType, validWriteOrigin } from "./admin";
import { apidocsKey, apidocsPut, APIDOCS_BUFFER_MAX_BYTES } from "./apidocs";
import {
  adminComponentRequestApi,
  componentRequestApi,
  readBoundedJson,
} from "./component-requests";
import { docContentType, docPaths, validDocPath } from "./docs";
import { packageContentHash } from "./hash";
import { metadataRejection, parsePackageManifest } from "./manifest";
import { manufacturerNormalizeApi } from "./manufacturers";
import { handleMeshGet, handleMeshPut, parseTarget, type MeshStore } from "./meshes";
import { buildModelsDoc, locateTarEntry, MODEL_FILE, type ModelsStore } from "./models";
import { projectLands } from "./lands";
import { nameTier, publishRejection } from "./namespace";
import { recaptchaOk } from "./recaptcha";
import { searchApi } from "./search";
import { supplierPartsApi } from "./supplier-parts";
import { supplierAdminApi } from "./suppliers";
import { readTar } from "./tar";

const JSON_HEADERS = { "Content-Type": "application/json" };
const SPA_CONTENT_SECURITY_POLICY = [
  "default-src 'self'",
  "base-uri 'none'",
  "object-src 'none'",
  "frame-ancestors 'none'",
  "form-action 'self'",
  // Google Analytics rides alongside reCAPTCHA; its bootstrap is served from
  // /analytics.js rather than inlined, so no 'unsafe-inline' is needed here.
  "script-src 'self' https://www.google.com/recaptcha/ https://www.gstatic.com/recaptcha/ https://www.googletagmanager.com",
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data: https:",
  "font-src 'self' data:",
  "connect-src 'self' https://www.google.com/recaptcha/ https://www.googletagmanager.com https://www.google-analytics.com https://*.google-analytics.com https://*.analytics.google.com",
  "frame-src https://www.google.com/recaptcha/ https://recaptcha.google.com/recaptcha/",
].join("; ");

function json(status: number, body: unknown, headers: Record<string, string> = {}): Response {
  return new Response(JSON.stringify(body), { status, headers: { ...JSON_HEADERS, ...headers } });
}

/// A `versions` row as the metadata-bearing queries select it.
interface VersionRow {
  version?: string;
  hash?: string;
  size?: number;
  r2_key?: string;
  published_at?: string;
  description: string | null;
  license: string | null;
  repository: string | null;
  docs: string | null;
  api_docs_size?: number | null;
}

/// The `[package]` metadata a version carries, in the shape every API
/// returns it: absent keys stay null, `docs` is always an array. Rows
/// published before the metadata columns existed read as null — the same
/// shape as a manifest that simply declares nothing.
function manifestMeta(row: VersionRow) {
  let docs: string[] = [];
  if (row.docs) {
    try {
      const parsed: unknown = JSON.parse(row.docs);
      if (Array.isArray(parsed)) docs = parsed.filter((d): d is string => typeof d === "string");
    } catch {
      docs = [];
    }
  }
  return {
    description: row.description ?? null,
    license: row.license ?? null,
    repository: row.repository ?? null,
    docs,
  };
}

/// `/packages/<name…>[/<version>[.tar]]` — the name may contain one `/`
/// (scoped `@scope/name`), so parse from the RIGHT: a trailing segment that
/// starts with a digit is the version.
function parsePackagePath(pathname: string): { name: string; version?: string; tar: boolean } | null {
  const rest = decodeURIComponent(pathname).replace(/^\/packages\//, "");
  if (!rest || rest === pathname) return null;
  const tar = rest.endsWith(".tar");
  const stem = tar ? rest.slice(0, -4) : rest;
  const slash = stem.lastIndexOf("/");
  if (slash >= 0) {
    const last = stem.slice(slash + 1);
    if (/^\d/.test(last)) {
      return { name: stem.slice(0, slash), version: last, tar };
    }
  }
  if (tar) return null; // a tarball URL always names a version
  return { name: stem, tar: false };
}

const EXACT_VERSION = /^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$/;

/// Production responses are HTTPS-only and cannot be embedded by another
/// origin. The frame guard matters especially for the cookie-authenticated
/// admin UI: a same-site sibling must not be able to clickjack real controls.
export function withProductionSecurity(resp: Response): Response {
  const out = new Response(resp.body, resp);
  out.headers.set("Strict-Transport-Security", "max-age=31536000; includeSubDomains");
  out.headers.set("X-Frame-Options", "DENY");
  const csp = out.headers.get("Content-Security-Policy");
  out.headers.set(
    "Content-Security-Policy",
    csp
      ? `${csp}; frame-ancestors 'none'; object-src 'none'; base-uri 'none'`
      : SPA_CONTENT_SECURITY_POLICY,
  );
  return out;
}

/// A local dev server (`npm run dev`, `wrangler dev`) is reached over plain
/// http on a loopback host. Neither the https redirect nor HSTS may apply
/// there: the redirect makes dev unusable, and an HSTS header on `localhost`
/// pins EVERY local project's port to https in the developer's browser.
/// Deployed traffic always carries the zone's own hostname, so this exempts
/// nothing in production.
function isLoopbackHost(hostname: string): boolean {
  return (
    hostname === "localhost" ||
    hostname.endsWith(".localhost") ||
    hostname === "127.0.0.1" ||
    hostname === "[::1]" ||
    hostname === "::1"
  );
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);
    const local = isLoopbackHost(url.hostname);
    // https-only: permanent-redirect any plain-http request.
    if (url.protocol === "http:" && !local) {
      url.protocol = "https:";
      return Response.redirect(url.toString(), 301);
    }
    const resp = await route(env, request, url);
    return local ? resp : withProductionSecurity(resp);
  },
} satisfies ExportedHandler<Env>;

async function route(env: Env, request: Request, url: URL): Promise<Response> {
  const { pathname } = url;
  try {
    if (pathname === "/login" && request.method === "POST") {
      return await cliLogin(env, request);
    }
    // `/packages` (and its harmless trailing-slash form) is the web
    // catalogue. Only a non-empty suffix belongs to the CLI/package API.
    if (pathname.startsWith("/packages/") && pathname !== "/packages/") {
      return await packages(env, request, pathname);
    }
    // Stable external contract consumed by `cohdl search`. Keep separate
    // from `/api/search`, whose package-only shape belongs to the web UI.
    if (pathname === "/search") {
      return await searchApi(env, request, url);
    }
    if (pathname === "/manufacturers/normalize") {
      return await manufacturerNormalizeApi(env, request, url);
    }
    if (pathname.startsWith("/suppliers/") && pathname.endsWith("/parts")) {
      return await supplierPartsApi(env, request, url);
    }
    if (pathname === "/api/component-requests") {
      return await componentRequestApi(env, request, url);
    }
    if (
      pathname === "/api/admin/component-requests" ||
      pathname.startsWith("/api/admin/component-requests/")
    ) {
      return await adminComponentRequestApi(env, request, url);
    }
    if (
      (pathname.startsWith("/api/admin/suppliers/") &&
        pathname.endsWith("/snapshot")) ||
      pathname.startsWith("/api/admin/manufacturer-aliases/")
    ) {
      return await supplierAdminApi(env, request, url);
    }
    if (pathname === "/api/admin" || pathname.startsWith("/api/admin/")) {
      return await adminApi(env, request, url);
    }
    if (pathname.startsWith("/api/")) {
      return await api(env, request, url);
    }
  } catch (e) {
    return json(500, { error: `internal error: ${e instanceof Error ? e.message : e}` });
  }
  // Everything else: the SPA via the assets binding.
  return env.ASSETS.fetch(request);
}

// ---------------------------------------------------------------------------
// CLI contract
// ---------------------------------------------------------------------------

async function cliLogin(env: Env, request: Request): Promise<Response> {
  const account = await accountForToken(env, request);
  if (!account) return json(401, { error: "bad token" });
  return json(200, {
    account: account.email,
    official: account.is_official === 1,
    brands: await verifiedBrands(env, account.id),
  });
}

async function packages(env: Env, request: Request, pathname: string): Promise<Response> {
  // `PUT …/{version}/docs` — the api-docs sidecar upload (docs/apidocs.md).
  // Strip the trailing verb segment, then reuse the right-to-left
  // name/version parse the other package paths get.
  if (request.method === "PUT" && pathname.endsWith("/docs")) {
    const target = parsePackagePath(pathname.slice(0, -"/docs".length));
    if (!target || !target.version || target.tar) {
      return json(400, { error: "PUT api docs to /packages/{name}/{version}/docs" });
    }
    return await apidocsPut(env, request, target.name, target.version);
  }
  const parsed = parsePackagePath(pathname);
  if (!parsed) return json(404, { error: "not found" });
  const { name, version, tar } = parsed;

  if (request.method === "GET") {
    if (!version) {
      const rows = await env.DB.prepare(
        "SELECT version FROM versions WHERE name = ? ORDER BY published_at ASC",
      )
        .bind(name)
        .all<{ version: string }>();
      if (rows.results.length === 0) return json(404, { error: "not found" });
      return json(200, { name, versions: rows.results.map((r) => r.version) });
    }
    const row = await env.DB.prepare(
      `SELECT hash, size, r2_key, published_at, description, license, repository, docs
         FROM versions WHERE name = ? AND version = ?`,
    )
      .bind(name, version)
      .first<VersionRow>();
    if (!row) return json(404, { error: "not found" });
    if (tar) {
      const obj = await env.PKG.get(row.r2_key!);
      if (!obj) return json(404, { error: "content missing" });
      return new Response(obj.body, {
        headers: { "Content-Type": "application/x-tar", "Content-Length": String(row.size) },
      });
    }
    return json(200, {
      name,
      version,
      hash: row.hash,
      size: row.size,
      published_at: row.published_at,
      ...manifestMeta(row),
    });
  }

  if (request.method === "POST") {
    if (!version || tar) return json(400, { error: "publish to /packages/{name}/{version}" });
    if (!EXACT_VERSION.test(version)) {
      return json(400, { error: `\`${version}\` is not an exact X.Y.Z version` });
    }
    const account = await accountForToken(env, request);
    if (!account) return json(401, { error: "login required" });

    // Three-tier namespace: the server is the final arbiter (RFC-030).
    const grants = {
      isOfficial: account.is_official === 1,
      verifiedBrands: await verifiedBrands(env, account.id),
    };
    const rejection = publishRejection(name, grants);
    if (rejection) return json(403, { error: rejection });

    const existing = await env.DB.prepare("SELECT owner_account FROM packages WHERE name = ?")
      .bind(name)
      .first<{ owner_account: number }>();
    if (existing && existing.owner_account !== account.id) {
      return json(403, { error: `\`${name}\` is owned by another account` });
    }
    const dup = await env.DB.prepare("SELECT 1 FROM versions WHERE name = ? AND version = ?")
      .bind(name, version)
      .first();
    if (dup) {
      return json(409, {
        error: `\`${name} ${version}\` is already published — a version is one immutable identity; publish a new version`,
      });
    }

    const body = new Uint8Array(await request.arrayBuffer());
    let files: Map<string, Uint8Array>;
    try {
      files = readTar(body);
    } catch (e) {
      return json(400, { error: `bad package archive: ${e instanceof Error ? e.message : e}` });
    }
    if (![...files.keys()].some((f) => f.endsWith(".cohdl"))) {
      return json(400, { error: "the package contains no .cohdl files" });
    }

    // The manifest inside the archive is the sole identity authority
    // (RFC-029) — the URL must agree with what the package declares about
    // itself, and its `[package]` metadata is what the web UI displays.
    const manifestFile = files.get("cohdl.toml");
    if (!manifestFile) {
      return json(400, { error: "the package has no cohdl.toml manifest" });
    }
    const manifest = parsePackageManifest(new TextDecoder().decode(manifestFile));
    if (manifest.name !== name) {
      return json(400, {
        error: `the manifest declares \`[package] name = "${manifest.name ?? ""}"\` but this publishes \`${name}\` — the manifest is the sole identity authority`,
      });
    }
    if (manifest.version !== version) {
      return json(400, {
        error: `the manifest declares \`[package] version = "${manifest.version ?? ""}"\` but this publishes \`${version}\` — the manifest is the sole version authority`,
      });
    }
    const metaRejection = metadataRejection(manifest);
    if (metaRejection) return json(400, { error: metaRejection });
    // The server's own hash is the authoritative identity (RFC-030): the
    // publisher's local computation is never trusted.
    const hash = await packageContentHash(files);
    // RFC-017 documents the package ships, as an index over the tar (the
    // tar in R2 stays the only copy of the bytes).
    const docs = docPaths(files);

    const r2Key = `pkg/${name}/${version}.tar`;
    await env.PKG.put(r2Key, body);
    const now = new Date().toISOString();
    const tierInfo = nameTier(name);
    const tier = "tier" in tierInfo ? tierInfo.tier : "contrib";
    const writes: D1PreparedStatement[] = [];
    if (!existing) {
      writes.push(
        env.DB.prepare(
          "INSERT INTO packages (name, tier, owner_account, created_at) VALUES (?, ?, ?, ?)",
        ).bind(name, tier, account.id, now),
      );
    }
    writes.push(
      env.DB.prepare(
        `INSERT INTO versions
           (name, version, hash, size, r2_key, published_at, description, license, repository, docs)
         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
      ).bind(
        name,
        version,
        hash,
        body.length,
        r2Key,
        now,
        manifest.description,
        manifest.license,
        manifest.repository,
        JSON.stringify(docs),
      ),
      // Search exposes only the newest release. Its docs upload immediately
      // repopulates these rows; until then stale parts must not be advertised
      // as belonging to the new exact version.
      env.DB.prepare("DELETE FROM part_search WHERE package_name = ?").bind(name),
    );
    await env.DB.batch(writes);
    return json(200, { name, version, hash, docs });
  }

  return json(405, { error: "method not allowed" });
}

// ---------------------------------------------------------------------------
// Web UI API
// ---------------------------------------------------------------------------

/// Cookie-authenticated browser mutations must be non-simple, exact-origin
/// JSON requests. This blocks cross-origin form/no-cors writes and same-site
/// sibling origins from driving a user's registry session.
export function webJsonWriteRejection(request: Request, url: URL): Response | null {
  if (!validWriteOrigin(request, url)) {
    return json(403, { error: "same-origin request required" });
  }
  if (!hasJsonContentType(request)) {
    return json(415, { error: "Content-Type application/json required" });
  }
  return null;
}

async function api(env: Env, request: Request, url: URL): Promise<Response> {
  const path = url.pathname;

  if (path === "/api/config" && request.method === "GET") {
    return json(200, {
      recaptcha_site_key: env.RECAPTCHA_SITE_KEY ?? null,
      component_requests_enabled:
        isLoopbackHost(url.hostname) ||
        Boolean(env.RECAPTCHA_SITE_KEY && env.RECAPTCHA_SECRET_KEY),
    });
  }

  if (path === "/api/signup" && request.method === "POST") {
    const rejection = webJsonWriteRejection(request, url);
    if (rejection) return rejection;
    let body: {
      email?: string;
      password?: string;
      recaptcha?: string;
    };
    try {
      body = await request.json();
    } catch {
      return json(400, { error: "request body must be valid JSON" });
    }
    const { email, password, recaptcha } = body;
    if (!(await recaptchaOk(env, request, recaptcha, "signup"))) {
      return json(403, { error: "reCAPTCHA verification failed — reload the page and try again" });
    }
    if (!email || !password || password.length < 8) {
      return json(400, { error: "email and a password of at least 8 characters are required" });
    }
    const exists = await env.DB.prepare("SELECT 1 FROM accounts WHERE email = ?")
      .bind(email)
      .first();
    if (exists) return json(409, { error: "an account with that email already exists" });
    const now = new Date().toISOString();
    await env.DB.prepare(
      "INSERT INTO accounts (email, password_hash, is_official, created_at) VALUES (?, ?, 0, ?)",
    )
      .bind(email, await hashPassword(password), now)
      .run();
    return sessionResponse(env, email);
  }

  if (path === "/api/session" && request.method === "POST") {
    const rejection = webJsonWriteRejection(request, url);
    if (rejection) return rejection;
    let body: {
      email?: string;
      password?: string;
      recaptcha?: string;
    };
    try {
      body = await request.json();
    } catch {
      return json(400, { error: "request body must be valid JSON" });
    }
    const { email, password, recaptcha } = body;
    if (!(await recaptchaOk(env, request, recaptcha, "login"))) {
      return json(403, { error: "reCAPTCHA verification failed — reload the page and try again" });
    }
    const row = await env.DB.prepare("SELECT id, password_hash FROM accounts WHERE email = ?")
      .bind(email ?? "")
      .first<{ id: number; password_hash: string }>();
    if (!row || !password || !(await verifyPassword(password, row.password_hash))) {
      return json(401, { error: "bad email or password" });
    }
    return sessionResponse(env, email!);
  }

  if (path === "/api/session" && request.method === "DELETE") {
    const rejection = webJsonWriteRejection(request, url);
    if (rejection) return rejection;
    const sessionId = sessionIdForRequest(request);
    if (sessionId) await env.SESSIONS.delete(`session:${sessionId}`);
    return json(
      200,
      { signed_out: true },
      {
        "Cache-Control": "no-store",
        "Set-Cookie":
          "__Host-session=; HttpOnly; Secure; SameSite=Strict; Path=/; Max-Age=0",
      },
    );
  }

  if (path === "/api/me" && request.method === "GET") {
    const account = await accountForSession(env, request);
    if (!account) {
      return json(401, { error: "not signed in" }, { "Cache-Control": "no-store" });
    }
    return json(
      200,
      {
        account: account.email,
        official: account.is_official === 1,
        brands: await verifiedBrands(env, account.id),
      },
      { "Cache-Control": "no-store" },
    );
  }

  if (path === "/api/tokens" && request.method === "POST") {
    const rejection = webJsonWriteRejection(request, url);
    if (rejection) return rejection;
    const account = await accountForSession(env, request);
    if (!account) return json(401, { error: "not signed in" });
    const body = await readBoundedJson(request, 1024);
    if (!body.ok) return json(400, { error: "request body must be valid JSON" });
    const parsed = parseTokenRequest(body.value, account);
    if (!parsed.ok) return json(parsed.status, { error: parsed.error });
    const raw = [...crypto.getRandomValues(new Uint8Array(24))]
      .map((b) => b.toString(16).padStart(2, "0"))
      .join("");
    const token = `${TOKEN_PREFIX[parsed.scope]}${raw}`;
    const now = new Date();
    const expiresAt =
      parsed.scope === "admin" ? new Date(now.getTime() + ADMIN_TOKEN_TTL_MS).toISOString() : null;
    await env.DB.prepare(
      "INSERT INTO tokens (token_hash, account_id, created_at, scope, expires_at) VALUES (?, ?, ?, ?, ?)",
    )
      .bind(await sha256Hex(token), account.id, now.toISOString(), parsed.scope, expiresAt)
      .run();
    // Shown exactly once; only the hash is stored.
    return json(
      200,
      { token, scope: parsed.scope, expires_at: expiresAt },
      { "Cache-Control": "no-store" },
    );
  }

  if (path === "/api/search" && request.method === "GET") {
    const q = (url.searchParams.get("q") ?? "").trim();
    const like = `%${q}%`;
    const requestedTier = url.searchParams.get("tier");
    const tier =
      requestedTier === "official" || requestedTier === "brand" || requestedTier === "contrib"
        ? requestedTier
        : "";
    // Preserve the old 50-row default. A hard cap of 50 retains the existing D1 work and
    // response allocation; the catalogue must walk pages, never request all.
    const integer = (key: string, fallback: number, minimum: number, maximum: number) => {
      const raw = url.searchParams.get(key);
      if (raw === null) return fallback;
      if (!/^(0|[1-9][0-9]*)$/.test(raw)) return null;
      const value = Number(raw);
      return Number.isSafeInteger(value) && value >= minimum && value <= maximum ? value : null;
    };
    // Older callers could send any limit (it was ignored). Preserve their
    // successful response while bounding every page to the existing ceiling.
    const requestedLimit = Number(url.searchParams.get("limit") ?? 50);
    const limit = Number.isFinite(requestedLimit) ? Math.max(1, Math.min(50, Math.trunc(requestedLimit))) : 50;
    const offset = integer("offset", 0, 0, Number.MAX_SAFE_INTEGER);
    if (offset === null) {
      return json(400, { error: "offset must be a non-negative safe integer" });
    }
    const orderBy = url.searchParams.get("sort") === "name" ? "p.name ASC" : "updated DESC, p.name ASC";
    // Descriptions live only on `versions` (one immutable fact per version);
    // anything package-level derives from the newest version by subquery —
    // both what a hit displays and what a hit matches on.
    const totalRow = await env.DB.prepare(
      `SELECT COUNT(DISTINCT p.name) AS total
         FROM packages p JOIN versions v ON v.name = p.name
        WHERE (p.name LIKE ?
           OR (SELECT description FROM versions WHERE name = p.name ORDER BY published_at DESC LIMIT 1) LIKE ?)
          AND (? = '' OR p.tier = ?)`,
    )
      .bind(like, like, tier, tier)
      .first<{ total: number }>();
    const rows = await env.DB.prepare(
      `SELECT p.name, p.tier, MAX(v.published_at) AS updated,
              (SELECT version FROM versions WHERE name = p.name ORDER BY published_at DESC LIMIT 1) AS latest,
              (SELECT description FROM versions WHERE name = p.name ORDER BY published_at DESC LIMIT 1) AS description
       FROM packages p JOIN versions v ON v.name = p.name
       WHERE (p.name LIKE ?
          OR (SELECT description FROM versions WHERE name = p.name ORDER BY published_at DESC LIMIT 1) LIKE ?)
         AND (? = '' OR p.tier = ?)
       GROUP BY p.name ORDER BY ${orderBy} LIMIT ? OFFSET ?`,
    )
      .bind(like, like, tier, tier, limit, offset)
      .all();
    const total = Number(totalRow?.total ?? 0);
    return json(200, {
      results: rows.results,
      total,
      truncated: offset < total && rows.results.length < total - offset,
    });
  }

  if (path === "/api/recent" && request.method === "GET") {
    const rows = await env.DB.prepare(
      `SELECT v.name, v.version, v.published_at, v.description, p.tier
       FROM versions v JOIN packages p ON p.name = v.name
       WHERE v.version = (
         SELECT newest.version
           FROM versions newest
          WHERE newest.name = v.name
          ORDER BY newest.published_at DESC, newest.version DESC
          LIMIT 1
       )
       ORDER BY v.published_at DESC LIMIT 10`,
    ).all();
    return json(200, { results: rows.results });
  }

  if (path.startsWith("/api/packages/") && request.method === "GET") {
    const name = decodeURIComponent(path.slice("/api/packages/".length));
    const pkg = await env.DB.prepare("SELECT name, tier, created_at FROM packages WHERE name = ?")
      .bind(name)
      .first();
    if (!pkg) return json(404, { error: "not found" });
    const versions = await env.DB.prepare(
      `SELECT version, hash, size, published_at, description, license, repository, docs,
              api_docs_size
         FROM versions WHERE name = ? ORDER BY published_at DESC`,
    )
      .bind(name)
      .all<VersionRow>();
    return json(200, {
      ...pkg,
      versions: versions.results.map((v) => ({
        version: v.version,
        hash: v.hash,
        size: v.size,
        published_at: v.published_at,
        // Whether a `cohdl docs` sidecar was uploaded for this version
        // (api_docs_size IS NOT NULL) — the UI's cue to offer the API tab.
        api_docs: typeof v.api_docs_size === "number",
        ...manifestMeta(v),
      })),
    });
  }

  // One file out of a published version's immutable tar, for the web UI's
  // document rendering: `?pkg=<name>&version=<X.Y.Z>&path=<p>`.
  //
  // Any file the archive contains is servable, not just the `#[doc]`-declared
  // ones — a rendered document's own figures are relative paths that were
  // never declared themselves, and the whole tar is public at
  // `/packages/{name}/{ver}.tar` regardless. The `docs` list decides what the
  // UI *presents* as a document; this endpoint just serves package bytes,
  // sandboxed and never content-sniffed.
  if (path === "/api/doc" && request.method === "GET") {
    const pkg = url.searchParams.get("pkg") ?? "";
    const version = url.searchParams.get("version") ?? "";
    const docPath = url.searchParams.get("path") ?? "";
    if (!pkg || !EXACT_VERSION.test(version) || !docPath || !validDocPath(docPath)) {
      return json(400, { error: "need ?pkg=<name>&version=<X.Y.Z>&path=<package-relative path>" });
    }
    const row = await env.DB.prepare("SELECT r2_key FROM versions WHERE name = ? AND version = ?")
      .bind(pkg, version)
      .first<{ r2_key: string }>();
    if (!row) return json(404, { error: "not found" });
    const obj = await env.PKG.get(row.r2_key);
    if (!obj) return json(404, { error: "content missing" });
    let content: Uint8Array | undefined;
    try {
      content = readTar(new Uint8Array(await obj.arrayBuffer())).get(docPath);
    } catch (e) {
      return json(500, { error: `bad package archive: ${e instanceof Error ? e.message : e}` });
    }
    if (!content) {
      return json(404, { error: `\`${pkg} ${version}\` contains no file \`${docPath}\`` });
    }
    // The tar reader hands back a view into the archive; the response body is
    // that view's own bytes.
    const body = content.buffer.slice(
      content.byteOffset,
      content.byteOffset + content.byteLength,
    ) as ArrayBuffer;
    return new Response(body, {
      headers: {
        "Content-Type": docContentType(docPath),
        "Content-Security-Policy": "sandbox",
        "X-Content-Type-Options": "nosniff",
        // A published version is immutable, so its documents are too.
        "Cache-Control": "public, max-age=31536000, immutable",
      },
    });
  }

  // RFC-035 3D bodies: every footprint of a version as model / no-body /
  // pending / none (models.ts states each, and its cost). The `model` clause
  // is read from the API-docs sidecar when that version's sidecar is schema
  // v2 and carries it; the lexical scan of the tar's `.cohdl` sources is the
  // FALLBACK for versions published before docsjson.rs learned the clause.
  // One streamed tar walk per request, cached at the edge.
  if (path === "/api/models" && request.method === "GET") {
    const pkg = url.searchParams.get("pkg") ?? "";
    const version = url.searchParams.get("version") ?? "";
    if (!pkg || !EXACT_VERSION.test(version)) {
      return json(400, { error: "need ?pkg=<name>&version=<X.Y.Z>" });
    }
    const store = modelsStore(env);
    const row = await store.version(pkg, version);
    if (!row) return json(404, { error: "not found" });
    const sidecarKey =
      typeof row.api_docs_size === "number" ? (row.api_docs_r2_key ?? apidocsKey(pkg, version)) : null;
    // The answer is a pure function of the immutable tar and the (content-
    // addressed) sidecar object, so both name the cache entry: a replaced
    // sidecar is a new key, never a stale hit.
    const cacheKey = new Request(
      `${url.origin}/api/models?${new URLSearchParams({ pkg, version, sidecar: sidecarKey ?? "" })}`,
    );
    const cache = edgeCache();
    const hit = await cache?.match(cacheKey);
    if (hit) return hit;
    const result = await buildModelsDoc(store, pkg, version, sidecarKey, row);
    if (!result.ok) return json(result.status, { error: result.error });
    const resp = json(200, result.doc, {
      // Short in browsers: a re-uploaded sidecar may change the source.
      "Cache-Control": "public, max-age=600",
      "X-Content-Type-Options": "nosniff",
      // What the walk cost, for whoever is measuring it.
      "X-Tar-Bytes-Read": String(result.bytesRead),
    });
    await cache?.put(cacheKey, resp.clone()).catch(() => {});
    return resp;
  }

  // One model file out of a version's tar by a ranged R2 read — never a whole-
  // archive buffer. `offset` is the content offset `/api/models` handed out;
  // the header in front of it is re-read and must name exactly `path`.
  if (path === "/api/model-file" && request.method === "GET") {
    const pkg = url.searchParams.get("pkg") ?? "";
    const version = url.searchParams.get("version") ?? "";
    const filePath = url.searchParams.get("path") ?? "";
    const offset = Number(url.searchParams.get("offset") ?? "");
    if (
      !pkg ||
      !EXACT_VERSION.test(version) ||
      !validDocPath(filePath) ||
      !MODEL_FILE.test(filePath) ||
      !Number.isSafeInteger(offset)
    ) {
      return json(400, {
        error: "need ?pkg=<name>&version=<X.Y.Z>&path=<.step/.stp path>&offset=<content offset>",
      });
    }
    const store = modelsStore(env);
    const row = await store.version(pkg, version);
    if (!row) return json(404, { error: "not found" });
    const size = await locateTarEntry(store, row.r2_key, filePath, offset);
    if (size === null) {
      return json(404, { error: `\`${pkg} ${version}\` has no file \`${filePath}\` at that offset` });
    }
    const obj = size > 0 ? await env.PKG.get(row.r2_key, { range: { offset, length: size } }) : null;
    if (size > 0 && !obj) return json(404, { error: "content missing" });
    return new Response(obj ? obj.body : new Uint8Array(0), {
      headers: {
        "Content-Type": "application/octet-stream",
        "Content-Length": String(size),
        "Content-Security-Policy": "sandbox",
        "X-Content-Type-Options": "nosniff",
        // A published version is immutable, so its model files are too.
        "Cache-Control": "public, max-age=31536000, immutable",
      },
    });
  }

  // A body's derived mesh (meshes.ts): GET serves the GLB converted from
  // exactly the STEP this version publishes, found by that STEP's sha256;
  // PUT (package owner's publish token) stores one, refused unless the GLB's
  // own record names that same sha256. The Worker hashes, never converts.
  if (path === "/api/model-mesh" && (request.method === "GET" || request.method === "PUT")) {
    const target = parseTarget(url, validDocPath);
    if (!target) {
      return json(400, {
        error: "need ?pkg=<name>&version=<X.Y.Z>&path=<.step/.stp path>&offset=<content offset>",
      });
    }
    const store = meshStore(env);
    return request.method === "GET"
      ? handleMeshGet(store, target)
      : handleMeshPut(store, target, await accountForToken(env, request), request);
  }

  // A version's api-docs sidecar (docs/apidocs.md), byte-for-byte as
  // uploaded: `?pkg=<name>&version=<X.Y.Z>`. Public like the tar. Unlike
  // the tar the sidecar is replaceable, so it is cached briefly rather
  // than `immutable`.
  if ((path === "/api/apidocs" || path === "/api/lands") && request.method === "GET") {
    const pkg = url.searchParams.get("pkg") ?? "";
    const version = url.searchParams.get("version") ?? "";
    if (!pkg || !EXACT_VERSION.test(version)) {
      return json(400, { error: "need ?pkg=<name>&version=<X.Y.Z>" });
    }
    const row = await env.DB.prepare(
      "SELECT api_docs_size, api_docs_r2_key FROM versions WHERE name = ? AND version = ?",
    )
      .bind(pkg, version)
      .first<{ api_docs_size: number | null; api_docs_r2_key: string | null }>();
    if (!row || typeof row.api_docs_size !== "number") {
      return json(404, { error: `\`${pkg} ${version}\` has no api docs` });
    }
    const sidecarKey = row.api_docs_r2_key ?? apidocsKey(pkg, version);
    if (path === "/api/lands") {
      if (row.api_docs_size > APIDOCS_BUFFER_MAX_BYTES) {
        return json(413, { error: "land projection exceeds the 16000000-byte parse budget; use the full API document" });
      }
      // Projection identity follows the replaceable sidecar pointer, exactly
      // like /api/models. Re-upload selects a new cache entry without KV.
      const cacheKey = new Request(`${url.origin}/api/lands?${new URLSearchParams({ pkg, version, sidecar: sidecarKey })}`);
      const cache = edgeCache();
      const hit = await cache?.match(cacheKey);
      if (hit) return hit;
      const obj = await env.PKG.get(sidecarKey);
      if (!obj) return json(404, { error: `No api docs for ${pkg} ${version}` });
      const response = json(200, projectLands(await obj.json()), { "Cache-Control": "public, max-age=600" });
      await cache?.put(cacheKey, response.clone()).catch(() => {});
      return response;
    }
    const obj = await env.PKG.get(sidecarKey);
    if (!obj) return json(404, { error: `No api docs for ${pkg} ${version}` });
    return new Response(obj.body, {
      headers: {
        "Content-Type": "application/json",
        "Cache-Control": "public, max-age=600",
        "X-Content-Type-Options": "nosniff",
      },
    });
  }

  return json(404, { error: "not found" });
}

async function sessionResponse(env: Env, email: string): Promise<Response> {
  const row = await env.DB.prepare("SELECT id, is_official FROM accounts WHERE email = ?")
    .bind(email)
    .first<{ id: number; is_official: number }>();
  const session = await createSession(env, row!.id);
  return json(
    200,
    {
      account: email,
      official: row!.is_official === 1,
      brands: await verifiedBrands(env, row!.id),
    },
    {
      "Cache-Control": "no-store",
      "Set-Cookie": `__Host-session=${session}; HttpOnly; Secure; SameSite=Strict; Path=/; Max-Age=${7 * 24 * 3600}`,
    },
  );
}

/// models.ts's storage, over D1 + R2.
function modelsStore(env: Env): ModelsStore {
  return {
    version: (pkg, version) =>
      env.DB.prepare(
        "SELECT r2_key, api_docs_size, api_docs_r2_key FROM versions WHERE name = ? AND version = ?",
      )
        .bind(pkg, version)
        .first<{ r2_key: string; api_docs_size: number | null; api_docs_r2_key: string | null }>(),
    stream: async (key) => (await env.PKG.get(key))?.body ?? null,
    bytes: async (key, offset, length) => {
      const obj = await env.PKG.get(key, { range: { offset, length } });
      return obj ? new Uint8Array(await obj.arrayBuffer()) : null;
    },
  };
}

/// meshes.ts's storage: models.ts's, plus ownership and the `meshes/` prefix.
function meshStore(env: Env): MeshStore {
  return {
    ...modelsStore(env),
    packageOwner: async (pkg) =>
      (
        await env.DB.prepare("SELECT owner_account FROM packages WHERE name = ?")
          .bind(pkg)
          .first<{ owner_account: number }>()
      )?.owner_account ?? null,
    getMesh: async (key) => {
      const obj = await env.PKG.get(key);
      return obj ? { body: obj.body, size: obj.size } : null;
    },
    putMesh: async (key, glb, record) => {
      await env.PKG.put(key, glb, {
        httpMetadata: { contentType: "model/gltf-binary" },
        customMetadata: {
          source_sha256: record.source_sha256,
          converter: `${record.converter} ${record.converter_version}`,
          triangles: String(record.triangles),
        },
      });
    },
  };
}

/// The colo's edge cache, where the runtime has one (not in unit tests).
function edgeCache(): Cache | null {
  const c = (globalThis as { caches?: { default?: Cache } }).caches;
  return c?.default ?? null;
}
