import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { ApiDocs, ApiDocsItem } from "../src/ui/api";
import { Explorer } from "../src/ui/api-explorer";

const device = (name: string) => ({
  kind: "device", name, fq: `diode::${name}`, pub: true,
  device: { designator_prefix: "D", variants: [], generics: [], pins: [], specs: [] },
});
const part = (name: string, of: string, footprint: string, mpn = name) => ({
  kind: "part", name, fq: `diode::${name}`, pub: true,
  part: {
    device: `diode::${of}`, args: [],
    primary: { fields: [{ name: "mfr", value: "Acme" }, { name: "mpn", value: mpn }], footprint },
    alts: [],
  },
});
const docOf = (items: unknown[]) => ({
  schema_version: 1,
  package: { name: "diode", version: "0.2.9", root: "diode" },
  dependencies: [{ name: "@acme/sod", version: "0.3.3", root: "acme_sod" }],
  items, impls: [], foreign: [],
}) as unknown as ApiDocs;
const render = (doc: ApiDocs, fq: string) =>
  renderToStaticMarkup(
    <QueryClientProvider client={new QueryClient()}>
      <Explorer
        name="diode" version="0.2.9" doc={doc}
        selected={doc.items?.find((i: ApiDocsItem) => i.fq === fq)}
        onSyncFilter={() => {}} onClearSelection={() => {}}
      />
    </QueryClientProvider>,
  );

const SOD = "/package/%40acme/sod?version=0.3.3&amp;view=api&amp;item=acme_sod%3A%3ASOD123";
const LOCAL = "/package/diode?version=0.2.9&amp;view=api&amp;item=diode%3A%3AFP_OWN";

describe("a part's footprint link", () => {
  const doc = docOf([device("D1"), part("P1", "D1", "acme_sod::SOD123"), part("P2", "D1", "diode::FP_OWN")]);

  it("opens the footprint in the library that owns it, at the pinned version", () => {
    const html = render(doc, "diode::P1");
    // The approved-vendors column and the Footprint section.
    expect(html.split(`href="${SOD}"`)).toHaveLength(3);
    expect(html).not.toContain('href="/package/%40acme/sod"');
  });

  it("stays in this package for a footprint of its own", () => {
    expect(render(doc, "diode::P2").split(`href="${LOCAL}"`)).toHaveLength(3);
  });
});

describe("a device's parts", () => {
  it("lists each bound part with its maker, MPN and footprint, and no others", () => {
    const html = render(
      docOf([device("D1"), device("D2"), part("P1", "D1", "acme_sod::SOD123", "MPN-1"), part("X9", "D2", "diode::FP_OWN", "MPN-9")]),
      "diode::D1",
    );
    const detail = html.slice(html.indexOf("Parts (1)"));
    expect(detail).toContain('href="/package/diode?version=0.2.9&amp;view=api&amp;item=diode%3A%3AP1"');
    expect(detail).toContain("Acme");
    expect(detail).toContain("MPN-1");
    expect(detail).toContain(`href="${SOD}"`);
    expect(detail).not.toContain("MPN-9");
  });

  it("says so when no part uses the device", () => {
    expect(render(docOf([device("D1")]), "diode::D1")).toContain("No part in this package uses this device.");
  });

  it("renders a long list in steps", () => {
    const many = Array.from({ length: 200 }, (_, i) => part(`P${i}`, "D1", "diode::FP_OWN", `MPN-${i}-`));
    const html = render(docOf([device("D1"), ...many]), "diode::D1");
    expect(html).toContain("Parts (200)");
    expect(html.match(/MPN-\d+-/g)).toHaveLength(25);
    expect(html).toContain("Show 100 more (175 left)");
  });
});
