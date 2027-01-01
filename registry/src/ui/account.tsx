// /account (design/phase-three.md 5.1): signed out it is the way in; signed
// in it gives a publisher a token for `cohdl login` and says which names the
// account may publish under.
import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "@tanstack/react-router";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { del, isUnauthorized, post, useConfig, useMe, type Me, type MintedToken } from "./api";
import { ErrorState, Loading } from "./registry-pages";
import { Command, Field, Page, day, useTitle } from "./page";
import { recaptchaToken } from "./recaptcha";

/// Where `tools/upload_supplier_snapshot.py` reads the admin token. `read -s`
/// keeps it out of the terminal and shell history, and the subshell's
/// `umask 077` creates the file owner-only from the start (the tool refuses
/// it otherwise); the variable dies with the subshell.
const ADMIN_TOKEN_SAVE_COMMAND =
  "(umask 077 && mkdir -p ~/.cohdl && read -rs t && printf %s \"$t\" > ~/.cohdl/admin-token)";


export function Account({ mode }: { mode: "signin" | "signup" }) {
  const me = useMe();
  useTitle(me.data ? "Account" : me.isPending || !isUnauthorized(me.error) ? "Account" : mode === "signup" ? "Create an account" : "Sign in");
  if (me.isPending)
    return <Page heading="Account"><Loading>Loading your account…</Loading></Page>;
  if (me.isError && !isUnauthorized(me.error))
    return <Page heading="Account">
      <ErrorState title="Could not check your session" error={me.error} retry={() => me.refetch()} />
    </Page>;
  return me.data ? <SignedIn me={me.data} /> : <SignedOut mode={mode} />;
}

function SignedOut({ mode }: { mode: "signin" | "signup" }) {
  const config = useConfig(), qc = useQueryClient();
  const [email, setEmail] = useState(""), [password, setPassword] = useState("");
  const signup = mode === "signup";
  const auth = useMutation({
    mutationFn: async () => {
      const recaptcha = await recaptchaToken(config.data?.recaptcha_site_key, signup ? "signup" : "login");
      return post<Me>(signup ? "/api/signup" : "/api/session", { email, password, recaptcha });
    },
    onSuccess: (data) => { qc.setQueryData(["me"], data); setPassword(""); },
  });
  // The other form is another page: what the last one answered is not its.
  const { reset } = auth;
  useEffect(() => reset(), [mode, reset]);
  return <Page heading={signup ? "Create an account" : "Sign in"} lead="An account publishes packages to the registry and creates the tokens the command line signs in with.">
    <div className="grid page__body">
      <div className="span-5 flow">
        <form className="form" aria-busy={auth.isPending} onSubmit={(event) => { event.preventDefault(); auth.mutate(); }}>
          <Field id="account-email" label="Email address" name="email" type="email" autoComplete="email" required value={email} onChange={(event) => setEmail(event.target.value)} />
          <Field id="account-password" label="Password" name="password" type="password" autoComplete={signup ? "new-password" : "current-password"} minLength={signup ? 8 : undefined} help={signup ? "At least 8 characters." : undefined} required value={password} onChange={(event) => setPassword(event.target.value)} />
          <div className="actions">
            {/* Copper says "press this"; with sign-in unavailable there is nothing to press. */}
            <button className={`btn ${config.isError ? "btn--sec" : "btn--primary"}`} type="submit" disabled={auth.isPending || config.isPending || config.isError}>
              {auth.isPending ? (signup ? "Creating account…" : "Signing in…") : signup ? "Create account" : "Sign in"}
            </button>
          </div>
          {auth.isError && <ErrorState title={signup ? "Could not create the account" : "Could not sign in"} error={auth.error} />}
          {config.isError && <ErrorState title="Sign-in is unavailable" error={config.error} retry={() => config.refetch()} />}
        </form>
        <p className="t-small muted">This password signs in to this site only. The command line uses a token, created here after signing in.</p>
        <p>{signup ? <Link to="/account">Sign in</Link> : <Link to="/account" search={{ mode: "signup" }}>Create an account</Link>}</p>
      </div>
    </div>
  </Page>;
}

function SignedIn({ me }: { me: Me }) {
  const qc = useQueryClient(), navigate = useNavigate();
  const [token, setToken] = useState<MintedToken | null>(null);
  const mint = useMutation({
    mutationFn: (scope: "publish" | "admin") => post<MintedToken>("/api/tokens", { scope }),
    onMutate: () => setToken(null),
    onSuccess: setToken,
  });
  const signOut = useMutation({
    mutationFn: () => del<{ signed_out: boolean }>("/api/session", {}),
    onSuccess: async () => { setToken(null); qc.removeQueries({ queryKey: ["me"] }); await navigate({ to: "/" }); },
  });
  const tier = me.official ? "official" : me.brands.length ? "brand" : "contrib";
  return <Page heading="Account" facts={<div className="page__facts">
    <span className="mono">{me.account}</span>
    <span className="chip">{tier}</span>
    <button className="btn btn--sec" type="button" disabled={signOut.isPending} onClick={() => signOut.mutate()}>Sign out</button>
  </div>}>
    {signOut.isError && <ErrorState title="Could not sign out" error={signOut.error} />}
    <div className="grid page__body">
      <div className="span-8 sections">
        <section className="flow">
        <h2 className="t-sub">CLI tokens</h2>
        <p>A token signs the command line in to this account. It is shown once, when it is created; the registry keeps only its hash.</p>
        <div className="actions">
          <button className="btn btn--primary" type="button" disabled={mint.isPending} onClick={() => mint.mutate("publish")}>Create CLI token</button>
        </div>
        {me.official && <>
          <p>An admin token uploads supplier catalogues and manufacturer aliases with <code>tools/upload_supplier_snapshot.py</code>. It cannot publish a package, and it expires after 30 days.</p>
          <div className="actions">
            <button className="btn btn--sec" type="button" disabled={mint.isPending} onClick={() => mint.mutate("admin")}>Create admin token</button>
          </div>
        </>}
        {mint.isError && <ErrorState title="Could not create a token" error={mint.error} />}
        <div className="flow" role="status">{token && <>
          <Command wrap label={token.scope === "admin" ? "New admin token" : "New CLI token"} value={token.token} chip={<span className="chip chip--warn">shown once</span>} />
          <p>Copy it now. It is not shown again.{token.expires_at && <> It expires on <time dateTime={token.expires_at}>{day(token.expires_at)}</time>.</>}</p>
          {token.scope === "admin"
            ? <Command wrap label="Then save it: run this and paste the token at the silent prompt" value={ADMIN_TOKEN_SAVE_COMMAND} />
            : <Command label="Then sign the command line in" value="cohdl login" />}
        </>}</div>
        </section>
        <section className="flow">
        <h2 className="t-sub">Namespaces</h2>
        <table className="tbl tbl--read">
          <thead>
            <tr><th scope="col">Namespace</th><th scope="col">Who may publish</th><th scope="col" className="ref">Tier</th></tr>
          </thead>
          <tbody>
            {me.official && <tr>
              <th scope="row">bare names</th>
              <td>The official libraries, such as <code>std</code>. This account may publish them.</td>
              <td className="ref"><span className="chip">official</span></td>
            </tr>}
            {me.brands.map((brand) => <tr key={brand}>
              <th scope="row"><span className="mono">@{brand}/*</span></th>
              <td>A manufacturer’s namespace, verified for this account.</td>
              <td className="ref"><span className="chip">brand</span></td>
            </tr>)}
            <tr>
              <th scope="row"><span className="mono">@contrib/*</span></th>
              <td>Every signed-in account.</td>
              <td className="ref"><span className="chip">contrib</span></td>
            </tr>
          </tbody>
        </table>
        {!me.official && me.brands.length === 0 && <p>A manufacturer namespace is granted by the registry’s maintainers once they have verified who is asking. The <Link to="/docs">publishing guide</Link> says how each kind of name is assigned.</p>}
        </section>
        {me.official && <section className="flow">
          <h2 className="t-sub">Administration</h2>
          <p>Manage verified manufacturer namespaces and review missing component requests.</p>
          <div className="actions">
            <Link to="/admin">Publishers</Link>
            <Link to="/admin/requests">Component requests</Link>
          </div>
        </section>}
      </div>
    </div>
  </Page>;
}
