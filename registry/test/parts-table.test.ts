import { describe, expect, it } from "vitest";
import { partGroups } from "../src/ui/parts-table";
import type { ApiDocs, ApiDocsItem } from "../src/ui/api";
const part = (name: string, variant: string, pub = true, pn = "C1234"): ApiDocsItem => ({
  kind: "part", name, fq: `pkg::${name}`, pub, module: "pkg", file: "src/main.cohdl", line: 1,
  part: { device: "pkg::Resistor", variant, primary: { fields: [{ name: "mfr", value: "Yageo" }], suppliers: [{ supplier: "lcsc", pn, at: ["0", "0"], rotate: 0 }] } },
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
// The index concatenates a group's records, so the two ways that can go wrong
// are a hit spanning a boundary and a record that carries the separator.
describe("concatenated search index cannot match across records", () => {
  const many: ApiDocs = { ...doc, items: ["D", "C", "B", "A"].map((name, i) => part(name, "R0402", true, `C100${i}`)) };
  it("keeps every record its own haystack", () => {
    // Four same-variant parts are one group, so these records are adjacent.
    expect(partGroups(many, "").map(g => g.rows.map(r => r.name))).toEqual([["A", "B", "C", "D"]]);
    // The last two characters of one record and the first of the next: `}` `{`.
    // Without a separator this would match three of the four boundaries.
    expect(partGroups(many, "}{")).toEqual([]);
    expect(partGroups(many, '"}{"')).toEqual([]);
    // A real whole-record substring still matches, once per row. The parts are
    // declared D, C, B, A and numbered C1000..C1003 in that order, so C1002 is
    // B — which is also a check that rows keep their sorted identity.
    expect(partGroups(many, "c1002").flatMap(g => g.rows).map(r => r.name)).toEqual(["B"]);
    expect(partGroups(many, "r0402").flatMap(g => g.rows).map(r => r.name)).toEqual(["A", "B", "C", "D"]);
  });
  it("search text carries no literal separator, and a query holding one matches nothing", () => {
    const nul: ApiDocs = { ...doc, items: [part("NUL", "R0402", true, "C\u00001")] };
    // JSON.stringify escapes U+0000; the record holds the six characters.
    expect(JSON.stringify(nul.items![0])).not.toContain("\u0000");
    expect(partGroups(nul, "\\u00001").flatMap(g => g.rows).map(r => r.name)).toEqual(["NUL"]);
    expect(partGroups(nul, "\u0000")).toEqual([]);
    expect(partGroups(many, "r0402\u0000")).toEqual([]);
  });
  it("returns the same rows in the same order as a per-record scan", () => {
    const scan = (filter: string) => partGroups(many, "")
      .map(g => ({ name: g.name, rows: g.rows.filter(r => JSON.stringify(r).toLowerCase().includes(filter.toLowerCase())) }))
      .filter(g => g.rows.length > 0);
    for (const filter of ["", "c100", "C1003", "yageo", "r0402", "lcsc", "zzz", "A"])
      expect(partGroups(many, filter).map(g => [g.name, g.rows.map(r => r.fq)]))
        .toEqual((filter ? scan(filter) : partGroups(many, "")).map(g => [g.name, g.rows.map(r => r.fq)]));
  });
});
