import { describe, expect, it } from "vitest";
import type { LandBodyDoc } from "../src/ui/api";
import {
  footprintForLand,
  landKey,
  landStatus,
  parseLandParam,
  summariseLands,
  viewableLandKeys,
} from "../src/ui/lands-model";

const step = (name: string, file = "src/a.cohdl"): LandBodyDoc => ({
  file,
  name,
  state: "model",
  path: `models/${name}.step`,
  transform: { at: [0, 0, 0], rotate: [0, 0, 0] },
  blob: { offset: 512, size: 100 },
  viewable: true,
});
const vrml = (name: string): LandBodyDoc => ({
  file: "src/a.cohdl",
  name,
  state: "model",
  path: `models/${name}.wrl`,
  transform: null,
  blob: { offset: 1024, size: 100 },
  viewable: false,
});
const missing = (name: string): LandBodyDoc => ({
  file: "src/a.cohdl",
  name,
  state: "model",
  path: `models/${name}.step`,
  transform: null,
  blob: null,
  viewable: false,
});
const noBody = (name: string): LandBodyDoc => ({
  file: "src/a.cohdl",
  name,
  state: "no-body",
  reason: "The maker publishes no body.",
  record: `models/${name}.no-body.md`,
});
const pending = (name: string): LandBodyDoc => ({
  file: "src/a.cohdl",
  name,
  state: "pending",
  status_document: "docs/RELEASE-STATUS.md",
});
const none = (name: string): LandBodyDoc => ({ file: "src/a.cohdl", name, state: "none" });

describe("landStatus", () => {
  it("separates the three model outcomes from the three bodiless ones", () => {
    expect(landStatus(step("A"))).toBe("viewable");
    expect(landStatus(vrml("A"))).toBe("vrml");
    expect(landStatus(missing("A"))).toBe("file-missing");
    expect(landStatus(noBody("A"))).toBe("no-body");
    expect(landStatus(pending("A"))).toBe("pending");
    expect(landStatus(none("A"))).toBe("unstated");
  });
});

describe("summariseLands", () => {
  it("is empty for a package with no lands, and for a missing document", () => {
    expect(summariseLands({ lands: [] }).total).toBe(0);
    expect(summariseLands(undefined).rows).toEqual([]);
    expect(summariseLands(null).total).toBe(0);
  });

  it("states the count with number agreement", () => {
    expect(summariseLands({ lands: [step("A")] }).line).toBe("1 of 1 lands has a 3D body");
    expect(summariseLands({ lands: [pending("A")] }).line).toBe("The 1 land has no 3D body");
    expect(summariseLands({ lands: [pending("A"), noBody("B")] }).line).toBe(
      "None of the 2 lands has a 3D body",
    );
    expect(summariseLands({ lands: [step("A"), step("B"), noBody("C")] }).line).toBe(
      "2 of 3 lands have a 3D body",
    );
    expect(summariseLands({ lands: [step("A"), pending("B")] }).line).toBe(
      "1 of 2 lands has a 3D body",
    );
  });

  it("counts a VRML body as a body but not as viewable, and a missing file as neither", () => {
    const s = summariseLands({ lands: [vrml("A"), missing("B"), step("C")] });
    expect(s.withBody).toBe(2);
    expect(s.viewable).toBe(1);
    expect(s.total).toBe(3);
  });

  it("lists drawable bodies first and keeps the server's order within a state", () => {
    const s = summariseLands({
      lands: [noBody("A"), step("B"), pending("C"), none("D"), step("E"), vrml("F")],
    });
    expect(s.rows.map((r) => r.name)).toEqual(["B", "E", "F", "C", "A", "D"]);
  });

  it("carries what each row's link needs and says the state in words", () => {
    const s = summariseLands({ lands: [step("A"), noBody("B"), pending("C"), missing("D")] });
    const by = new Map(s.rows.map((r) => [r.name, r]));
    expect(by.get("A")).toMatchObject({
      key: "src/a.cohdl:A",
      path: "models/A.step",
      offset: 512,
      label: "3D body",
    });
    expect(by.get("B")).toMatchObject({
      record: "models/B.no-body.md",
      reason: "The maker publishes no body.",
      label: "No body, with a written reason",
    });
    expect(by.get("C")).toMatchObject({
      record: "docs/RELEASE-STATUS.md",
      label: "Pending: no body, no written reason",
    });
    expect(by.get("D")?.offset).toBeUndefined();
    expect(by.get("D")?.label).toBe("Body file missing from the archive");
  });

  it("skips malformed rows rather than throwing", () => {
    const lands = [null, { state: "model" }, step("A")] as unknown as LandBodyDoc[];
    expect(summariseLands({ lands }).rows.map((r) => r.name)).toEqual(["A"]);
    expect(summariseLands({ lands: "x" as unknown as LandBodyDoc[] }).total).toBe(0);
  });
});

describe("viewableLandKeys", () => {
  it("holds only lands the registry can draw, keyed by file and name", () => {
    const keys = viewableLandKeys({
      lands: [step("A"), step("A", "src/b.cohdl"), vrml("B"), pending("C")],
    });
    expect([...keys].sort()).toEqual(["src/a.cohdl:A", "src/b.cohdl:A"]);
    expect(keys.has(landKey("src/a.cohdl", "B"))).toBe(false);
  });
});

describe("parseLandParam", () => {
  it("accepts file:name", () => {
    expect(parseLandParam("src/s8050.cohdl:FP_JSCJ_SOT23")).toEqual({
      file: "src/s8050.cohdl",
      name: "FP_JSCJ_SOT23",
    });
  });

  it("rejects everything else", () => {
    for (const bad of [undefined, null, 1, true, "", "FP", ":FP", "src/a.cohdl:", "a b:FP",
      "src/a.cohdl:9FP", "src/a.cohdl:FP-1", "a:b:c", `${"x".repeat(241)}:FP`]) {
      expect(parseLandParam(bad)).toBeNull();
    }
  });
});

describe("footprintForLand", () => {
  const items = [
    null,
    { kind: "part", file: "src/a.cohdl", name: "FP", fq: "p::part" },
    { kind: "footprint", file: "src/b.cohdl", name: "FP", fq: "p::b::FP" },
    { kind: "footprint", file: "src/a.cohdl", name: "FP", fq: "p::FP" },
  ];

  it("matches kind, file and name together", () => {
    expect(footprintForLand(items, { file: "src/a.cohdl", name: "FP" })?.fq).toBe("p::FP");
    expect(footprintForLand(items, { file: "src/b.cohdl", name: "FP" })?.fq).toBe("p::b::FP");
  });

  it("finds nothing for a land the documents do not declare", () => {
    expect(footprintForLand(items, { file: "src/c.cohdl", name: "FP" })).toBeUndefined();
    expect(footprintForLand([], { file: "src/a.cohdl", name: "FP" })).toBeUndefined();
  });
});
