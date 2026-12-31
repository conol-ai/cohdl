# Release status: `esim` 0.3.0

This version uses RFC-035 footprint models. Review and publication remain separate steps.

## This package's lands

The package has one land with a 3D model.

A `model` clause needs cohdl 0.11.0 or later to check or build.

## Re-layout required

Each old 0.2.x pad stops 0.40 mm short of its corresponding nominal
terminal. Keep the new central land isolated. Review the
[height discrepancy and proposed stencil](README.md#geometry-repair-in-030)
before release. The manufacturer has not confirmed the derived PCB pattern.
