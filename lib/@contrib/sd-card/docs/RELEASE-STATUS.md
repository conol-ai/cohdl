# Release status: `@contrib/sd-card` 0.2.0

This version uses RFC-035 footprint models. Review and publication remain separate steps.

## This package's lands

The package has one land with a 3D model.

A `model` clause needs cohdl 0.11.0 or later to check or build.

**Layout change since 0.1.1.** No pins or copper moved. The earlier
courtyard failed to cover the side wing by 0.38 mm and the card mouth by
0.625 mm. The new rectangle is the union of the original rectangle and the
manufacturer's footprint courtyard after registration. Rerun clearance checks.

This is a push-pull socket. The wing is on the pin 1 side. In the local frame,
the inserted card extends to +5.90 mm on Y. Reserve additional finger and
extraction space beyond the courtyard. The socket model excludes the card.

The [drawing record](drawn-outline.evidence.md) gives both sources and the
coordinate transform. `python3 -I tools/verify_microsd_datum.py FOOTPRINT`
replays the independent ten-pad registration with the cited file.
