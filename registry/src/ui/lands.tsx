// The package page's "Lands and 3D bodies" panel: every land of the selected
// version with its body state, and a direct link into the 3D viewer for the
// ones the registry can draw. It reads `/api/models` only — never the API
// docs sidecar, which stays behind the API tab — and renders nothing for a
// package with no lands.

import { useEffect, useId, useState } from "react";
import { Link } from "@tanstack/react-router";
import { docUrl, modelFileUrl, useModels } from "./api";
import { Icon } from "./components";
import { summariseLands, type LandRow } from "./lands-model";

const LANDS_CAP = 6;

export function LandsPanel({
  name,
  version,
  versionParam,
  hasApiDocs,
}: {
  name: string;
  version: string;
  /// The `version` search param to carry: undefined for the latest release.
  versionParam: string | undefined;
  /// Whether this version has API docs to open a land in. Without them the
  /// panel still states each land's body, and offers the file itself.
  hasApiDocs: boolean;
}) {
  const models = useModels(name, version, true);
  const [showAll, setShowAll] = useState(false);
  const headingId = useId();
  useEffect(() => setShowAll(false), [name, version]);

  // Supplementary to the page: while loading, on error, or with no lands,
  // there is nothing true to say here, so nothing is drawn.
  if (!models.data) return null;
  const summary = summariseLands(models.data);
  if (summary.total === 0) return null;

  const rows = showAll ? summary.rows : summary.rows.slice(0, LANDS_CAP);
  return (
    <section className="lands-panel" aria-labelledby={headingId}>
      <div className="lands-panel-heading">
        <h2 id={headingId}>Lands and 3D bodies</h2>
        <p>
          {summary.line} in {version}.
        </p>
      </div>
      <ul className="lands-list">
        {rows.map((row) => (
          <LandItem
            key={row.key}
            row={row}
            name={name}
            version={version}
            versionParam={versionParam}
            hasApiDocs={hasApiDocs}
          />
        ))}
      </ul>
      {summary.total > LANDS_CAP && (
        <button
          type="button"
          className="text-button lands-more"
          aria-expanded={showAll}
          onClick={() => setShowAll((all) => !all)}
        >
          {showAll ? `Show the first ${LANDS_CAP}` : `Show all ${summary.total}`}
        </button>
      )}
    </section>
  );
}

function LandItem({
  row,
  name,
  version,
  versionParam,
  hasApiDocs,
}: {
  row: LandRow;
  name: string;
  version: string;
  versionParam: string | undefined;
  hasApiDocs: boolean;
}) {
  const download =
    row.path !== undefined && row.offset !== undefined
      ? modelFileUrl(name, version, row.path, row.offset)
      : undefined;
  return (
    <li className={`land-row land-row-${row.status}`}>
      <span className="land-row-name">
        {hasApiDocs ? (
          <Link
            to="/package/$"
            params={{ _splat: name }}
            search={{ version: versionParam, view: "api", land: row.key }}
            title={`${row.name} in ${row.file}`}
          >
            <code>{row.name}</code>
          </Link>
        ) : (
          <code title={row.file}>{row.name}</code>
        )}
      </span>
      <span className="land-row-state">{row.label}</span>
      <span className="land-row-action">
        {row.status === "viewable" && hasApiDocs && (
          <Link
            className="land-open"
            to="/package/$"
            params={{ _splat: name }}
            search={{ version: versionParam, view: "api", land: row.key, body: 1 }}
          >
            <Icon name="cube" size={15} />
            <span>
              Open 3D body<span className="sr-only"> of {row.name}</span>
            </span>
          </Link>
        )}
        {(row.status === "vrml" || (row.status === "viewable" && !hasApiDocs)) && download && (
          <a href={download}>
            Download {row.status === "vrml" ? "the VRML" : "the STEP"}
            <span className="sr-only"> of {row.name}</span>
          </a>
        )}
        {row.status === "no-body" && row.record && (
          <a href={docUrl(name, version, row.record)}>
            Read the reason<span className="sr-only"> for {row.name}</span>
          </a>
        )}
        {row.status === "pending" && row.record && (
          <a href={docUrl(name, version, row.record)}>
            Release status<span className="sr-only"> listing {row.name}</span>
          </a>
        )}
      </span>
    </li>
  );
}
