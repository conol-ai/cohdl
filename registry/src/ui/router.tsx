// The registered router: the route tree, and what stands in when a route is
// not found or throws. It is a module of its own so a test can read what is
// actually registered (L4 (i)) without mounting the application; `main.tsx`
// stays the one file that imports a stylesheet.
import { createRouter } from "@tanstack/react-router";
import { ownsPartsScroll } from "./parts-place";
import { RouteErrorPanel, routeTree } from "./routes";
import { parseCatalogueUrlSearch, stringifyCatalogueSearch } from "./catalogue-model";

export const router = createRouter({
  routeTree,
  defaultErrorComponent: RouteErrorPanel,
  // Exactly one owner: skip the router's onRendered reset for the table.
  scrollRestoration: ({ location }) => !ownsPartsScroll(location.pathname, location.search),
  // Repeatable class filters are part of the public `/search` URL contract.
  stringifySearch: (search) => stringifyCatalogueSearch(search),
  parseSearch: parseCatalogueUrlSearch,
});

declare module "@tanstack/react-router" {
  interface Register {
    router: typeof router;
  }
}
