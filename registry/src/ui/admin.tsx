// /admin (design/phase-three.md 5.4): an official account granting or
// revoking a manufacturer namespace for a publisher. Also the gate both
// administration pages stand behind.
import React, { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "@tanstack/react-router";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { del, isUnauthorized, put, useAdminAccounts, useMe, type AdminAccount, type BrandChange } from "./api";
import { ErrorState, Loading } from "./registry-pages";
import { AdminTabs, Field, Page, useTitle } from "./page";

/// Being signed out is not an error, and neither is being refused: each is a
/// sentence with one link. Nothing behind the gate is rendered, so nothing
/// behind it is requested, until the session is known to be official.
export function AdminGate({ heading, current, children }: {
  heading: string;
  current: "publishers" | "requests";
  children: React.ReactNode;
}) {
  const me = useMe();
  useTitle(heading);
  if (me.isPending)
    return <Page heading={heading}><Loading>Loading your session…</Loading></Page>;
  if (me.isError && !isUnauthorized(me.error))
    return <Page heading={heading}>
      <ErrorState title="Could not check your session" error={me.error} retry={() => me.refetch()} />
    </Page>;
  if (!me.data)
    return <Page heading={heading}>
      <p className="empty">Administration is open to official accounts. <Link to="/account">Sign in</Link></p>
    </Page>;
  if (!me.data.official)
    return <Page heading={heading}>
      <p className="empty"><span className="mono">{me.data.account}</span> is not an official account, so it cannot administer the registry. <Link to="/account">Account</Link></p>
    </Page>;
  return <Page heading={heading}>
    <AdminTabs current={current} />
    {children}
  </Page>;
}

interface Target { account: AdminAccount; brand: string; }

/// What a grant or a revocation answered, said in the response's own terms:
/// `brand`, `verified` and `changed`, and the email of the account it names.
function BrandLine({ change, email }: { change: BrandChange; email: string }) {
  const namespace = <span className="mono">@{change.brand}/*</span>, who = <span className="mono">{email}</span>;
  return <>
    <span className={`chip${change.changed ? " chip--ok" : ""}`}>{change.changed ? "updated" : "unchanged"}</span>{" "}
    <span>{change.verified
      ? change.changed ? <>{namespace} is verified for {who}.</> : <>{namespace} was already verified for {who}. Nothing changed.</>
      : change.changed ? <>{namespace} is no longer verified for {who}.</> : <>{namespace} was not verified for {who}. Nothing changed.</>}</span>
  </>;
}

function RevokeDialog({ target, error, busy, onCancel, onConfirm }: {
  target: Target | null;
  error: unknown;
  busy: boolean;
  onCancel: () => void;
  onConfirm: (target: Target) => void;
}) {
  const dialog = useRef<HTMLDialogElement>(null), cancel = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    const element = dialog.current;
    if (!element) return;
    if (target && !element.open) { element.showModal(); cancel.current?.focus(); }
    if (!target && element.open) element.close();
  }, [target]);
  // `close` fires for Escape as for Cancel; closing returns focus to the
  // button that opened the dialog.
  return <dialog ref={dialog} className="dlg" aria-labelledby="revoke-title" onClose={onCancel}>{target && <>
    <h2 id="revoke-title" className="t-sub">Revoke <span className="mono">@{target.brand}/*</span> from <span className="mono">{target.account.email}</span>?</h2>
    <p><span className="mono">{target.account.email}</span> will no longer be verified for <span className="mono">@{target.brand}/*</span>.</p>
    {error != null && <ErrorState title="Could not revoke the namespace" error={error} />}
    <div className="actions">
      <button ref={cancel} className="btn btn--sec" type="button" onClick={onCancel}>Cancel</button>
      <button className="btn btn--sec" type="button" disabled={busy} onClick={() => onConfirm(target)}>Revoke @{target.brand}/*</button>
    </div>
  </>}</dialog>;
}

export function AdminPublishers({ account }: { account?: number }) {
  return <AdminGate heading="Registry administration" current="publishers"><Publishers selectedId={account} /></AdminGate>;
}

function Publishers({ selectedId }: { selectedId?: number }) {
  const qc = useQueryClient(), navigate = useNavigate();
  const [searchInput, setSearchInput] = useState(""), [search, setSearch] = useState("");
  const [brand, setBrand] = useState("");
  const [change, setChange] = useState<BrandChange | null>(null);
  const [target, setTarget] = useState<Target | null>(null);
  const list = useAdminAccounts(search);
  const accounts = list.data?.accounts ?? [];
  const selected = accounts.find((account) => account.id === selectedId);

  // The answer says which claim of which account is now verified or not;
  // the lists already read are brought up to it, and nothing is read again.
  const apply = (answer: BrandChange) => {
    qc.setQueriesData<{ accounts: AdminAccount[]; truncated: boolean }>({ queryKey: ["admin", "accounts"] }, (old) => old && {
      ...old,
      accounts: old.accounts.map((row) => row.id !== answer.account_id ? row : {
        ...row,
        brands: row.brands.some((claim) => claim.brand === answer.brand)
          ? row.brands.map((claim) => claim.brand === answer.brand ? { ...claim, verified: answer.verified } : claim)
          : answer.verified ? [...row.brands, { brand: answer.brand, verified: true }] : row.brands,
      }),
    });
    setChange(answer);
  };
  const grant = useMutation({
    mutationFn: ({ account, brand: name }: Target) => put<BrandChange>(`/api/admin/accounts/${account.id}/brands`, { brand: name }),
    onMutate: () => setChange(null),
    onSuccess: (answer) => { setBrand(""); apply(answer); },
  });
  const revoke = useMutation({
    mutationFn: ({ account, brand: name }: Target) => del<BrandChange>(`/api/admin/accounts/${account.id}/brands`, { brand: name }),
    onMutate: () => setChange(null),
    onSuccess: (answer) => { setTarget(null); apply(answer); },
  });
  const busy = grant.isPending || revoke.isPending;
  // Another account is another subject: what was said of the last one goes.
  const { reset: resetGrant } = grant, { reset: resetRevoke } = revoke;
  useEffect(() => { setChange(null); setBrand(""); setTarget(null); resetGrant(); resetRevoke(); }, [selectedId, resetGrant, resetRevoke]);

  const choose = (event: React.MouseEvent, id: number) => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0) return;
    event.preventDefault();
    void navigate({ to: "/admin", search: { account: id } });
  };

  return <div className="grid work">
    <div className="explorer flow">
      <form role="search" onSubmit={(event) => { event.preventDefault(); setSearch(searchInput.trim()); }}>
        <Field id="admin-search" label="Search accounts" type="search" autoComplete="off" spellCheck={false} value={searchInput} onChange={(event) => setSearchInput(event.target.value)} />
      </form>
      {list.isPending ? <Loading>Loading accounts…</Loading>
        : list.isError ? <ErrorState title="Could not load accounts" error={list.error} retry={() => list.refetch()} />
        : accounts.length === 0 ? <p className="empty">{search ? <>No account matches <span className="mono">{search}</span>.</> : "There are no accounts."}</p>
        : <>
          <ul className="list list--pad">{accounts.map((row) => <li key={row.id}>
            <a href={`/admin?account=${row.id}`} aria-current={row.id === selected?.id ? "true" : undefined} onClick={(event) => choose(event, row.id)}>
              <span className="list__name">{row.email}</span>
            </a>
          </li>)}</ul>
          {list.data?.truncated && <p className="t-small muted">Showing the first {accounts.length} accounts.</p>}
        </>}
    </div>
    <div className="detail flow">{!selected ? <p className="empty">Select an account to see its namespaces.</p> : <>
      <h2 className="t-sub mono">{selected.email}</h2>
      <p className="notice" role="status">{change && change.account_id === selected.id && <BrandLine change={change} email={selected.email} />}</p>
      <form className="form form--narrow" onSubmit={(event) => {
        event.preventDefault();
        const name = brand.trim();
        if (name) grant.mutate({ account: selected, brand: name });
      }}>
        <Field id="admin-namespace" label="Namespace to grant" mono required pattern="[A-Za-z0-9_][A-Za-z0-9_\-]*" autoCapitalize="none" autoComplete="off" spellCheck={false} disabled={busy} help="Letters, digits, underscores and hyphens. It cannot start with a hyphen." value={brand} onChange={(event) => setBrand(event.target.value)} />
        <div className="actions">
          {/* Copper says "press this"; while the dialog asks about something
              else, nothing behind it does. */}
          <button className={`btn ${target ? "btn--sec" : "btn--primary"}`} type="submit" disabled={busy}>Grant</button>
        </div>
      </form>
      {grant.isError && <ErrorState title="Could not grant the namespace" error={grant.error} />}
      {selected.brands.length === 0 ? <p className="empty">This account has no manufacturer namespace.</p> : <table className="tbl tbl--data claims">
        <thead>
          <tr><th scope="col">Namespace</th><th scope="col">State</th><th scope="col">Action</th></tr>
        </thead>
        <tbody>{selected.brands.map((claim) => <tr key={claim.brand}>
          <th scope="row">@{claim.brand}/*</th>
          <td><span className={`chip${claim.verified ? " chip--ok" : ""}`}>{claim.verified ? "verified" : "reserved"}</span></td>
          <td className="act">{claim.verified
            ? <button className="btn btn--sec" type="button" disabled={busy} onClick={() => { revoke.reset(); setTarget({ account: selected, brand: claim.brand }); }}>Revoke</button>
            : <button className="btn btn--sec" type="button" disabled={busy} onClick={() => grant.mutate({ account: selected, brand: claim.brand })}>Grant</button>}</td>
        </tr>)}</tbody>
      </table>}
    </>}</div>
    <RevokeDialog target={target} error={revoke.isError ? revoke.error : null} busy={revoke.isPending} onCancel={() => setTarget(null)} onConfirm={(wanted) => revoke.mutate(wanted)} />
  </div>;
}
