// A read-only projection of the existing compiler sidecar. No second stored
// identity or generated inventory: replacing a sidecar changes this view too.
export function projectLands(value: unknown) {
  if (!value || typeof value !== "object") throw new Error("invalid API document");
  const doc = value as Record<string, unknown>;
  if (!doc.package || !Array.isArray(doc.items)) throw new Error("invalid API document");
  const items = doc.items.filter(i => i && typeof i === "object") as Record<string, unknown>[];
  const counts: Record<string, number> = {};
  for (const item of items) if (typeof item.kind === "string") counts[item.kind] = (counts[item.kind] ?? 0) + 1;
  const geometry = (item: Record<string, unknown>) => item.kind === "pad" || item.kind === "footprint";
  return {
    schema_version: doc.schema_version,
    generator: doc.generator,
    package: doc.package,
    dependencies: doc.dependencies,
    items: [...items.filter(geometry), ...items.filter(i => i.kind === "part").slice(0, 3)],
    foreign: Array.isArray(doc.foreign) ? doc.foreign.filter(i => i && typeof i === "object").filter(geometry) : [],
    summary: counts,
  };
}
