// What the registry's pages that are not the catalogue share
// (design/phase-three.md section 4): one frame, one title form, the labelled
// field, the install strip and the administration tabs. A page's layout is a
// class on its own root; the shell and the route table know nothing of it.
import React, { useEffect } from "react";
import { Link } from "@tanstack/react-router";
import { Copy } from "./registry-pages";

/// `<what the page is> — CoHDL registry`. The index alone is `CoHDL registry`.
export function useTitle(what: string) {
  useEffect(() => { document.title = `${what} — CoHDL registry`; }, [what]);
}

/// The frame: the wrap, one `h1` at the Section step from column 1, at most
/// one sentence or one line of facts under it, then the content.
export function Page({ heading, lead, facts, children }: {
  heading: string;
  lead?: React.ReactNode;
  facts?: React.ReactNode;
  children?: React.ReactNode;
}) {
  return <div className="wrap page">
    <h1 className="t-title">{heading}</h1>
    {lead && <p className="page__lead">{lead}</p>}
    {facts}
    {children}
  </div>;
}

/// A label one hair above its control, and at most one line under it: the
/// error when there is one, the help otherwise.
export function Field({ id, label, help, error, mono = false, ...input }: {
  id: string;
  label: string;
  help?: string;
  error?: string;
  mono?: boolean;
} & Omit<React.InputHTMLAttributes<HTMLInputElement>, "id">) {
  const note = error ?? help;
  return <div className="lf">
    <label className="t-label" htmlFor={id}>{label}</label>
    <div className={`field${mono ? " field--mono" : ""}${error ? " field--bad" : ""}`}>
      <input id={id} aria-invalid={error ? true : undefined} aria-describedby={note ? `${id}-note` : undefined} {...input} />
    </div>
    {note && <p id={`${id}-note`} className={`lf__note${error ? " lf__note--bad" : ""}`}>{note}</p>}
  </div>;
}

export function TextArea({ id, label, error, ...area }: {
  id: string;
  label: string;
  error?: string;
} & Omit<React.TextareaHTMLAttributes<HTMLTextAreaElement>, "id">) {
  return <div className="lf">
    <label className="t-label" htmlFor={id}>{label}</label>
    <textarea id={id} className="area" aria-invalid={error ? true : undefined} aria-describedby={error ? `${id}-note` : undefined} {...area} />
    {error && <p id={`${id}-note`} className="lf__note lf__note--bad">{error}</p>}
  </div>;
}

/// The install strip: a command, or a token, and the button that copies it.
/// A value that cannot fit one line wraps, and its button stretches with it.
export function Command({ label, value, wrap = false, chip }: {
  label: string;
  value: string;
  wrap?: boolean;
  chip?: React.ReactNode;
}) {
  return <div className="lf">
    <p className="lf__label"><span className="t-label">{label}</span>{chip}</p>
    <div className={`cmd${wrap ? " cmd--wrap" : ""}`}>
      <code>{value}</code>
      <Copy value={value} />
    </div>
  </div>;
}

/// The two administration pages, as tabs that are links.
export function AdminTabs({ current }: { current: "publishers" | "requests" }) {
  return <nav className="tabs" aria-label="Registry administration">
    <Link to="/admin" activeOptions={{ exact: true, includeSearch: false }} aria-current={current === "publishers" ? "page" : undefined}>Publishers</Link>
    <Link to="/admin/requests" activeOptions={{ exact: true, includeSearch: false }} aria-current={current === "requests" ? "page" : undefined}>Component requests</Link>
  </nav>;
}

export const day = (value: string) => {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : date.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
};
