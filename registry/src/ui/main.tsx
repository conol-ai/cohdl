import React from "react";
import ReactDOM from "react-dom/client";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { RouterProvider, createRouter } from "@tanstack/react-router";
import { ownsPartsScroll } from "./parts-place";
import { retryUnlessClientError } from "./api";
import { RouteErrorPanel, routeTree } from "./routes";
import { parseCatalogueUrlSearch, stringifyCatalogueSearch } from "./catalogue-model";
// The token layer cohdl.org and the registry share. It only declares custom
// properties and two @font-face rules; a face is fetched when a rule first uses it.
import "../../../site/public/css/tokens.css";
import "../../../site/public/css/system.css";
import "./registry.css";

const queryClient = new QueryClient({
  defaultOptions: { queries: { retry: retryUnlessClientError } },
});
const router = createRouter({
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

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>
  </React.StrictMode>,
);
