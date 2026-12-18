// What a version's `/api/models` answer says about each land's 3D body,
// reduced to the few facts the package page and the API explorer list:
// which lands have a body, which of those the registry can draw, and why
// the rest have none. Pure functions — no fetches, no React.

import type { LandBodyDoc, ModelsDoc } from "./api";

/// `viewable` — a STEP body the registry draws.
/// `vrml` — a body file the registry cannot draw (download only).
/// `file-missing` — a `model` clause naming a file the archive lacks.
/// `no-body` — deliberately none, with a written reason.
/// `pending` — none yet, and no written reason.
/// `unstated` — neither a clause, a reason, nor a pending entry.
export type LandBodyStatus =
  | "viewable"
  | "vrml"
  | "file-missing"
  | "no-body"
  | "pending"
  | "unstated";

export interface LandRow {
  /// `file:name` — unique within a version, and the `land` search param.
  key: string;
  file: string;
  name: string;
  status: LandBodyStatus;
  /// A few plain words for the state; never the only carrier of the link.
  label: string;
  /// The model path, when the land has a `model` clause.
  path?: string;
  /// The tar content offset of the body file, when the archive has it.
  offset?: number;
  /// The no-body record's reason, verbatim.
  reason?: string;
  /// The document that backs a `no-body` or `pending` state.
  record?: string;
}

export interface LandSummary {
  rows: LandRow[];
  total: number;
  /// Lands whose body file is in the archive (viewable or not).
  withBody: number;
  viewable: number;
  /// "1 of 3 lands has a 3D body"; "None of the 3 lands has a 3D body".
  line: string;
}

export function landKey(file: string, name: string): string {
  return `${file}:${name}`;
}

export function landStatus(land: LandBodyDoc): LandBodyStatus {
  switch (land.state) {
    case "model":
      return !land.blob ? "file-missing" : land.viewable ? "viewable" : "vrml";
    case "no-body":
      return "no-body";
    case "pending":
      return "pending";
    default:
      return "unstated";
  }
}

const LABELS: Record<LandBodyStatus, string> = {
  viewable: "3D body",
  vrml: "VRML body, download only",
  "file-missing": "Body file missing from the archive",
  "no-body": "No body, with a written reason",
  pending: "Pending: no body, no written reason",
  unstated: "No body and no written reason",
};

/// Lands with a drawable body first, then the other states in the order a
/// reader cares about; within a state, the server's (file, name) order.
const ORDER: LandBodyStatus[] = [
  "viewable",
  "vrml",
  "file-missing",
  "pending",
  "no-body",
  "unstated",
];

export function summariseLands(doc: Pick<ModelsDoc, "lands"> | null | undefined): LandSummary {
  const lands = Array.isArray(doc?.lands) ? doc.lands : [];
  const rows: LandRow[] = [];
  for (const land of lands) {
    if (!land || typeof land.name !== "string" || typeof land.file !== "string") continue;
    const status = landStatus(land);
    const row: LandRow = {
      key: landKey(land.file, land.name),
      file: land.file,
      name: land.name,
      status,
      label: LABELS[status],
    };
    if (land.state === "model") {
      row.path = land.path;
      if (land.blob) row.offset = land.blob.offset;
    } else if (land.state === "no-body") {
      row.reason = land.reason;
      row.record = land.record;
    } else if (land.state === "pending") {
      row.record = land.status_document;
    }
    rows.push(row);
  }
  // Array.prototype.sort is stable: the server's order survives within a state.
  rows.sort((a, b) => ORDER.indexOf(a.status) - ORDER.indexOf(b.status));
  const viewable = rows.filter((row) => row.status === "viewable").length;
  const withBody = rows.filter((row) => row.status === "viewable" || row.status === "vrml").length;
  const total = rows.length;
  const line =
    withBody > 0
      ? `${withBody} of ${total} lands ${withBody === 1 ? "has" : "have"} a 3D body`
      : total === 1
        ? "The 1 land has no 3D body"
        : `None of the ${total} lands has a 3D body`;
  return { rows, total, withBody, viewable, line };
}

/// The keys of the lands whose body the registry can draw — what the API
/// explorer's item list marks.
export function viewableLandKeys(doc: Pick<ModelsDoc, "lands"> | null | undefined): Set<string> {
  const keys = new Set<string>();
  for (const row of summariseLands(doc).rows) {
    if (row.status === "viewable") keys.add(row.key);
  }
  return keys;
}

const LAND_PARAM = /^([^\s:]{1,240}):([A-Za-z_][A-Za-z0-9_]{0,127})$/;

/// The `land` search param: `file:name`, as `/api/models` names a land.
/// Anything else is dropped rather than carried in the URL.
export function parseLandParam(value: unknown): { file: string; name: string } | null {
  if (typeof value !== "string") return null;
  const match = LAND_PARAM.exec(value);
  return match ? { file: match[1], name: match[2] } : null;
}

/// The footprint item a `land` param names. `/api/models` identifies a land
/// by source file and declaration name; the API docs own the fq path.
export function footprintForLand<T extends { kind: string; file: string; name: string }>(
  items: readonly (T | null | undefined)[],
  land: { file: string; name: string },
): T | undefined {
  for (const item of items) {
    if (item && item.kind === "footprint" && item.name === land.name && item.file === land.file) {
      return item;
    }
  }
  return undefined;
}
