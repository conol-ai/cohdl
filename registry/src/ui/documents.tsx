// Inline reader for published RFC-017 package documents (R3).
// Renders Markdown and plain text safely via React elements (markdown.tsx)
// with same-version relative image/sibling link resolution, while preserving
// direct archive downloads for binary files and raw text.
import React, { useEffect, useState } from "react";
import { docUrl, useDocText, type VersionRow } from "./api";
import { Markdown } from "./markdown";
import { ErrorState, Loading } from "./registry-pages";

export function isTextDoc(path: string): boolean {
  return /\.(md|markdown|txt)$/i.test(path);
}

export function isMarkdownDoc(path: string): boolean {
  return /\.(md|markdown)$/i.test(path);
}

export function pickFirstDoc(docs: readonly string[]): string | null {
  if (docs.length === 0) return null;
  const readme = docs.find((d) => /(^|\/)readme\.(md|markdown|txt)$/i.test(d));
  return readme ?? docs.find(isTextDoc) ?? docs[0];
}

export function resolveDocPath(
  pkg: string,
  version: string,
  activePath: string,
  relPath: string,
): string | null {
  const dir = activePath.includes("/")
    ? activePath.slice(0, activePath.lastIndexOf("/") + 1)
    : "";
  const joined = `${dir}${relPath}`.split("/").reduce<string[]>((acc, seg) => {
    if (seg === "." || seg === "") return acc;
    if (seg === "..") {
      acc.pop();
      return acc;
    }
    acc.push(seg);
    return acc;
  }, []);
  return joined.length > 0 ? docUrl(pkg, version, joined.join("/")) : null;
}

function siblingTarget(event: React.MouseEvent, docs: readonly string[]): string | null {
  const anchor = (event.target as HTMLElement).closest("a");
  const href = anchor?.getAttribute("href");
  if (!href?.startsWith("/api/doc?")) return null;
  const target = new URLSearchParams(href.slice(href.indexOf("?") + 1)).get("path");
  if (target && docs.includes(target) && isTextDoc(target)) return target;
  return null;
}

export function ReadmeView({
  name,
  version,
  path,
  docs,
  onOpenDoc,
}: {
  name: string;
  version: string;
  path: string;
  docs: readonly string[];
  onOpenDoc?: (target: string) => void;
}) {
  const text = useDocText(name, version, path);
  const resolve = (rel: string) => resolveDocPath(name, version, path, rel);
  const onClick = (event: React.MouseEvent) => {
    if (!onOpenDoc) return;
    const target = siblingTarget(event, docs);
    if (target) {
      event.preventDefault();
      onOpenDoc(target);
    }
  };

  if (text.isPending) return <Loading>Loading {path}…</Loading>;
  if (text.isError)
    return (
      <ErrorState
        title={`Could not load ${path}`}
        error={text.error}
        retry={() => text.refetch()}
      />
    );
  if (!text.data || text.data.trim() === "")
    return (
      <p className="empty">
        <span className="mono">{path}</span> is empty.
      </p>
    );
  return (
    <article className="doc-article" onClick={onClick}>
      {isMarkdownDoc(path) ? (
        <Markdown source={text.data} resolve={resolve} />
      ) : (
        <pre className="md-code" tabIndex={0} aria-label={path}>
          <code>{text.data}</code>
        </pre>
      )}
    </article>
  );
}

export function DocumentsView({
  name,
  version,
  initialPath,
}: {
  name: string;
  version: VersionRow;
  initialPath?: string | null;
}) {
  const docs = version.docs;
  const [selected, setSelected] = useState<string | null>(initialPath ?? null);
  useEffect(() => {
    setSelected(initialPath && docs.includes(initialPath) ? initialPath : null);
  }, [version.version, initialPath, docs]);

  const active = selected && docs.includes(selected) ? selected : pickFirstDoc(docs);
  const text = useDocText(name, version.version, active && isTextDoc(active) ? active : null);

  if (docs.length === 0 || !active) {
    return (
      <div className="wrap">
        <p className="empty">
          No reference documents were published with {name} {version.version}.
        </p>
      </div>
    );
  }

  const resolve = (rel: string) => resolveDocPath(name, version.version, active, rel);
  const onLinkClick = (event: React.MouseEvent) => {
    const target = siblingTarget(event, docs);
    if (target) {
      event.preventDefault();
      setSelected(target);
    }
  };

  const body = (
    <>
      <div className="doc-head">
        <h2 className="mono-title">{active}</h2>
        <a
          className="t-small"
          href={docUrl(name, version.version, active)}
          rel="noopener noreferrer"
          target="_blank"
        >
          Download raw file
        </a>
      </div>
      {!isTextDoc(active) ? (
        <div className="flow">
          <p className="muted">
            This file is served directly from the immutable {version.version} archive.
          </p>
          <div className="actions">
            <a
              className="btn btn--sec"
              href={docUrl(name, version.version, active)}
              rel="noopener noreferrer"
              target="_blank"
            >
              Download {active}
            </a>
          </div>
        </div>
      ) : text.isPending ? (
        <Loading>Loading {active}…</Loading>
      ) : text.isError ? (
        <ErrorState
          title={`Could not load ${active}`}
          error={text.error}
          retry={() => text.refetch()}
        />
      ) : !text.data || text.data.trim() === "" ? (
        <p className="empty">
          <span className="mono">{active}</span> is empty.
        </p>
      ) : isMarkdownDoc(active) ? (
        <article className="doc-article" onClick={onLinkClick}>
          <Markdown source={text.data} resolve={resolve} />
        </article>
      ) : (
        <article className="doc-article">
          <pre className="md-code" tabIndex={0} aria-label={active}>
            <code>{text.data}</code>
          </pre>
        </article>
      )}
    </>
  );

  if (docs.length === 1) {
    return (
      <div className="wrap grid work">
        <section className="ov__main">{body}</section>
      </div>
    );
  }

  return (
    <div className="wrap grid work">
      <aside className="explorer">
        <h2>Documents ({docs.length})</h2>
        <nav aria-label={`Documents in ${name} ${version.version}`}>
          <ul className="list">
            {docs.map((path) => (
              <li key={path}>
                <button
                  type="button"
                  className="doc-pick"
                  aria-current={path === active ? "true" : undefined}
                  onClick={() => setSelected(path)}
                >
                  <span className="list__name">{path}</span>
                </button>
              </li>
            ))}
          </ul>
        </nav>
      </aside>
      <section className="detail">{body}</section>
    </div>
  );
}
