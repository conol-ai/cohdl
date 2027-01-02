import { flushSync } from "react-dom";
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import type { ApiDocs, ApiDocsItem } from "./api";
import { shortName, itemsByFq } from "./apidocs-model";
export type ColumnSet = "identity" | "sourcing" | "fab" | "all";
type PartItem = Extract<ApiDocsItem, {
  kind: "part";
}>;
const sets: ColumnSet[] = ["identity", "sourcing", "fab", "all"];
const labels = { identity: "Identity", sourcing: "Sourcing", fab: "Fabrication", all: "All" };
interface PartGroup { name: string; rows: PartItem[] }
// `JSON.stringify` escapes U+0000 as the six characters `\u0000`, so a literal
// NUL can never occur inside a record and is free to separate them. Pinned by
// `search text carries no literal separator` in parts-table.test.ts.
const SEPARATOR = "\u0000";
interface SearchIndex {
  groups: PartGroup[];
  // One concatenated haystack per group rather than 8,977 separate strings:
  // `hay[g]` is every row of `groups[g]`, lower-cased and NUL-separated, and
  // `starts[g][r]` is where row r begins in it (ascending, with the total
  // length at `[rows.length]`). A filter is then one `indexOf` walk per group
  // instead of a Map lookup and an `includes()` call per row. Measured on the
  // published `passive 1.3.4` document — 8,977 rows, 5,011,461 characters of
  // search text — per filter: 16.6-70.2 ms for the per-row shape against
  // 1.3-23.5 ms for this one, same rows in the same order.
  hay: string[];
  starts: Int32Array[];
}
const searchCache = new WeakMap<ApiDocs, SearchIndex>();
export function partGroups(doc: ApiDocs, filter: string): PartGroup[] {
  let cached = searchCache.get(doc);
  if (!cached) {
    const collected = new Map<string, PartItem[]>();
    for (const item of doc.items ?? []) {
      if (item.kind !== "part" || !item.pub) continue;
      const key = `${shortName(item.part.device)}${item.part.variant ? ` / ${item.part.variant}` : ""}`;
      const list = collected.get(key) ?? [];
      list.push(item); collected.set(key, list);
    }
    const groups = [...collected].sort(([a], [b]) => a.localeCompare(b)).map(([name, rows]) => ({ name, rows: rows.sort((a, b) => a.name.localeCompare(b.name)) }));
    // Compiler documents are immutable query results. Build the search text
    // once, before the table appears, not on every keystroke.
    const hay: string[] = [], starts: Int32Array[] = [];
    for (const group of groups) {
      const offsets = new Int32Array(group.rows.length + 1);
      let at = 0;
      const records = group.rows.map((item, index) => {
        const record = JSON.stringify(item).toLowerCase();
        offsets[index] = at;
        at += record.length + SEPARATOR.length;
        return record;
      });
      offsets[group.rows.length] = at;
      hay.push(records.join(SEPARATOR) + SEPARATOR);
      starts.push(offsets);
    }
    cached = { groups, hay, starts };
    searchCache.set(doc, cached);
  }
  if (!filter) return cached.groups;
  const query = filter.toLowerCase();
  // A query carrying the separator spans no single record, so it matches none.
  if (query.includes(SEPARATOR)) return [];
  const out: PartGroup[] = [];
  for (let group = 0; group < cached.groups.length; group++) {
    const hay = cached.hay[group], starts = cached.starts[group], source = cached.groups[group].rows;
    const rows: PartItem[] = [];
    for (let from = 0, row = 0; from < hay.length;) {
      const hit = hay.indexOf(query, from);
      if (hit < 0) break;
      while (starts[row + 1] <= hit) row++;
      rows.push(source[row]);
      // One hit is enough: resume at the record after the one that matched.
      from = starts[row + 1];
      row++;
    }
    if (rows.length > 0) out.push({ name: cached.groups[group].name, rows });
  }
  return out;
}

const field = (part: PartItem, name: string) => part.part.primary.fields.find(f => f.name === name)?.value ?? "—";
// `into` is how far the window top is past the row's own top. Without it a
// restored place is short by up to two rows, and each further reload loses one
// more. A place saved before it existed is read as the old rule, -28.
interface Place { set: ColumnSet; row: number; into?: number; y: number; top: number; left: number; stuck: boolean }

// The place is written on every scroll event, so it cannot live in
// `history.state`: outside Chromium `replaceState` is metered -- WebKit throws
// a SecurityError past 100 calls in 10 seconds, and a drag through 8,977 rows
// is one call a frame -- and a throw inside the scroll handler would take the
// row render down with it. So the entry carries an id, written once, and the
// place lives in `sessionStorage`: synchronous, unmetered, and with exactly the
// entry's lifetime. A pushed entry mints a fresh id, so no two entries share a
// place.
const mintPlaceId = () => `p${Date.now().toString(36)}${Math.random().toString(36).slice(2, 8)}`;
const placeKey = (mint: boolean) => {
  let id = history.state?.registryPlaceId as string | undefined;
  if (!id && mint) {
    id = mintPlaceId();
    history.replaceState({ ...history.state, registryPlaceId: id }, "");
  }
  return id ? `registryPlace:${id}` : undefined;
};
const writePlace = (place: Place) => {
  const key = placeKey(true);
  // A storage-less context (a disabled-storage reader) keeps no place; it must
  // not lose the render that follows this call.
  try { if (key) sessionStorage.setItem(key, JSON.stringify(place)); } catch { /* no place kept */ }
};
const readPlace = (): Place | undefined => {
  const key = placeKey(false);
  try {
    const raw = key && sessionStorage.getItem(key);
    return raw ? JSON.parse(raw) as Place : undefined;
  } catch { return undefined; }
};

export function PartsTable({ doc }: {
  doc: ApiDocs;
}) {
  const [small, setSmall] = useState(() => matchMedia("(max-width: 47rem)").matches);
  const initial = new URLSearchParams(location.search);
  const [cols, setCols] = useState<ColumnSet>(() => {
    const value = initial.get("cols") as ColumnSet;
    return sets.includes(value) && !(small && value === "all") ? value : "identity";
  });
  const [filter, setFilter] = useState(initial.get("filter") ?? "");
  const [view, setView] = useState(0);
  const frame = useRef<HTMLDivElement>(null), table = useRef<HTMLTableElement>(null), section = useRef<HTMLElement>(null), work = useRef<HTMLDivElement>(null);
  const pending = useRef<{
    row: number;
    scrollY: number;
    left: number;
    moved: boolean;
  } | null>(null);
  const saved = useRef<{
    row: number;
    scrollY: number;
    left: number;
  } | null>(null);
  const previous = useRef<ColumnSet>("identity");
  const groups = useMemo(() => partGroups(doc, filter), [doc, filter]);
  const byFq = useMemo(() => itemsByFq(doc), [doc]);
  const rowH = small ? 140 : 35;
  let offset = 0;
  const layout = groups.map(g => { const out = { ...g, top: offset }; offset += 28 + g.rows.length * rowH; return out; });
  const total = groups.reduce((n, g) => n + g.rows.length, 0);
  const bodyHeight = offset;
  const start = () => {
    if (!table.current)
      return 0;
    return cols === "all" && !small ? frame.current!.scrollTop : Math.max(0, 70 - table.current.getBoundingClientRect().top);
  };
  const viewport = innerHeight;
  const renderedFilter = useRef(filter);
  const windowTop = renderedFilter.current === filter ? view : 0;
  const currentGroup = layout.reduce((out, g, i) => g.top <= windowTop ? i : out, 0);
  const next = layout[currentGroup + 1];
  const shift = next ? Math.min(0, next.top - windowTop - 28) : 0;
  // About two screens of overscan, always bounded below the 150-row budget
  // together with ALL permanent group landmarks and spacer rows.
  const overscan = rowH * 8;
  const low = Math.max(0, windowTop - overscan), high = windowTop + viewport + overscan;
  const locate = (offset = start()) => {
    const gi = layout.reduce((out, g, i) => g.top <= offset ? i : out, 0);
    const g = layout[gi];
    return g ? groups.slice(0, gi).reduce((n, v) => n + v.rows.length, 0) + Math.max(0, Math.min(g.rows.length - 1, Math.floor((offset - g.top - 28) / rowH))) : 0;
  };
  const rowOffset = (index: number) => {
    let rest = index;
    for (const g of layout) {
      if (rest < g.rows.length)
        return g.top + 28 + rest * rowH;
      rest -= g.rows.length;
    }
    return 0;
  };
  const placeOffset = (p: Place) => rowOffset(p.row) + (p.into ?? -28);
  const updateUrl = (set: ColumnSet, q: string, push = false) => {
    const url = new URL(location.href);
    url.searchParams.set("cols", set);
    if (q)
      url.searchParams.set("filter", q);
    else
      url.searchParams.delete("filter");
    const state = { ...history.state, registryPane: push, registrySet: set };
    if (push)
      history.pushState({ ...state, registryPlaceId: mintPlaceId() }, "", url);
    else
      history.replaceState(state, "", url);
  };
  const change = (set: ColumnSet, fromHistory = false) => {
    if (small && set === "all")
      set = "identity";
    if (set === cols)
      return;
    const at = { row: locate(), scrollY, left: frame.current?.scrollLeft ?? 0, moved: view > 0 };
    if (set === "all") {
      previous.current = cols;
      saved.current = at;
      if (work.current)
        work.current.style.setProperty("--pin-h", `${work.current.getBoundingClientRect().height}px`);
    }
    pending.current = set === "all" ? at : cols === "all" ? { ...at, scrollY: saved.current?.scrollY ?? scrollY } : null;
    if (!fromHistory)
      updateUrl(set, filter, set === "all");
    setCols(set);
  };
  useLayoutEffect(() => {
    if (work.current && !work.current.style.getPropertyValue("--pin-h"))
      work.current.style.setProperty("--pin-h", `${bodyHeight + 77}px`);
    const p = pending.current;
    if (p && table.current && frame.current) {
      if (cols === "all")
        frame.current.scrollTop = rowOffset(p.row) - 28;
      else if (p.moved)
        window.scrollTo(0, scrollY + table.current.getBoundingClientRect().top + rowOffset(p.row) - 98);
      else
        window.scrollTo(0, p.scrollY);
      pending.current = null;
    }
    // Exactly the covered content becomes inert. The live bar stays reachable.
    const covered = [...document.querySelectorAll<HTMLElement>(".pkghead,.pkg-intro,.rfoot")];
    covered.forEach(e => e.inert = cols === "all" && !small);
    setView(start());
    return () => covered.forEach(e => e.inert = false);
  }, [cols, small, bodyHeight]);
  const latest = useRef({ cols, small, start, locate, rowOffset, placeOffset, change });
  latest.current = { cols, small, start, locate, rowOffset, placeOffset, change };
  useEffect(() => {
    const media = matchMedia("(max-width: 47rem)");
    const pane = frame.current;
    // `offset` is the window top the caller has already read, so the one
    // layout read a scroll needs is not taken twice.
    const persist = (offset = latest.current.start()) => {
      const active = latest.current;
      const row = active.locate(offset);
      const bounds = table.current?.getBoundingClientRect();
      const stuck = !active.small && !!bounds && bounds.top < 70 && bounds.bottom > 98;
      writePlace({ set: active.cols, row, into: offset - active.rowOffset(row), y: scrollY, top: pane?.scrollTop ?? 0, left: pane?.scrollLeft ?? 0, stuck });
    };
    const restore = () => {
      const place = readPlace();
      if (!place || !table.current) return;
      const active = latest.current;
      if (active.cols === "all" && pane) {
        pane.scrollTop = place.set === "all" ? place.top : active.rowOffset(place.row) - 28;
        pane.scrollLeft = place.left;
      } else if (place.stuck) {
        scrollTo(0, scrollY + table.current.getBoundingClientRect().top + active.placeOffset(place) - 70);
      } else scrollTo(0, place.y);
      setView(active.start());
    };
    // The saved place is the only authoritative record of where the reader is,
    // so it is written synchronously on every handled scroll, before the
    // render and before any navigation can read it. Nothing defers it.
    //
    // Two earlier shapes both lost it. A trailing debounce (`setTimeout` after
    // `flushSync`) left it absent, so a reload restored `scrollY` 0. A
    // leading-edge throttle left it one interval stale, so a second scroll
    // inside the interval and an immediate reload restored the FIRST position:
    // measured 700 restoring 300, read 17-21 ms after the preceding write.
    // `pagehide` rescues neither -- its `replaceState` is dropped on a reload
    // about half the time. A write-before-read ordering is not something a
    // settle can establish; it either holds on every event or it does not.
    const scroll = () => {
      const offset = latest.current.start();
      persist(offset);
      flushSync(() => setView(offset));
    };
    const leave = () => persist();
    const resize = () => { setSmall(media.matches); if (media.matches && latest.current.cols === "all") latest.current.change(previous.current); };
    const pop = () => { const value = new URLSearchParams(location.search).get("cols") as ColumnSet; latest.current.change(sets.includes(value) ? value : "identity", true); };
    const escape = (e: KeyboardEvent) => {
      if (e.key !== "Escape" || latest.current.cols !== "all") return;
      if (history.state?.registryPane) history.back(); else latest.current.change(previous.current);
    };
    media.addEventListener("change", resize);
    window.addEventListener("scroll", scroll, { passive: true });
    pane?.addEventListener("scroll", scroll, { passive: true });
    window.addEventListener("popstate", pop);
    window.addEventListener("keydown", escape);
    // Not `persist` itself: a listener is handed the event, which `persist`
    // would read as a window offset.
    window.addEventListener("pagehide", leave);
    window.addEventListener("pageshow", restore);
    return () => {
      media.removeEventListener("change", resize); window.removeEventListener("scroll", scroll);
      pane?.removeEventListener("scroll", scroll); window.removeEventListener("popstate", pop);
      window.removeEventListener("keydown", escape); window.removeEventListener("pagehide", leave);
      window.removeEventListener("pageshow", restore);
    };
  }, []);
  useLayoutEffect(() => {
    if (small && initial.get("cols") === "all") updateUrl("identity", filter);
    const restoration = history.scrollRestoration;
    history.scrollRestoration = "manual";
    const p = readPlace();
    if (!p)
      return () => { history.scrollRestoration = restoration; };
    if (cols === "all" && frame.current) {
      frame.current.scrollTop = p.set === "all" ? p.top : rowOffset(p.row) - 28;
      frame.current.scrollLeft = p.left;
    }
    else if (p.stuck && table.current)
      window.scrollTo(0, scrollY + table.current.getBoundingClientRect().top + placeOffset(p) - 70);
    else
      window.scrollTo(0, p.y);
    setView(start());
    return () => { history.scrollRestoration = restoration; };
  }, []);
  useLayoutEffect(() => {
    if (renderedFilter.current === filter) return;
    renderedFilter.current = filter;
    // Reset after React commits the filtered rows, not inside the input event.
    // The render above already uses the first matching window for this commit.
    if (cols === "all" && frame.current) frame.current.scrollTop = 0;
    else if (table.current) window.scrollTo(0, Math.min(scrollY, scrollY + table.current.getBoundingClientRect().top - (small ? 112 : 70)));
    setView(0);
  }, [filter]);
  useEffect(() => { updateUrl(cols, filter); }, [filter]);
  const countColumns = 14;
  const spacer = (height: number, key: string) => height > 0 && <tr key={key} className="virtual-space" aria-hidden="true">
    <td colSpan={countColumns} style={{ height, padding: 0 }} />
  </tr>;
  return <div ref={work} className={`wrap grid work${cols === "all" && !small ? " has-pinned" : ""}`}>
    <section ref={section} className="detail detail--full parts-section" data-cols={cols} aria-label={`Parts of ${doc.package.name} ${doc.package.version}`}>
      <div className="dense__bar">
        <h2 className="t-label dense__plain">Parts</h2>
        <h2 className="t-label dense__of">Parts of <span className="mono">{doc.package.name} {doc.package.version}</span>
        </h2>
        <div className="seg" aria-label="Column set">{sets.map(set => <button className="btn btn--sec" key={set} data-cols={set} aria-current={cols === set ? "true" : undefined} onClick={() => change(set)}>{labels[set]}</button>)}</div>
        <label className="field parts-filter">
          <span className="sr-only">Filter parts</span>
          <input aria-label="Filter parts" value={filter} onChange={e => {
            const value = e.target.value;
            setFilter(value);
          }} />
        </label>
        <span className="dense__note">All takes the window; it scrolls sideways and down inside its own frame.</span>
        <span className="count">{total.toLocaleString("en-US")} parts</span>
      </div>
      <div ref={frame} className="dense dense--long dense--stack virtual-table" data-cols={cols} data-total={total} data-filter={filter}>
        <table ref={table} className="tbl tbl--data" aria-rowcount={total + groups.length + 1}>
          <thead>
            <tr>{[["Part", ""], ["Device", "c-id"], ["Value", "c-id"], ["Tol.", "c-id"], ["Rating", "c-id"], ["Variant", "c-id"], ["Manufacturer", "c-src"], ["MPN", "c-src"], ["Supplier", "c-src"], ["Supplier PN", "c-src"], ["Alternates", "c-src c-alts"], ["Footprint", "c-fab"], ["Pads", "c-fab"], ["Courtyard (mm)", "c-fab"]].map(([name, cls]) => <th scope="col" key={name} className={cls}>{name}</th>)}</tr>
          </thead>
          {layout.map((g, gi) => {
            const a = Math.max(0, Math.floor((low - g.top - 28) / rowH)), b = Math.max(a, Math.min(g.rows.length, Math.ceil((high - g.top - 28) / rowH)));
            const from = Math.min(g.rows.length, a), to = Math.min(g.rows.length, b);
            return <tbody key={g.name}>
              <tr className="group" data-group={g.name} data-stuck={gi === currentGroup ? "" : undefined} style={{ "--stuck-shift": `${shift}px` } as React.CSSProperties}>
                <th colSpan={countColumns} scope="rowgroup">
                  <span>{g.name} — {g.rows.length.toLocaleString("en-US")} parts</span>
                </th>
              </tr>
              {spacer(from * rowH, "before")}{g.rows.slice(from, to).map(item => {
                const part = item.part, fp = part.primary.footprint ? byFq.get(part.primary.footprint) : undefined;
                const alts = [...new Set((part.alts ?? []).map(a => a.fields.find(f => f.name === "mfr")?.value).filter(Boolean))] as string[];
                const args = part.args ?? [];
                const supplier = part.primary.suppliers?.[0];
                return <tr key={item.fq} className="part-data" data-name={item.name} style={{ height: rowH }}>
                  <th scope="row">
                    <a href={`?view=api&item=${encodeURIComponent(item.fq)}`}>{item.name}</a>
                  </th>
                  <td className="c-id" data-label="Device">{shortName(part.device)}</td>
                  <td className="c-id mono" data-label="Value">{args[0] ?? "—"}</td>
                  <td className="c-id mono" data-label="Tol.">{args.find(v => v.endsWith("%")) ?? "—"}</td>
                  <td className="c-id mono" data-label="Rating">{args.find(v => v.endsWith("V")) ?? "—"}</td>
                  <td className="c-id mono" data-label="Variant">{part.variant ?? "—"}</td>
                  <td className="c-src" data-label="Manufacturer">{field(item, "mfr")}</td>
                  <td className="c-src mono" data-label="MPN">{field(item, "mpn")}</td>
                  <td className="c-src mono" data-label="Supplier">{supplier?.supplier ?? "—"}</td>
                  <td className="c-src mono" data-label="Supplier PN">{supplier?.pn ?? "—"}</td>
                  <td className="c-src c-alts" data-label="Alternates" title={alts.join(", ")}>
                    <span className="alts">{alts.slice(0, 2).join(", ") || "—"}{alts.length > 2 && <span className="alts__more"> +{alts.length - 2}</span>}</span>
                  </td>
                  <td className="c-fab mono" data-label="Footprint">{shortName(part.primary.footprint ?? "—")}</td>
                  <td className="c-fab mono" data-label="Pads">{fp?.kind === "footprint" ? fp.footprint.pads?.length ?? 0 : "—"}</td>
                  <td className="c-fab mono" data-label="Courtyard">{fp?.kind === "footprint" ? fp.footprint.courtyard?.size.join(" × ") ?? "—" : "—"}</td>
                </tr>;
              })}{spacer((g.rows.length - to) * rowH, "after")}</tbody>;
          })}
        </table>
      </div>{!total && <p className="empty">Nothing matches <code>{filter}</code>.</p>}
    </section>
  </div>;
}
