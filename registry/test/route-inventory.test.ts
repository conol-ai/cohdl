import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { router } from "../src/ui/router";

/// L4 (i): the sweep's routes are the registered ones. The inventory is read
/// from the built router -- every route `addChildren` actually registered,
/// however its path was written -- plus the two components that stand in when
/// no route matches or one throws. Nothing here reads the text of routes.tsx:
/// `const ninth = "/ninth"; createRoute({ path: ninth })` has no `path:`
/// literal to find, and is a route all the same.
function registered(): string[] {
  const identities = new Set<string>();
  for (const route of Object.values(router.routesById) as { id: string; fullPath: string }[])
    if (route.id !== "__root__") identities.add(route.fullPath);
  if (router.routeTree.options.notFoundComponent) identities.add("(not found)");
  if (router.options.defaultErrorComponent) identities.add("(route error)");
  return [...identities].sort();
}

/// The first column of the case list the design pins: one line a case, route
/// pattern, state, viewport, tab-separated.
function cased(): string[] {
  const text = readFileSync(new URL("../../design/tools/phase3-cases.txt", import.meta.url), "utf8");
  return [...new Set(text.split("\n").filter(Boolean).map((line) => line.split("\t")[0]))].sort();
}

describe("route inventory", () => {
  it("every registered route has a case, and every case a registered route", () => {
    const routes = registered(), cases = cased();
    // Compared by name, never by count: the failure says which route.
    expect({
      "registered with no case": routes.filter((route) => !cases.includes(route)),
      "cased but not registered": cases.filter((route) => !routes.includes(route)),
    }).toEqual({ "registered with no case": [], "cased but not registered": [] });
  });

  it("finds the ten identities there are today", () => {
    expect(registered()).toEqual([
      "(not found)", "(route error)", "/", "/account", "/admin", "/admin/requests",
      "/docs", "/package/$", "/packages", "/request",
    ]);
  });
});
