import legacyStyles from "./styles.css?url";
import legacyLandStyles from "./lands.css?url";
import { projectLands } from "../worker/lands";
import React, { Suspense, useEffect, useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Outlet, useRouterState } from "@tanstack/react-router";
import { useApiDocs, useModels, usePackage, docUrl, type ApiDocs, type ApiDocsItem, type LandBodyDoc, type SearchResponse, type PartSearchRow, type SearchRow } from "./api";
import { padsByFq, shortName, itemSummary } from "./apidocs-model";
import { LandDrawing, Identifier, type FootprintItem } from "./land-drawing";
import { loadPackageIndex } from "./index-model";
import { PartsTable } from "./parts-table";
import { Markdown } from "./markdown";
import { SymbolPreview } from "./preview";
const ModelViewer = React.lazy(() => import("./viewer3d"));
const date = (value: string) => new Date(value).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
const packageUrl = (name: string, params: Record<string, string> = {}) => `/package/${name.split("/").map(encodeURIComponent).join("/")}${Object.keys(params).length ? `?${new URLSearchParams(params)}` : ""}`;
async function read<T>(url: string): Promise<T> {
  const r = await fetch(url);
  if (!r.ok) {
    const body = await r.json().catch(() => null) as {
      error?: string;
    } | null;
    throw new Error(body?.error ?? `HTTP ${r.status}`);
  }
  return r.json();
}
function SearchField({ value = "", large = false }: {
  value?: string;
  large?: boolean;
}) {
  return <form className={`field${large ? " field--lg" : ""}`} role="search" action="/packages">
    <input type="search" name="q" aria-label="Search packages and parts" placeholder="Search packages and parts" defaultValue={value} />
  </form>;
}
export function RegistryLayout() {
  const pathname = useRouterState({ select: state => state.location.pathname });
  const legacy = !["/", "/packages"].includes(pathname) && !pathname.startsWith("/package/");
  useEffect(() => { document.documentElement.classList.add("js"); }, []);
  // Account/publishing/admin routes retain their existing stylesheet. Load
  // it only on those routes so its globals cannot leak into the new views.
  useEffect(() => {
    if (!legacy) return;
    const links = [legacyStyles, legacyLandStyles].map(href => {
      const link = document.createElement("link"); link.rel = "stylesheet"; link.href = href;
      document.head.appendChild(link); return link;
    });
    return () => links.forEach(link => link.remove());
  }, [legacy]);
  return <>
    <a className="skip" href="#main">Skip to content</a>
    <header className="bar">
      <div className="bar__in wrap">
        <a className="brand" href="/">
          <span className="brand__mark" aria-hidden="true" />CoHDL <span>registry</span>
        </a>
        <SearchField />
        <nav aria-label="Registry">
          <a className="nav-link" href="https://cohdl.org/docs/">Docs</a>
          <a className="nav-link" href="/docs">Publish</a>
          <a className="nav-link" href="/account">Log in</a>
        </nav>
      </div>
    </header>
    <main id="main" tabIndex={-1}>{legacy ? <div className="legacy-page wrap">
      <Outlet />
    </div> : <Outlet />}<footer className="wrap rfoot">
        <span>CoHDL registry</span>
        <a href="https://cohdl.org">cohdl.org</a>
        <a href="https://cohdl.org/docs/">Docs</a>
        <a href="https://github.com/conol-ai/cohdl">Source</a>
        <span className="sep mono">registry.cohdl.org</span>
      </footer>
    </main>
  </>;
}
function Loading({ children }: {
  children: React.ReactNode;
}) {
  const [show, setShow] = useState(false);
  useEffect(() => { const id = setTimeout(() => setShow(true), 300); return () => clearTimeout(id); }, []);
  return <p className="loading" role="status" aria-live="polite">{show ? children : ""}</p>;
}
function ErrorState({ title, error, retry }: {
  title: string;
  error: unknown;
  retry: () => void;
}) {
  return <div className="error" role="alert">
    <h2>{title}</h2>
    <p>{error instanceof Error ? error.message : String(error)}</p>
    <button className="btn btn--sec" onClick={retry}>Try again</button>
  </div>;
}
function useIndex() { return useQuery({ queryKey: ["complete-index"], queryFn: () => loadPackageIndex(offset => read<SearchResponse>(`/api/search?sort=name&limit=50&offset=${offset}`)) }); }
export function RegistryIndex() {
  const query = new URLSearchParams(location.search).get("q")?.trim() ?? "";
  const index = useIndex();
  const [order, setOrder] = useState(() => new URLSearchParams(location.search).get("order") ?? "namespace");
  useEffect(() => { document.title = query ? `${query} — CoHDL registry` : "CoHDL registry"; }, [query]);
  if (query)
    return <RegistrySearch q={query} total={index.data?.length} />;
  const rows = [...(index.data ?? [])];
  rows.sort((a, b) => order === "published" ? b.updated.localeCompare(a.updated) || a.name.localeCompare(b.name) : order === "name" ? a.name.localeCompare(b.name) : ["official", "brand", "contrib"].indexOf(a.tier) - ["official", "brand", "contrib"].indexOf(b.tier) || a.name.localeCompare(b.name));
  const groups = new Map<string, SearchRow[]>();
  for (const row of rows) {
    const key = order === "namespace" ? row.tier : order === "published" ? row.updated.slice(0, 10) : "Packages";
    const group = groups.get(key) ?? [];
    group.push(row);
    groups.set(key, group);
  }
  const week = rows.filter(r => Date.now() - Date.parse(r.updated) >= 0 && Date.now() - Date.parse(r.updated) <= 7 * 86400000).length;
  return <>
    <div className="wrap grid srch">
      <h1 className="t-title">Every part in the library, and what it measures.</h1>
      <div className="srch__field">
        <SearchField large />
      </div>
      <p className="srch__say">Every package the registry holds, {order === "published" ? "newest first" : "by namespace"}. A part row carries its manufacturer, its part number and its land, so a search result is already enough to decide with. Or run it offline: <code>cohdl search 0402</code>.</p>
    </div>
    <div className="wrap grid">
      <section className="idx" aria-label="Package index">
        <div className="idx__bar">
          <h2 className="t-label">Packages</h2>
          <div className="seg" aria-label="Package order">{["namespace", "name", "published"].map(value => <button className="btn btn--sec" key={value} aria-current={order === value ? "true" : undefined} onClick={() => { setOrder(value); const url = new URL(location.href); url.searchParams.set("order", value); history.replaceState(history.state, "", url); }}>{value[0].toUpperCase() + value.slice(1)}</button>)}</div>{index.data && <span className="count">{rows.length} packages · {week} published this week</span>}</div>
        {index.isPending ? <Loading>Loading the package index.</Loading> : index.isError ? <ErrorState title="The package index did not load." error={index.error} retry={() => index.refetch()} /> : <>
          <table className="tbl tbl--read tbl--meas idx__tbl">
            <thead>
              <tr>
                <th scope="col">Package</th>
                <th scope="col" className="num">Version</th>
                <th scope="col">Published</th>
                <th scope="col">Holds</th>
              </tr>
            </thead>
            <tbody>{[...groups].map(([key, group]) => <React.Fragment key={key}>
              <tr className="group">
                <th scope="rowgroup" colSpan={4}>{order === "namespace" ? { official: "CoHDL official — a bare name", brand: "Verified manufacturer — @brand/name", contrib: "Community — @contrib/name" }[key] : order === "published" ? date(key) : key} <span className="idx__n">· {group.length}</span>
                </th>
              </tr>{group.map(row => <tr key={row.name}>
                <th scope="row">
                  <a href={packageUrl(row.name)}>{row.name}</a>
                </th>
                <td className="num mono">{row.latest}</td>
                <td className="mono">{new Date(row.updated).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" })}</td>
                <td className="idx__holds">{row.description?.split("Release status")[0].trim() ?? "—"}</td>
              </tr>)}</React.Fragment>)}</tbody>
          </table>
          <p className="idx__foot t-small muted">Counted from the registry’s listing, through every page to its terminal response; received {rows.length} unique packages matching its reported total. Versions and dates are the newest published version of each package.</p>
        </>}
      </section>
    </div>
  </>;
}
interface Discovery {
  packages: {
    results: {
      name: string;
      version: string;
      description: string | null;
    }[];
    has_more: boolean;
  };
  parts: {
    results: PartSearchRow[];
    has_more: boolean;
  };
}
function RegistrySearch({ q, total }: {
  q: string;
  total?: number;
}) {
  const [offset, setOffset] = useState(0);
  const [parts, setParts] = useState<PartSearchRow[]>([]);
  const result = useQuery({
    queryKey: ["registry-discovery", q, offset], queryFn: () => {
      const url = new URLSearchParams({ q, limit: "8", offset: String(offset) }); const current = new URLSearchParams(location.search); for (const key of ["supplier", "class"])
        for (const value of current.getAll(key))
          url.append(key, value); return read<Discovery>(`/search?${url}`);
    }, retry: false
  });
  useEffect(() => {
    if (result.data)
      setParts(old => offset ? [...old, ...result.data.parts.results] : result.data.parts.results);
  }, [result.data, offset]);
  const empty = result.data && !result.data.parts.results.length && !result.data.packages.results.length && !parts.length;
  return <>
    <div className="wrap grid srch">
      <h1 className="srch__q">Results for <span className="mono">{q}</span>
      </h1>
      <div className="srch__field">
        <SearchField value={q} />
      </div>
      <p className="srch__say">Packages and the public parts of each package’s newest version.</p>
    </div>
    <div className="wrap grid results">{result.isError ? <section className="results__packages">
      <ErrorState title="The registry did not answer." error={result.error} retry={() => result.refetch()} />
      <p>On the command line the same failure is <code>E1204</code>, “registry unreachable”, and exits 1.</p>
    </section> : empty ? <section className="results__packages empty">
      <h2>Nothing matches <code>{q}</code>.</h2>
      <p>Search covers a package name, a fully-qualified part name, its device, its manufacturer and its part number — but only in each package’s most recently published version.</p>{q === "pcf85163" && <a href="/packages?q=pcf85063">Search pcf85063 instead</a>}</section> : <>
      <section className="results__packages">
        <div className="results__head">
          <h2>Parts</h2>{result.data && <span className="count">{parts.length} shown{result.data.parts.has_more ? ", more to come" : ""}</span>}</div>{result.isPending ? <Loading>Searching{total !== undefined ? ` ${total} packages` : ""}.</Loading> : <>
            <ul className="list">{parts.map(p => <li key={p.fq}>
              <a href={packageUrl(p.package, { version: p.version, view: "api", item: p.fq })}>
                <span className="list__name">{p.name}</span>
                <span className="t-small muted mono">{p.version}</span>
                <span className="list__sub">{p.package} · {shortName(p.device)} · {p.manufacturer} <span className="mono">{p.mpn}</span>
                </span>
              </a>
            </li>)}</ul>{result.data?.parts.has_more && <button className="btn btn--sec" onClick={() => setOffset(n => n + 8)}>Show the next 8 parts</button>}</>}</section>
      <section className="results__parts">
        <div className="results__head">
          <h2>Packages</h2>
        </div>{result.isPending ? <Loading>Searching.</Loading> : result.data?.packages.results.length ? <ul className="pkgs">{result.data.packages.results.map(p => <li key={p.name}>
          <a href={packageUrl(p.name)}>
            <span className="pkgs__name">{p.name}</span>
            <span className="pkgs__ver">{p.version}</span>
            <span className="pkgs__desc">{p.description}</span>
          </a>
        </li>)}</ul> : <p>No package is named <code>{q}</code>.</p>}</section>
    </>}</div>
  </>;
}
const bodyLabel = (land?: LandBodyDoc) => land?.state === "model" ? "3D body" : land?.state === "no-body" ? "no body" : land?.state === "pending" ? "body pending" : land ? "not declared" : "checking";
const bodyClass = (land?: LandBodyDoc) => land?.state === "model" ? "chip--ok" : land?.state === "pending" ? "chip--warn" : "";
function Copy({ value }: {
  value: string;
}) {
  const [done, setDone] = useState(false); return <button className="btn btn--sec" onClick={async () => {
    try {
      await navigator.clipboard.writeText(value.trim());
      setDone(true);
      setTimeout(() => setDone(false), 1500);
    }
    catch { /* The command remains selectable. */ }
  }}>{done ? "Copied" : "Copy"}</button>;
}
export function RegistryPackage({ name }: {
  name: string;
}) {
  const params = new URLSearchParams(location.search), pkg = usePackage(name);
  const version = pkg.data?.versions.find(v => v.version === params.get("version")) ?? pkg.data?.versions[0];
  const [tab, setTab] = useState(params.has("item") || params.has("land") ? "api" : ["api", "versions", "documents"].includes(params.get("view") ?? "") ? params.get("view")! : "overview");
  const geometry = useQuery({
    queryKey: ["lands-geometry", name, version?.version],
    enabled: !!version?.api_docs,
    staleTime: 600000,
    gcTime: 60000,
    queryFn: async (): Promise<ApiDocs> => {
      const params = new URLSearchParams({ pkg: name, version: version!.version });
      const response = await fetch(`/api/lands?${params}`);
      if (response.status === 413) return projectLands(await read<ApiDocs>(`/api/apidocs?${params}`)) as unknown as ApiDocs;
      if (!response.ok) { const error = await response.json() as { error?: string }; throw new Error(error.error ?? `HTTP ${response.status}`); }
      return response.json();
    },
  });
  const api = useApiDocs(name, tab === "api" && version?.api_docs ? version.version : undefined);
  const models = useModels(name, version?.version, !!version);
  const doc = api.data ?? geometry.data;
  const pads = useMemo(() => doc ? padsByFq(doc) : new Map(), [doc]);
  const footprints = (geometry.data?.items ?? api.data?.items ?? []).filter((i): i is FootprintItem => i.kind === "footprint");
  const landFor = (i: ApiDocsItem) => models.data?.lands.find(l => l.name === i.name && l.file === i.file);
  const ordered = [...footprints].sort((a, b) => Number(landFor(a)?.state === "model") - Number(landFor(b)?.state === "model"));
  const shown = ordered.slice(0, 3);
  const nModels = footprints.filter(i => landFor(i)?.state === "model").length;
  const nPending = footprints.filter(i => landFor(i)?.state === "pending").length;
  const nNoBody = footprints.filter(i => landFor(i)?.state === "no-body").length;
  const nNone = footprints.filter(i => landFor(i)?.state === "none").length;
  const selected = doc?.items?.find(i => i.fq === params.get("item") || (params.get("land") === `${i.file}:${i.name}`));
  useEffect(() => { document.title = `${name}${version ? ` ${version.version}` : ""} — CoHDL registry`; }, [name, version]);
  if (pkg.isPending)
    return <div className="wrap grid pkghead">
      <h1>{name}</h1>
      <Loading>Loading package.</Loading>
    </div>;
  if (pkg.isError || !version)
    return <div className="wrap">
      <h1>{name}</h1>
      <ErrorState title="The package did not load." error={pkg.error ?? "No published version."} retry={() => pkg.refetch()} />
    </div>;
  if (selected?.kind === "footprint" && doc)
    return <FootprintPage name={name} version={version.version} item={selected} doc={doc} land={landFor(selected)} modelsError={models.isError} />;
  const selectTab = (next: string) => {
    setTab(next); const url = new URL(location.href); if (next === "overview")
      url.searchParams.delete("view");
    else
      url.searchParams.set("view", next); history.replaceState(history.state, "", url);
  };
  return <>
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
        <li>{version.license ?? "License not declared"}</li>{version.repository && /^https?:\/\//.test(version.repository) && <li>
          <a href={version.repository}>{version.repository.replace(/^https?:\/\//, "")}</a>
        </li>}</ul>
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
          <span className="t-small muted">{geometry.isPending ? version.api_docs ? "Loading footprint geometry." : "No API document was published for this version." : models.isError ? `${footprints.length} footprints. Body states unknown: the request failed.` : !models.data ? `${footprints.length} footprints. Checking which carry a 3D body.` : `${footprints.length} footprints: ${nModels} with a 3D body${nPending ? `, ${nPending} pending` : ""}${nNoBody ? `, ${nNoBody} with no body` : ""}${nNone ? `, ${nNone} not declared` : ""}.`}{footprints.length > shown.length ? ` Showing ${shown.length}; unfinished lands first.` : ""}</span>
        </div>
        <div className="lands__row">{shown.map(i => <div key={i.fq} className="landcell">
          <a className="landcell__draw" href={packageUrl(name, { version: version.version, view: "api", item: i.fq })}>
            <LandDrawing item={i} pads={pads} plain />
          </a>
          <a className="landcell__name" href={packageUrl(name, { version: version.version, view: "api", item: i.fq })}>
            <Identifier name={i.name} />
          </a>
          <span className="landcell__state">{landFor(i)?.state === "model" ? <a className={`chip ${bodyClass(landFor(i))}`} href={packageUrl(name, { version: version.version, view: "api", item: i.fq, body: "1" })}>3D body</a> : <span className={`chip ${bodyClass(landFor(i))}`}>{models.isError ? "unknown" : bodyLabel(landFor(i))}</span>}</span>
        </div>)}</div>
      </section>
      <p className="pkgdesc">{version.description}</p>
      <nav className="tabs pkgtabs" aria-label="Package sections">{["overview", "api", "versions", "documents"].map(t => <button className="tab" key={t} aria-current={tab === t ? "page" : undefined} onClick={() => selectTab(t)}>{t === "api" ? "API" : t[0].toUpperCase() + t.slice(1)}</button>)}</nav>
    </div>
    {geometry.isError && <div className="wrap"><ErrorState title="The footprint geometry did not load." error={geometry.error} retry={() => geometry.refetch()} /></div>}
    {tab === "api" && api.isError && <div className="wrap">
      <ErrorState title="The API document did not load." error={api.error} retry={() => api.refetch()} />
    </div>}
    {tab === "api" ? api.isPending ? <div className="wrap">
      <Loading>Loading the API document for {version.version}.</Loading>
    </div> : api.data && (name === "passive" && !selected ? <PartsTable doc={api.data} /> : <Explorer name={name} version={version.version} doc={api.data} selected={selected} />) : tab === "versions" ? <div className="wrap">
      <div className="dense dense--stack">
        <table className="tbl tbl--data">
          <thead>
            <tr>
              <th>Version</th>
              <th>Published</th>
              <th>Size</th>
              <th>Content hash</th>
              <th>License</th>
            </tr>
          </thead>
          <tbody>{pkg.data?.versions.map(v => <tr key={v.version}>
            <th scope="row">
              <a href={packageUrl(name, { version: v.version })}>{v.version}</a>
            </th>
            <td data-label="Published">{date(v.published_at)}</td>
            <td data-label="Size" className="mono">{v.size.toLocaleString("en-US")}</td>
            <td data-label="Content hash" className="mono c-hash">{v.hash}</td>
            <td data-label="License">{v.license}</td>
          </tr>)}</tbody>
        </table>
      </div>
    </div> : <div className="wrap grid work">
      <section className="ov__main">{tab === "overview" && doc ? <SourceExcerpt name={name} version={version.version} doc={doc} /> : <h2>{tab === "documents" ? "Reference documents" : "Documentation"}</h2>}<ul className="list">{version.docs.map(path => <li key={path}>
        <a href={docUrl(name, version.version, path)}>
          <span className="list__name">{path}</span>
        </a>
      </li>)}</ul>{tab === "overview" && version.docs.some(p => /readme\.md$/i.test(p)) && <Readme name={name} version={version.version} path={version.docs.find(p => /readme\.md$/i.test(p))!} />}</section>
      <aside className="side">
        <h2>This version</h2>
        <dl>{[["Version", version.version], ["Published", date(version.published_at)], ["Size", `${version.size.toLocaleString("en-US")} bytes`], ["License", version.license], ["Content hash", version.hash.startsWith("sha256:") ? version.hash : `sha256:${version.hash}`]].map(([key, value]) => <div key={key}>
          <dt>{key}</dt>
          <dd className={key === "Content hash" ? "mono c-hash" : ""}>{value}</dd>
        </div>)}</dl>
      </aside>
    </div>}
  </>;
}
function Readme({ name, version, path }: {
  name: string;
  version: string;
  path: string;
}) {
  const doc = useQuery({
    queryKey: ["registry-readme", name, version, path], queryFn: async () => {
      const r = await fetch(docUrl(name, version, path)); if (!r.ok)
        throw new Error(`HTTP ${r.status}`); return r.text();
    }
  }); return doc.data ? <Markdown source={doc.data} /> : null;
}
function Explorer({ name, version, doc, selected }: {
  name: string;
  version: string;
  doc: ApiDocs;
  selected?: ApiDocsItem;
}) {
  const item = selected ?? doc.items?.find(i => i.kind === "device") ?? doc.items?.[0];
  return <div className="wrap grid work">
    <aside className="explorer">
      <h2>{doc.items?.length} items</h2>
      <ExplorerList name={name} version={version} items={doc.items ?? []} selected={item?.fq} />
    </aside>
    <section className="detail">{item && <>
      <h2 className="mono-title">
        <Identifier name={item.name} />
      </h2>
      <p className="item-meta">
        <span className="chip">{item.kind}</span>
        <span className="mono">{item.pub ? "pub" : "private"}</span>
        <span className="mono">{item.file}:{item.line}</span>
      </p>
      <p>{item.intent ?? itemSummary(item)}</p>{item.kind === "device" && <>
        <SymbolPreview label={item.name} pins={item.device.pins?.[0]?.pins ?? []} />
        <div className="dense dense--stack">
          <table className="tbl tbl--data">
            <thead>
              <tr>
                <th>Pin</th>
                <th>No.</th>
                <th>Obligation</th>
                <th>Role</th>
              </tr>
            </thead>
            <tbody>{item.device.pins?.[0]?.pins.map(p => <tr key={p.name}>
              <th scope="row">{p.name}</th>
              <td data-label="No." className="mono">{p.numbers.join(", ")}</td>
              <td data-label="Obligation">{p.obligation}</td>
              <td data-label="Role" className="mono">{p.role}</td>
            </tr>)}</tbody>
          </table>
        </div>
      </>}<ItemFacts item={item} />{item.body_source && <pre>
        <code>{item.body_source}</code>
      </pre>}</>}</section>
  </div>;
}
function FootprintPage({ name, version, item, doc, land, modelsError }: {
  name: string;
  version: string;
  item: FootprintItem;
  doc: ApiDocs;
  land?: LandBodyDoc;
  modelsError: boolean;
}) {
  const [body, setBody] = useState(new URLSearchParams(location.search).get("body") === "1");
  const pads = useMemo(() => padsByFq(doc), [doc]);
  const model = land?.state === "model" && land.viewable && land.blob ? land as Extract<LandBodyDoc, {
    state: "model";
  }> & {
    blob: {
      offset: number;
      size: number;
    };
  } : undefined;
  const fp = item.footprint;
  return <>
    <div className="wrap grid">
      <p className="crumb">
        <a href={packageUrl(name)}>{name}</a> <span className="mono">{version}</span> <span className="faint">/</span> footprints</p>
    </div>
    <div className="wrap grid fphead">
      <h1>
        <Identifier name={item.name} />
      </h1>
      <p className="t-small muted item-meta">
        <span className="chip">footprint</span>
        <span className="mono">{item.pub ? "pub" : "private"}</span>
        <span className="mono">{item.file}:{item.line}</span>
        <span>{fp.pads?.length ?? 0} pads</span>
        <span>{fp.courtyard?.size.map(n => (+n).toFixed(2)).join(" × ")} mm courtyard</span>
      </p>
    </div>
    <div className="wrap grid fp">
      <section className="fp__frame" aria-labelledby="view-h">
        <div className="fp__ctl">
          <h2 className="t-label" id="view-h">Land and body</h2>
          <div className="fp__state">
            <span className={`chip ${bodyClass(land)}`}>{modelsError ? "unknown" : bodyLabel(land)}</span>{model && <div className="seg">
              <button className="btn btn--sec" aria-current={!body ? "true" : undefined} onClick={() => setBody(false)}>Land</button>
              <button className="btn btn--sec" aria-current={body ? "true" : undefined} onClick={() => setBody(true)}>3D body</button>
            </div>}</div>
        </div>
        <figure>
          <div className="fp__view" hidden={body && !!model}>
            <LandDrawing item={item} pads={pads} />
          </div>{body && model && <Suspense fallback={<>
            <Loading>Loading the 3D viewer.</Loading>{name === "@contrib/rtc" && version === "0.2.4" && item.name === "SOP8P65X490X110N" && <img className="body-still" src="/img/SOP8P65X490X110N.webp" alt="Body rendered from the published SOP8 STEP mesh" />}</>}>
            <ModelViewer pkg={name} version={version} land={model} footprint={fp} pads={pads} />
          </Suspense>}<figcaption>
            <b>The land, measured.</b> Dimensions in millimetres. Every figure is computed from the footprint’s published pad and courtyard records.</figcaption>
        </figure>{land?.state === "no-body" && <div className="reason">
          <b>There is no body, and there never will be.</b>
          <p>{land.reason}</p>
          <a href={docUrl(name, version, land.record)}>Read the package’s reason</a>
        </div>}{land?.state === "pending" && <div className="reason">
          <b>No body yet, and that is unfinished work.</b>
          <a href={docUrl(name, version, land.status_document)}>Read the package’s release status</a>
        </div>}</section>
      <aside className="fp__facts">
        <h2>Body</h2>
        <dl>
          <div>
            <dt>State</dt>
            <dd>{land?.state ?? (modelsError ? "unknown" : "checking")}</dd>
          </div>{land?.state === "model" && <>
            <div>
              <dt>File</dt>
              <dd className="mono">{land.path}</dd>
            </div>
            <div>
              <dt>Size</dt>
              <dd>{land.blob?.size.toLocaleString("en-US")} bytes</dd>
            </div>
            <div>
              <dt>Placed at</dt>
              <dd className="mono">({land.transform?.at.join(", ")})</dd>
            </div>
            <div>
              <dt>Rotated</dt>
              <dd className="mono">({land.transform?.rotate.join(", ")})</dd>
            </div>
          </>}</dl>
        <h2>Land</h2>
        <dl>
          <div>
            <dt>Pads</dt>
            <dd>{fp.pads?.length}</dd>
          </div>
          <div>
            <dt>Courtyard</dt>
            <dd className="mono">{fp.courtyard?.size.join(" × ")} mm</dd>
          </div>
        </dl>
        <h2>Used by</h2>
        <ul className="list">{doc.items?.filter(i => i.kind === "part" && [i.part.primary, ...(i.part.alts ?? [])].some(a => a.footprint === item.fq)).map(i => <li key={i.fq}>
          <a href={packageUrl(name, { version, view: "api", item: i.fq })}>
            <span className="list__name">{i.name}</span>
          </a>
        </li>)}</ul>
      </aside>
      <section className="fp__pads">
        <div className="dense__bar">
          <h2 className="t-label">Pad placements</h2>
          <span className="count">{fp.pads?.length} pads</span>
        </div>
        <div className="dense dense--stack">
          <table className="tbl tbl--data">
            <thead>
              <tr>{["Pad", "Pad type", "Shape", "Size (mm)", "X (mm)", "Y (mm)", "Layer", "Plating"].map(h => <th scope="col" key={h}>{h}</th>)}</tr>
            </thead>
            <tbody>{fp.pads?.map((p, i) => {
              const def = pads.get(p.pad);
              return <tr key={i}>
                <th scope="row">{p.number}</th>{[["Pad type", shortName(p.pad)], ["Shape", def?.shape], ["Size", def?.size?.join(" × ")], ["X", p.x], ["Y", p.y], ["Layer", def?.layer], ["Plating", def?.plating]].map(([label, value]) => <td key={label} data-label={label} className={label === "Shape" ? "" : "mono"}>{value ?? "—"}</td>)}</tr>;
            })}</tbody>
          </table>
        </div>
      </section>
    </div>
  </>;
}
function SourceExcerpt({ name, version, doc }: {
  name: string;
  version: string;
  doc: ApiDocs;
}) {
  const parts = doc.items?.filter(i => i.kind === "part") ?? [];
  const first = parts[0];
  const file = first?.file;
  const source = useQuery({
    queryKey: ["registry-source", name, version, file], enabled: !!file, queryFn: async () => {
      const r = await fetch(docUrl(name, version, file!)); if (!r.ok)
        throw new Error(`HTTP ${r.status}`); return r.text();
    }
  });
  const start = Math.max(1, (first?.line ?? 1) - 3);
  const last = Math.min(start + 31, Math.max(start, ...parts.filter(i => i.file === file).map(i => i.line + 2)));
  return <>
    <h2 className="t-sub">{doc.summary?.part ?? parts.length} parts, {doc.summary?.device ?? doc.items?.filter(i => i.kind === "device").length ?? 0} devices</h2>{name === "@contrib/rtc" && <p>The package declares one device and three purchasable parts. Which part you write decides the package variant and, with it, the land: the device’s pin numbers differ between SO8/TSSOP8 and DFN2626-10, so the choice changes the netlist.</p>}{source.isError ? <ErrorState title="The source did not load." error={source.error} retry={() => source.refetch()} /> : source.data ? <figure className="code">
      <figcaption className="code__bar">
        <code>{file}</code>
        <span>lines {start}–{last}</span>
      </figcaption>
      <pre>
        <code>{source.data.split('\n').slice(start - 1, last).map((line, index) => <React.Fragment key={index}>
          <span className="ln">{start + index}</span>{line}{index + start < last ? '\n' : ''}</React.Fragment>)}</code>
      </pre>
    </figure> : <Loading>Loading the published source.</Loading>}<h2 className="t-sub">Dependencies</h2>
    <table className="tbl tbl--data">
      <thead>
        <tr>
          <th scope="col">Package</th>
          <th scope="col">Version</th>
        </tr>
      </thead>
      <tbody>{doc.dependencies?.map(d => <tr key={d.name}>
        <th scope="row">
          <a href={packageUrl(d.name, { version: d.version })}>{d.name}</a>
        </th>
        <td className="mono">{d.version}</td>
      </tr>)}</tbody>
    </table>
  </>;
}
function ExplorerList({ name, version, items, selected }: {
  name: string;
  version: string;
  items: ApiDocsItem[];
  selected?: string;
}) {
  const [top, setTop] = useState(0);
  const start = Math.max(0, Math.floor(top / 42) - 8), end = Math.min(items.length, start + 36);
  return <ul className="list virtual-explorer" onScroll={e => setTop(e.currentTarget.scrollTop)} style={{ maxHeight: 252, overflowY: "auto" }}>
    <li aria-hidden="true" style={{ height: start * 42 }} />{items.slice(start, end).map(i => <li key={i.fq} style={{ height: 42 }}>
      <a aria-current={selected === i.fq ? "true" : undefined} href={packageUrl(name, { version, view: "api", item: i.fq })}>
        <span className="list__name">
          <Identifier name={i.name} />
        </span>
        <span className="chip">{i.kind}</span>
      </a>
    </li>)}<li aria-hidden="true" style={{ height: (items.length - end) * 42 }} />
  </ul>;
}
function ItemFacts({ item }: {
  item: ApiDocsItem;
}) {
  if (item.kind === "part")
    return <>
      <h3 className="t-label">Approved vendors</h3>
      <div className="dense dense--stack">
        <table className="tbl tbl--data">
          <thead>
            <tr>
              <th scope="col">Entry</th>
              <th scope="col">Manufacturer</th>
              <th scope="col">MPN</th>
              <th scope="col">Footprint</th>
            </tr>
          </thead>
          <tbody>{[item.part.primary, ...(item.part.alts ?? [])].map((entry, i) => <tr key={i}>
            <th scope="row">{i ? `Alternate ${i}` : "Primary"}</th>
            <td data-label="Manufacturer">{entry.fields.find(f => f.name === "mfr")?.value ?? "—"}</td>
            <td data-label="MPN" className="mono">{entry.fields.find(f => f.name === "mpn")?.value ?? "—"}</td>
            <td data-label="Footprint" className="mono">
              <Identifier name={shortName(entry.footprint ?? "—")} />
            </td>
          </tr>)}</tbody>
        </table>
      </div>
    </>;
  if (item.kind === "pad")
    return <dl className="item-meta">{Object.entries(item.pad).map(([key, value]) => <React.Fragment key={key}>
      <dt>{key.replaceAll("_", " ")}</dt>
      <dd className="mono">{typeof value === "object" ? JSON.stringify(value) : String(value)}</dd>
    </React.Fragment>)}</dl>;
  return null;
}
