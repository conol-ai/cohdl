// RFC-035 3D bodies for the web UI's footprint viewer.
//
// `GET /api/models?pkg&version` answers, for every footprint a published
// version declares, which of three things is true — and says only what the
// package's own published bytes support:
//
//   model    the footprint has a `model "PATH" [at (…)] [rotate (…)]` clause;
//            the response carries the path, the transform, and where the
//            model file's bytes sit inside the tar (for `/api/model-file`).
//   no-body  the tar has `models/<land>.no-body.md`; the response quotes its
//            `- Reason:` line (tools/check_models.py's own record format).
//   pending  neither, AND the package's own `docs/RELEASE-STATUS.md` names
//            the land as pending. The library's pending list
//            (tools/models_pending.txt) is not shipped, so the status
//            document is the only evidence a published version carries.
//   none     neither, and nothing in the version says why. For a version
//            published before RFC-035 that is all that can honestly be said.
//
// Where the `model` clause comes from: the API-docs sidecar is PREFERRED.
// RFC-035 §5 gives the sidecar (schema v2) a per-footprint `model` object
// (`path`, `offset`, `rotate`, `sha256`), so once `docsjson.rs` emits it
// and a version's sidecar is v2, the clause is read from there and the
// viewer changes not at all. The lexical scan of the tar's `.cohdl` sources
// is a FALLBACK for versions published before `docsjson.rs` learned the
// clause (every version as of 2026-12-05). It mirrors docs.ts's `#[doc]`
// scan: lexical, comment-stripping, never a parse; a transform it cannot
// read as plain `mm` literals and whole degrees is reported as unread
// rather than guessed.
//
// Cost (stated, not hidden): the tar is walked as a stream so memory stays
// at one chunk plus the retained text entries, but a tar has no index — the
// walk reads the whole archive every time (pack_tar sorts paths, and `src/`
// sorts after `docs/` and `models/`, so the sources are near the end
// anyway). One walk per request, never one per footprint; the route's
// result is put in the edge cache, keyed on the sidecar object too, so a
// version is walked once per colo until its sidecar is replaced.

import { parseTarHeader, walkTarStream } from "./tar";

export const STATUS_DOCUMENT = "docs/RELEASE-STATUS.md";
/// The sidecar is fully parsed for `model` objects only within the same
/// bound the publish path fully parses it (apidocs.ts APIDOCS_BUFFER_MAX_BYTES);
/// above it the scan answers.
export const SIDECAR_PARSE_MAX_BYTES = 16_000_000;
/// Total bytes of source and record text the walk may retain. The library's
/// largest package keeps about 2.3 MB; a package past this is answered with
/// an error rather than an unbounded heap.
export const SCAN_KEEP_MAX_BYTES = 32_000_000;
/// The file extensions the viewer can convert (RFC-035's closed set, less
/// legacy `.wrl`, which a browser STEP converter does not read).
const STEP_FILE = /\.(step|stp)$/i;

export interface ModelTransform {
  /// `at (x, y, z)` in millimetres, footprint frame (+y down).
  at: [number, number, number];
  /// `rotate (rx, ry, rz)` in whole degrees, applied X then Y then Z.
  rotate: [number, number, number];
}

export type LandBody =
  | {
      state: "model";
      path: string;
      /// `null` when the clause carries a transform the reader could not
      /// read exactly; the viewer then shows the model alone and says so.
      transform: ModelTransform | null;
      /// Where the model file's bytes sit in the tar; `null` if the tar has
      /// no such file (E817 makes that impossible for a published 0.11 package).
      blob: { offset: number; size: number } | null;
      /// Whether the browser viewer can convert this file (STEP only).
      viewable: boolean;
    }
  | { state: "no-body"; reason: string; record: string }
  | { state: "pending"; status_document: string }
  | { state: "none" };

export type Land = { file: string; name: string } & LandBody;

export interface ModelsDoc {
  package: string;
  version: string;
  /// Which source the `model` clauses were read from.
  source: "api-docs" | "source-scan";
  /// The package's own release-status document, when it ships one.
  status_document: string | null;
  lands: Land[];
}

// --- the lexical scan -------------------------------------------------------

type Tok =
  | { k: "id"; v: string }
  | { k: "str"; v: string }
  | { k: "num"; v: string; unit: string }
  | { k: "p"; v: string };

/// Tokens of a `.cohdl` file, enough for the shapes this module reads.
/// `//` comments are dropped (the language's only comment form); strings are
/// kept raw, as the compiler's lexer keeps them.
export function tokenize(text: string): Tok[] {
  const out: Tok[] = [];
  let i = 0;
  const n = text.length;
  while (i < n) {
    const c = text[i];
    if (c === "/" && text[i + 1] === "/") {
      while (i < n && text[i] !== "\n") i++;
    } else if (c === '"') {
      let j = i + 1;
      while (j < n && text[j] !== '"' && text[j] !== "\n") j += text[j] === "\\" ? 2 : 1;
      out.push({ k: "str", v: text.slice(i + 1, j) });
      i = j + 1;
    } else if (/[A-Za-z_]/.test(c)) {
      let j = i + 1;
      while (j < n && /[A-Za-z0-9_]/.test(text[j])) j++;
      out.push({ k: "id", v: text.slice(i, j) });
      i = j;
    } else if (/[0-9]/.test(c)) {
      const m = /^[0-9]+(?:\.[0-9]+)?/.exec(text.slice(i, i + 64))!;
      let j = i + m[0].length;
      let k = j;
      while (k < n && /[A-Za-z]/.test(text[k])) k++;
      out.push({ k: "num", v: m[0], unit: text.slice(j, k) });
      i = k;
    } else if (/\s/.test(c)) {
      i++;
    } else {
      out.push({ k: "p", v: c });
      i++;
    }
  }
  return out;
}

export interface ScannedFootprint {
  name: string;
  model: { path: string; transform: ModelTransform | null } | null;
}

/// Every `footprint NAME { … }` in one source file, with its `model` clause.
export function scanFootprints(text: string): ScannedFootprint[] {
  const t = tokenize(text);
  const out: ScannedFootprint[] = [];
  for (let i = 0; i + 2 < t.length; i++) {
    const kw = t[i];
    const name = t[i + 1];
    if (!(kw.k === "id" && kw.v === "footprint" && name.k === "id")) continue;
    if (!(t[i + 2].k === "p" && t[i + 2].v === "{")) continue;
    // A `footprint` keyword preceded by `.`/`::` is a path segment, not a declaration.
    const prev = t[i - 1];
    if (prev && prev.k === "p" && (prev.v === ":" || prev.v === ".")) continue;
    let depth = 0;
    let model: ScannedFootprint["model"] = null;
    let j = i + 2;
    for (; j < t.length; j++) {
      const tok = t[j];
      if (tok.k === "p" && tok.v === "{") depth++;
      else if (tok.k === "p" && tok.v === "}") {
        depth--;
        if (depth === 0) break;
      } else if (
        depth === 1 &&
        tok.k === "id" &&
        tok.v === "model" &&
        t[j + 1]?.k === "str" &&
        model === null
      ) {
        const [clause, next] = readModelClause(t, j + 1);
        model = clause;
        j = next - 1;
      }
    }
    out.push({ name: name.v, model });
    i = j;
  }
  return out;
}

/// `"PATH" [at (L, L, L)] [rotate (I, I, I)]` starting at the string token.
/// Returns the clause and the index after it.
function readModelClause(t: Tok[], at: number): [NonNullable<ScannedFootprint["model"]>, number] {
  const path = (t[at] as { v: string }).v;
  let i = at + 1;
  const transform: ModelTransform = { at: [0, 0, 0], rotate: [0, 0, 0] };
  let exact = true;
  for (const key of ["at", "rotate"] as const) {
    const kw = t[i];
    if (!(kw?.k === "id" && kw.v === key)) continue;
    const [vals, next] = readTriple(t, i + 1, key === "at" ? "mm" : "");
    if (vals) transform[key] = vals;
    else exact = false;
    i = next;
  }
  return [{ path, transform: exact ? transform : null }, i];
}

/// `( v , v , v )` of plain literals, each optionally negative, with the
/// given unit (`""` = a bare whole number). Anything else — an expression,
/// a `const`, another unit — is "not read" (null), and the scan skips to
/// the closing parenthesis so the rest of the body still scans.
function readTriple(
  t: Tok[],
  i: number,
  unit: string,
): [[number, number, number] | null, number] {
  if (!(t[i]?.k === "p" && t[i].v === "(")) return [null, i];
  const vals: number[] = [];
  let j = i + 1;
  let ok = true;
  while (j < t.length && !(t[j].k === "p" && t[j].v === ")")) {
    let neg = false;
    if (t[j].k === "p" && t[j].v === "-") {
      neg = true;
      j++;
    }
    const tok = t[j];
    if (tok?.k === "num" && tok.unit === unit && (unit !== "" || !tok.v.includes("."))) {
      vals.push((neg ? -1 : 1) * Number(tok.v));
      j++;
    } else {
      ok = false;
      j++;
      continue;
    }
    if (t[j]?.k === "p" && t[j].v === ",") j++;
    else if (!(t[j]?.k === "p" && t[j].v === ")")) ok = false;
  }
  const next = j < t.length ? j + 1 : j;
  if (!ok || vals.length !== 3) return [null, next];
  return [[vals[0], vals[1], vals[2]], next];
}

// --- the shipped records ------------------------------------------------------

const REASON = /^- Reason: (\S.*)$/m;

/// The `- Reason:` line of a `models/<land>.no-body.md` record, verbatim.
export function noBodyReason(record: string): string | null {
  return REASON.exec(record)?.[1].trim() ?? null;
}

/// The lands a package's own release-status document names as pending: the
/// backticked names in the paragraph that starts `Pending (` inside the
/// "This package's lands" section. Nothing else in the document — notably
/// the release-wide "Pending lands outside this release" list, which names
/// OTHER packages' lands — is read.
export function pendingLands(statusDoc: string): Set<string> {
  const out = new Set<string>();
  const lines = statusDoc.split("\n");
  let inSection = false;
  let inParagraph = false;
  for (const line of lines) {
    if (line.startsWith("## ")) {
      inSection = line.trim() === "## This package's lands";
      inParagraph = false;
      continue;
    }
    if (!inSection) continue;
    if (line.startsWith("Pending (")) inParagraph = true;
    else if (line.trim() === "") inParagraph = false;
    if (inParagraph) for (const m of line.matchAll(/`([^`]+)`/g)) out.add(m[1]);
  }
  return out;
}

// --- the sidecar --------------------------------------------------------------

function mmValue(v: unknown): number | null {
  if (typeof v === "number" && Number.isFinite(v)) return v;
  if (typeof v === "string" && /^-?[0-9]+(\.[0-9]+)?(mm)?$/.test(v)) return parseFloat(v);
  return null;
}

function wholeDegrees(v: unknown): number | null {
  return typeof v === "number" && Number.isInteger(v) ? v : null;
}

function triple<T>(v: unknown, read: (x: unknown) => T | null): [T, T, T] | null {
  if (!Array.isArray(v) || v.length !== 3) return null;
  const out = v.map(read);
  return out.some((x) => x === null) ? null : (out as [T, T, T]);
}

/// The footprints of a schema-v2 sidecar with their `model` objects, or null
/// when the document is not v2 (v1 has no `model` object at all, so a v1
/// sidecar cannot tell "no clause" from "not recorded").
export function sidecarFootprints(
  doc: unknown,
): { file: string; name: string; model: ScannedFootprint["model"] }[] | null {
  if (typeof doc !== "object" || doc === null) return null;
  if (Reflect.get(doc, "schema_version") !== 2) return null;
  const items: unknown = Reflect.get(doc, "items");
  if (!Array.isArray(items)) return [];
  const out: { file: string; name: string; model: ScannedFootprint["model"] }[] = [];
  for (const item of items) {
    if (typeof item !== "object" || item === null) continue;
    if (item.kind !== "footprint" || typeof item.file !== "string" || typeof item.name !== "string") {
      continue;
    }
    const raw: unknown = item.footprint?.model;
    let model: ScannedFootprint["model"] = null;
    if (typeof raw === "object" && raw !== null && typeof Reflect.get(raw, "path") === "string") {
      const offset: unknown = Reflect.get(raw, "offset");
      const rotate: unknown = Reflect.get(raw, "rotate");
      const at = offset === undefined ? [0, 0, 0] : triple(offset, mmValue);
      const rot = rotate === undefined ? [0, 0, 0] : triple(rotate, wholeDegrees);
      model = {
        path: Reflect.get(raw, "path") as string,
        transform:
          at && rot
            ? { at: at as [number, number, number], rotate: rot as [number, number, number] }
            : null,
      };
    }
    out.push({ file: item.file, name: item.name, model });
  }
  return out;
}

// --- assembling the answer ----------------------------------------------------

export interface ModelsStore {
  /// The version's tar key and sidecar pointer; null when unpublished.
  version(
    pkg: string,
    version: string,
  ): Promise<{ r2_key: string; api_docs_size: number | null; api_docs_r2_key: string | null } | null>;
  /// The whole object as a stream.
  stream(key: string): Promise<ReadableStream<Uint8Array> | null>;
  /// `length` bytes at `offset`, buffered (small reads only).
  bytes(key: string, offset: number, length: number): Promise<Uint8Array | null>;
}

export type ModelsResult =
  | { ok: true; doc: ModelsDoc; bytesRead: number }
  | { ok: false; status: number; error: string };

const V2_PREFIX = '{"schema_version":2,';

export async function buildModelsDoc(
  store: ModelsStore,
  pkg: string,
  version: string,
  sidecarKey: string | null,
  row: { r2_key: string; api_docs_size: number | null },
): Promise<ModelsResult> {
  // 1. The sidecar, when it carries the clause. A 20-byte ranged read tells
  //    v1 from v2 without fetching a document that cannot answer.
  let fromSidecar: ReturnType<typeof sidecarFootprints> = null;
  if (sidecarKey && typeof row.api_docs_size === "number") {
    const head = await store.bytes(sidecarKey, 0, V2_PREFIX.length);
    const isV2 = head !== null && new TextDecoder().decode(head) === V2_PREFIX;
    if (isV2 && row.api_docs_size <= SIDECAR_PARSE_MAX_BYTES) {
      const body = await store.bytes(sidecarKey, 0, row.api_docs_size);
      try {
        fromSidecar = body ? sidecarFootprints(JSON.parse(new TextDecoder().decode(body))) : null;
      } catch {
        fromSidecar = null; // a malformed sidecar is answered by the scan
      }
    }
  }

  // 2. One walk of the tar: the records always (the sidecar does not carry
  //    them), the sources only when the sidecar did not answer.
  const stream = await store.stream(row.r2_key);
  if (!stream) return { ok: false, status: 404, error: "content missing" };
  let keptBytes = 0;
  let overBudget = false;
  const wanted = (name: string) =>
    name === STATUS_DOCUMENT ||
    (name.startsWith("models/") && name.endsWith(".no-body.md")) ||
    (fromSidecar === null && name.endsWith(".cohdl"));
  let walk;
  try {
    walk = await walkTarStream(stream, (name, size) => {
      if (!wanted(name)) return false;
      if (keptBytes + size > SCAN_KEEP_MAX_BYTES) {
        overBudget = true;
        return false;
      }
      keptBytes += size;
      return true;
    });
  } catch (e) {
    return { ok: false, status: 500, error: `bad package archive: ${e instanceof Error ? e.message : e}` };
  }
  if (overBudget) {
    return {
      ok: false,
      status: 422,
      error: `\`${pkg} ${version}\` has more source than the 3D index reads (${SCAN_KEEP_MAX_BYTES} bytes)`,
    };
  }

  const dec = new TextDecoder();
  const files = new Map(walk.entries.map((e) => [e.name, e]));
  let footprints: { file: string; name: string; model: ScannedFootprint["model"] }[];
  if (fromSidecar) {
    footprints = fromSidecar;
  } else {
    footprints = [];
    for (const [name, content] of [...walk.kept].sort(([a], [b]) => (a < b ? -1 : 1))) {
      if (!name.endsWith(".cohdl")) continue;
      for (const fp of scanFootprints(dec.decode(content))) footprints.push({ file: name, ...fp });
    }
  }
  const status = walk.kept.get(STATUS_DOCUMENT);
  const pending = status ? pendingLands(dec.decode(status)) : new Set<string>();

  const lands: Land[] = footprints.map(({ file, name, model }): Land => {
    if (model) {
      const entry = files.get(model.path);
      return {
        file,
        name,
        state: "model",
        path: model.path,
        transform: model.transform,
        blob: entry ? { offset: entry.offset, size: entry.size } : null,
        viewable: STEP_FILE.test(model.path),
      };
    }
    const recordPath = `models/${name}.no-body.md`;
    const record = walk.kept.get(recordPath);
    const reason = record ? noBodyReason(dec.decode(record)) : null;
    if (reason) return { file, name, state: "no-body", reason, record: recordPath };
    if (pending.has(name)) return { file, name, state: "pending", status_document: STATUS_DOCUMENT };
    return { file, name, state: "none" };
  });
  lands.sort((a, b) => (a.file + "\0" + a.name < b.file + "\0" + b.name ? -1 : 1));

  return {
    ok: true,
    bytesRead: walk.bytesRead,
    doc: {
      package: pkg,
      version,
      source: fromSidecar ? "api-docs" : "source-scan",
      status_document: status ? STATUS_DOCUMENT : null,
      lands,
    },
  };
}

/// Verify that `offset` is where the content of tar entry `path` starts, by
/// reading the 512-byte header just before it. Returns the entry size.
///
/// The offset comes from the client (it was handed out by `/api/models`), so
/// it is checked, not trusted: the header must parse, be a regular file and
/// carry exactly this name. A publisher could plant header-shaped bytes inside
/// another file of the same archive; the worst that buys is serving their own
/// public package bytes under their own path, sandboxed — nothing beyond what
/// `/packages/{name}/{ver}.tar` already serves.
export async function locateTarEntry(
  store: ModelsStore,
  key: string,
  path: string,
  offset: number,
): Promise<number | null> {
  if (!Number.isSafeInteger(offset) || offset < 512 || offset % 512 !== 0) return null;
  const raw = await store.bytes(key, offset - 512, 512);
  if (!raw || raw.length !== 512) return null;
  let header;
  try {
    header = parseTarHeader(raw);
  } catch {
    return null;
  }
  return header && header.file && header.name === path ? header.size : null;
}

export const MODEL_FILE = STEP_FILE;
