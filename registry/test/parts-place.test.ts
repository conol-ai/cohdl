import { describe, expect, it } from "vitest";
import { ownsPartsScroll } from "../src/ui/parts-place";
describe("single scroll owner", () => {
  it("reserves window/pane restoration for the parts view of every package", () => {
    expect(ownsPartsScroll("/package/passive", { view: "api", cols: "all", filter: "0402" })).toBe(true);
    for (const name of ["passive", "@contrib/rtc", "misc"]) {
      expect(ownsPartsScroll(`/package/${name}`, { view: "api", cols: "identity" })).toBe(true);
    }
  });
  it("leaves overview, individual declarations and other documents to the router", () => {
    for (const [path, search] of [["/", {}], ["/package/passive", {}], ["/package/passive", { view: "api", item: "passive::Part" }], ["/package/passive", { view: "api", land: "src:Land" }]] as const) {
      expect(ownsPartsScroll(path, search)).toBe(false);
    }
  });
});
