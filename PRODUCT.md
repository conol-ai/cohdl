# Product

<!-- impeccable:product-schema 1 -->

> Written 2026-12-06 from the repository alone (CLAUDE.md, `site/`, `registry/`, `docs/`), in a
> session where nobody could be interviewed. Every line is an inference from that evidence until
> the owner confirms it; nothing here was stated by a person in an interview.

## Platform

web

## Users

Electronics engineers, and firmware/software engineers who design their own boards, evaluating or
using CoHDL at a desk next to a PCB tool (KiCad, LCEDA Pro), a terminal and component datasheets.
On cohdl.org they are deciding whether to trust a compiler with a board. On registry.cohdl.org
they are mid-design, looking up a part, a land pattern, its pin facts and its 3D body.

A second audience is AI coding agents: the language, the `--json` diagnostics and the registry
search are built to be driven by a model. They read the CLI and the API, not these pages.

## Product Purpose

CoHDL is a language and compiler for PCB schematics. A board is typed text; the compiler checks
it (units, pin obligations, four residual DRC rules) and emits a KiCad netlist, BOM, footprints,
layout constraints, IPC-2581, a native `.kicad_pcb` and an LCEDA Pro netlist. The registry
distributes versioned, content-hashed component packages with their datasheet evidence, land
patterns and 3D bodies.

## Positioning

Same source and the same exact dependency set give the same verdict, the same designators and
the same output bytes. Errors name the exact instance, pin and unit. Dependencies are exact
versions with a sha256 the registry computed, verified before any source is parsed.

## Operating Context

`cohdl check` / `build` / `fmt` / `add` / `install` / `publish` in a terminal; `cohdl.toml`,
`cohdl.lock`, `design.lock`; KiCad and pcbnew; assembler placement previews; manufacturer
datasheets and their land-pattern drawings; STEP bodies.

## Capabilities and Constraints

- cohdl.org is static HTML: page bodies in `site/content/`, built with their shared layouts by
  Eleventy into `site/dist/`. Nothing is rendered in the browser.
- registry.cohdl.org is React 19 + Vite + TanStack Router, served by a Cloudflare Worker with a
  strict CSP (`script-src 'self'` plus named hosts; no inline scripts).
- The registry's 3D body viewer loads three.js and a precomputed GLB only after the visitor asks
  for a body.
- A merge to `main` deploys both surfaces.

## Brand Commitments

- Name "CoHDL"; the mark in `site/public/logo.svg`; "A project by Conol."
- Headline in use: "The schematic is source code."
- Not confirmed as binding by the owner: the current dark navy and blue palette.

## Evidence on Hand

- Real compiler output and source in `site/public/docs/getting-started/` (Blinky, E113, E701).
- OpenMicroKbd case study with photographs in `site/public/img/openmicrokbd/`.
- Live registry data: package evidence records, land geometry, STEP bodies and their meshes.
- No testimonials, customer logos, benchmarks or usage numbers exist; do not invent them.

## Product Principles

- State what the compiler does and show its real output; never claim.
- Say plainly what is unfinished ("pending", "no body, with a written reason").
- Exactness over approximation: versions, hashes, dimensions and units are shown in full.
