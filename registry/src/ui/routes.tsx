import { RegistryLayout, RegistryIndex, RegistryPackage, ErrorState } from "./registry-pages";
// Code-based TanStack Router route tree. The package route is a splat —
// scoped names (`@sparkfun/power`) contain a `/`. The table carries paths and
// components and nothing about appearance: a page's layout is a class on the
// page's own root.

import React from "react";
import {
  Link,
  createRootRoute,
  createRoute,
  useRouterState,
  type ErrorComponentProps,
} from "@tanstack/react-router";
import { parseLandParam } from "./lands-model";
import {
  parseCatalogueSearch,
} from "./catalogue-model";
import { Account } from "./account";
import { AdminPublishers } from "./admin";
import {
  AdminComponentRequestsPage,
  ComponentRequestPage,
} from "./component-requests";
import { Page, useTitle } from "./page";
import { PublishGuide } from "./publish-guide";

// ---------------------------------------------------------------------------

function Layout() { return <RegistryLayout />; }

/// The address matches nothing: say so, name it, and give the way back.
function NotFound() {
  useTitle("Not found");
  const path = useRouterState({ select: (state) => state.location.pathname });
  return <Page heading="Page not found">
    <p className="empty"><span className="mono">{path}</span> is not a page on the registry. <Link to="/">All packages</Link></p>
  </Page>;
}

/// The router's defaultErrorComponent (wired in router.tsx): any exception a
/// route throws while rendering lands here, inside the shell, instead of
/// unmounting the whole React root to a blank page.
export function RouteErrorPanel({ error }: ErrorComponentProps) {
  useTitle("Error");
  return <Page heading="Error">
    <ErrorState title="This page failed to render" error={error} retry={() => window.location.reload()} action="Reload" />
  </Page>;
}

const rootRoute = createRootRoute({ component: Layout, notFoundComponent: NotFound });

// ---------------------------------------------------------------------------

function Home() { return <RegistryIndex />; }

const homeRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: "/",
  validateSearch: (s: Record<string, unknown>): { q?: string; order?: "namespace" | "name" | "published" } => ({
    q: typeof s.q === "string" && s.q ? s.q : undefined,
    order: s.order === "namespace" || s.order === "name" || s.order === "published" ? s.order : undefined,
  }),
  component: Home,
});

function ComponentRequestRoute() {
  const { part } = requestRoute.useSearch();
  return <ComponentRequestPage initialPart={part} />;
}

const requestRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: "/request",
  validateSearch: (search: Record<string, unknown>): { part?: string } =>
    typeof search.part === "string" && search.part ? { part: search.part } : {},
  component: ComponentRequestRoute,
});

// ---------------------------------------------------------------------------

function Catalogue() { return <RegistryIndex />; }

const catalogRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: "/packages",
  validateSearch: (search: Record<string, unknown>): ReturnType<typeof parseCatalogueSearch> & { order?: "namespace" | "name" | "published" } => ({ ...parseCatalogueSearch(search),
    order: search.order === "namespace" || search.order === "name" || search.order === "published" ? search.order : undefined,
  }),
  component: Catalogue,
});

// ---------------------------------------------------------------------------

function PackagePage() { const { _splat } = packageRoute.useParams(); return <RegistryPackage name={_splat ?? ""} />; }

const packageRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: "/package/$",
  // API-explorer state is shareable: `view=api` (or a present `item`)
  // selects the API tab, `item` deep-links one declaration, `q`/`kind`
  // filter. `body=1` opens the selected footprint's 3D body; `land`
  // (`file:name`) names a footprint as `/api/models` does and is replaced by
  // its `item` once the API docs resolve it. Both mean nothing without a
  // footprint to apply to, so they are dropped unless one is named. Defaults
  // are canonically omitted.
  validateSearch: (
    search: Record<string, unknown>,
  ): {
    version?: string;
    view?: "api" | "versions" | "documents";
    cols?: "identity" | "sourcing" | "fab" | "all";
    filter?: string;
    item?: string;
    q?: string;
    kind?: string;
    land?: string;
    body?: 1;
  } => {
    const item = typeof search.item === "string" && search.item ? search.item : undefined;
    const land =
      !item && typeof search.land === "string" && parseLandParam(search.land)
        ? search.land
        : undefined;
    const body =
      (item || land) && (search.body === 1 || search.body === "1" || search.body === true)
        ? (1 as const)
        : undefined;
    return {
      version:
        typeof search.version === "string" && search.version ? search.version : undefined,
      view: search.view === "api" || search.view === "versions" || search.view === "documents" ? search.view : undefined,
      cols: search.cols === "identity" || search.cols === "sourcing" || search.cols === "fab" || search.cols === "all" ? search.cols : undefined,
      filter: typeof search.filter === "string" && search.filter ? search.filter : undefined,
      item,
      q: typeof search.q === "string" && search.q ? search.q : undefined,
      kind: typeof search.kind === "string" && search.kind ? search.kind : undefined,
      land,
      body,
    };
  },
  component: PackagePage,
});

// ---------------------------------------------------------------------------

function AccountRoute() {
  const { mode } = accountRoute.useSearch();
  return <Account mode={mode ?? "signin"} />;
}

const accountRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: "/account",
  // Signing in is the default and is omitted; creating an account is another
  // page, so it is another address and Back returns from it.
  validateSearch: (search: Record<string, unknown>): { mode?: "signup" } =>
    search.mode === "signup" ? { mode: "signup" } : {},
  component: AccountRoute,
});

function AdminRoute() {
  const { account } = adminRoute.useSearch();
  return <AdminPublishers account={account} />;
}

const adminRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: "/admin",
  // The selected account is part of the address.
  validateSearch: (search: Record<string, unknown>): { account?: number } => {
    const id = Number(search.account);
    return Number.isSafeInteger(id) && id > 0 ? { account: id } : {};
  },
  component: AdminRoute,
});

const adminRequestsRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: "/admin/requests",
  component: AdminComponentRequestsPage,
});

const docsRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: "/docs",
  component: PublishGuide,
});

export const routeTree = rootRoute.addChildren([
  homeRoute,
  requestRoute,
  catalogRoute,
  packageRoute,
  accountRoute,
  adminRoute,
  adminRequestsRoute,
  docsRoute,
]);
