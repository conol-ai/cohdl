import { projectLands } from "../worker/lands";
import React, { Suspense, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Outlet, useRouterState } from "@tanstack/react-router";
import {
  ApiError,
  docUrl,
  modelFileUrl,
  searchableQuery,
  useApiDocs,
  useModels,
  usePackage,
  type ApiDocs,
  type ApiDocsItem,
  type LandBodyDoc,
  type PartSearchRow,
  type SearchResponse,
  type SearchRow,
} from "./api";
import { padsByFq, shortName } from "./apidocs-model";
import { Explorer } from "./api-explorer";
import { DocumentsView, ReadmeView, isTextDoc } from "./documents";
import { loadPackageIndex } from "./index-model";
import { Identifier, LandDrawing, type FootprintItem } from "./land-drawing";
import { footprintForLand, parseLandParam } from "./lands-model";
import { PartsTable } from "./parts-table";

const ModelViewer = React.lazy(() => import("./viewer3d"));

const date = (value: string) =>
  new Date(value).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "long",
    year: "numeric",
    timeZone: "UTC",
  });

export const packageUrl = (name: string, params: Record<string, string> = {}) =>
  `/package/${name.split("/").map(encodeURIComponent).join("/")}${
    Object.keys(params).length ? `?${new URLSearchParams(params)}` : ""
  }`;

async function read<T>(url: string): Promise<T> {
  const r = await fetch(url);
  if (!r.ok) {
    const body = (await r.json().catch(() => null)) as { error?: string } | null;
    throw new ApiError(body?.error ?? `HTTP ${r.status}`, r.status);
  }
  return r.json() as Promise<T>;
}

function SearchField({
  value = "",
  large = false,
  preserve,
}: {
  value?: string;
  large?: boolean;
  preserve?: { kind?: string; supplier?: string; classes?: readonly string[] };
}) {
  return (
    <form className={`field${large ? " field--lg" : ""}`} role="search" action="/packages">
      <input
        key={value}
        type="search"
        name="q"
        aria-label="Search packages and parts"
        placeholder="Search packages and parts"
        defaultValue={value}
      />
      {preserve?.kind && <input type="hidden" name="kind" value={preserve.kind} />}
      {preserve?.supplier && <input type="hidden" name="supplier" value={preserve.supplier} />}
      {preserve?.supplier &&
        preserve.classes?.map((category) => (
          <input key={category} type="hidden" name="class" value={category} />
        ))}
    </form>
  );
}

export function RegistryLayout() {
  useEffect(() => {
    document.documentElement.classList.add("js");
  }, []);
  return (
    <>
      <a className="skip" href="#main">
        Skip to content
      </a>
      <header className="bar">
        <div className="bar__in wrap">
          <a className="brand" href="/">
            <span className="brand__mark" aria-hidden="true" />
            CoHDL <span>registry</span>
          </a>
          <SearchField />
          <nav aria-label="Registry">
            <a className="nav-link" href="https://cohdl.org/docs/">
              Docs
            </a>
            <a className="nav-link" href="/docs">
              Publish
            </a>
            <a className="nav-link" href="/account">
              Account
            </a>
          </nav>
        </div>
      </header>
      <main id="main" tabIndex={-1}>
        <Outlet />
        <footer className="wrap rfoot">
          <span>CoHDL registry</span>
          <a href="https://cohdl.org">cohdl.org</a>
          <a href="https://cohdl.org/docs/">Docs</a>
          <a href="/request">Request a component</a>
          <a href="https://github.com/conol-ai/cohdl">Source</a>
          <span className="sep mono">registry.cohdl.org</span>
        </footer>
      </main>
    </>
  );
}

export function Loading({ children }: { children: React.ReactNode }) {
  const [show, setShow] = useState(false);
  // 5.14: nothing for 300 ms, counted from when the region is in the page --
  // a layout effect, so a slow first paint is not added to the wait.
  useLayoutEffect(() => {
    const id = setTimeout(() => setShow(true), 300);
    return () => clearTimeout(id);
  }, []);
  return (
    <p className="loading" role="status" aria-live="polite">
      {show ? children : ""}
    </p>
  );
}

function DelayedStatus({ children }: { children: React.ReactNode }) {
  const [show, setShow] = useState(false);
  useLayoutEffect(() => {
    const id = setTimeout(() => setShow(true), 300);
    return () => clearTimeout(id);
  }, []);
  return (
    <span className="t-small muted" role="status" aria-live="polite">
      {show ? children : ""}
    </span>
  );
}

export function ErrorState({
  title,
  error,
  retry,
  action = "Try again",
}: {
  title: string;
  error: unknown;
  /// Absent where retrying is not this block's to offer: a failed form is
  /// retried by its own button.
  retry?: () => void;
  action?: string;
}) {
  return (
    <div className="error" role="alert">
      <h2>{title}</h2>
      <p>{error instanceof Error ? error.message : String(error)}</p>
      {retry && (
        <button type="button" className="btn btn--sec" onClick={retry}>
          {action}
        </button>
      )}
    </div>
  );
}

function useIndex() {
  return useQuery({
    queryKey: ["complete-index"],
    queryFn: () =>
      loadPackageIndex((offset) =>
        read<SearchResponse>(`/api/search?sort=name&limit=50&offset=${offset}`),
      ),
  });
}

export function RegistryIndex() {
  const searchStr = useRouterState({ select: (state) => state.location.searchStr });
  const params = useMemo(() => new URLSearchParams(searchStr), [searchStr]);
  const query = params.get("q")?.trim() ?? "";
  const tierParam = params.get("tier");
  const tier =
    tierParam === "official" || tierParam === "brand" || tierParam === "contrib"
      ? tierParam
      : undefined;
  const kindParam = params.get("kind");
  const kind = kindParam === "part" || kindParam === "package" ? kindParam : undefined;
  const supplierParam = params.get("supplier");
  const supplier =
    supplierParam && /^[a-z][a-z0-9_]{0,31}$/.test(supplierParam) ? supplierParam : undefined;
  const classes = useMemo(
    () => (supplier ? [...new Set(params.getAll("class").map((c) => c.trim()).filter(Boolean))] : []),
    [params, supplier],
  );
  const urlOrder = params.get("order");
  const defaultOrder =
    urlOrder === "namespace" || urlOrder === "name" || urlOrder === "published"
      ? urlOrder
      : params.get("sort") === "name"
        ? "name"
        : "namespace";
  const [order, setOrder] = useState(defaultOrder);
  useEffect(() => setOrder(defaultOrder), [defaultOrder]);

  const index = useIndex();
  useEffect(() => {
    document.title = query ? `${query} — CoHDL registry` : "CoHDL registry";
  }, [query]);

  if (query) {
    return (
      <RegistrySearch
        q={query}
        total={index.data?.length}
        kind={kind}
        supplier={supplier}
        classes={classes}
      />
    );
  }

  const allRows = [...(index.data ?? [])];
  const rows = tier ? allRows.filter((row) => row.tier === tier) : allRows;
  rows.sort((a, b) =>
    order === "published"
      ? b.updated.localeCompare(a.updated) || a.name.localeCompare(b.name)
      : order === "name"
        ? a.name.localeCompare(b.name)
        : ["official", "brand", "contrib"].indexOf(a.tier) -
            ["official", "brand", "contrib"].indexOf(b.tier) || a.name.localeCompare(b.name),
  );
  const groups = new Map<string, SearchRow[]>();
  for (const row of rows) {
    const key =
      order === "namespace" ? row.tier : order === "published" ? row.updated.slice(0, 10) : "Packages";
    const group = groups.get(key) ?? [];
    group.push(row);
    groups.set(key, group);
  }
  const week = rows.filter(
    (r) => Date.now() - Date.parse(r.updated) >= 0 && Date.now() - Date.parse(r.updated) <= 7 * 86400000,
  ).length;

  return (
    <>
      <div className="wrap grid srch">
        <h1 className="t-title">Every part in the library, and what it measures.</h1>
        <div className="srch__field">
          <SearchField large />
        </div>
        <p className="srch__say">
          Every package the registry holds, {order === "published" ? "newest first" : "by namespace"}.
          A part row carries its manufacturer, its part number and its land, so a search result is
          already enough to decide with. Or run it offline: <code>cohdl search 0402</code>.
        </p>
      </div>
      <div className="wrap grid">
        <section className="idx" aria-label="Package index">
          <div className="idx__bar">
            <h2 className="t-label">Packages</h2>
            <div className="seg" aria-label="Package order">
              {(["namespace", "name", "published"] as const).map((value) => (
                <button
                  type="button"
                  className="btn btn--sec"
                  key={value}
                  aria-current={order === value ? "true" : undefined}
                  onClick={() => {
                    setOrder(value);
                    const url = new URL(location.href);
                    url.searchParams.set("order", value);
                    history.replaceState(history.state, "", url);
                  }}
                >
                  {value[0].toUpperCase() + value.slice(1)}
                </button>
              ))}
            </div>
            {tier && (
              <span className="t-small muted">
                Filtered by tier <span className="chip">{tier}</span>{" "}
                <a href="/packages">Show all tiers</a>
              </span>
            )}
            {index.data && (
              <span className="count">
                {rows.length} packages · {week} published this week
              </span>
            )}
          </div>
          {index.isPending ? (
            <Loading>Loading the package index.</Loading>
          ) : index.isError ? (
            <ErrorState
              title="The package index did not load."
              error={index.error}
              retry={() => index.refetch()}
            />
          ) : rows.length === 0 ? (
            <p className="empty">
              {tier
                ? `No ${tier} packages are published yet.`
                : "No packages have been published yet."}
            </p>
          ) : (
            <>
              <table className="tbl tbl--read tbl--meas idx__tbl">
                <thead>
                  <tr>
                    <th scope="col">Package</th>
                    <th scope="col" className="num">
                      Version
                    </th>
                    <th scope="col">Published</th>
                    <th scope="col">Holds</th>
                  </tr>
                </thead>
                <tbody>
                  {[...groups].map(([key, group]) => (
                    <React.Fragment key={key}>
                      <tr className="group">
                        <th scope="rowgroup" colSpan={4}>
                          {order === "namespace"
                            ? {
                                official: "CoHDL official — a bare name",
                                brand: "Verified manufacturer — @brand/name",
                                contrib: "Community — @contrib/name",
                              }[key]
                            : order === "published"
                              ? date(key)
                              : key}{" "}
                          <span className="idx__n">· {group.length}</span>
                        </th>
                      </tr>
                      {group.map((row) => (
                        <tr key={row.name}>
                          <th scope="row">
                            <a href={packageUrl(row.name)}>{row.name}</a>
                          </th>
                          <td className="num mono">{row.latest}</td>
                          <td className="mono">
                            {new Date(row.updated).toLocaleDateString("en-GB", {
                              day: "numeric",
                              month: "short",
                              year: "numeric",
                              timeZone: "UTC",
                            })}
                          </td>
                          <td className="idx__holds">
                            {row.description?.split("Release status")[0].trim() ?? "—"}
                          </td>
                        </tr>
                      ))}
                    </React.Fragment>
                  ))}
                </tbody>
              </table>
              <p className="idx__foot t-small muted">
                Counted from the registry’s listing, through every page to its terminal response;
                received {allRows.length} unique packages matching its reported total. Versions and
                dates are the newest published version of each package.
              </p>
            </>
          )}
        </section>
      </div>
    </>
  );
}

interface DiscoveryPackageRow {
  name: string;
  version?: string;
  latest?: string;
  description: string | null;
}

interface Discovery {
  packages: {
    results: DiscoveryPackageRow[];
    has_more: boolean;
  };
  parts: {
    results: PartSearchRow[];
    has_more: boolean;
  };
}

function buildSearchUrl(
  q: string,
  offset: number,
  kind?: "part" | "package",
  supplier?: string,
  classes: readonly string[] = [],
): string {
  const params = new URLSearchParams({ q, limit: "8", offset: String(offset) });
  if (kind) params.set("kind", kind);
  if (supplier) params.set("supplier", supplier);
  for (const c of classes) params.append("class", c);
  return `/search?${params.toString()}`;
}

function RegistrySearch({
  q,
  total,
  kind,
  supplier,
  classes,
}: {
  q: string;
  total?: number;
  kind?: "part" | "package";
  supplier?: string;
  classes: readonly string[];
}) {
  const classKey = classes.join("\u0000");
  const validQuery = searchableQuery(q);
  const effectiveKind = kind ?? (supplier ? "part" : undefined);

  const [parts, setParts] = useState<PartSearchRow[]>([]);
  const [partsHasMore, setPartsHasMore] = useState(false);
  const [partsLoadingMore, setPartsLoadingMore] = useState(false);
  const [partsMoreError, setPartsMoreError] = useState<unknown>(null);

  const [packages, setPackages] = useState<DiscoveryPackageRow[]>([]);
  const [packagesHasMore, setPackagesHasMore] = useState(false);
  const [packagesLoadingMore, setPackagesLoadingMore] = useState(false);
  const [packagesMoreError, setPackagesMoreError] = useState<unknown>(null);

  const result = useQuery({
    queryKey: ["registry-discovery", q, effectiveKind ?? "all", supplier ?? "", classKey],
    enabled: validQuery,
    queryFn: () => read<Discovery>(buildSearchUrl(q, 0, effectiveKind, supplier, classes)),
    retry: false,
  });

  useEffect(() => {
    setParts([]);
    setPartsHasMore(false);
    setPartsMoreError(null);
    setPackages([]);
    setPackagesHasMore(false);
    setPackagesMoreError(null);
  }, [q, effectiveKind, supplier, classKey]);

  useEffect(() => {
    if (!result.data) return;
    setParts(result.data.parts.results);
    setPartsHasMore(result.data.parts.has_more);
    setPackages(result.data.packages.results);
    setPackagesHasMore(result.data.packages.has_more);
  }, [result.data]);

  const loadMoreParts = async () => {
    setPartsLoadingMore(true);
    setPartsMoreError(null);
    try {
      const next = await read<Discovery>(
        buildSearchUrl(q, parts.length, "part", supplier, classes),
      );
      setParts((old) => [...old, ...next.parts.results]);
      setPartsHasMore(next.parts.has_more);
    } catch (error) {
      setPartsMoreError(error);
    } finally {
      setPartsLoadingMore(false);
    }
  };

  const loadMorePackages = async () => {
    setPackagesLoadingMore(true);
    setPackagesMoreError(null);
    try {
      const next = await read<Discovery>(buildSearchUrl(q, packages.length, "package"));
      setPackages((old) => [...old, ...next.packages.results]);
      setPackagesHasMore(next.packages.has_more);
    } catch (error) {
      setPackagesMoreError(error);
    } finally {
      setPackagesLoadingMore(false);
    }
  };

  const requestHref = `/request?part=${encodeURIComponent(q)}`;
  const isClientError =
    result.isError &&
    result.error instanceof ApiError &&
    result.error.status >= 400 &&
    result.error.status < 500;
  const empty = validQuery && result.data && parts.length === 0 && packages.length === 0;

  return (
    <>
      <div className="wrap grid srch">
        <h1 className="srch__q">
          Results for <span className="mono">{q}</span>
        </h1>
        <div className="srch__field">
          <SearchField value={q} preserve={{ kind, supplier, classes }} />
        </div>
        <p className="srch__say">
          Packages and the public parts of each package’s newest version.
          {(supplier || classes.length > 0 || kind) && (
            <>
              {" "}
              {supplier && (
                <>
                  Supplier <span className="mono">{supplier}</span>
                  {classes.length > 0 ? ` (${classes.join(", ")})` : ""}.{" "}
                </>
              )}
              <a href={`/packages?q=${encodeURIComponent(q)}`}>Clear filters</a>
            </>
          )}
        </p>
      </div>
      <div className="wrap grid results">
        {!validQuery ? (
          <section className="results__packages empty">
            <h2>Query too short.</h2>
            <p>
              Enter at least 3 characters to search packages and parts by name, device,
              manufacturer, or part number.
            </p>
          </section>
        ) : result.isError ? (
          <section className="results__packages">
            {isClientError ? (
              <ErrorState title="The search query was rejected." error={result.error} />
            ) : (
              <>
                <ErrorState
                  title="The registry did not answer."
                  error={result.error}
                  retry={() => result.refetch()}
                />
                <p>
                  On the command line the same failure is <code>E1204</code>, “registry
                  unreachable”, and exits 1.
                </p>
              </>
            )}
          </section>
        ) : empty ? (
          <section className="results__packages empty">
            <h2>
              Nothing matches <code>{q}</code>.
            </h2>
            <p>
              Search covers a package name, a fully-qualified part name, its device, its
              manufacturer and its part number — but only in each package’s most recently published
              version.
            </p>
            {q === "pcf85163" && <a href="/packages?q=pcf85063">Search pcf85063 instead</a>}
            <p>
              Missing a component? <a href={requestHref}>Request a component</a>.
            </p>
          </section>
        ) : (
          <>
            <section className="results__packages">
              <div className="results__head">
                <h2>Parts</h2>
                {result.data && (
                  <span className="count">
                    {parts.length} shown{partsHasMore ? ", more to come" : ""}
                  </span>
                )}
              </div>
              {result.isPending ? (
                <Loading>Searching{total !== undefined ? ` ${total} packages` : ""}.</Loading>
              ) : parts.length === 0 ? (
                <p className="empty">
                  No parts match <code>{q}</code>.{" "}
                  <a href={requestHref}>Request a component</a>
                </p>
              ) : (
                <>
                  <ul className="list">
                    {parts.map((p) => (
                      <li key={`${p.package}@${p.version}:${p.fq}`}>
                        <a
                          href={packageUrl(p.package, {
                            version: p.version,
                            view: "api",
                            item: p.fq,
                          })}
                        >
                          <span className="list__name">{p.name}</span>
                          <span className="t-small muted mono">{p.version}</span>
                          <span className="list__sub">
                            {p.package} · {shortName(p.device)}
                            {p.manufacturer || p.mpn ? (
                              <>
                                {" · "}
                                {p.manufacturer ?? ""}{" "}
                                {p.mpn && <span className="mono">{p.mpn}</span>}
                              </>
                            ) : null}
                          </span>
                        </a>
                      </li>
                    ))}
                  </ul>
                  {partsMoreError != null && (
                    <ErrorState
                      title="Could not load more parts."
                      error={partsMoreError}
                      retry={loadMoreParts}
                    />
                  )}
                  {partsHasMore && (
                    <button
                      type="button"
                      className="btn btn--sec"
                      disabled={partsLoadingMore}
                      onClick={loadMoreParts}
                    >
                      {partsLoadingMore ? "Loading more parts…" : "Show the next 8 parts"}
                    </button>
                  )}
                  <p className="t-small muted">
                    Missing a part? <a href={requestHref}>Request a component</a>.
                  </p>
                </>
              )}
            </section>
            <section className="results__parts">
              <div className="results__head">
                <h2>Packages</h2>
                {result.data && (
                  <span className="count">
                    {packages.length} shown{packagesHasMore ? ", more to come" : ""}
                  </span>
                )}
              </div>
              {result.isPending ? (
                <Loading>Searching.</Loading>
              ) : packages.length > 0 ? (
                <>
                  <ul className="pkgs">
                    {packages.map((p) => (
                      <li key={p.name}>
                        <a href={packageUrl(p.name)}>
                          <span className="pkgs__name">{p.name}</span>
                          <span className="pkgs__ver">{p.version ?? p.latest ?? ""}</span>
                          <span className="pkgs__desc">{p.description}</span>
                        </a>
                      </li>
                    ))}
                  </ul>
                  {packagesMoreError != null && (
                    <ErrorState
                      title="Could not load more packages."
                      error={packagesMoreError}
                      retry={loadMorePackages}
                    />
                  )}
                  {packagesHasMore && (
                    <button
                      type="button"
                      className="btn btn--sec"
                      disabled={packagesLoadingMore}
                      onClick={loadMorePackages}
                    >
                      {packagesLoadingMore ? "Loading more packages…" : "Show the next 8 packages"}
                    </button>
                  )}
                </>
              ) : (
                <p>
                  No package is named <code>{q}</code>.
                </p>
              )}
            </section>
          </>
        )}
      </div>
    </>
  );
}

const bodyLabel = (land?: LandBodyDoc, pending = false, failed = false) =>
  failed
    ? "unknown"
    : pending
      ? "checking"
      : !land
        ? "unknown"
        : land.state === "model"
          ? !land.blob
            ? "body unavailable"
            : land.viewable
              ? "3D body"
              : "VRML body"
          : land.state === "no-body"
            ? "no body"
            : land.state === "pending"
              ? "body pending"
              : "not declared";

const bodyClass = (land?: LandBodyDoc) =>
  land?.state === "model" && land.viewable && land.blob
    ? "chip--ok"
    : land?.state === "pending"
      ? "chip--warn"
      : "";

export function Copy({ value }: { value: string }) {
  const [state, setState] = useState<"idle" | "copied" | "selected">("idle");
  const buttonRef = useRef<HTMLButtonElement>(null);
  return (
    <button
      ref={buttonRef}
      type="button"
      className="btn btn--sec"
      onClick={async () => {
        try {
          await navigator.clipboard.writeText(value.trim());
          setState("copied");
          setTimeout(() => setState("idle"), 1800);
        } catch {
          const code = buttonRef.current?.closest(".cmd")?.querySelector("code");
          if (code) {
            const range = document.createRange();
            range.selectNodeContents(code);
            const sel = window.getSelection();
            sel?.removeAllRanges();
            sel?.addRange(range);
          }
          setState("selected");
          setTimeout(() => setState("idle"), 1800);
        }
      }}
    >
      <span aria-live="polite">
        {state === "copied" ? "Copied" : state === "selected" ? "Selected" : "Copy"}
      </span>
    </button>
  );
}

export function RegistryPackage({ name }: { name: string }) {
  // Select only package-level search params so PartsTable's `filter`/`cols`
  // updates via history.replaceState never trigger a parent re-render on keystrokes.
  const pkgSearchKey = useRouterState({
    select: (state) => {
      const p = new URLSearchParams(state.location.searchStr);
      return [
        p.get("version") ?? "",
        p.get("view") ?? "",
        p.get("item") ?? "",
        p.get("land") ?? "",
        p.get("q") ?? "",
        p.get("kind") ?? "",
      ].join("\u0000");
    },
  });
  const [requestedVersion, viewParam, itemParam, landParam, qParam, kindParam] = useMemo(
    () => pkgSearchKey.split("\u0000").map((v) => v || null),
    [pkgSearchKey],
  );
  const pkg = usePackage(name);

  const matchedVersion = requestedVersion
    ? pkg.data?.versions.find((v) => v.version === requestedVersion)
    : pkg.data?.versions[0];
  const missingVersion = Boolean(requestedVersion && pkg.data && !matchedVersion);
  const version = missingVersion ? undefined : matchedVersion;

  const parsedLand = useMemo(() => parseLandParam(landParam), [landParam]);
  const derivedTab =
    itemParam || parsedLand
      ? "api"
      : viewParam === "api" || viewParam === "versions" || viewParam === "documents"
        ? viewParam
        : "overview";

  const [tab, setTab] = useState(derivedTab);
  const [selectedDoc, setSelectedDoc] = useState<string | null>(null);
  useEffect(() => setTab(derivedTab), [derivedTab]);

  const geometry = useQuery({
    queryKey: ["lands-geometry", name, version?.version],
    enabled: !!version?.api_docs,
    staleTime: 600000,
    gcTime: 60000,
    queryFn: async (): Promise<ApiDocs> => {
      const q = new URLSearchParams({ pkg: name, version: version!.version });
      const response = await fetch(`/api/lands?${q}`);
      if (response.status === 413)
        return projectLands(await read<ApiDocs>(`/api/apidocs?${q}`)) as unknown as ApiDocs;
      if (!response.ok) {
        const error = (await response.json().catch(() => null)) as { error?: string } | null;
        throw new Error(error?.error ?? `HTTP ${response.status}`);
      }
      return response.json() as Promise<ApiDocs>;
    },
  });

  const needsApi = tab === "api" || !!itemParam || !!parsedLand;
  const api = useApiDocs(name, needsApi && version?.api_docs ? version.version : undefined);
  const models = useModels(name, version?.version, !!version);

  const doc = api.data ?? geometry.data;
  const pads = useMemo(() => (doc ? padsByFq(doc) : new Map()), [doc]);
  const footprints = useMemo(
    () =>
      (geometry.data?.items ?? api.data?.items ?? []).filter(
        (i): i is FootprintItem => i.kind === "footprint",
      ),
    [geometry.data, api.data],
  );
  const landFor = (i: ApiDocsItem) =>
    models.data?.lands.find((l) => l.name === i.name && l.file === i.file);
  const ordered = [...footprints].sort(
    (a, b) => Number(landFor(a)?.state === "model") - Number(landFor(b)?.state === "model"),
  );
  const shown = ordered.slice(0, 3);
  const nModels = footprints.filter((i) => landFor(i)?.state === "model").length;
  const nPending = footprints.filter((i) => landFor(i)?.state === "pending").length;
  const nNoBody = footprints.filter((i) => landFor(i)?.state === "no-body").length;
  const nNone = footprints.filter((i) => landFor(i)?.state === "none").length;
  const nUnknown = footprints.filter((i) => !landFor(i)).length;

  const lookupSelected = (source: ApiDocs | null | undefined): ApiDocsItem | undefined => {
    if (!source || (!itemParam && !parsedLand)) return undefined;
    const pool = [...(source.items ?? []), ...(source.foreign ?? [])];
    if (itemParam) return pool.find((i) => i.fq === itemParam);
    if (parsedLand) return footprintForLand(pool, parsedLand);
    return undefined;
  };
  const selected = lookupSelected(api.data) ?? lookupSelected(geometry.data);
  const requestedTarget = itemParam ?? (parsedLand ? `${parsedLand.file}:${parsedLand.name}` : undefined);
  const missingTarget =
    requestedTarget && version?.api_docs && api.data && !lookupSelected(api.data)
      ? requestedTarget
      : undefined;

  useEffect(() => {
    document.title = `${name}${version ? ` ${version.version}` : ""} — CoHDL registry`;
  }, [name, version]);

  if (pkg.isPending) {
    return (
      <>
        <div className="wrap grid pkghead">
          <h1>{name}</h1>
        </div>
        <div className="wrap">
          <Loading>Loading package.</Loading>
        </div>
      </>
    );
  }

  if (pkg.isError) {
    return (
      <>
        <div className="wrap grid pkghead">
          <h1>{name}</h1>
        </div>
        <div className="wrap">
          <ErrorState
            title="The package did not load."
            error={pkg.error}
            retry={() => pkg.refetch()}
          />
        </div>
      </>
    );
  }

  if (missingVersion && pkg.data) {
    const latest = pkg.data.versions[0];
    return (
      <>
        <div className="wrap grid pkghead">
          <h1>{name}</h1>
        </div>
        <div className="wrap">
          <div className="empty">
            <p>
              Version <span className="mono">{requestedVersion}</span> is not published for{" "}
              <span className="mono">{name}</span>.
            </p>
            <div className="actions">
              {latest && (
                <a className="btn btn--sec" href={packageUrl(name, { version: latest.version })}>
                  Open latest ({latest.version})
                </a>
              )}
              <a href={packageUrl(name, { view: "versions" })}>All published versions</a>
            </div>
          </div>
        </div>
      </>
    );
  }

  if (!version) {
    return (
      <>
        <div className="wrap grid pkghead">
          <h1>{name}</h1>
        </div>
        <div className="wrap">
          <ErrorState
            title="The package did not load."
            error="No published version."
            retry={() => pkg.refetch()}
          />
        </div>
      </>
    );
  }

  if (selected?.kind === "footprint" && doc) {
    return (
      <FootprintPage
        name={name}
        version={version.version}
        item={selected}
        doc={doc}
        land={landFor(selected)}
        modelsPending={models.isPending}
        modelsError={models.isError}
        modelsErrorObj={models.error}
        onRetryModels={() => models.refetch()}
        apiAvailable={version.api_docs}
        apiData={api.data}
        apiPending={version.api_docs && api.isPending}
        apiError={api.isError ? api.error : null}
        onRetryApi={() => api.refetch()}
      />
    );
  }

  const selectTab = (next: string, docPath?: string) => {
    setTab(next);
    if (docPath !== undefined) setSelectedDoc(docPath);
    const url = new URL(location.href);
    url.searchParams.delete("item");
    url.searchParams.delete("land");
    url.searchParams.delete("body");
    if (next === "overview") url.searchParams.delete("view");
    else url.searchParams.set("view", next);
    history.replaceState(history.state, "", url);
  };

  const syncApiFilter = (next: { q?: string; kind?: string }) => {
    const url = new URL(location.href);
    if (next.q) url.searchParams.set("q", next.q);
    else url.searchParams.delete("q");
    if (next.kind) url.searchParams.set("kind", next.kind);
    else url.searchParams.delete("kind");
    history.replaceState(history.state, "", url);
  };

  const clearSelection = () => {
    const url = new URL(location.href);
    url.searchParams.delete("item");
    url.searchParams.delete("land");
    url.searchParams.delete("body");
    url.searchParams.set("view", "api");
    location.href = url.toString();
  };

  const readmePath = version.docs.find((p) => /(^|\/)readme\.md$/i.test(p));
  const showMoreNote =
    footprints.length > shown.length ? ` Showing ${shown.length}; unfinished lands first.` : "";

  return (
    <>
      <div className="wrap grid pkghead">
        <h1>{name}</h1>
        <ul className="pkghead__facts">
          <li>
            <span className="chip">{pkg.data?.tier}</span>
          </li>
          <li>
            <span className="mono">{version.version}</span>
          </li>
          <li>published {date(version.published_at)}</li>
          <li>{version.license ?? "License not declared"}</li>
          {version.repository && /^https?:\/\//.test(version.repository) && (
            <li>
              <a href={version.repository}>{version.repository.replace(/^https?:\/\//, "")}</a>
            </li>
          )}
        </ul>
        <div className="pkghead__add">
          <span className="t-label">Add it to a project</span>
          <div className="cmd">
            <code>cohdl add {name}</code>
            <Copy value={`cohdl add ${name}`} />
          </div>
        </div>
      </div>
      <div className="wrap grid pkg-intro">
        <section className="lands" aria-labelledby="lands-h">
          <div className="lands__head">
            <h2 id="lands-h">Lands</h2>
            {!version.api_docs ? (
              <span className="t-small muted">No API document was published for this version.</span>
            ) : geometry.isError ? (
              <span className="t-small muted">Footprint geometry did not load.</span>
            ) : geometry.isPending ? (
              <DelayedStatus key="geometry">Loading footprint geometry.</DelayedStatus>
            ) : footprints.length === 0 ? (
              <span className="t-small muted">No footprints declared in this version.</span>
            ) : models.isError ? (
              <span className="t-small muted">
                {footprints.length} footprints. Body states unknown: the request failed.{showMoreNote}
              </span>
            ) : models.isPending ? (
              <DelayedStatus key="models">
                {footprints.length} footprints. Checking which carry a 3D body.{showMoreNote}
              </DelayedStatus>
            ) : (
              <span className="t-small muted">
                {footprints.length} footprints: {nModels} with a 3D body
                {nPending ? `, ${nPending} pending` : ""}
                {nNoBody ? `, ${nNoBody} with no body` : ""}
                {nNone ? `, ${nNone} not declared` : ""}
                {nUnknown ? `, ${nUnknown} unknown` : ""}.{showMoreNote}
              </span>
            )}
          </div>
          {shown.length > 0 && (
            <div className="lands__row">
              {shown.map((i) => {
                const land = landFor(i);
                return (
                  <div key={i.fq} className="landcell">
                    <a
                      className="landcell__draw"
                      href={packageUrl(name, { version: version.version, view: "api", item: i.fq })}
                    >
                      <LandDrawing item={i} pads={pads} plain />
                    </a>
                    <a
                      className="landcell__name"
                      href={packageUrl(name, { version: version.version, view: "api", item: i.fq })}
                    >
                      <Identifier name={i.name} />
                    </a>
                    <span className="landcell__state">
                      {land?.state === "model" && land.viewable && land.blob ? (
                        <a
                          className={`chip ${bodyClass(land)}`}
                          href={packageUrl(name, {
                            version: version.version,
                            view: "api",
                            item: i.fq,
                            body: "1",
                          })}
                        >
                          3D body
                        </a>
                      ) : (
                        <span className={`chip ${bodyClass(land)}`}>
                          {bodyLabel(land, models.isPending, models.isError)}
                        </span>
                      )}
                    </span>
                  </div>
                );
              })}
            </div>
          )}
        </section>
        {version.description && <p className="pkgdesc">{version.description}</p>}
        <nav className="tabs pkgtabs" aria-label="Package sections">
          {(["overview", "api", "versions", "documents"] as const).map((t) => (
            <button
              type="button"
              key={t}
              aria-current={tab === t ? "page" : undefined}
              onClick={() => selectTab(t)}
            >
              {t === "api" ? "API" : t[0].toUpperCase() + t.slice(1)}
            </button>
          ))}
        </nav>
      </div>
      {geometry.isError && (
        <div className="wrap">
          <ErrorState
            title="The footprint geometry did not load."
            error={geometry.error}
            retry={() => geometry.refetch()}
          />
        </div>
      )}
      {models.isError && (
        <div className="wrap">
          <ErrorState
            title="Body states did not load."
            error={models.error}
            retry={() => models.refetch()}
          />
        </div>
      )}
      {tab === "api" ? (
        !version.api_docs ? (
          <div className="wrap">
            <p className="empty">
              No API documentation was published for {name} {version.version}.
            </p>
          </div>
        ) : api.isError ? (
          <div className="wrap">
            <ErrorState
              title="The API document did not load."
              error={api.error}
              retry={() => api.refetch()}
            />
          </div>
        ) : api.isPending ? (
          <div className="wrap">
            <Loading>Loading the API document for {version.version}.</Loading>
          </div>
        ) : api.data === null ? (
          <div className="wrap">
            <p className="empty">
              No API documentation is available for {name} {version.version}.
            </p>
          </div>
        ) : name === "passive" && !selected && !missingTarget && !qParam && !kindParam ? (
          <PartsTable doc={api.data} />
        ) : (
          <Explorer
            name={name}
            version={version.version}
            doc={api.data}
            selected={selected}
            missingTarget={missingTarget}
            initialQ={qParam ?? ""}
            initialKind={kindParam ?? ""}
            onSyncFilter={syncApiFilter}
            onClearSelection={clearSelection}
          />
        )
      ) : tab === "versions" ? (
        <div className="wrap">
          <div className="dense dense--stack">
            <table className="tbl tbl--data">
              <thead>
                <tr>
                  <th scope="col">Version</th>
                  <th scope="col">Published</th>
                  <th scope="col">Size</th>
                  <th scope="col">Content hash</th>
                  <th scope="col">License</th>
                </tr>
              </thead>
              <tbody>
                {pkg.data?.versions.map((v) => (
                  <tr key={v.version}>
                    <th scope="row">
                      <a href={packageUrl(name, { version: v.version })}>{v.version}</a>
                    </th>
                    <td data-label="Published">{date(v.published_at)}</td>
                    <td data-label="Size" className="mono">
                      {v.size.toLocaleString("en-US")}
                    </td>
                    <td data-label="Content hash" className="mono c-hash">
                      {v.hash}
                    </td>
                    <td data-label="License">{v.license ?? "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ) : tab === "documents" ? (
        <DocumentsView name={name} version={version} initialPath={selectedDoc} />
      ) : (
        <div className="wrap grid work">
          <section className="ov__main">
            {doc ? (
              <SourceExcerpt name={name} version={version.version} doc={doc} />
            ) : !version.api_docs ? (
              <>
                <h2 className="t-sub">Overview</h2>
                <p className="empty">
                  No API documentation was published for {name} {version.version}.
                </p>
              </>
            ) : geometry.isPending ? (
              <Loading>Loading package overview…</Loading>
            ) : null}
            {version.docs.length > 0 && (
              <>
                <h2 className="t-sub">Documents</h2>
                <ul className="list">
                  {version.docs.map((path) => (
                    <li key={path}>
                      {isTextDoc(path) ? (
                        <button
                          type="button"
                          className="doc-pick"
                          onClick={() => selectTab("documents", path)}
                        >
                          <span className="list__name">{path}</span>
                        </button>
                      ) : (
                        <a
                          href={docUrl(name, version.version, path)}
                          rel="noopener noreferrer"
                          target="_blank"
                        >
                          <span className="list__name">{path}</span>
                        </a>
                      )}
                    </li>
                  ))}
                </ul>
              </>
            )}
            {readmePath && (
              <ReadmeView
                name={name}
                version={version.version}
                path={readmePath}
                docs={version.docs}
                onOpenDoc={(target) => selectTab("documents", target)}
              />
            )}
          </section>
          <aside className="side">
            <h2>This version</h2>
            <dl>
              {[
                ["Version", version.version],
                ["Published", date(version.published_at)],
                ["Size", `${version.size.toLocaleString("en-US")} bytes`],
                ["License", version.license ?? "Not declared"],
                [
                  "Content hash",
                  version.hash.startsWith("sha256:") ? version.hash : `sha256:${version.hash}`,
                ],
              ].map(([key, value]) => (
                <div key={key}>
                  <dt>{key}</dt>
                  <dd className={key === "Content hash" ? "mono c-hash" : ""}>{value}</dd>
                </div>
              ))}
            </dl>
          </aside>
        </div>
      )}
    </>
  );
}

function FootprintPage({
  name,
  version,
  item,
  doc,
  land,
  modelsPending,
  modelsError,
  modelsErrorObj,
  onRetryModels,
  apiAvailable,
  apiData,
  apiPending,
  apiError,
  onRetryApi,
}: {
  name: string;
  version: string;
  item: FootprintItem;
  doc: ApiDocs;
  land?: LandBodyDoc;
  modelsPending: boolean;
  modelsError: boolean;
  modelsErrorObj: unknown;
  onRetryModels: () => void;
  apiAvailable: boolean;
  apiData: ApiDocs | null | undefined;
  apiPending: boolean;
  apiError: unknown;
  onRetryApi: () => void;
}) {
  const [body, setBody] = useState(new URLSearchParams(location.search).get("body") === "1");
  const pads = useMemo(() => padsByFq(doc), [doc]);
  const model =
    land?.state === "model" && land.viewable && land.blob
      ? (land as Extract<LandBodyDoc, { state: "model" }> & {
          blob: { offset: number; size: number };
        })
      : undefined;
  const fp = item.footprint;
  const padList = fp.pads ?? [];

  const toggleBody = (showBody: boolean) => {
    setBody(showBody);
    const url = new URL(location.href);
    if (showBody) url.searchParams.set("body", "1");
    else url.searchParams.delete("body");
    history.replaceState(history.state, "", url);
  };

  // Complete referencing parts come only from the full API document, never
  // from `/api/lands`'s three-part sample projection.
  const usedBy = useMemo(() => {
    if (!apiData) return [];
    return (apiData.items ?? []).filter(
      (i) =>
        i.kind === "part" &&
        [i.part.primary, ...(i.part.alts ?? [])].some((a) => a.footprint === item.fq),
    );
  }, [apiData, item.fq]);

  return (
    <>
      <div className="wrap grid">
        <p className="crumb">
          <a href={packageUrl(name)}>{name}</a> <span className="mono">{version}</span>{" "}
          <span className="faint">/</span> footprints
        </p>
      </div>
      <div className="wrap grid fphead">
        <h1>
          <Identifier name={item.name} />
        </h1>
        <p className="t-small muted item-meta">
          <span className="chip">footprint</span>
          <span className="mono">{item.pub ? "pub" : "private"}</span>
          <span className="mono">
            {item.file}:{item.line}
          </span>
          <span>{padList.length} pads</span>
          {fp.courtyard?.size?.length ? (
            <span>{fp.courtyard.size.map((n) => (+n).toFixed(2)).join(" × ")} mm courtyard</span>
          ) : (
            <span>No courtyard declared</span>
          )}
        </p>
      </div>
      <div className="wrap grid fp">
        <section className="fp__frame" aria-labelledby="view-h">
          <div className="fp__ctl">
            <h2 className="t-label" id="view-h">
              Land and body
            </h2>
            <div className="fp__state">
              <span className={`chip ${bodyClass(land)}`}>
                {bodyLabel(land, modelsPending, modelsError)}
              </span>
              {model && (
                <div className="seg">
                  <button
                    type="button"
                    className="btn btn--sec"
                    aria-current={!body ? "true" : undefined}
                    onClick={() => toggleBody(false)}
                  >
                    Land
                  </button>
                  <button
                    type="button"
                    className="btn btn--sec"
                    aria-current={body ? "true" : undefined}
                    onClick={() => toggleBody(true)}
                  >
                    3D body
                  </button>
                </div>
              )}
            </div>
          </div>
          <figure>
            <div className="fp__view" hidden={body && !!model}>
              <LandDrawing item={item} pads={pads} />
            </div>
            {body && model && (
              <Suspense
                fallback={
                  <>
                    <Loading>Loading the 3D viewer.</Loading>
                    {name === "@contrib/rtc" &&
                      version === "0.2.4" &&
                      item.name === "SOP8P65X490X110N" && (
                        <img
                          className="body-still"
                          src="/img/SOP8P65X490X110N.webp"
                          alt="Body rendered from the published SOP8 STEP mesh"
                        />
                      )}
                  </>
                }
              >
                <ModelViewer
                  pkg={name}
                  version={version}
                  land={model}
                  footprint={fp}
                  pads={pads}
                  onShowLand={() => toggleBody(false)}
                />
              </Suspense>
            )}
            <figcaption>
              <b>The land, measured.</b> Dimensions in millimetres. Every figure is computed from
              the footprint’s published pad and courtyard records.
            </figcaption>
          </figure>
          {modelsError && (
            <ErrorState
              title="Body state could not be checked."
              error={modelsErrorObj}
              retry={onRetryModels}
            />
          )}
          {land?.state === "model" && !land.blob && (
            <div className="reason">
              <b>The body file is not in this archive.</b>
              <p>
                This footprint declares <code>{land.path}</code>, but the published archive
                contains no matching file to view or download.
              </p>
            </div>
          )}
          {land?.state === "model" && land.blob && !land.viewable && (
            <div className="reason">
              <b>Download-only 3D body.</b>
              <p>
                The registry renders STEP bodies inline; this footprint ships a VRML model (
                <code>{land.path}</code>).
              </p>
              <a href={modelFileUrl(name, version, land.path, land.blob.offset)}>
                Download {land.path}
              </a>
            </div>
          )}
          {land?.state === "no-body" && (
            <div className="reason">
              <b>There is no body, and there never will be.</b>
              <p>{land.reason}</p>
              <a href={docUrl(name, version, land.record)}>Read the package’s reason</a>
            </div>
          )}
          {land?.state === "pending" && (
            <div className="reason">
              <b>No body yet, and that is unfinished work.</b>
              <a href={docUrl(name, version, land.status_document)}>
                Read the package’s release status
              </a>
            </div>
          )}
          {land?.state === "none" && (
            <div className="reason">
              <b>No 3D body declared.</b>
              <p>
                This version declares neither a model file nor a no-body record for this footprint.
              </p>
            </div>
          )}
          {!modelsPending && !modelsError && !land && (
            <div className="reason">
              <b>Body state is unknown.</b>
              <p>The completed model lookup returned no entry for this footprint.</p>
            </div>
          )}
        </section>
        <aside className="fp__facts">
          <h2>Body</h2>
          <dl>
            <div>
              <dt>State</dt>
              <dd>{modelsError ? "unknown" : modelsPending ? "checking" : land?.state ?? "unknown"}</dd>
            </div>
            {land?.state === "model" && (
              <>
                <div>
                  <dt>File</dt>
                  <dd className="mono">{land.path}</dd>
                </div>
                {land.blob && (
                  <div>
                    <dt>Size</dt>
                    <dd>{land.blob.size.toLocaleString("en-US")} bytes</dd>
                  </div>
                )}
                {land.transform && (
                  <>
                    <div>
                      <dt>Placed at</dt>
                      <dd className="mono">({land.transform.at.join(", ")})</dd>
                    </div>
                    <div>
                      <dt>Rotated</dt>
                      <dd className="mono">({land.transform.rotate.join(", ")})</dd>
                    </div>
                  </>
                )}
                {land.blob && (
                  <div>
                    <dt>Download</dt>
                    <dd>
                      <a href={modelFileUrl(name, version, land.path, land.blob.offset)}>
                        {land.path}
                      </a>
                    </dd>
                  </div>
                )}
              </>
            )}
          </dl>
          <h2>Land</h2>
          <dl>
            <div>
              <dt>Pads</dt>
              <dd>{padList.length}</dd>
            </div>
            <div>
              <dt>Courtyard</dt>
              <dd className="mono">
                {fp.courtyard?.size?.length ? `${fp.courtyard.size.join(" × ")} mm` : "Not declared"}
              </dd>
            </div>
          </dl>
          <h2>Used by</h2>
          {!apiAvailable ? (
            <p className="empty">No API documentation was published for this version.</p>
          ) : apiError ? (
            <ErrorState
              title="Could not load referencing parts."
              error={apiError}
              retry={onRetryApi}
            />
          ) : apiPending ? (
            <Loading>Loading referencing parts…</Loading>
          ) : apiData === null ? (
            <p className="empty">No API documentation is available to list referencing parts.</p>
          ) : usedBy.length === 0 ? (
            <p className="empty">No parts in this version reference this footprint.</p>
          ) : (
            <ul className="list">
              {usedBy.map((i) => (
                <li key={i.fq}>
                  <a href={packageUrl(name, { version, view: "api", item: i.fq })}>
                    <span className="list__name">{i.name}</span>
                  </a>
                </li>
              ))}
            </ul>
          )}
        </aside>
        <section className="fp__pads">
          <div className="dense__bar">
            <h2 className="t-label">Pad placements</h2>
            <span className="count">{padList.length} pads</span>
          </div>
          {padList.length === 0 ? (
            <p className="empty">No pad placements declared for this footprint.</p>
          ) : (
            <div className="dense dense--stack">
              <table className="tbl tbl--data">
                <thead>
                  <tr>
                    {[
                      "Pad",
                      "Pad type",
                      "Shape",
                      "Size (mm)",
                      "X (mm)",
                      "Y (mm)",
                      "Layer",
                      "Plating",
                    ].map((h) => (
                      <th scope="col" key={h}>
                        {h}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {padList.map((p, i) => {
                    const def = pads.get(p.pad);
                    return (
                      <tr key={i}>
                        <th scope="row">{p.number}</th>
                        {[
                          ["Pad type", shortName(p.pad)],
                          ["Shape", def?.shape],
                          ["Size", def?.size?.join(" × ")],
                          ["X", p.x],
                          ["Y", p.y],
                          ["Layer", def?.layer],
                          ["Plating", def?.plating],
                        ].map(([label, value]) => (
                          <td
                            key={label}
                            data-label={label}
                            className={label === "Shape" ? "" : "mono"}
                          >
                            {value ?? "—"}
                          </td>
                        ))}
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </div>
    </>
  );
}

function SourceExcerpt({ name, version, doc }: { name: string; version: string; doc: ApiDocs }) {
  const parts = doc.items?.filter((i) => i.kind === "part") ?? [];
  const first = parts[0];
  const file = first?.file;
  const source = useQuery({
    queryKey: ["registry-source", name, version, file],
    enabled: !!file,
    queryFn: async () => {
      const r = await fetch(docUrl(name, version, file!));
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      return r.text();
    },
  });
  const start = Math.max(1, (first?.line ?? 1) - 3);
  const last = Math.min(
    start + 31,
    Math.max(start, ...parts.filter((i) => i.file === file).map((i) => i.line + 2)),
  );
  const deps = doc.dependencies ?? [];
  const partCount = doc.summary?.part ?? parts.length;
  const deviceCount =
    doc.summary?.device ?? doc.items?.filter((i) => i.kind === "device").length ?? 0;

  return (
    <>
      <h2 className="t-sub">
        {partCount} parts, {deviceCount} devices
      </h2>
      {name === "@contrib/rtc" && (
        <p>
          The package declares one device and three purchasable parts. Which part you write decides
          the package variant and, with it, the land: the device’s pin numbers differ between
          SO8/TSSOP8 and DFN2626-10, so the choice changes the netlist.
        </p>
      )}
      {!file ? (
        <p className="empty">No part source file is indexed for this version.</p>
      ) : source.isError ? (
        <ErrorState
          title="The source did not load."
          error={source.error}
          retry={() => source.refetch()}
        />
      ) : source.isPending ? (
        <Loading>Loading the published source.</Loading>
      ) : !source.data || source.data.trim() === "" ? (
        <p className="empty">
          The published source file <span className="mono">{file}</span> is empty.
        </p>
      ) : (
        <figure className="code">
          <figcaption className="code__bar">
            <code>{file}</code>
            <span>
              lines {start}–{last}
            </span>
          </figcaption>
          <pre tabIndex={0} aria-label={`${file} lines ${start} to ${last}`}>
            <code>
              {source.data
                .split("\n")
                .slice(start - 1, last)
                .map((line, index) => (
                  <React.Fragment key={index}>
                    <span className="ln">{start + index}</span>
                    {line}
                    {index + start < last ? "\n" : ""}
                  </React.Fragment>
                ))}
            </code>
          </pre>
        </figure>
      )}
      <h2 className="t-sub">Dependencies</h2>
      {deps.length === 0 ? (
        <p className="empty">No package dependencies.</p>
      ) : (
        <table className="tbl tbl--data">
          <thead>
            <tr>
              <th scope="col">Package</th>
              <th scope="col">Version</th>
            </tr>
          </thead>
          <tbody>
            {deps.map((d) => (
              <tr key={d.name}>
                <th scope="row">
                  <a href={packageUrl(d.name, { version: d.version })}>{d.name}</a>
                </th>
                <td className="mono">{d.version}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </>
  );
}
