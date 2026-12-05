# Release status: `@contrib/current-sense` 0.1.0

Not yet published. Written 2026-12-05 on the nightly library branch.

## This package's lands

This package declares no lands of its own. `SENSE_INA240A3D` sits on
`soic::TI_D0008A_4214825C` (soic 0.4.3), whose body, provenance and pending
state are `soic`'s to report, not this package's.

## What this package does add

One purchasable part with one exact manufacturer MPN, one device declaration
and one datasheet, retained unmodified beside the package (`docs/`), with its
SHA-256 recorded in `docs/README.md`.

The datasheet is the source for the pin table and for the package drawing the
land was already built from; `tests/library.rs` records the pin digest so a
silent pin change cannot ship.
