# Release status: `cellular` 0.3.0

This version uses RFC-035 footprint models. Review and publication remain separate steps.

## This package's lands

2 lands with the following outcomes — 2 modelled, 0 with a no-body record, 0 pending.

A `model` clause needs cohdl 0.11.0 or later to check or build.

## Breaking correction from 0.2.1

`FP_T520_D` moves the centres from ±2.00 to ±3.12 mm and adopts the
KEMET 7343-31 density B pad sizes and courtyard. Re-route both contacts,
check the positive terminal on pad 1, and regenerate the stencil.
The 3.10 mm upper case limit does not qualify the old electrical part.
**Do not release an order against the 070 suffix on this evidence.**
Confirm the exact order code and the application requirements first.

The Air780E/EG layout is unchanged. Its height is nominal only. Keep
assembly and mechanical tolerances separate from this outline.
