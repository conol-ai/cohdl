import { RegistryLayout, RegistryIndex, RegistryPackage } from "./registry-pages";
// Code-based TanStack Router route tree. The package route is a splat —
// scoped names (`@sparkfun/power`) contain a `/`.

import React, { useEffect, useRef, useState } from "react";
import {
  Link,
  createRootRoute,
  createRoute,
  useNavigate,
  type ErrorComponentProps,
} from "@tanstack/react-router";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import {
  del,
  isUnauthorized,
  post,
  put,
  useAdminAccounts,
  useConfig,
  useMe,
  type AdminAccount,
  type Me,
} from "./api";
import { parseLandParam } from "./lands-model";
import {
  BrandMark,
  CommandBox,
  Icon,
  LoadingRows,
  StatePanel,
  TierBadge,
  formatDate,
} from "./components";
import {
  parseCatalogueSearch,
} from "./catalogue-model";
import { recaptchaToken } from "./recaptcha";
import {
  AdminComponentRequestsPage,
  ComponentRequestPage,
} from "./component-requests";

// ---------------------------------------------------------------------------

function usePageTitle(title: string) {
  useEffect(() => {
    document.title = `${title} · CoHDL Registry`;
  }, [title]);
}

function Layout() { return <RegistryLayout />; }

function NotFound() {
  usePageTitle("Not found");
  return (
    <div className="narrow-page">
      <StatePanel title="That route does not exist" icon="search">
        Check the URL or return to the package catalogue.
        <div className="state-inline-action">
          <Link className="button button-primary" to="/packages">
            Explore packages
          </Link>
        </div>
      </StatePanel>
    </div>
  );
}

/// The router's defaultErrorComponent (wired in main.tsx): any exception a
/// route throws while rendering lands in this panel instead of unmounting
/// the whole React root to a blank page.
export function RouteErrorPanel({ error, reset }: ErrorComponentProps) {
  return (
    <div className="narrow-page">
      <StatePanel
        tone="error"
        icon="shield"
        title="This page failed to render"
        action={
          <div className="state-action-row">
            <button className="button button-secondary" onClick={reset}>
              Try again
            </button>
            <button className="button button-ghost" onClick={() => window.location.reload()}>
              Reload the page
            </button>
          </div>
        }
      >
        {error instanceof Error ? error.message : String(error)}
      </StatePanel>
    </div>
  );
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
  usePageTitle("Request a component");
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

interface MintedToken {
  token: string;
  scope: "publish" | "admin";
  expires_at: string | null;
}

/// Where `tools/upload_supplier_snapshot.py` reads the admin token. `read -s`
/// keeps it out of the terminal and shell history, and the subshell's
/// `umask 077` creates the file owner-only from the start (the tool refuses
/// it otherwise); the variable dies with the subshell.
const ADMIN_TOKEN_SAVE_COMMAND =
  "(umask 077 && mkdir -p ~/.cohdl && read -rs t && printf %s \"$t\" > ~/.cohdl/admin-token)";

function Account() {
  const me = useMe();
  const config = useConfig();
  const qc = useQueryClient();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [mode, setMode] = useState<"signin" | "signup">("signin");
  const [token, setToken] = useState<MintedToken | null>(null);
  usePageTitle(me.data ? "Account" : mode === "signup" ? "Create account" : "Sign in");

  const auth = useMutation({
    mutationFn: async () => {
      const action = mode === "signup" ? "signup" : "login";
      const recaptcha = await recaptchaToken(config.data?.recaptcha_site_key, action);
      return post<Me>(mode === "signup" ? "/api/signup" : "/api/session", {
        email,
        password,
        recaptcha,
      });
    },
    onSuccess: (data) => {
      qc.setQueryData(["me"], data);
      setPassword("");
    },
  });
  const mintToken = useMutation({
    mutationFn: (scope: "publish" | "admin") => post<MintedToken>("/api/tokens", { scope }),
    onMutate: () => setToken(null),
    onSuccess: (d) => setToken(d),
  });
  const logout = useMutation({
    mutationFn: () => del<{ signed_out: boolean }>("/api/session", {}),
    onSuccess: async () => {
      setToken(null);
      qc.removeQueries({ queryKey: ["me"] });
      await navigate({ to: "/" });
    },
  });

  if (me.isPending) {
    return (
      <div className="account-page">
        <div className="page-heading">
          <p className="eyebrow">Registry identity</p>
          <h1>Account</h1>
        </div>
        <LoadingRows count={2} />
      </div>
    );
  }

  if (me.isError && !isUnauthorized(me.error)) {
    return (
      <div className="narrow-page">
        <StatePanel
          tone="error"
          icon="shield"
          title="Could not check your registry session"
          action={
            <button className="button button-secondary" onClick={() => me.refetch()}>
              Try again
            </button>
          }
        >
          Your account state is unchanged. The registry could not reach the session service.
        </StatePanel>
      </div>
    );
  }

  if (me.data) {
    const identityTier = me.data.official ? "official" : me.data.brands.length > 0 ? "brand" : "contrib";
    return (
      <div className="account-page">
        <div className="page-heading page-heading-row">
          <div>
            <p className="eyebrow">Registry identity</p>
            <h1>Account</h1>
            <p>Manage publishing access and command-line credentials.</p>
          </div>
          <button
            className="button button-ghost"
            type="button"
            disabled={logout.isPending}
            onClick={() => logout.mutate()}
          >
            {logout.isPending ? "Signing out…" : "Sign out"}
          </button>
        </div>

        <section className="identity-card">
          <span className="identity-avatar" aria-hidden="true">
            {me.data.account.slice(0, 1).toUpperCase()}
          </span>
          <div className="identity-main">
            <span className="identity-label">Signed in as</span>
            <h2>{me.data.account}</h2>
            <TierBadge tier={identityTier} />
          </div>
          <div className="identity-proof">
            <Icon name="shield" size={21} />
            <span>
              <strong>Session protected</strong>
              <small>Web credentials never become CLI tokens.</small>
            </span>
          </div>
        </section>

        {logout.isError && (
          <StatePanel tone="error" title="Could not sign out">
            {(logout.error as Error).message}
          </StatePanel>
        )}

        <div className="account-grid">
          <section className="content-panel token-panel">
            <div className="panel-heading">
              <div>
                <p className="eyebrow">Command-line access</p>
                <h2>CLI tokens</h2>
              </div>
              <Icon name="terminal" size={23} />
            </div>
            <p>
              Create a separate credential for <code>cohdl publish</code>. The raw token is shown
              once; the registry stores only its hash.
            </p>
            {me.data.official && (
              <p>
                An <strong>admin token</strong> uploads supplier catalogs and manufacturer aliases with{" "}
                <code>tools/upload_supplier_snapshot.py</code>. It cannot publish packages, and it
                expires after 30 days.
              </p>
            )}
            <div className="token-actions">
              <button
                className="button button-primary"
                type="button"
                onClick={() => mintToken.mutate("publish")}
                disabled={mintToken.isPending}
              >
                {mintToken.isPending ? "Creating token…" : "Create CLI token"}
              </button>
              {me.data.official && (
                <button
                  className="button button-secondary"
                  type="button"
                  onClick={() => mintToken.mutate("admin")}
                  disabled={mintToken.isPending}
                >
                  Create admin token
                </button>
              )}
            </div>
            {mintToken.isError && (
              <StatePanel tone="error" title="Could not create a token">
                {(mintToken.error as Error).message}
              </StatePanel>
            )}
            {token && (
              <div className="token-reveal" role="status">
                <div className="token-warning">
                  <Icon name="shield" size={18} />
                  <span>Copy this token now. It cannot be shown again.</span>
                </div>
                {token.scope === "admin" ? (
                  <>
                    <CommandBox command={token.token} label="New admin token" />
                    <CommandBox
                      command={ADMIN_TOKEN_SAVE_COMMAND}
                      label={`Then save it (paste at the silent prompt). Expires ${token.expires_at ?? ""}`}
                      compact
                    />
                  </>
                ) : (
                  <>
                    <CommandBox command={token.token} label="New CLI token" />
                    <CommandBox command="cohdl login" label="Then authenticate the CLI" compact />
                  </>
                )}
              </div>
            )}
          </section>

          <section className="content-panel scope-panel">
            <div className="panel-heading">
              <div>
                <p className="eyebrow">Publish authority</p>
                <h2>Namespaces</h2>
              </div>
              <Icon name="shield" size={23} />
            </div>
            {me.data.official && (
              <div className="scope-row">
                <TierBadge tier="official" />
                <div>
                  <strong>Bare package names</strong>
                  <p>May publish official libraries such as <code>std</code>.</p>
                </div>
              </div>
            )}
            {me.data.brands.map((brand) => (
              <div className="scope-row" key={brand}>
                <TierBadge tier="brand" />
                <div>
                  <strong>@{brand}/*</strong>
                  <p>Verified manufacturer namespace.</p>
                </div>
              </div>
            ))}
            <div className="scope-row">
              <TierBadge tier="contrib" />
              <div>
                <strong>@contrib/*</strong>
                <p>Available to every authenticated publisher.</p>
              </div>
            </div>
            {!me.data.official && me.data.brands.length === 0 && (
              <p className="panel-footnote">
                Manufacturer verification is human-gated. See the{" "}
                <Link to="/docs">publishing guide</Link> for the trust model.
              </p>
            )}
          </section>
        </div>
      </div>
    );
  }

  return (
    <div className="auth-page">
      <section className="auth-intro">
        <p className="eyebrow">Publisher access</p>
        <h1>{mode === "signup" ? "Start publishing hardware libraries." : "Welcome back."}</h1>
        <p>
          One registry identity connects the web dashboard and separately issued CLI credentials.
        </p>
        <ul className="auth-benefits">
          <li>
            <Icon name="hash" size={19} />
            Server-computed content identities
          </li>
          <li>
            <Icon name="shield" size={19} />
            Structural namespace trust
          </li>
          <li>
            <Icon name="cube" size={19} />
            Immutable exact releases
          </li>
        </ul>
      </section>

      <section className="auth-card">
        <div className="auth-card-heading">
          <BrandMark size={38} />
          <div>
            <p className="eyebrow">{mode === "signup" ? "Create account" : "Registry sign in"}</p>
            <h2>{mode === "signup" ? "Create your identity" : "Access your account"}</h2>
          </div>
        </div>
        <form
          className="auth-form"
          onSubmit={(event) => {
            event.preventDefault();
            auth.mutate();
          }}
        >
          <label htmlFor="account-email">Email address</label>
          <input
            id="account-email"
            name="email"
            type="email"
            autoComplete="email"
            placeholder="you@company.com"
            required
            value={email}
            onChange={(event) => setEmail(event.target.value)}
          />
          <label htmlFor="account-password">Password</label>
          <input
            id="account-password"
            name="password"
            type="password"
            autoComplete={mode === "signup" ? "new-password" : "current-password"}
            minLength={mode === "signup" ? 8 : undefined}
            placeholder={mode === "signup" ? "At least 8 characters" : "Your password"}
            required
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
          {mode === "signup" && (
            <p className="field-help">Use at least 8 characters. Your password is never a CLI token.</p>
          )}
          <button
            className="button button-primary auth-submit"
            type="submit"
            disabled={auth.isPending || config.isPending || config.isError}
          >
            {auth.isPending
              ? mode === "signup"
                ? "Creating account…"
                : "Signing in…"
              : mode === "signup"
                ? "Create account"
                : "Sign in"}
          </button>
          {auth.isError && (
            <StatePanel tone="error" title={mode === "signup" ? "Could not create account" : "Could not sign in"}>
              {(auth.error as Error).message}
            </StatePanel>
          )}
          {config.isError && (
            <StatePanel tone="error" title="Sign-in configuration is unavailable">
              Reload the page and try again.
            </StatePanel>
          )}
        </form>
        <div className="auth-switch">
          <span>{mode === "signup" ? "Already have an account?" : "New to CoHDL Registry?"}</span>
          <button
            type="button"
            className="text-button"
            onClick={() => {
              auth.reset();
              setMode(mode === "signup" ? "signin" : "signup");
            }}
          >
            {mode === "signup" ? "Sign in" : "Create an account"}
          </button>
        </div>
      </section>
    </div>
  );
}

const accountRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: "/account",
  component: Account,
});

// ---------------------------------------------------------------------------

interface RevokeTarget {
  account: AdminAccount;
  scope: string;
}

function RevokeDialog({
  target,
  busy,
  error,
  onCancel,
  onConfirm,
}: {
  target: RevokeTarget | null;
  busy: boolean;
  error?: string;
  onCancel(): void;
  onConfirm(target: RevokeTarget): void;
}) {
  const dialog = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const element = dialog.current;
    if (!element) return;
    if (target && !element.open) element.showModal();
    if (!target && element.open) element.close();
  }, [target]);

  return (
    <dialog
      ref={dialog}
      className="confirm-dialog"
      aria-labelledby="revoke-dialog-title"
      aria-describedby="revoke-dialog-description"
      onCancel={(event) => {
        event.preventDefault();
        if (!busy) onCancel();
      }}
      onClose={() => {
        if (target && !busy) onCancel();
      }}
    >
      {target && (
        <div className="dialog-content">
          <span className="dialog-icon">
            <Icon name="shield" size={24} />
          </span>
          <p className="eyebrow">Confirm privilege change</p>
          <h2 id="revoke-dialog-title">Revoke @{target.scope}/*?</h2>
          <p id="revoke-dialog-description">
            This immediately removes publish access from <strong>{target.account.email}</strong>.
            The unverified claim remains reserved to this account.
          </p>
          {error && (
            <p className="dialog-error" role="alert">
              {error}
            </p>
          )}
          <div className="dialog-actions">
            <button
              type="button"
              className="button button-secondary"
              disabled={busy}
              autoFocus
              onClick={onCancel}
            >
              Keep verification
            </button>
            <button
              type="button"
              className="button button-danger"
              disabled={busy}
              onClick={() => onConfirm(target)}
            >
              {busy ? "Revoking…" : "Revoke verification"}
            </button>
          </div>
        </div>
      )}
    </dialog>
  );
}

function AdminDashboard({ accountEmail }: { accountEmail: string }) {
  const qc = useQueryClient();
  const [searchInput, setSearchInput] = useState("");
  const [search, setSearch] = useState("");
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [brand, setBrand] = useState("");
  const [status, setStatus] = useState<string | null>(null);
  const [revokeTarget, setRevokeTarget] = useState<RevokeTarget | null>(null);
  const accountsQuery = useAdminAccounts(search);
  const accounts = accountsQuery.data?.accounts ?? [];
  const selected =
    accounts.find((account) => account.id === selectedId) ??
    accounts.find((account) => account.email === accountEmail) ??
    accounts[0];

  const refreshGrants = () =>
    Promise.all([
      qc.invalidateQueries({ queryKey: ["admin", "accounts"] }),
      qc.invalidateQueries({ queryKey: ["me"] }),
    ]);

  const grant = useMutation({
    mutationFn: ({ account, scope }: { account: AdminAccount; scope: string }) =>
      put<unknown>(`/api/admin/accounts/${account.id}/brands`, { brand: scope }),
    onSuccess: async (_data, { account, scope }) => {
      setBrand("");
      setStatus(
        `Verified @${scope} for ${account.email}. The account may now publish every package under @${scope}/*.`,
      );
      await refreshGrants();
    },
  });

  const revoke = useMutation({
    mutationFn: ({ account, scope }: { account: AdminAccount; scope: string }) =>
      del<unknown>(`/api/admin/accounts/${account.id}/brands`, { brand: scope }),
    onSuccess: async (_data, { account, scope }) => {
      setRevokeTarget(null);
      setStatus(
        `Revoked @${scope} verification from ${account.email}. The unverified claim is preserved.`,
      );
      await refreshGrants();
    },
  });

  const busy = grant.isPending || revoke.isPending;
  const verified = selected?.brands.filter((claim) => claim.verified) ?? [];
  const unverified = selected?.brands.filter((claim) => !claim.verified) ?? [];

  const clearFeedback = () => {
    setStatus(null);
    grant.reset();
    revoke.reset();
  };

  const chooseAccount = (account: AdminAccount, focus = false) => {
    clearFeedback();
    setBrand("");
    setRevokeTarget(null);
    setSelectedId(account.id);
    if (focus) {
      requestAnimationFrame(() => {
        document.getElementById(`admin-account-${account.id}`)?.focus();
      });
    }
  };

  return (
    <div className="admin-page">
      <div className="page-heading page-heading-row">
        <div>
          <p className="eyebrow">Official operations</p>
          <h1>Registry administration</h1>
          <p>Review publisher accounts and manage manufacturer namespace verification.</p>
        </div>
        <span className="operator-badge">
          <Icon name="shield" size={17} />
          Official session
        </span>
      </div>

      <div className="admin-local-nav" aria-label="Registry administration sections">
        <Link className="is-active" to="/admin" aria-current="page">
          Publishers
        </Link>
        <Link to="/admin/requests">Component requests</Link>
      </div>

      <div className="admin-workspace">
        <section className="content-panel account-browser" aria-labelledby="account-heading">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">Publishers</p>
              <h2 id="account-heading">Accounts</h2>
            </div>
            <span className="panel-count">{accounts.length}</span>
          </div>
          <form
            className="admin-search"
            role="search"
            aria-label="Publisher account search"
            onSubmit={(event) => {
              event.preventDefault();
              clearFeedback();
              setBrand("");
              setSelectedId(null);
              setSearch(searchInput.trim());
            }}
          >
            <div className="admin-search-box">
              <Icon name="search" size={17} />
              <input
                id="admin-account-search"
                aria-label="Find an account by email"
                type="search"
                placeholder="Search email…"
                value={searchInput}
                onChange={(event) => setSearchInput(event.target.value)}
                disabled={busy}
              />
              <button type="submit" disabled={busy || accountsQuery.isFetching}>
                {accountsQuery.isFetching ? "…" : "Go"}
              </button>
            </div>
            {search && (
              <button
                type="button"
                className="text-button admin-clear"
                disabled={busy}
                onClick={() => {
                  clearFeedback();
                  setBrand("");
                  setSearchInput("");
                  setSearch("");
                  setSelectedId(null);
                }}
              >
                Clear “{search}”
              </button>
            )}
          </form>

          {accountsQuery.isPending ? (
            <div className="account-list-loading" aria-label="Loading accounts">
              <span className="skeleton skeleton-copy" />
              <span className="skeleton skeleton-copy" />
              <span className="skeleton skeleton-copy" />
            </div>
          ) : accountsQuery.isError ? (
            <StatePanel
              tone="error"
              title="Could not load accounts"
              action={
                <button className="button button-secondary" onClick={() => accountsQuery.refetch()}>
                  Try again
                </button>
              }
            >
              {(accountsQuery.error as Error).message}
            </StatePanel>
          ) : accounts.length === 0 ? (
            <StatePanel icon="search" title="No accounts match this search" />
          ) : (
            <>
              {accountsQuery.data?.truncated && (
                <p className="field-help">
                  Showing the first 100 accounts. Refine the email search for another publisher.
                </p>
              )}
              <div
                className="account-list"
                role="listbox"
                aria-label="Registry accounts"
                aria-orientation="vertical"
              >
                {accounts.map((account, index) => (
                  <button
                    id={`admin-account-${account.id}`}
                    type="button"
                    role="option"
                    key={account.id}
                    className={
                      account.id === selected?.id ? "account-row account-row-active" : "account-row"
                    }
                    aria-selected={account.id === selected?.id}
                    tabIndex={account.id === selected?.id ? 0 : -1}
                    disabled={busy}
                    onClick={() => chooseAccount(account)}
                    onKeyDown={(event) => {
                      if (!["ArrowUp", "ArrowDown", "Home", "End"].includes(event.key)) return;
                      event.preventDefault();
                      const nextIndex =
                        event.key === "Home"
                          ? 0
                          : event.key === "End"
                            ? accounts.length - 1
                            : event.key === "ArrowDown"
                              ? (index + 1) % accounts.length
                              : (index - 1 + accounts.length) % accounts.length;
                      chooseAccount(accounts[nextIndex], true);
                    }}
                  >
                    <span className="account-row-avatar" aria-hidden="true">
                      {account.email.slice(0, 1).toUpperCase()}
                    </span>
                    <span className="account-row-main">
                      <strong>{account.email}</strong>
                      <small>
                        {account.brands.length} {account.brands.length === 1 ? "claim" : "claims"}
                      </small>
                    </span>
                    {account.official && <TierBadge tier="official" />}
                  </button>
                ))}
              </div>
            </>
          )}
        </section>

        {selected ? (
          <section
            className="content-panel claims-panel"
            aria-labelledby="brands-heading"
            aria-busy={busy}
          >
            <div className="selected-account">
              <span className="identity-avatar" aria-hidden="true">
                {selected.email.slice(0, 1).toUpperCase()}
              </span>
              <div>
                <p className="eyebrow">Managing publisher</p>
                <h2 id="brands-heading">{selected.email}</h2>
                <p>
                  Joined {formatDate(selected.created_at)}
                  {selected.official && (
                    <>
                      {" "}
                      · <TierBadge tier="official" />
                    </>
                  )}
                </p>
              </div>
            </div>

            <form
              className="brand-grant"
              onSubmit={(event) => {
                event.preventDefault();
                const scope = brand.trim();
                if (!scope || !selected) return;
                clearFeedback();
                grant.mutate({ account: selected, scope });
              }}
            >
              <label htmlFor="admin-brand">Grant manufacturer namespace</label>
              <div className="scope-input">
                <span aria-hidden="true">@</span>
                <input
                  id="admin-brand"
                  value={brand}
                  onChange={(event) => setBrand(event.target.value)}
                  pattern="[A-Za-z0-9_][A-Za-z0-9_-]*"
                  title="Use letters, digits, underscores, and hyphens; the first character cannot be a hyphen."
                  placeholder="manufacturer"
                  autoCapitalize="none"
                  autoComplete="off"
                  spellCheck={false}
                  required
                  disabled={busy}
                  aria-describedby="brand-scope-help brand-scope-warning"
                />
                <button
                  className="button button-primary"
                  type="submit"
                  disabled={busy || !brand.trim()}
                >
                  {grant.isPending ? "Granting…" : "Grant verification"}
                </button>
              </div>
              <p id="brand-scope-help" className="field-help">
                Exact and case-sensitive, for example <code>espressif</code>.
              </p>
              <div id="brand-scope-warning" className="admin-warning">
                <Icon name="shield" size={18} />
                <p>
                  <strong>Verify authority out of band.</strong> Account email addresses are
                  self-declared and are not proof of manufacturer ownership.{" "}
                  <strong>Namespace-wide access.</strong> This authorizes every package under{" "}
                  <code>@{brand.trim() || "brand"}/*</code>, not just one library.
                </p>
              </div>
            </form>

            <div className="claim-group">
              <div className="claim-heading">
                <h3>Verified namespaces</h3>
                <span>{verified.length}</span>
              </div>
              {verified.length === 0 ? (
                <p className="empty-line">No verified manufacturer namespaces.</p>
              ) : (
                <ul className="brand-claims">
                  {verified.map((claim) => (
                    <li key={claim.brand}>
                      <span className="claim-identity">
                        <span className="claim-status claim-status-active" aria-hidden="true" />
                        <span>
                          <code>@{claim.brand}/*</code>
                          <small>Publishing enabled</small>
                        </span>
                      </span>
                      <button
                        type="button"
                        className="button button-danger button-small"
                        disabled={busy}
                        onClick={() => {
                          clearFeedback();
                          setRevokeTarget({ account: selected, scope: claim.brand });
                        }}
                      >
                        Revoke
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </div>

            <div className="claim-group">
              <div className="claim-heading">
                <h3>Reserved, inactive claims</h3>
                <span>{unverified.length}</span>
              </div>
              {unverified.length === 0 ? (
                <p className="empty-line">No inactive claims.</p>
              ) : (
                <ul className="brand-claims brand-claims-inactive">
                  {unverified.map((claim) => (
                    <li key={claim.brand}>
                      <span className="claim-identity">
                        <span className="claim-status" aria-hidden="true" />
                        <span>
                          <code>@{claim.brand}/*</code>
                          <small>Publishing disabled; ownership preserved</small>
                        </span>
                      </span>
                      <button
                        type="button"
                        className="button button-secondary button-small"
                        disabled={busy}
                        onClick={() => {
                          clearFeedback();
                          grant.mutate({ account: selected, scope: claim.brand });
                        }}
                      >
                        {grant.isPending && grant.variables?.scope === claim.brand
                          ? "Re-verifying…"
                          : "Re-verify"}
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </div>

            {status && (
              <StatePanel tone="success" icon="check" title="Registry permission updated">
                {status}
              </StatePanel>
            )}
            {grant.isError && (
              <StatePanel tone="error" title="Could not grant verification">
                {(grant.error as Error).message}
              </StatePanel>
            )}
            {revoke.isError && (
              <StatePanel tone="error" title="Could not revoke verification">
                {(revoke.error as Error).message}
              </StatePanel>
            )}
          </section>
        ) : (
          <StatePanel icon="search" title="Select a publisher account">
            Search the registry and choose an account to manage its namespace claims.
          </StatePanel>
        )}
      </div>

      <RevokeDialog
        target={revokeTarget}
        busy={revoke.isPending}
        error={revoke.isError ? (revoke.error as Error).message : undefined}
        onCancel={() => setRevokeTarget(null)}
        onConfirm={({ account, scope }) => {
          clearFeedback();
          revoke.mutate({ account, scope });
        }}
      />
    </div>
  );
}

function Admin() {
  const me = useMe();
  usePageTitle("Registry administration");
  if (me.isPending) {
    return (
      <div className="admin-page">
        <div className="page-heading">
          <p className="eyebrow">Official operations</p>
          <h1>Registry administration</h1>
        </div>
        <LoadingRows count={2} />
      </div>
    );
  }
  if (me.isError && !isUnauthorized(me.error)) {
    return (
      <div className="narrow-page">
        <StatePanel
          tone="error"
          icon="shield"
          title="Could not verify the official session"
          action={
            <button className="button button-secondary" onClick={() => me.refetch()}>
              Try again
            </button>
          }
        >
          No administration controls are available until the registry can verify your session.
        </StatePanel>
      </div>
    );
  }
  if (!me.data) {
    return (
      <div className="narrow-page">
        <StatePanel
          icon="shield"
          title="Sign in with an official account"
          action={
            <Link className="button button-primary" to="/account">
              Go to sign in
            </Link>
          }
        >
          Registry administration is available only through a protected official web session.
        </StatePanel>
      </div>
    );
  }
  if (!me.data.official) {
    return (
      <div className="narrow-page">
        <StatePanel tone="error" icon="shield" title="Official account access is required">
          You are signed in as {me.data.account}, which does not have registry administration
          authority.
        </StatePanel>
      </div>
    );
  }
  return <AdminDashboard accountEmail={me.data.account} />;
}

const adminRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: "/admin",
  component: Admin,
});

function AdminComponentRequestRoute() {
  usePageTitle("Component requests");
  return <AdminComponentRequestsPage />;
}

const adminRequestsRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: "/admin/requests",
  component: AdminComponentRequestRoute,
});

// ---------------------------------------------------------------------------

const MANIFEST_EXAMPLE = `[package]
name = "@contrib/your-name"
version = "1.0.0"
license = "MIT"                 # required
description = "One line: what the package gives a design."
repository = "https://github.com/you/your-name"`;

function Docs() {
  usePageTitle("Publishing guide");
  return (
    <div className="docs-page">
      <div className="page-heading docs-hero">
        <p className="eyebrow">Publisher documentation</p>
        <h1>Ship a trusted hardware library.</h1>
        <p>
          From registry identity to immutable release: the complete path for publishing a CoHDL
          package.
        </p>
      </div>

      <div className="docs-layout">
        <aside className="docs-rail">
          <span>On this page</span>
          <nav aria-label="Publishing guide sections">
            <a href="#access">1. Get access</a>
            <a href="#namespaces">2. Choose a namespace</a>
            <a href="#manifest">3. Describe the package</a>
            <a href="#documents">4. Include documents</a>
            <a href="#publish">5. Publish</a>
            <a href="#consume">6. Consume</a>
          </nav>
          <div className="docs-rail-note">
            <Icon name="shield" size={18} />
            <span>Trust comes from the package name’s structure, not a self-declared flag.</span>
          </div>
        </aside>

        <div className="docs-content">
          <section id="access" className="docs-step">
            <span className="step-number">01</span>
            <div>
              <p className="eyebrow">Registry identity</p>
              <h2>Create access</h2>
              <p>
                Create an account and mint a one-time CLI token from the{" "}
                <Link to="/account">Account</Link> page. The registry stores only the token hash.
              </p>
              <CommandBox command="cohdl login" />
            </div>
          </section>

          <section id="namespaces" className="docs-step">
            <span className="step-number">02</span>
            <div>
              <p className="eyebrow">Structural trust</p>
              <h2>Choose a namespace</h2>
              <p>
                The package name itself communicates who is authorized to publish it. These tiers
                cannot be overridden by manifest metadata.
              </p>
              <div className="namespace-grid">
                <article>
                  <TierBadge tier="official" />
                  <code>std</code>
                  <p>Bare names are reserved for CoHDL’s official libraries.</p>
                </article>
                <article id="brands">
                  <TierBadge tier="brand" />
                  <code>@yourbrand/name</code>
                  <p>Requires human-verified authority for the named manufacturer.</p>
                </article>
                <article>
                  <TierBadge tier="contrib" />
                  <code>@contrib/your-name</code>
                  <p>Open to every authenticated community publisher.</p>
                </article>
              </div>
            </div>
          </section>

          <section id="manifest" className="docs-step">
            <span className="step-number">03</span>
            <div>
              <p className="eyebrow">Package identity</p>
              <h2>Describe the release</h2>
              <p>
                Your <code>cohdl.toml</code> is the identity authority inside the archive. Its name
                and exact version must match the publish request.
              </p>
              <pre className="code-panel">
                <code>{MANIFEST_EXAMPLE}</code>
              </pre>
              <div className="docs-callout">
                <Icon name="document" size={19} />
                <p>
                  <strong>License is required.</strong> Description and repository are optional,
                  but strong metadata makes a library easier to evaluate and reuse.
                </p>
              </div>
            </div>
          </section>

          <section id="documents" className="docs-step">
            <span className="step-number">04</span>
            <div>
              <p className="eyebrow">Design context</p>
              <h2>Include documents and datasheets</h2>
              <p>
                Every RFC-017 <code>#[doc("path")]</code> reference is indexed with the release.
                Markdown and text render inline; PDFs, figures, errata, and other files remain
                downloadable from the immutable package artifact.
              </p>
              <p>
                Paths are package-relative, so README figures and document-to-document links
                continue to resolve within the same exact version.
              </p>
            </div>
          </section>

          <section id="publish" className="docs-step">
            <span className="step-number">05</span>
            <div>
              <p className="eyebrow">Immutable release</p>
              <h2>Publish from the package directory</h2>
              <CommandBox command="cohdl publish" />
              <p>
                The registry re-reads the manifest, enforces namespace authority, and computes the
                authoritative content hash itself. A published version can never be replaced.
              </p>
              <div className="proof-row">
                <span>
                  <Icon name="check" size={16} /> Identity matched
                </span>
                <span>
                  <Icon name="check" size={16} /> Namespace authorized
                </span>
                <span>
                  <Icon name="check" size={16} /> Content hashed
                </span>
              </div>
            </div>
          </section>

          <section id="consume" className="docs-step">
            <span className="step-number">06</span>
            <div>
              <p className="eyebrow">Reproducible design</p>
              <h2>Consume the exact identity</h2>
              <CommandBox command={"cohdl add <name>@<version>"} />
              <p>
                Run <code>cohdl install</code> on a fresh clone. Use <code>cohdl update</code> when
                you intentionally want to move pins. CoHDL accepts exact versions only—never
                floating ranges.
              </p>
              <Link className="button button-primary" to="/packages">
                Explore published packages <Icon name="arrow" size={16} />
              </Link>
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}

const docsRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: "/docs",
  component: Docs,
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
