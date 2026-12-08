#!/usr/bin/env python3
"""Write the registry home's package index from the registry's own listing.

The rows are not invented and not scraped: `GET /api/search?q=&tier=T&sort=name`
is the Worker's real listing endpoint (registry/src/worker/index.ts), and the
closed three-tier namespace partitions every package into exactly one of
official / brand / contrib. Each of the three calls returns its whole tier --
`truncated: false`, `len(results) == total` -- and the three totals sum to the
unfiltered call's own `total`, so the set is complete by the endpoint's
arithmetic rather than by hope.

    curl -s 'https://registry.cohdl.org/api/search?q=&tier=official&sort=name' \
         -o data/tier-official.json          # and brand, and contrib

CAVEAT the implementer must have: that endpoint is hard-capped at `LIMIT 50`
and takes no `limit`/`offset`. Three tiers under 50 is luck, not design --
official already holds 34. See SPEC.md "The index needs one API change".

Usage:  python3 -I tools/pkgindex.py        (idempotent; rewrites in place)
"""
import json, re, pathlib, datetime

HERE = pathlib.Path(__file__).resolve().parent.parent
TIERS = [
    ("official", "CoHDL official", "a bare name"),
    ("brand", "Verified manufacturer", "@brand/name"),
    ("contrib", "Community", "@contrib/name"),
]
TODAY = datetime.date(2026, 12, 7)
MONTH = "January February March April May June July August September October November December".split()


def load():
    rows, totals = [], {}
    for key, _, _ in TIERS:
        d = json.loads((HERE / "data" / f"tier-{key}.json").read_text())
        assert not d["truncated"] and len(d["results"]) == d["total"], key
        totals[key] = d["total"]
        for r in d["results"]:
            rows.append(
                dict(
                    name=r["name"],
                    tier=key,
                    version=r["latest"],
                    day=datetime.date.fromisoformat(r["updated"][:10]),
                    holds=r["description"].split("Release status")[0].strip(),
                )
            )
    return rows, totals


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def date_short(d):
    return f"{d.day} {MONTH[d.month - 1][:3]} {d.year}"


def row(r, i):
    href = (
        "/design/prototypes/registry/package-passive.html"
        if r["name"] == "passive"
        else "/design/prototypes/registry/package.html"
    )
    return (
        f'                <tr>\n'
        f'                  <th scope="row"><a href="{href}">{esc(r["name"])}</a></th>\n'
        f'                  <td class="num mono">{r["version"]}</td>\n'
        f'                  <td class="mono">{date_short(r["day"])}</td>\n'
        f'                  <td class="idx__holds">{esc(r["holds"])}</td>\n'
        f'                </tr>\n'
    )


def group(text, count):
    return (
        f'                <tr class="group"><th scope="rowgroup" colspan="4">'
        f'{esc(text)} <span class="idx__n">\u00b7 {count}</span></th></tr>\n'
    )


def by_namespace(rows):
    out = ""
    for key, label, shape in TIERS:
        part = sorted((r for r in rows if r["tier"] == key), key=lambda r: r["name"])
        out += group(f"{label} — {shape}", len(part))
        for i, r in enumerate(part):
            out += row(r, i)
    return out


def by_published(rows):
    out = ""
    days = sorted({r["day"] for r in rows}, reverse=True)
    for d in days:
        part = sorted((r for r in rows if r["day"] == d), key=lambda r: r["name"])
        age = (TODAY - d).days
        label = f"{d.day} {MONTH[d.month - 1]} {d.year}"
        if age <= 7:
            label += " — this week"
        out += group(label, len(part))
        for i, r in enumerate(part):
            out += row(r, i)
    return out


def write(page, body, rows, totals):
    p = HERE / "registry" / page
    s = p.read_text()
    s = re.sub(
        r"(<!--#index-->)(?:.*?)(<!--#/index-->)",
        lambda m: m.group(1) + "\n" + body + "              " + m.group(2),
        s,
        flags=re.S,
    )
    week = sum(1 for r in rows if (TODAY - r["day"]).days <= 7)
    s = re.sub(
        r"(<!--#count-->)(?:.*?)(<!--#/count-->)",
        lambda m: f"{m.group(1)}{len(rows)} packages · {week} published this week{m.group(2)}",
        s,
        flags=re.S,
    )
    p.write_text(s)
    print(f"{page}: {len(rows)} rows, {week} this week, tiers {totals}")


if __name__ == "__main__":
    rows, totals = load()
    write("home.html", by_namespace(rows), rows, totals)
    write("home-recent.html", by_published(rows), rows, totals)
