// /request and /admin/requests (design/phase-three.md 5.3, 5.5): anyone may
// ask for a part the registry does not have; an official account works
// through the queue.
import React, { useEffect, useRef, useState } from "react";
import { Link } from "@tanstack/react-router";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import {
  ApiError,
  post,
  put,
  useAdminComponentRequests,
  useConfig,
  type ComponentRequestChange,
  type ComponentRequestResponse,
  type ComponentRequestRow,
  type ComponentRequestSort,
  type ComponentRequestStatus,
} from "./api";
import { ErrorState, Loading } from "./registry-pages";
import { AdminGate } from "./admin";
import { Field, Page, TextArea, day, useTitle } from "./page";
import { recaptchaToken } from "./recaptcha";

interface RequestValues {
  manufacturer: string;
  part_number: string;
  datasheet_url: string;
  description: string;
}
type RequestErrors = Partial<Record<keyof RequestValues, string>>;
const FIELDS = ["manufacturer", "part_number", "datasheet_url", "description"] as const;
const EMPTY: RequestValues = { manufacturer: "", part_number: "", datasheet_url: "", description: "" };
const scalars = (value: string) => [...value].length;

function validate(values: RequestValues): RequestErrors {
  const errors: RequestErrors = {};
  const manufacturer = values.manufacturer.trim(), part = values.part_number.trim();
  if (!manufacturer || scalars(manufacturer) > 128) errors.manufacturer = "Enter a manufacturer name of 128 characters or fewer.";
  if (!part || scalars(part) > 128) errors.part_number = "Enter a part number of 128 characters or fewer.";
  try {
    const url = new URL(values.datasheet_url.trim());
    if (url.protocol !== "https:" || url.username || url.password || !url.hostname) throw new Error("invalid URL");
  } catch {
    errors.datasheet_url = "Enter a complete HTTPS datasheet or product-page URL.";
  }
  if (scalars(values.description.trim()) > 2000) errors.description = "Keep the description to 2,000 characters or fewer.";
  return errors;
}
const focusFirst = (errors: RequestErrors) => {
  const name = FIELDS.find((field) => errors[field]);
  if (name) document.getElementById(`request-${name}`)?.focus();
};
const counted = (errors: RequestErrors) => {
  const n = FIELDS.filter((field) => errors[field]).length;
  return n === 1 ? "1 field needs correcting" : `${n} fields need correcting`;
};

export function ComponentRequestPage({ initialPart = "" }: { initialPart?: string }) {
  useTitle("Request a component");
  const config = useConfig();
  const [values, setValues] = useState<RequestValues>({ ...EMPTY, part_number: initialPart });
  // Field errors, and the sentence that came with them when the server named them.
  const [errors, setErrors] = useState<RequestErrors>({}), [refusal, setRefusal] = useState<string | null>(null);
  const [result, setResult] = useState<(ComponentRequestResponse & { manufacturer: string; part_number: string }) | null>(null);
  const recorded = useRef<HTMLDivElement>(null);
  useEffect(() => {
    setValues((current) => current.part_number || !initialPart ? current : { ...current, part_number: initialPart });
  }, [initialPart]);
  const submission = useMutation({
    mutationFn: async (submitted: RequestValues) => {
      let recaptcha: string | undefined;
      try {
        recaptcha = await recaptchaToken(config.data?.recaptcha_site_key, "component_request");
      } catch {
        throw new ApiError("could not load request verification", 403);
      }
      return post<ComponentRequestResponse>("/api/component-requests", {
        manufacturer: submitted.manufacturer,
        part_number: submitted.part_number,
        datasheet_url: submitted.datasheet_url,
        description: submitted.description || undefined,
        recaptcha,
      });
    },
    onSuccess: (response, submitted) => {
      setErrors({});
      setResult({ ...response, manufacturer: submitted.manufacturer.trim(), part_number: submitted.part_number.trim() });
      requestAnimationFrame(() => recorded.current?.focus());
    },
    onError: (error) => {
      if (!(error instanceof ApiError) || !error.fields) return;
      const named = error.fields as RequestErrors;
      setErrors(named); setRefusal(error.fields.form ?? error.message);
      requestAnimationFrame(() => focusFirst(named));
    },
  });
  const lead = "Ask for a part the registry does not have. A request needs no account.";
  if (config.data && !config.data.component_requests_enabled)
    return <Page heading="Request a component">
      <p className="empty">Component requests are switched off on this registry. <Link to="/">All packages</Link></p>
    </Page>;
  if (result)
    return <Page heading="Request a component" lead={lead}>
      <div className="grid page__body">
        <div ref={recorded} tabIndex={-1} role="status" className="span-6 flow">
          <p className="notice">
            <span>{result.manufacturer}</span>
            <span className="mono">{result.part_number}</span>
            <span className={`chip${result.duplicate ? "" : " chip--ok"}`}>{result.duplicate ? "already requested" : "received"}</span>
          </p>
          <p>{result.duplicate ? "This part had been requested before; the request now counts once more." : "The request is recorded for the registry’s maintainers."}</p>
          <div className="actions">
            <button className="btn btn--sec" type="button" onClick={() => { submission.reset(); setRefusal(null); setValues(EMPTY); setResult(null); }}>Request another component</button>
            <Link to="/">All packages</Link>
          </div>
        </div>
      </div>
    </Page>;
  const set = (name: keyof RequestValues) => (event: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    setValues((current) => ({ ...current, [name]: event.target.value }));
    if (errors[name]) setErrors(({ [name]: _gone, ...rest }) => rest);
  };
  const named = FIELDS.some((field) => errors[field]);
  return <Page heading="Request a component" lead={lead}>
    <div className="grid page__body">
      <form className="span-6 form" noValidate aria-busy={submission.isPending} onSubmit={(event) => {
        event.preventDefault();
        const found = validate(values);
        setErrors(found); setRefusal(null); submission.reset();
        if (FIELDS.some((field) => found[field])) { requestAnimationFrame(() => focusFirst(found)); return; }
        submission.mutate({
          manufacturer: values.manufacturer.trim(),
          part_number: values.part_number.trim(),
          datasheet_url: values.datasheet_url.trim(),
          description: values.description.trim(),
        });
      }}>
        <div className="form__pair">
          <Field id="request-manufacturer" label="Manufacturer" name="manufacturer" autoComplete="organization" maxLength={128} required error={errors.manufacturer} value={values.manufacturer} onChange={set("manufacturer")} />
          <Field id="request-part_number" label="Part number" name="part_number" mono autoCapitalize="none" autoComplete="off" spellCheck={false} maxLength={128} required placeholder="LM358DR" error={errors.part_number} value={values.part_number} onChange={set("part_number")} />
        </div>
        <Field id="request-datasheet_url" label="Datasheet URL" name="datasheet_url" type="url" inputMode="url" autoComplete="url" required placeholder="https://www.ti.com/lit/ds/symlink/lm358.pdf" error={errors.datasheet_url} value={values.datasheet_url} onChange={set("datasheet_url")} />
        <TextArea id="request-description" label="Description (optional)" name="description" maxLength={2000} error={errors.description} value={values.description} onChange={set("description")} />
        {named && <ErrorState title={counted(errors)} error={refusal ?? "Nothing was sent. Correct the marked fields and submit again."} />}
        <div className="actions">
          <button className={`btn ${config.isError ? "btn--sec" : "btn--primary"}`} type="submit" disabled={submission.isPending || config.isPending || config.isError}>{submission.isPending ? "Submitting…" : "Submit request"}</button>
          <Link to="/">All packages</Link>
        </div>
        {submission.isError && !named && <ErrorState title="Could not submit the request" error={refusal ?? submission.error} />}
        {config.isError && <ErrorState title="Component requests are unavailable" error={config.error} retry={() => config.refetch()} />}
      </form>
    </div>
  </Page>;
}

const host = (value: string) => {
  try { const url = new URL(value); return url.protocol === "https:" || url.protocol === "http:" ? url.hostname : null; } catch { return null; }
};
type Filter = ComponentRequestStatus | "all";
type Listing = { requests: ComponentRequestRow[]; truncated: boolean };

function Segmented<T extends string>({ id, label, value, options, onChange }: {
  id: string;
  label: string;
  value: T;
  options: readonly (readonly [T, string])[];
  onChange: (next: T) => void;
}) {
  return <div className="lf">
    <span id={id} className="lf__label t-label">{label}</span>
    <div className="seg" role="group" aria-labelledby={id}>{options.map(([key, name]) =>
      <button key={key} className="btn btn--sec" type="button" aria-pressed={value === key} onClick={() => onChange(key)}>{name}</button>)}
    </div>
  </div>;
}

export function AdminComponentRequestsPage() {
  return <AdminGate heading="Component requests" current="requests"><Queue /></AdminGate>;
}

function Queue() {
  const qc = useQueryClient();
  const [status, setStatus] = useState<Filter>("open"), [sort, setSort] = useState<ComponentRequestSort>("requested");
  const [searchInput, setSearchInput] = useState(""), [search, setSearch] = useState("");
  const [change, setChange] = useState<ComponentRequestChange | null>(null);
  const list = useAdminComponentRequests(status, sort, search);
  const update = useMutation({
    mutationFn: ({ id, status: next }: { id: number; status: ComponentRequestStatus }) =>
      put<ComponentRequestChange>(`/api/admin/component-requests/${id}`, { status: next }),
    onMutate: () => setChange(null),
    onSuccess: (answer) => {
      // The answer carries the row as it now is. Every list already read is
      // brought up to it: the row is replaced, and leaves a list whose
      // status it no longer has. Nothing is read again.
      for (const [key, old] of qc.getQueriesData<Listing>({ queryKey: ["admin", "component-requests"] })) {
        if (!old) continue;
        const wanted = key[2] as Filter;
        qc.setQueryData<Listing>(key, {
          ...old,
          requests: old.requests.map((row) => row.id === answer.request.id ? answer.request : row)
            .filter((row) => wanted === "all" || row.status === wanted),
        });
      }
      setChange(answer);
    },
  });
  const rows = list.data?.requests ?? [];
  const filtered = search !== "" || status !== "open";
  const clear = () => { setSearchInput(""); setSearch(""); setStatus("open"); setChange(null); };
  return <div className="flow queue">
    <div className="filters">
      <form role="search" className="lf" onSubmit={(event) => { event.preventDefault(); setSearch(searchInput.trim()); setChange(null); }}>
        <label className="t-label" htmlFor="requests-search">Search requests</label>
        <div className="field"><input id="requests-search" type="search" autoComplete="off" spellCheck={false} value={searchInput} onChange={(event) => setSearchInput(event.target.value)} /></div>
      </form>
      <Segmented id="requests-status" label="Status" value={status} options={[["open", "Open"], ["resolved", "Resolved"], ["all", "All"]] as const} onChange={(next) => { setStatus(next); setChange(null); }} />
      <Segmented id="requests-order" label="Order" value={sort} options={[["requested", "Most requested"], ["newest", "Newest"]] as const} onChange={setSort} />
    </div>
    <p className="notice" role="status">{change && <>
      <span className={`chip${change.changed ? " chip--ok" : ""}`}>{change.changed ? "updated" : "unchanged"}</span>{" "}
      <span><span className="mono">{change.request.part_number}</span>{change.changed
        ? change.request.status === "resolved" ? " is resolved." : " is open again."
        : ` was already ${change.request.status}. Nothing changed.`}</span>
    </>}</p>
    {update.isError && <ErrorState title="Could not update the request" error={update.error} />}
    {list.isPending ? <Loading>Loading requests…</Loading>
      : list.isError ? <ErrorState title="Could not load component requests" error={list.error} retry={() => list.refetch()} />
      : rows.length === 0 ? (filtered
        ? <div className="empty"><p>No request matches these filters.</p><button className="btn btn--sec" type="button" onClick={clear}>Clear filters</button></div>
        : <p className="empty">No open component requests.</p>)
      : <>
        <table className="tbl tbl--data tbl--read requests">
          <thead>
            <tr>
              <th scope="col">Part number</th><th scope="col">Manufacturer</th><th scope="col">Description</th><th scope="col">Datasheet</th>
              <th scope="col">Requested</th><th scope="col">Last requested</th><th scope="col">State</th><th scope="col">Action</th>
            </tr>
          </thead>
          <tbody>{rows.map((row) => {
            const site = host(row.datasheet_url);
            return <tr key={row.id}>
              <th scope="row">{row.part_number}</th>
              <td data-label="Manufacturer">{row.manufacturer}</td>
              <td data-label="Description" className="requests__text">{row.description ?? ""}</td>
              <td data-label="Datasheet">{site ? <a href={row.datasheet_url} rel="noreferrer">{site}</a> : row.datasheet_url}</td>
              <td data-label="Requested">{row.request_count}</td>
              <td data-label="Last requested">{day(row.last_requested_at)}</td>
              <td data-label="State"><span className={`chip${row.status === "resolved" ? " chip--ok" : ""}`}>{row.status}</span></td>
              <td className="act"><button className="btn btn--sec" type="button" disabled={update.isPending} onClick={() => update.mutate({ id: row.id, status: row.status === "open" ? "resolved" : "open" })}>{row.status === "open" ? "Resolve" : "Reopen"}</button></td>
            </tr>;
          })}</tbody>
        </table>
        {list.data?.truncated && <p className="t-small muted">Showing the first {rows.length} requests.</p>}
      </>}
  </div>;
}
