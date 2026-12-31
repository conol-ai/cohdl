# Release status: `@contrib/mic` 0.2.0

This version uses RFC-035 footprint models. Review and publication remain separate steps.

## This package's lands

The package has one land with a 3D model.

A `model` clause needs cohdl 0.11.0 or later to check or build.

## Layout migration from 0.1.1

`FP_TDK_T3902` keeps all copper, paste and hole coordinates. The courtyard formerly centred at Y +0.327 mm missed the −Y end of the nominal can by 0.077 mm. Centre it on the body and move the reference clear of the new upper edge. Recheck neighbours and legend clearance. No placement transform is required.
