import { describe, expect, it } from "vitest";
import { ownsPartsScroll } from "../src/ui/parts-place";
describe("single scroll owner", () => {
  it("reserves window/pane restoration for the real passive parts view", () => {
    expect(ownsPartsScroll("/package/passive", { view: "api", cols: "all", filter: "0402" })).toBe(true);
    expect(ownsPartsScroll("/package/passive", { view: "api", cols: "identity" })).toBe(true);
  });
  it("leaves overview, individual declarations and other documents to the router", () => {
    for (const [path, search] of [["/", {}], ["/package/passive", {}], ["/package/passive", { view: "api", item: "passive::Part" }], ["/package/passive", { view: "api", land: "src:Land" }], ["/package/@contrib/rtc", { view: "api" }]] as const) {
      expect(ownsPartsScroll(path, search)).toBe(false);
    }
  });
});
