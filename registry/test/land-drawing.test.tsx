import { readFileSync } from "node:fs";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { ApiDocs } from "../src/ui/api";
import { padsByFq } from "../src/ui/apidocs-model";
import { Identifier, LandDrawing } from "../src/ui/land-drawing";
const doc = JSON.parse(readFileSync(new URL("../../site/tools/SOP8P65X490X110N.json", import.meta.url), "utf8")) as ApiDocs;
describe("data-derived land", () => {
  it("computes the four figures from the published footprint and pad data", () => {
    const item = doc.items!.find(i => i.kind === "footprint")!;
    if (item.kind !== "footprint")
      throw new Error("missing source footprint");
    const markup = renderToStaticMarkup(<LandDrawing item={item} pads={padsByFq(doc)} />);
    for (const figure of ["0.65", "4.35", "1.15", "0.45"])
      expect(markup).toContain(`>${figure}</text>`);
    expect(markup).toContain('<title');
    expect(markup).toContain('<desc');
    expect(markup.match(/pathLength="1"/g)).toHaveLength(8);
    const changed = structuredClone(doc);
    const pad = changed.items!.find(i => i.kind === "pad")!;
    if (pad.kind !== "pad")
      throw new Error("missing pad");
    pad.pad.size![1] = "0.46";
    expect(renderToStaticMarkup(<LandDrawing item={item} pads={padsByFq(changed)} />)).toContain('>0.46</text>');
  });
  it("never breaks a decimal underscore or a number", () => {
    expect(renderToStaticMarkup(<Identifier name="SOP8P65X490X110N" />)).toBe('SOP8<wbr/>P65<wbr/>X490<wbr/>X110<wbr/>N');
    const markup = renderToStaticMarkup(<Identifier name="KICAD_ST_WLCSP_80_3_5X3_27MM" />);
    expect(markup).toContain('80_3_5<wbr/>X3_27<wbr/>MM');
  });
});
