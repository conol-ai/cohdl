// What the sweep (tools/sweep.mjs) answers requests with. Every value is
// declared against the type the client already has for that response, so a
// fixture cannot carry a field the Worker does not send: `npm run typecheck`
// refuses it (DESIGN-CHECKLIST R13). Only erasable syntax, so Node can import
// this file as it stands.
import type {
  AdminAccount,
  BrandChange,
  ComponentRequestChange,
  ComponentRequestResponse,
  ComponentRequestRow,
  Me,
  MintedToken,
  RegistryConfig,
} from "../../src/ui/api";

export const config = { recaptcha_site_key: null, component_requests_enabled: true } satisfies RegistryConfig;
export const configOff = { recaptcha_site_key: null, component_requests_enabled: false } satisfies RegistryConfig;

export const contrib = { account: "contrib@example.test", official: false, brands: [] } satisfies Me;
export const brand = { account: "brand@example.test", official: false, brands: ["ti"] } satisfies Me;
export const official = { account: "official@example.test", official: true, brands: [] } satisfies Me;

const ada = {
  id: 11,
  email: "ada@example.test",
  official: false,
  created_at: "2026-03-02T09:00:00.000Z",
  brands: [{ brand: "ti", verified: true }, { brand: "st", verified: false }],
} satisfies AdminAccount;
const grace = {
  id: 12,
  email: "grace@example.test",
  official: false,
  created_at: "2026-04-11T09:00:00.000Z",
  brands: [],
} satisfies AdminAccount;
export const accounts = { accounts: [ada, grace], truncated: false } satisfies { accounts: AdminAccount[]; truncated: boolean };
export const noAccounts = { accounts: [], truncated: false } satisfies { accounts: AdminAccount[]; truncated: boolean };

const tps = {
  id: 21,
  manufacturer: "Texas Instruments",
  part_number: "TPS63070RNMR",
  datasheet_url: "https://www.ti.com/lit/ds/symlink/tps63070.pdf",
  description: "2 V to 16 V buck-boost converter, 3.6 A switch current",
  status: "open",
  request_count: 3,
  created_at: "2026-10-02T08:15:00.000Z",
  last_requested_at: "2026-11-20T14:30:00.000Z",
  updated_at: "2026-11-20T14:30:00.000Z",
  resolved_at: null,
} satisfies ComponentRequestRow;
const w25 = {
  id: 22,
  manufacturer: "Winbond",
  part_number: "W25Q128JVSIQ",
  datasheet_url: "https://www.winbond.com/resource-files/w25q128jv.pdf",
  description: null,
  status: "resolved",
  request_count: 1,
  created_at: "2026-09-14T10:00:00.000Z",
  last_requested_at: "2026-09-14T10:00:00.000Z",
  updated_at: "2026-10-01T12:00:00.000Z",
  resolved_at: "2026-10-01T12:00:00.000Z",
} satisfies ComponentRequestRow;
export const requests = { requests: [tps, w25], truncated: false } satisfies { requests: ComponentRequestRow[]; truncated: boolean };
export const noRequests = { requests: [], truncated: false } satisfies { requests: ComponentRequestRow[]; truncated: boolean };

// Long enough that its strip wraps at 390, as a real token's does.
export const token = {
  token: "cohdl_pat_3f9a1c0de4b7a2d58c6e9f1034ab7c5d2e8f6a1b9c0d4e7f",
  scope: "publish",
  expires_at: null,
} satisfies MintedToken;
export const adminToken = {
  token: "cohdl_admin_7b2e4d6f8a0c1e3f5a7b9d0c2e4f6a8b1c3d5e7f9a0b2c4d",
  scope: "admin",
  expires_at: "2027-01-08T10:00:00.000Z",
} satisfies MintedToken;

export const received = { ok: true, duplicate: false } satisfies ComponentRequestResponse;
export const duplicate = { ok: true, duplicate: true } satisfies ComponentRequestResponse;

// The two mutation answers, with exactly the Worker's keys:
// worker/admin.ts (account_id, brand, verified, changed) and
// worker/component-requests.ts (request, changed).
export const granted = { account_id: 11, brand: "nxp", verified: true, changed: true } satisfies BrandChange;
export const grantedAlready = { account_id: 11, brand: "nxp", verified: true, changed: false } satisfies BrandChange;
export const revoked = { account_id: 11, brand: "ti", verified: false, changed: true } satisfies BrandChange;
const tpsResolved = { ...tps, status: "resolved", updated_at: "2026-12-09T09:00:00.000Z", resolved_at: "2026-12-09T09:00:00.000Z" } satisfies ComponentRequestRow;
export const resolved = { request: tpsResolved, changed: true } satisfies ComponentRequestChange;
export const resolvedAlready = { request: tpsResolved, changed: false } satisfies ComponentRequestChange;

// A failure has the shape the Worker's failures have. The text is the
// harness's, and the page must show it verbatim.
export const failure = (text: string) => ({ error: text }) satisfies { error: string };
export const invalid = {
  error: "check the highlighted fields",
  fields: { datasheet_url: "fixture: the datasheet address was refused" },
} satisfies { error: string; fields: Record<string, string> };

// The wrong answers of the controls (L5 (e)): each is a well-typed response
// that belongs to another screen.
export const accountsExchanged = {
  accounts: [{ ...ada, brands: grace.brands }, { ...grace, brands: ada.brands }],
  truncated: false,
} satisfies { accounts: AdminAccount[]; truncated: boolean };
export const requestsOther = {
  requests: [{ ...tps, part_number: "LM358DR" }, { ...w25, part_number: "AT24C02D" }],
  truncated: false,
} satisfies { requests: ComponentRequestRow[]; truncated: boolean };

// The one answer that is wrong on purpose: `route-error` is reached by a body
// of the wrong shape, so it is typed as what it lacks.
export const meWithoutBrands = { account: "contrib@example.test", official: false } satisfies Omit<Me, "brands">;
