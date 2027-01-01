import React from "react";
import ReactDOM from "react-dom/client";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { RouterProvider } from "@tanstack/react-router";
import { retryUnlessClientError } from "./api";
import { router } from "./router";
// The token layer cohdl.org and the registry share. It only declares custom
// properties and two @font-face rules; a face is fetched when a rule first uses it.
import "../../../site/public/css/tokens.css";
import "../../../site/public/css/system.css";
import "./registry.css";

const queryClient = new QueryClient({
  defaultOptions: { queries: { retry: retryUnlessClientError } },
});
ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>
  </React.StrictMode>,
);
