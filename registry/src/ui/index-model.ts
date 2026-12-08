import type { SearchResponse, SearchRow } from "./api";
// Walk until an empty terminal page, even when the first page says complete.
// A changed total, duplicate identity or premature end is visible failure.
export async function loadPackageIndex(read: (offset: number) => Promise<SearchResponse>): Promise<SearchRow[]> {
  const rows: SearchRow[] = [];
  const names = new Set<string>();
  let total: number | undefined;
  for (; ;) {
    const page = await read(rows.length);
    if (!Number.isSafeInteger(page.total) || page.total < 0 || !Array.isArray(page.results))
      throw new Error("Invalid package listing response.");
    total ??= page.total;
    if (page.total !== total)
      throw new Error("Package listing total changed while loading; try again.");
    if (page.results.length === 0) {
      if (page.truncated || rows.length !== total)
        throw new Error(`Incomplete package index: received ${rows.length} of ${total}.`);
      return rows;
    }
    for (const row of page.results) {
      if (!row.name || names.has(row.name))
        throw new Error(`Duplicate package in listing: ${row.name}.`);
      names.add(row.name);
      rows.push(row);
    }
    if (rows.length > total || page.truncated !== (rows.length < total))
      throw new Error(`Package listing disagrees with total ${total}.`);
  }
}
