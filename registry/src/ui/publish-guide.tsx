// /docs, the nav's "Publish" (design/phase-three.md 5.2): the six steps from
// an account to a published version, and what a consumer then pins. The page
// is static; it sends no request and is the same for everyone.
import React from "react";
import { Link } from "@tanstack/react-router";
import { Copy } from "./registry-pages";
import { Page, useTitle } from "./page";

/// A manifest that would publish: it carries `license`, which the registry
/// requires.
const MANIFEST = `[package]
name = "@contrib/your-name"
version = "1.0.0"
license = "MIT"
description = "What the package gives a design."
repository = "https://github.com/you/your-name"`;

const SECTIONS = [
  ["access", "Get access"],
  ["namespace", "Choose a name"],
  ["manifest", "Write the manifest"],
  ["documents", "Attach documents"],
  ["publish", "Publish a version"],
  ["consume", "Use a published version"],
] as const;

function Strip({ value }: { value: string }) {
  return <div className="cmd">
    <code>{value}</code>
    <Copy value={value} />
  </div>;
}

export function PublishGuide() {
  useTitle("Publishing a package");
  const heading = (id: typeof SECTIONS[number][0]) => <h2 className="t-sub">{SECTIONS.find(([key]) => key === id)![1]}</h2>;
  return <Page heading="Publishing a package" lead="From an account to a published version, and what a project that uses the package then pins.">
    <div className="grid work guide">
      <nav className="side" aria-label="On this page">
        <ul>{SECTIONS.map(([id, title]) => <li key={id}><a href={`#${id}`}>{title}</a></li>)}</ul>
      </nav>
      <div className="detail--read">
        <section id="access" className="flow">
          {heading("access")}
          <p>Create an account, then create a CLI token on the <Link to="/account">account page</Link>. Give the token to the command line:</p>
          <Strip value="cohdl login" />
        </section>
        <section id="namespace" className="flow">
          {heading("namespace")}
          <p>The form of a package’s name says who may publish it. Nothing in a manifest overrides that.</p>
          <table className="tbl tbl--read">
            <thead>
              <tr><th scope="col">Name</th><th scope="col">Who may publish</th><th scope="col">How that is established</th></tr>
            </thead>
            <tbody>
              <tr>
                <th scope="row"><span className="mono">name</span></th>
                <td>CoHDL’s maintainers.</td>
                <td>The account is marked official.</td>
              </tr>
              <tr>
                <th scope="row"><span className="mono">@brand/name</span></th>
                <td>The manufacturer.</td>
                <td>A maintainer verifies the claim and grants the namespace to the manufacturer’s account.</td>
              </tr>
              <tr>
                <th scope="row"><span className="mono">@contrib/name</span></th>
                <td>Anyone.</td>
                <td>Signing in.</td>
              </tr>
            </tbody>
          </table>
        </section>
        <section id="manifest" className="flow">
          {heading("manifest")}
          <p><code>cohdl.toml</code> names the package inside its archive. Its name and exact version must match what is published. <code>license</code> is required; <code>description</code> and <code>repository</code> are optional.</p>
          <div className="code">
            <div className="code__bar"><b>cohdl.toml</b></div>
            <pre><code>{MANIFEST}</code></pre>
          </div>
        </section>
        <section id="documents" className="flow">
          {heading("documents")}
          <p>Every <code>#[doc("path")]</code> reference is indexed with the version. Markdown and text are rendered on the package’s page; PDFs, figures and other files stay downloadable from the archive. Paths are relative to the package, so a link from one document to another resolves within the same version.</p>
        </section>
        <section id="publish" className="flow">
          {heading("publish")}
          <Strip value="cohdl publish" />
          <p>The registry reads the manifest again, checks that the account may publish under the name, and computes the content hash itself. A published version is never replaced.</p>
        </section>
        <section id="consume" className="flow">
          {heading("consume")}
          <Strip value="cohdl add <name>@<version>" />
          <p>A dependency is one exact version, never a range. <code>cohdl install</code> fetches what the lock file names on a fresh clone; <code>cohdl update</code> moves a pin when you mean to.</p>
        </section>
      </div>
    </div>
  </Page>;
}
