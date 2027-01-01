import { describe, expect, it } from "vitest";
import { loadPackageIndex } from "../src/ui/index-model";
import type { SearchResponse, SearchRow } from "../src/ui/api";
const row = (name: string) => ({ name }) as SearchRow;
describe("complete index", () => {
  it("reads successive pages and the empty terminal page", async () => {
    const offsets: number[] = [];
    const pages: SearchResponse[] = [
      { results: [row("a"), row("b")], total: 3, truncated: true },
      { results: [row("c")], total: 3, truncated: false },
      { results: [], total: 3, truncated: false },
    ];
    expect((await loadPackageIndex(async (offset) => { offsets.push(offset); return pages.shift()!; })).map(r => r.name)).toEqual(["a", "b", "c"]);
    expect(offsets).toEqual([0, 2, 3]);
  });
  it.each([
    [{ results: [], total: 3, truncated: true }],
    [{ results: [row("a")], total: 2, truncated: true }, { results: [], total: 2, truncated: false }],
    [{ results: [row("a")], total: 2, truncated: true }, { results: [row("b")], total: 3, truncated: true }],
    [{ results: [row("a"), row("a")], total: 2, truncated: false }],
    [{ results: [row("a")], total: 2, truncated: false }],
  ])("rejects incomplete or inconsistent pages %#", async (...pages) => {
    await expect(loadPackageIndex(async () => pages.shift() as SearchResponse)).rejects.toThrow();
  });
});
