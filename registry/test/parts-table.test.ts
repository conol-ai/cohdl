import { describe, expect, it } from "vitest";
import { partGroups } from "../src/ui/parts-table";
import type { ApiDocs, ApiDocsItem } from "../src/ui/api";
const part = (name: string, variant: string, pub = true): ApiDocsItem => ({
  kind: "part", name, fq: `pkg::${name}`, pub, module: "pkg", file: "src/main.cohdl", line: 1,
  part: { device: "pkg::Resistor", variant, primary: { fields: [{ name: "mfr", value: "Yageo" }], suppliers: [{ supplier: "lcsc", pn: "C1234", at: ["0", "0"], rotate: 0 }] } },
});
const doc: ApiDocs = { schema_version: 1, generator: "cohdl 0.11.0", package: { name: "pkg", version: "1.0.0", root: "pkg" }, items: [part("B", "R0402"), part("A", "R0201"), part("PRIVATE", "R0201", false)] };
describe("parts grouping and full-record filtering", () => {
  it("sorts real identities within device/variant groups and omits private parts", () => {
    expect(partGroups(doc, "").map(g => [g.name, g.rows.map(r => r.name)])).toEqual([["Resistor / R0201", ["A"]], ["Resistor / R0402", ["B"]]]);
  });
  it("searches supplier bindings and manufacturer text without changing the original groups", () => {
    expect(partGroups(doc, "c1234").flatMap(g => g.rows).map(r => r.name)).toEqual(["A", "B"]);
    expect(partGroups(doc, "YAGEO").flatMap(g => g.rows)).toHaveLength(2);
    expect(partGroups(doc, "no-match")).toEqual([]);
    expect(partGroups(doc, "").flatMap(g => g.rows)).toHaveLength(2);
  });
});
