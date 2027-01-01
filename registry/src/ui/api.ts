// The web UI's data layer: thin fetch wrappers + TanStack Query hooks.

import { useQuery } from "@tanstack/react-query";

export class ApiError extends Error {
  readonly status: number;
  readonly fields?: Record<string, string>;

  constructor(message: string, status: number, fields?: Record<string, string>) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.fields = fields;
  }
}

async function get<T>(url: string): Promise<T> {
  const r = await fetch(url);
  if (!r.ok) {
    const data = (await r.json().catch(() => null)) as { error?: string } | null;
    throw new ApiError(data?.error ?? `HTTP ${r.status}`, r.status);
  }
  return r.json() as Promise<T>;
}

async function write<T>(method: "POST" | "PUT" | "DELETE", url: string, body: unknown): Promise<T> {
  const r = await fetch(url, {
    method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = (await r.json().catch(() => null)) as
    | (T & { error?: string; fields?: Record<string, string> })
    | null;
  if (!r.ok) throw new ApiError(data?.error ?? `HTTP ${r.status}`, r.status, data?.fields);
  return data as T;
}

/// TanStack Query's default retries three times. A 4xx answer is the
/// request's own fault and will not change on retry, so only other failures
/// (network, 5xx) are retried.
export function retryUnlessClientError(failureCount: number, error: unknown): boolean {
  return !(error instanceof ApiError && error.status >= 400 && error.status < 500) && failureCount < 3;
}

/// The Worker's `/search` minimum, counted the same way (Unicode scalars of
/// the trimmed query). Shorter queries are never sent: they can only be 400.
export function searchableQuery(q: string): boolean {
  return [...q.trim()].length >= 3;
}

export function isUnauthorized(error: unknown): boolean {
  return error instanceof ApiError && error.status === 401;
}

export function post<T>(url: string, body: unknown): Promise<T> {
  return write<T>("POST", url, body);
}

export function put<T>(url: string, body: unknown): Promise<T> {
  return write<T>("PUT", url, body);
}

export function del<T>(url: string, body: unknown): Promise<T> {
  return write<T>("DELETE", url, body);
}

export interface SearchRow {
  name: string;
  tier: "official" | "brand" | "contrib";
  latest: string;
  updated: string;
  description: string | null;
}

export interface SearchResponse {
  results: SearchRow[];
  total: number;
  truncated: boolean;
}

export interface SupplierLink {
  label: string;
  url: string;
}

export interface SupplierCatalog {
  class: string;
  stock: number;
  snapshot_date: string;
}

export interface SupplierBinding {
  supplier: string;
  pn: string;
  at: [string, string];
  rotate: number;
  links: SupplierLink[];
  catalog: SupplierCatalog | null;
}

export interface PartSearchRow {
  package: string;
  tier: SearchRow["tier"];
  version: string;
  fq: string;
  name: string;
  device: string;
  intent: string | null;
  manufacturer: string | null;
  mpn: string | null;
  primary: boolean;
  suppliers?: SupplierBinding[];
}

export interface PartSearchResponse {
  query: string;
  parts: { results: PartSearchRow[]; has_more: boolean };
}

export interface RecentRow {
  name: string;
  version: string;
  published_at: string;
  tier: string;
  description: string | null;
}

/// One published version, with the `[package]` metadata its own manifest
/// declared and the RFC-017 documents it ships. `api_docs` says whether an
/// API documentation sidecar (docs/apidocs.md) has been uploaded for it.
export interface VersionRow {
  version: string;
  hash: string;
  size: number;
  published_at: string;
  description: string | null;
  license: string | null;
  repository: string | null;
  docs: string[];
  api_docs: boolean;
}

export interface PackageDetail {
  name: string;
  tier: string;
  created_at: string;
  versions: VersionRow[];
}

// ---------------------------------------------------------------------------
// Package API documentation — the schema_version 1 and 2 documents of
// docs/apidocs.md, produced by the Rust emitter and served byte-for-byte.
// Every string in it is publisher-derived content: it must only ever render
// as React text or SVG attributes, never as HTML.

export type ApiDocsKind =
  | "trait"
  | "device"
  | "fn"
  | "part"
  | "pad"
  | "footprint"
  | "design"
  | "subdesign";

export interface ApiDocsPackage {
  name: string;
  version: string;
  root: string;
  description?: string;
  license?: string;
  repository?: string;
}

export interface ApiDocsDependency {
  name: string;
  version: string;
  root: string;
}

export interface TraitPinDoc {
  name: string;
  obligation: "required" | "optional";
}

export interface TraitSpecDoc {
  name: string;
  type: string;
}

export interface TraitDoc {
  super_traits?: string[];
  designator_prefix?: string;
  pins?: TraitPinDoc[];
  specs?: TraitSpecDoc[];
}

export interface GenericDoc {
  name: string;
  /// v1: `{unit}` or `{traits}`. v2 adds `{const: "Int"}` — a compile-time
  /// integer parameter (RFC-033); exactly one of the three is present.
  bound: { unit?: string; traits?: string[]; const?: "Int" };
  /// A number for `const Int` generics, source text otherwise.
  default?: string | number;
}

export type PinRole = "input" | "output" | "bidirectional" | "passive" | "power_in" | "power_out";

export interface DevicePinDoc {
  name: string;
  obligation: "required" | "optional";
  numbers: string[];
  role: PinRole;
}

export interface SpecFieldDoc {
  name: string;
  /// Either `value` (literal, preserved source text) or `generic`
  /// (parameter name) — never both.
  value?: string;
  generic?: string;
}

export interface DeviceDoc {
  generics?: GenericDoc[];
  variants?: string[];
  designator_prefix: string;
  /// One entry (no `variant` key) for a variant-less device; one entry per
  /// variant, in declaration order, otherwise.
  pins?: { variant?: string; pins: DevicePinDoc[] }[];
  specs?: { variant?: string; fields: SpecFieldDoc[] }[];
}

export interface FnParamDoc {
  name: string;
  type: { kind: string; name?: string; traits?: string[] };
}

export interface InstDoc {
  name: string;
  type: string;
  args?: string[];
  variant?: string;
}

export interface FnDoc {
  generics?: GenericDoc[];
  params?: FnParamDoc[];
  /// RFC-033 (schema 2): an M2 item omits the lossy insts/calls/nets
  /// summary entirely — body_source at the ITEM level replaces it. v1 items
  /// always carry `nets` (possibly 0); `insts`/`calls` only when non-empty.
  insts?: InstDoc[];
  calls?: string[];
  nets?: number;
}

/// RFC-032: a subdesign's typed surface — like an fn, plus ports.
export interface SubdesignDoc {
  generics?: GenericDoc[];
  ports?: { name: string; obligation: "required" | "optional" }[];
  insts?: InstDoc[];
  calls?: string[];
  nets?: number;
}

export interface DesignDoc {
  insts?: InstDoc[];
  calls?: string[];
  nets?: number;
}

export interface AvlEntryDoc {
  fields: { name: string; value: string }[];
  footprint?: string;
  suppliers: { supplier: string; pn: string; at: [string, string]; rotate: number }[];
}

export interface PartDoc {
  device: string;
  args?: string[];
  variant?: string;
  primary: AvlEntryDoc;
  alts?: AvlEntryDoc[];
}

export type PadShapeName = "rect" | "circle" | "oval" | "annulus";

/// All geometry values are canonical mm decimal strings (`geom::mm`).
export interface PadDoc {
  shape?: PadShapeName;
  /// Arity follows the shape: circle 1; rect/oval 2; annulus
  /// `[outer_diameter, inner_diameter]`.
  size?: string[];
  layer?: string;
  plating?: string;
  drill?: { round?: string; slot?: string[] };
  chamfer?: { corner: string; cut: string };
  corner_radius?: string;
  mask_expansion?: string;
  paste?: "none" | { rect?: string[]; inset?: string[]; segmented_annulus?: string[] };
}

export interface FootprintPadDoc {
  number: string;
  pad: string;
  x: string;
  y: string;
  rotate?: number;
}

export interface MountHoleDoc {
  number: string;
  plating: string;
  shape: string;
  x: string;
  y: string;
  diameter?: string;
  size?: string[];
}

export interface OutlineDoc {
  shape: string;
  at: string[];
  size: string[];
}

export interface MarkerDoc {
  kind: string;
  pad?: string;
  cathode_pin?: string;
  shape: string;
}

export type SilkDoc =
  | { kind: "line"; from: string[]; to: string[]; width: string }
  | { kind: "circle"; at: string[]; radius: string; width?: string; fill?: boolean }
  | {
      kind: "arc";
      at: string[];
      radius: string;
      start_angle: number;
      end_angle: number;
      width: string;
    }
  | { kind: "polygon"; points: string[][]; width?: string; fill?: boolean };

export interface FootprintDoc {
  placeholder: boolean;
  pads?: FootprintPadDoc[];
  mount_holes?: MountHoleDoc[];
  courtyard?: OutlineDoc;
  window?: OutlineDoc;
  silkscreen_ref?: { at: string[] };
  markers?: MarkerDoc[];
  /// The EXPANDED graphics list (`emit::silk::graphics`) — semantic markers
  /// already reduced to checked primitives.
  silk?: SilkDoc[];
}

interface ApiDocsItemBase {
  fq: string;
  name: string;
  pub: boolean;
  module: string;
  file: string;
  line: number;
  intent?: string;
  docs?: string[];
}

/// One `items`/`foreign` entry: the common keys plus exactly one payload key
/// named after the kind. RFC-033 (schema 2): an M2 item additionally carries
/// `body_source` — its fmt-canonical body text — and omits the lossy
/// `insts`/`calls`/`nets` summary inside the payload.
export type ApiDocsItem = ApiDocsItemBase &
  (
    | { kind: "trait"; trait: TraitDoc }
    | { kind: "device"; device: DeviceDoc }
    | { kind: "fn"; fn: FnDoc }
    | { kind: "part"; part: PartDoc }
    | { kind: "pad"; pad: PadDoc }
    | { kind: "footprint"; footprint: FootprintDoc }
    | { kind: "design"; design: DesignDoc }
    | { kind: "subdesign"; subdesign: SubdesignDoc }
  ) &
  { body_source?: string };

export interface ApiDocsImpl {
  trait: string;
  device: string;
  file: string;
  line: number;
  pin_map?: { role: string; pin: string }[];
  spec_map?: { field: string; spec: string }[];
}

export interface ApiDocs {
  /// Read-only /api/lands projection; full compiler sidecars omit this.
  summary?: Partial<Record<ApiDocsKind, number>>;
  schema_version: number;
  generator: string;
  package: ApiDocsPackage;
  dependencies?: ApiDocsDependency[];
  items?: ApiDocsItem[];
  impls?: ApiDocsImpl[];
  foreign?: ApiDocsItem[];
}

export interface AdminBrandClaim {
  brand: string;
  verified: boolean;
}

export interface AdminAccount {
  id: number;
  email: string;
  official: boolean;
  created_at: string;
  brands: AdminBrandClaim[];
}

export interface Me {
  account: string;
  official: boolean;
  brands: string[];
}

export interface RegistryConfig {
  recaptcha_site_key: string | null;
  component_requests_enabled: boolean;
}

/// `POST /api/tokens` (worker/index.ts): the raw token is sent once.
export interface MintedToken {
  token: string;
  scope: "publish" | "admin";
  expires_at: string | null;
}

/// `PUT`/`DELETE /api/admin/accounts/{id}/brands` (worker/admin.ts).
export interface BrandChange {
  account_id: number;
  brand: string;
  verified: boolean;
  changed: boolean;
}

export interface ComponentRequestResponse {
  ok: true;
  duplicate: boolean;
}

export type ComponentRequestStatus = "open" | "resolved";
export type ComponentRequestSort = "requested" | "newest";

export interface ComponentRequestRow {
  id: number;
  manufacturer: string;
  part_number: string;
  datasheet_url: string;
  description: string | null;
  status: ComponentRequestStatus;
  request_count: number;
  created_at: string;
  last_requested_at: string;
  updated_at: string;
  resolved_at: string | null;
}

/// URL of a published document's bytes — served sandboxed from the immutable
/// tar in R2.
export function docUrl(pkg: string, version: string, path: string): string {
  const q = new URLSearchParams({ pkg, version, path });
  return `/api/doc?${q.toString()}`;
}

export function packageSearchUrl(
  q: string,
  tier?: SearchRow["tier"],
  sort: "updated" | "name" = "updated",
): string {
  const params = new URLSearchParams({ q });
  if (tier) params.set("tier", tier);
  if (sort !== "updated") params.set("sort", sort);
  return `/api/search?${params.toString()}`;
}

export function useSearch(
  q: string,
  tier?: SearchRow["tier"],
  sort: "updated" | "name" = "updated",
  enabled = true,
) {
  return useQuery({
    queryKey: ["search", q, tier ?? "all", sort],
    queryFn: () => get<SearchResponse>(packageSearchUrl(q, tier, sort)),
    enabled,
  });
}

/// Supplier-filtered discovery is part of the stable, enriched `/search`
/// contract. Do not substitute the implementation-private package endpoint.
export function partSearchUrl(q: string, supplier?: string, classes: string[] = []): string {
  const params = new URLSearchParams({ q, kind: "part" });
  if (supplier) params.set("supplier", supplier);
  for (const category of classes) params.append("class", category);
  return `/search?${params.toString()}`;
}

export function usePartSearch(
  q: string,
  supplier: string | undefined,
  classes: string[],
  enabled: boolean,
) {
  return useQuery({
    queryKey: ["part-search", q, supplier ?? "", classes],
    queryFn: () => get<PartSearchResponse>(partSearchUrl(q, supplier, classes)),
    enabled: enabled && searchableQuery(q),
  });
}

/// A part deep link reuses `/search`'s already-enriched row. The query comes
/// from the document itself and at most one request is made for the selected
/// part; no supplier or catalog N+1 lookups are introduced here. The index
/// holds only the latest release, so a row for another version is ignored.
export function useSuppliersForPart(
  packageName: string,
  version: string | undefined,
  part: ApiDocsItem | undefined,
) {
  const fields = part?.kind === "part" && Array.isArray(part.part.primary?.fields)
    ? part.part.primary.fields
    : [];
  const identity = part?.kind === "part" && Array.isArray(part.part.primary?.suppliers)
    ? part.part.primary.suppliers[0]?.pn
    : undefined;
  const query = identity ?? fields.find((field) => field.name === "mpn")?.value
    ?? fields.find((field) => field.name === "mfr")?.value
    ?? part?.name
    ?? "";
  return useQuery({
    queryKey: ["part-suppliers", packageName, version ?? "", part?.fq ?? "", query],
    queryFn: () => get<PartSearchResponse>(partSearchUrl(query)),
    enabled: part?.kind === "part" && version !== undefined && searchableQuery(query),
    select: (response) => response.parts.results.find((row) =>
      row.package === packageName && row.version === version && row.fq === part?.fq)?.suppliers,
  });
}

export function useRecent() {
  return useQuery({
    queryKey: ["recent"],
    queryFn: () => get<{ results: RecentRow[] }>("/api/recent"),
  });
}

export function usePackage(name: string) {
  return useQuery({
    queryKey: ["package", name],
    queryFn: () => get<PackageDetail>(`/api/packages/${encodeURIComponent(name)}`),
    retry: (failureCount, error) =>
      !(error instanceof ApiError && error.status === 404) && failureCount < 2,
  });
}

/// A document's text, for the Markdown renderer. Only ever called for text
/// documents (`.md`/`.txt`); binary ones are linked, not rendered.
export function useDocText(pkg: string, version: string | undefined, path: string | null) {
  return useQuery({
    queryKey: ["doc", pkg, version, path],
    enabled: !!version && !!path,
    staleTime: Infinity, // a published version is immutable
    queryFn: async () => {
      const r = await fetch(docUrl(pkg, version!, path!));
      if (!r.ok) throw new Error(`could not load \`${path}\` (HTTP ${r.status})`);
      return r.text();
    },
  });
}

/// A version's API documentation sidecar. `null` data means the version has
/// no docs uploaded (a normal state, not an error — the endpoint 404s).
/// Pass `version: undefined` to skip fetching entirely, e.g. when the
/// version row already says `api_docs: false`.
export function useApiDocs(pkg: string, version: string | undefined) {
  return useQuery({
    queryKey: ["apidocs", pkg, version],
    enabled: !!pkg && !!version,
    staleTime: 10 * 60 * 1000, // matches the endpoint's Cache-Control max-age
    // Generated catalogs can be very large. Once the API tab is no longer
    // observing this version, release its parsed object graph promptly.
    gcTime: 60 * 1000,
    retry: (failureCount, error) =>
      !(error instanceof ApiError && error.status === 404) && failureCount < 2,
    queryFn: async (): Promise<ApiDocs | null> => {
      const params = new URLSearchParams({ pkg, version: version! });
      const r = await fetch(`/api/apidocs?${params.toString()}`);
      if (r.status === 404) return null;
      if (!r.ok) {
        const data = (await r.json().catch(() => null)) as { error?: string } | null;
        throw new ApiError(data?.error ?? `HTTP ${r.status}`, r.status);
      }
      return r.json() as Promise<ApiDocs>;
    },
  });
}

export function useConfig() {
  return useQuery({
    queryKey: ["config"],
    staleTime: Infinity,
    queryFn: () => get<RegistryConfig>("/api/config"),
  });
}

export function useMe() {
  return useQuery({
    queryKey: ["me"],
    retry: false,
    queryFn: () => get<Me>("/api/me"),
  });
}

/// `PUT /api/admin/component-requests/{id}` (worker/component-requests.ts).
export interface ComponentRequestChange {
  request: ComponentRequestRow;
  changed: boolean;
}

export function useAdminAccounts(q: string) {
  return useQuery({
    queryKey: ["admin", "accounts", q],
    queryFn: () =>
      get<{ accounts: AdminAccount[]; truncated: boolean }>(
        `/api/admin/accounts?q=${encodeURIComponent(q)}`,
      ),
  });
}

export function useAdminComponentRequests(
  status: ComponentRequestStatus | "all",
  sort: ComponentRequestSort,
  q: string,
) {
  const params = new URLSearchParams({ status, sort });
  if (q) params.set("q", q);
  return useQuery({
    queryKey: ["admin", "component-requests", status, sort, q],
    queryFn: () =>
      get<{ requests: ComponentRequestRow[]; truncated: boolean }>(
        `/api/admin/component-requests?${params.toString()}`,
      ),
  });
}

// --- RFC-035 3D bodies (GET /api/models; see src/worker/models.ts) ---------

export interface ModelTransformDoc {
  at: [number, number, number];
  rotate: [number, number, number];
}

export type LandBodyDoc = { file: string; name: string } & (
  | {
      state: "model";
      path: string;
      transform: ModelTransformDoc | null;
      blob: { offset: number; size: number } | null;
      viewable: boolean;
    }
  | { state: "no-body"; reason: string; record: string }
  | { state: "pending"; status_document: string }
  | { state: "none" }
);

export interface ModelsDoc {
  package: string;
  version: string;
  source: "api-docs" | "source-scan";
  status_document: string | null;
  lands: LandBodyDoc[];
}

/// Every land's 3D state for one version. Fetched by the package page's
/// lands panel and by the API explorer's footprint views (`enabled`), once
/// per version under one query key: the route walks the whole tar, so this
/// must never be one request per footprint.
export function useModels(pkg: string, version: string | undefined, enabled: boolean) {
  return useQuery({
    queryKey: ["models", pkg, version],
    enabled: enabled && !!pkg && !!version,
    staleTime: 10 * 60 * 1000, // matches the endpoint's Cache-Control max-age
    retry: (failureCount, error) =>
      !(error instanceof ApiError && error.status < 500) && failureCount < 2,
    queryFn: () =>
      get<ModelsDoc>(`/api/models?${new URLSearchParams({ pkg, version: version! }).toString()}`),
  });
}

export function modelFileUrl(pkg: string, version: string, path: string, offset: number): string {
  return `/api/model-file?${new URLSearchParams({ pkg, version, path, offset: String(offset) }).toString()}`;
}

/// The body's precomputed GLB, found server-side by the sha256 of the exact
/// STEP at this tar offset (src/worker/meshes.ts).
export function modelMeshUrl(pkg: string, version: string, path: string, offset: number): string {
  return `/api/model-mesh?${new URLSearchParams({ pkg, version, path, offset: String(offset) }).toString()}`;
}
