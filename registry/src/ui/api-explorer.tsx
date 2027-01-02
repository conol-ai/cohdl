// Package API explorer (R4): covers all eight ApiDocsItem kinds with
// URL-synced `q`/`kind` filters, virtualized 42px item navigation, variant
// selection, AVL/supplier tables, padFacts (including inset paste), and
// keyboard-scrollable source/signature blocks.
import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import {
  docUrl,
  useSuppliersForPart,
  type ApiDocs,
  type ApiDocsImpl,
  type ApiDocsItem,
  type DeviceDoc,
  type FnDoc,
  type InstDoc,
  type PadDoc,
  type SubdesignDoc,
  type SupplierBinding,
} from "./api";
import {
  asArray,
  avlColumns,
  classifyFq,
  filterItems,
  fnSignature,
  itemSummary,
  itemsByFq,
  kindCounts,
  netCount,
  padFacts,
  padHalfSize,
  padsByFq,
  partsForDevice,
  pinsForVariant,
  specsForVariant,
  type PartItem,
} from "./apidocs-model";
import { Identifier, LandDrawing } from "./land-drawing";
import { PadCopper, SymbolPreview } from "./preview";
import { packageUrl } from "./registry-pages";

interface ExplorerProps {
  name: string;
  version: string;
  doc: ApiDocs;
  selected?: ApiDocsItem;
  missingTarget?: string;
  initialQ?: string;
  initialKind?: string;
  onSyncFilter: (next: { q?: string; kind?: string }) => void;
  onClearSelection: () => void;
}

function FqRef({
  fq,
  doc,
  name,
  version,
}: {
  fq: string;
  doc: ApiDocs;
  name: string;
  version: string;
}) {
  const target = classifyFq(fq, doc);
  if (target.kind === "local") {
    return (
      <a href={packageUrl(name, { version, view: "api", item: fq })}>
        <span className="mono">
          <Identifier name={fq} />
        </span>
      </a>
    );
  }
  if (target.kind === "dependency") {
    return (
      <a href={packageUrl(target.package, { version: target.version, view: "api", item: fq })}>
        <span className="mono">
          <Identifier name={fq} />
        </span>
      </a>
    );
  }
  return (
    <span className="mono">
      <Identifier name={fq} />
    </span>
  );
}

export function Explorer({
  name,
  version,
  doc,
  selected,
  missingTarget,
  initialQ = "",
  initialKind = "",
  onSyncFilter,
  onClearSelection,
}: ExplorerProps) {
  const allItems = useMemo(() => asArray(doc.items), [doc]);
  const hasPrivate = useMemo(() => allItems.some((i) => i && !i.pub), [allItems]);
  const [q, setQ] = useState(initialQ);
  const [kind, setKind] = useState(initialKind);
  const [showPrivate, setShowPrivate] = useState(() => !!selected && !selected.pub);

  useEffect(() => setQ(initialQ), [initialQ]);
  useEffect(() => setKind(initialKind), [initialKind]);
  useEffect(() => {
    if (selected && !selected.pub) setShowPrivate(true);
  }, [selected]);

  const byFq = useMemo(() => itemsByFq(doc), [doc]);
  const pads = useMemo(() => padsByFq(doc), [doc]);
  const impls = useMemo(() => asArray(doc.impls), [doc]);
  const qFiltered = useMemo(
    () => filterItems(allItems, { q, showPrivate }),
    [allItems, q, showPrivate],
  );
  const kinds = useMemo(() => kindCounts(qFiltered), [qFiltered]);
  const filtered = useMemo(
    () => filterItems(allItems, { q, kind: kind || undefined, showPrivate }),
    [allItems, q, kind, showPrivate],
  );

  const updateFilter = (nextQ: string, nextKind: string) => {
    setQ(nextQ);
    setKind(nextKind);
    onSyncFilter({
      q: nextQ.trim() || undefined,
      kind: nextKind || undefined,
    });
  };

  if (allItems.length === 0) {
    return (
      <div className="wrap">
        <p className="empty">
          No API declarations are indexed for {name} {version}.
        </p>
      </div>
    );
  }

  const activeItem = missingTarget
    ? undefined
    : selected ?? filtered.find((i) => i.kind === "device") ?? filtered[0];

  return (
    <div className="wrap grid work">
      <aside className="explorer flow">
        <h2>
          {filtered.length.toLocaleString("en-US")} of {allItems.length.toLocaleString("en-US")} items
        </h2>
        <label className="field">
          <span className="sr-only">Filter API items</span>
          <input
            type="search"
            aria-label="Filter API items"
            placeholder="Filter by name or path"
            value={q}
            onChange={(e) => updateFilter(e.target.value, kind)}
          />
        </label>
        {kinds.length > 1 && (
          <div className="api-kinds" role="group" aria-label="Filter by kind">
            <button
              type="button"
              className="btn btn--sec"
              aria-pressed={kind === ""}
              onClick={() => updateFilter(q, "")}
            >
              All
            </button>
            {kinds.map(({ kind: k, count }) => (
              <button
                type="button"
                className="btn btn--sec"
                key={k}
                aria-pressed={kind === k}
                onClick={() => updateFilter(q, kind === k ? "" : k)}
              >
                {k} ({count})
              </button>
            ))}
          </div>
        )}
        {hasPrivate && (
          <div className="actions">
            <button
              type="button"
              className="btn btn--sec"
              aria-pressed={showPrivate}
              onClick={() => setShowPrivate((v) => !v)}
            >
              {showPrivate ? "Showing private" : "Include private"}
            </button>
          </div>
        )}
        {filtered.length === 0 ? (
          <div className="empty">
            <p>No API items match this filter.</p>
            <button
              type="button"
              className="btn btn--sec"
              onClick={() => updateFilter("", "")}
            >
              Clear filters
            </button>
          </div>
        ) : (
          <ExplorerList
            name={name}
            version={version}
            items={filtered}
            selected={activeItem?.fq}
            q={q.trim() || undefined}
            kind={kind || undefined}
          />
        )}
      </aside>
      <section className="detail">
        {missingTarget ? (
          <div className="empty">
            <p>
              <span className="mono">{missingTarget}</span> is not a declaration of {name} {version}.
            </p>
            <button type="button" className="btn btn--sec" onClick={onClearSelection}>
              Show available items
            </button>
          </div>
        ) : activeItem ? (
          <ItemDetail
            name={name}
            version={version}
            doc={doc}
            item={activeItem}
            byFq={byFq}
            pads={pads}
            impls={impls}
          />
        ) : (
          <p className="empty">Select an item from the list to inspect its declaration.</p>
        )}
      </section>
    </div>
  );
}

function ExplorerList({
  name,
  version,
  items,
  selected,
  q,
  kind,
}: {
  name: string;
  version: string;
  items: ApiDocsItem[];
  selected?: string;
  q?: string;
  kind?: string;
}) {
  const listRef = useRef<HTMLUListElement>(null);
  const [top, setTop] = useState(0);
  const maxScroll = Math.max(0, items.length * 42 - 252);
  useLayoutEffect(() => {
    setTop(0);
    if (listRef.current) listRef.current.scrollTop = 0;
  }, [q, kind, items.length]);
  const effectiveTop = Math.min(top, maxScroll);
  const start =
    items.length <= 36 ? 0 : Math.min(Math.max(0, items.length - 1), Math.max(0, Math.floor(effectiveTop / 42) - 8));
  const end = Math.min(items.length, start + 36);
  const linkParams = (fq: string) => {
    const params: Record<string, string> = { version, view: "api", item: fq };
    if (q) params.q = q;
    if (kind) params.kind = kind;
    return params;
  };
  return (
    <ul
      ref={listRef}
      className="list virtual-explorer"
      onScroll={(e) => setTop(e.currentTarget.scrollTop)}
    >
      <li aria-hidden="true" style={{ height: start * 42 }} />
      {items.slice(start, end).map((i) => (
        <li key={i.fq} style={{ height: 42 }}>
          <a
            aria-current={selected === i.fq ? "true" : undefined}
            href={packageUrl(name, linkParams(i.fq))}
          >
            <span className="list__name">
              <Identifier name={i.name} />
            </span>
            <span className="chip">{i.kind}</span>
          </a>
        </li>
      ))}
      <li aria-hidden="true" style={{ height: (items.length - end) * 42 }} />
    </ul>
  );
}

function ItemDetail({
  name,
  version,
  doc,
  item,
  byFq,
  pads,
  impls,
}: {
  name: string;
  version: string;
  doc: ApiDocs;
  item: ApiDocsItem;
  byFq: Map<string, ApiDocsItem>;
  pads: Map<string, PadDoc>;
  impls: ApiDocsImpl[];
}) {
  const summary = item.intent ?? itemSummary(item);
  const docLinks = asArray(item.docs);

  return (
    <>
      <h2 className="mono-title">
        <Identifier name={item.name} />
      </h2>
      <p className="item-meta">
        <span className="chip">{item.kind}</span>
        <span className="mono">{item.pub ? "pub" : "private"}</span>
        <span className="mono">
          {item.file}:{item.line}
        </span>
      </p>
      {summary && <p>{summary}</p>}
      {docLinks.length > 0 && (
        <ul className="list">
          {docLinks.map((path) => (
            <li key={path}>
              <a
                href={docUrl(name, version, path)}
                rel="noopener noreferrer"
                target="_blank"
              >
                <span className="list__name">{path}</span>
              </a>
            </li>
          ))}
        </ul>
      )}
      {item.kind === "device" && item.device && (
        <DeviceDetail
          name={name}
          version={version}
          doc={doc}
          fq={item.fq}
          device={item.device}
          impls={impls}
        />
      )}
      {item.kind === "part" && item.part && (
        <PartDetail
          name={name}
          version={version}
          doc={doc}
          item={item}
          byFq={byFq}
          pads={pads}
        />
      )}
      {item.kind === "pad" && item.pad && <PadDetail name={item.name} pad={item.pad} />}
      {item.kind === "trait" && item.trait && (
        <TraitDetail
          name={name}
          version={version}
          doc={doc}
          item={item}
          impls={impls}
        />
      )}
      {item.kind === "fn" && item.fn && (
        <CircuitDetail
          name={name}
          version={version}
          doc={doc}
          keyword="fn"
          itemName={item.name}
          body={item.fn}
          bodySource={item.body_source}
        />
      )}
      {item.kind === "subdesign" && item.subdesign && (
        <CircuitDetail
          name={name}
          version={version}
          doc={doc}
          keyword="subdesign"
          itemName={item.name}
          body={item.subdesign}
          bodySource={item.body_source}
          ports={item.subdesign.ports}
        />
      )}
      {item.kind === "design" && item.design && (
        <CircuitDetail
          name={name}
          version={version}
          doc={doc}
          keyword="design"
          itemName={item.name}
          body={item.design}
          bodySource={item.body_source}
        />
      )}
    </>
  );
}

function DeviceDetail({
  name,
  version,
  doc,
  fq,
  device,
  impls,
}: {
  name: string;
  version: string;
  doc: ApiDocs;
  fq: string;
  device: DeviceDoc;
  impls: ApiDocsImpl[];
}) {
  const variants = asArray(device.variants);
  const [variant, setVariant] = useState<string | undefined>(variants[0]);
  useEffect(() => setVariant(asArray(device.variants)[0]), [fq, device]);

  const pins = pinsForVariant(device, variant);
  const specs = specsForVariant(device, variant);
  const generics = asArray(device.generics);
  const traits = impls.filter((impl) => impl?.device === fq);
  const parts = partsForDevice(asArray(doc.items), fq);

  return (
    <>
      {variants.length > 0 && (
        <div className="lf">
          <span id="device-variant-label" className="lf__label t-label">
            Package variant
          </span>
          <div className="seg" role="group" aria-labelledby="device-variant-label">
            {variants.map((candidate) => (
              <button
                type="button"
                key={candidate}
                className="btn btn--sec"
                aria-pressed={variant === candidate}
                onClick={() => setVariant(candidate)}
              >
                {candidate}
              </button>
            ))}
          </div>
        </div>
      )}
      {pins.length > 0 ? (
        <SymbolPreview
          label={`Schematic symbol of ${fq}${variant ? `, variant ${variant}` : ""}`}
          pins={pins}
        />
      ) : (
        <p className="empty">No pins declared for this device variant.</p>
      )}
      <p className="t-small muted">
        Designator prefix <code>{device.designator_prefix}</code>
      </p>
      <DeviceParts key={fq} name={name} version={version} doc={doc} parts={parts} />
      {generics.length > 0 && (
        <>
          <h3 className="t-label">Generics</h3>
          <div className="dense dense--stack">
            <table className="tbl tbl--data">
              <thead>
                <tr>
                  <th scope="col">Parameter</th>
                  <th scope="col">Bound</th>
                  <th scope="col">Default</th>
                </tr>
              </thead>
              <tbody>
                {generics.map((g) => (
                  <tr key={g?.name}>
                    <th scope="row">{g?.name}</th>
                    <td data-label="Bound" className="mono">
                      {g?.bound?.const === "Int"
                        ? "const Int"
                        : g?.bound?.unit ??
                          asArray(g?.bound?.traits).map((t, idx) => (
                            <React.Fragment key={t}>
                              {idx > 0 && " + "}
                              <FqRef fq={t} doc={doc} name={name} version={version} />
                            </React.Fragment>
                          ))}
                    </td>
                    <td data-label="Default" className="mono">
                      {g?.default ?? "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
      {pins.length > 0 && (
        <>
          <h3 className="t-label">Pins ({pins.length})</h3>
          <div className="dense dense--stack">
            <table className="tbl tbl--data">
              <thead>
                <tr>
                  <th scope="col">Pin</th>
                  <th scope="col">No.</th>
                  <th scope="col">Obligation</th>
                  <th scope="col">Role</th>
                </tr>
              </thead>
              <tbody>
                {pins.map((p) => (
                  <tr key={p.name}>
                    <th scope="row">{p.name}</th>
                    <td data-label="No." className="mono">
                      {asArray(p.numbers).join(", ") || "—"}
                    </td>
                    <td data-label="Obligation">{p.obligation}</td>
                    <td data-label="Role" className="mono">
                      {p.role}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
      {specs.length > 0 && (
        <>
          <h3 className="t-label">Specs ({specs.length})</h3>
          <div className="dense dense--stack">
            <table className="tbl tbl--data">
              <thead>
                <tr>
                  <th scope="col">Spec</th>
                  <th scope="col">Value</th>
                </tr>
              </thead>
              <tbody>
                {specs.map((spec) => (
                  <tr key={spec?.name}>
                    <th scope="row">{spec?.name}</th>
                    <td data-label="Value" className="mono">
                      {spec?.generic !== undefined ? spec.generic : spec?.value ?? "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
      {traits.length > 0 && (
        <>
          <h3 className="t-label">Implemented traits</h3>
          <ul className="list">
            {traits.map((impl) => (
              <li key={impl.trait}>
                <FqRef fq={impl.trait} doc={doc} name={name} version={version} />
              </li>
            ))}
          </ul>
        </>
      )}
    </>
  );
}

const FIRST_PARTS = 25;
const MORE_PARTS = 100;

/// The parts bound to one device. One `passive` device has 7,744 of them, so
/// the rows arrive in steps rather than all at once.
function DeviceParts({
  name,
  version,
  doc,
  parts,
}: {
  name: string;
  version: string;
  doc: ApiDocs;
  parts: PartItem[];
}) {
  const [shown, setShown] = useState(FIRST_PARTS);
  const hasVariant = parts.some((item) => item.part.variant);
  const left = parts.length - shown;
  const field = (item: PartItem, key: string) =>
    asArray(item.part.primary?.fields).find((f) => f?.name === key)?.value ?? "—";

  return (
    <>
      <h3 className="t-label">Parts ({parts.length.toLocaleString("en-US")})</h3>
      {parts.length === 0 ? (
        <p className="empty">No part in this package uses this device.</p>
      ) : (
        <div className="dense dense--stack dense--device-parts">
          <table className="tbl tbl--data">
            <thead>
              <tr>
                <th scope="col">Part</th>
                {hasVariant && <th scope="col">Variant</th>}
                <th scope="col">Manufacturer</th>
                <th scope="col">MPN</th>
                <th scope="col">Footprint</th>
              </tr>
            </thead>
            <tbody>
              {parts.slice(0, shown).map((item) => (
                <tr key={item.fq}>
                  <th scope="row">
                    <a href={packageUrl(name, { version, view: "api", item: item.fq })}>
                      <Identifier name={item.name} />
                    </a>
                  </th>
                  {hasVariant && (
                    <td data-label="Variant" className="mono">
                      {item.part.variant ?? "—"}
                    </td>
                  )}
                  <td data-label="Manufacturer">{field(item, "mfr")}</td>
                  <td data-label="MPN" className="mono">
                    {field(item, "mpn")}
                  </td>
                  <td data-label="Footprint" className="mono">
                    {item.part.primary?.footprint ? (
                      <FqRef
                        fq={item.part.primary.footprint}
                        doc={doc}
                        name={name}
                        version={version}
                      />
                    ) : (
                      "—"
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {left > 0 && (
        <p>
          <button
            type="button"
            className="btn btn--sec"
            onClick={() => setShown((n) => n + MORE_PARTS)}
          >
            Show {Math.min(left, MORE_PARTS)} more ({left.toLocaleString("en-US")} left)
          </button>
        </p>
      )}
    </>
  );
}

function PartDetail({
  name,
  version,
  doc,
  item,
  byFq,
  pads,
}: {
  name: string;
  version: string;
  doc: ApiDocs;
  item: Extract<ApiDocsItem, { kind: "part" }>;
  byFq: Map<string, ApiDocsItem>;
  pads: Map<string, PadDoc>;
}) {
  const part = item.part;
  const deviceItem = byFq.get(part.device);
  const device = deviceItem?.kind === "device" ? deviceItem.device : undefined;
  const columns = avlColumns(part);
  const entries = [
    { label: "Primary", entry: part.primary },
    ...asArray(part.alts).map((entry, idx) => ({ label: `Alternate ${idx + 1}`, entry })),
  ];
  const onlineSuppliers = useSuppliersForPart(name, version, item);
  const onlineMap = new Map(
    asArray(onlineSuppliers.data).map((b) => [`${b.supplier}\0${b.pn}`, b]),
  );
  const supplierBindings: SupplierBinding[] = [
    ...new Map(
      entries
        .flatMap(({ entry }) => asArray(entry?.suppliers))
        .map((b) => [`${b.supplier}\0${b.pn}`, b]),
    ).entries(),
  ].map(([key, binding]) => ({
    ...binding,
    links: onlineMap.get(key)?.links ?? [],
    catalog: onlineMap.get(key)?.catalog ?? null,
  }));

  const fpFq = part.primary?.footprint;
  const fpItem = fpFq ? byFq.get(fpFq) : undefined;

  return (
    <>
      <p className="t-small muted">
        Device <FqRef fq={part.device} doc={doc} name={name} version={version} />
        {Array.isArray(part.args) && part.args.length > 0 && (
          <>
            {" "}
            <code>({part.args.join(", ")})</code>
          </>
        )}
        {part.variant && (
          <>
            {" "}
            variant <code>{part.variant}</code>
          </>
        )}
      </p>
      {device && (
        <SymbolPreview
          label={`Schematic symbol of ${part.device}${part.variant ? `, variant ${part.variant}` : ""}`}
          pins={pinsForVariant(device, part.variant ?? device.variants?.[0])}
        />
      )}
      <h3 className="t-label">Approved vendors ({entries.length})</h3>
      <div className="dense dense--stack">
        <table className="tbl tbl--data">
          <thead>
            <tr>
              <th scope="col">Entry</th>
              {columns.map((col) => (
                <th scope="col" key={col}>
                  {col === "mfr" ? "Manufacturer" : col === "mpn" ? "MPN" : col}
                </th>
              ))}
              <th scope="col">Footprint</th>
            </tr>
          </thead>
          <tbody>
            {entries.map(({ label, entry }) => (
              <tr key={label}>
                <th scope="row">{label}</th>
                {columns.map((col) => {
                  const colLabel = col === "mfr" ? "Manufacturer" : col === "mpn" ? "MPN" : col;
                  const val = asArray(entry?.fields).find((f) => f?.name === col)?.value ?? "—";
                  return (
                    <td
                      key={col}
                      data-label={colLabel}
                      className={col === "mpn" ? "mono" : undefined}
                    >
                      {val}
                    </td>
                  );
                })}
                <td data-label="Footprint" className="mono">
                  {entry?.footprint ? (
                    <FqRef fq={entry.footprint} doc={doc} name={name} version={version} />
                  ) : (
                    "—"
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {supplierBindings.length > 0 && (
        <>
          <h3 className="t-label">Suppliers ({supplierBindings.length})</h3>
          <div className="dense dense--stack">
            <table className="tbl tbl--data">
              <thead>
                <tr>
                  <th scope="col">Supplier</th>
                  <th scope="col">Part number</th>
                  <th scope="col">Placement</th>
                  <th scope="col">Catalog</th>
                </tr>
              </thead>
              <tbody>
                {supplierBindings.map((b) => (
                  <tr key={`${b.supplier}:${b.pn}`}>
                    <th scope="row">{b.supplier}</th>
                    <td data-label="Part number" className="mono">
                      {b.pn}
                    </td>
                    <td data-label="Placement" className="mono">
                      at ({b.at.join(", ")}) rotate {b.rotate}
                    </td>
                    <td data-label="Catalog">
                      {b.catalog
                        ? `${b.catalog.class} · stock ${b.catalog.stock.toLocaleString("en-US")}`
                        : "—"}
                      {b.links.length > 0 && (
                        <>
                          {" "}
                          {b.links.map((link) => (
                            <a
                              key={link.label}
                              href={link.url}
                              rel="noopener noreferrer"
                              target="_blank"
                            >
                              {link.label}
                            </a>
                          ))}
                        </>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
      {fpFq && (
        <>
          <h3 className="t-label">Footprint</h3>
          <p className="t-small muted">
            <FqRef fq={fpFq} doc={doc} name={name} version={version} />
          </p>
          {fpItem?.kind === "footprint" &&
            (fpItem.footprint.placeholder ? (
              <p className="empty">This footprint is a placeholder with no pad geometry yet.</p>
            ) : (
              <div className="pad-preview">
                <LandDrawing item={fpItem} pads={pads} plain />
              </div>
            ))}
        </>
      )}
    </>
  );
}

function PadDetail({ name, pad }: { name: string; pad: PadDoc }) {
  const facts = padFacts(pad);
  const { hw, hh } = padHalfSize(pad);
  const hasGeom = hw > 0 || hh > 0;
  const extent = Math.max(hw, hh, 0.5);
  const margin = Math.max(0.25, extent * 0.4);
  const hair = Math.max(0.015, extent / 40);

  return (
    <>
      {hasGeom && (
        <div className="pad-preview">
          <svg
            className="land"
            viewBox={`${-(hw + margin)} ${-(hh + margin)} ${(hw + margin) * 2} ${(hh + margin) * 2}`}
            role="img"
            aria-label={`Pad ${name}`}
          >
            <title>{`Pad ${name}`}</title>
            <g className="pads">
              <PadCopper pad={pad} hair={hair} />
            </g>
          </svg>
        </div>
      )}
      {facts.length === 0 ? (
        <p className="empty">No pad attributes declared.</p>
      ) : (
        <dl className="api-facts">
          {facts.map((fact) => (
            <div key={fact.name}>
              <dt>{fact.name}</dt>
              <dd className="mono">{fact.value}</dd>
            </div>
          ))}
        </dl>
      )}
    </>
  );
}

function TraitDetail({
  name,
  version,
  doc,
  item,
  impls,
}: {
  name: string;
  version: string;
  doc: ApiDocs;
  item: Extract<ApiDocsItem, { kind: "trait" }>;
  impls: ApiDocsImpl[];
}) {
  const t = item.trait;
  const superTraits = asArray(t.super_traits);
  const pins = asArray(t.pins);
  const specs = asArray(t.specs);
  const implementors = impls.filter((impl) => impl?.trait === item.fq);

  return (
    <>
      {t.designator_prefix && (
        <p className="t-small muted">
          Designator prefix <code>{t.designator_prefix}</code>
        </p>
      )}
      {superTraits.length > 0 && (
        <>
          <h3 className="t-label">Super traits</h3>
          <ul className="list">
            {superTraits.map((st) => (
              <li key={st}>
                <FqRef fq={st} doc={doc} name={name} version={version} />
              </li>
            ))}
          </ul>
        </>
      )}
      {pins.length > 0 && (
        <>
          <h3 className="t-label">Pins ({pins.length})</h3>
          <div className="dense dense--stack">
            <table className="tbl tbl--data">
              <thead>
                <tr>
                  <th scope="col">Pin</th>
                  <th scope="col">Obligation</th>
                </tr>
              </thead>
              <tbody>
                {pins.map((pin) => (
                  <tr key={pin?.name}>
                    <th scope="row">{pin?.name}</th>
                    <td data-label="Obligation">{pin?.obligation}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
      {specs.length > 0 && (
        <>
          <h3 className="t-label">Specs ({specs.length})</h3>
          <div className="dense dense--stack">
            <table className="tbl tbl--data">
              <thead>
                <tr>
                  <th scope="col">Spec</th>
                  <th scope="col">Type</th>
                </tr>
              </thead>
              <tbody>
                {specs.map((spec) => (
                  <tr key={spec?.name}>
                    <th scope="row">{spec?.name}</th>
                    <td data-label="Type" className="mono">
                      {spec?.type}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
      <h3 className="t-label">Implementors ({implementors.length})</h3>
      {implementors.length === 0 ? (
        <p className="empty">No devices in this package implement this trait.</p>
      ) : (
        <ul className="list">
          {implementors.map((impl) => (
            <li key={impl.device}>
              <FqRef fq={impl.device} doc={doc} name={name} version={version} />
            </li>
          ))}
        </ul>
      )}
    </>
  );
}

function CircuitDetail({
  name,
  version,
  doc,
  keyword,
  itemName,
  body,
  bodySource,
  ports,
}: {
  name: string;
  version: string;
  doc: ApiDocs;
  keyword: "fn" | "subdesign" | "design";
  itemName: string;
  body: FnDoc | SubdesignDoc;
  bodySource?: string;
  ports?: { name: string; obligation: string }[];
}) {
  const insts = asArray(body.insts) as InstDoc[];
  const calls = asArray(body.calls);
  const portList = asArray(ports);
  const nets = netCount(body.nets);

  return (
    <>
      <pre className="md-code" tabIndex={0} aria-label={`${itemName} signature`}>
        <code>{fnSignature(keyword, itemName, body)}</code>
      </pre>
      {portList.length > 0 && (
        <>
          <h3 className="t-label">Ports ({portList.length})</h3>
          <div className="dense dense--stack">
            <table className="tbl tbl--data">
              <thead>
                <tr>
                  <th scope="col">Port</th>
                  <th scope="col">Obligation</th>
                </tr>
              </thead>
              <tbody>
                {portList.map((port) => (
                  <tr key={port?.name}>
                    <th scope="row">{port?.name}</th>
                    <td data-label="Obligation">{port?.obligation}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
      {bodySource !== undefined ? (
        <>
          <h3 className="t-label">Canonical body source</h3>
          <figure className="code">
            <pre tabIndex={0} aria-label={`${itemName} body source`}>
              <code>{bodySource}</code>
            </pre>
          </figure>
        </>
      ) : (
        nets !== null && (
          <p className="t-small muted">
            {nets} net statement{nets === 1 ? "" : "s"} in the body.
          </p>
        )
      )}
      {insts.length > 0 && (
        <>
          <h3 className="t-label">Instances ({insts.length})</h3>
          <div className="dense dense--stack">
            <table className="tbl tbl--data">
              <thead>
                <tr>
                  <th scope="col">Name</th>
                  <th scope="col">Device</th>
                  <th scope="col">Arguments</th>
                  <th scope="col">Variant</th>
                </tr>
              </thead>
              <tbody>
                {insts.map((inst, index) => (
                  <tr key={`${inst?.name}-${index}`}>
                    <th scope="row">{inst?.name}</th>
                    <td data-label="Device" className="mono">
                      <FqRef fq={inst?.type} doc={doc} name={name} version={version} />
                    </td>
                    <td data-label="Arguments" className="mono">
                      {Array.isArray(inst?.args) && inst.args.length > 0
                        ? inst.args.join(", ")
                        : "—"}
                    </td>
                    <td data-label="Variant" className="mono">
                      {inst?.variant ?? "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
      {calls.length > 0 && (
        <>
          <h3 className="t-label">Calls ({calls.length})</h3>
          <ul className="list">
            {calls.map((call) => (
              <li key={call}>
                <FqRef fq={call} doc={doc} name={name} version={version} />
              </li>
            ))}
          </ul>
        </>
      )}
    </>
  );
}
