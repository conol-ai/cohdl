# Design inventory: `cohdl inventory`

`cohdl inventory [PATH]` prints the resolved design as one JSON document: every
component with its value and part, every physical pin with its net, and the
nets. It is for whoever draws, imports or checks a schematic: unlike
`out/<name>.net`, it also lists the pins that are unconnected or `nc`.

```sh
cohdl inventory hardware/amp > inventory.json
```

| Argument | Meaning |
|---|---|
| `PATH` | project directory or single `.cohdl` file, as for `check` (default: the current directory) |
| `--design`, `--std`, `--no-std` | as for `check` |

The output is always JSON, so there is no `--json` flag.

The design is prepared exactly as `cohdl build` and
[`cohdl check-schematic`](schematic_equiv.md) do it, and the inventory is
printed from the model that `check-schematic` compares. Designators, values,
nets and `nc` pins therefore agree with both.

**The command is read-only.** It writes no artifact, no `design.lock` and no
`cohdl.lock`. Dependencies are resolved offline, as for `check-schematic`; if a
package is not cached (E1102), run `cohdl install`.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | the inventory is on stdout |
| 1 | the project has errors, or a dependency cannot be resolved |
| 2 | wrong usage, or the project declares no `design` |

On exit 1 or 2, stdout is empty. Diagnostics, warnings and notes always go to
stderr; for structured diagnostics use `cohdl check --json`.

## JSON

Shortened; a real document lists every component and net.

```json
{
  "schema_version": 1,
  "design": "Amp",
  "unlocked_designators": [],
  "components": [
    {
      "ref": "J1",
      "path": "Amp::input",
      "value": "Header5",
      "device": "amp::Header5",
      "device_name": "Header5",
      "variant": null,
      "part": "amp::HDR5",
      "mpn": "HDR-5",
      "mfr": "Example",
      "footprint": "amp::Land",
      "nc": ["5"],
      "pins": [
        { "number": "4", "name": "GND", "role": "passive", "net": "GND", "nc": false },
        { "number": "5", "name": "SPARE", "role": "passive", "net": null, "nc": true }
      ]
    }
  ],
  "nets": [
    { "name": "SIG", "pins": [{ "ref": "J1", "pin": "3" }, { "ref": "U1", "pin": "3" }] }
  ]
}
```

Every key is always present. A fact that is not known is `null`.

| Field | Meaning |
|---|---|
| `schema_version` | changes only when an existing field changes meaning or goes away |
| `design` | name of the design |
| `unlocked_designators` | designators not in `design.lock` yet. They may still change: run `cohdl build` before you rely on them |
| `ref` | reference designator |
| `path` | the instance's path in the source |
| `value` | the value `check-schematic` compares: the capacitance, resistance, inductance or frequency, else the device name |
| `device`, `device_name` | the device's full path, and its last segment |
| `variant` | the selected package variant, `null` if the device has none |
| `part` | full path of the bound part |
| `mpn`, `mfr`, `footprint` | from the part's `primary` entry; `footprint` is a full path |
| `nc` | the numbers of the component's `nc` pins, the same ones that have `"nc": true` |
| `pins` | one row for each **physical** pin of the selected variant |
| `nets` | every net with its physical pins, as in the `.net` file |

A pin row has the physical `number`, the logical `name`, the `role` (`input`,
`output`, `bidirectional`, `passive`, `power_in` or `power_out`), the `net` and
`nc`. A logical pin with several numbers has one row for each, with the same
name. Its state is one of:

| `net` | `nc` | Meaning |
|---|---|---|
| a name | `false` | on that net |
| `null` | `true` | declared not connected |
| `null` | `false` | left open, and the design does not declare it `nc` |

A net can hold a single pin. That pin joins nothing, and `check-schematic`
counts it as unconnected.

Order is fixed: components by designator (`C2` before `C10`); pins by number,
then those that are not plain numbers, as text (`A1`, `A10`, `A2`); nets by
name; `unlocked_designators` by instance path. The same inputs give the same
bytes.

Fitted state (DNP) is not part of a CoHDL design, so it is not here.

## Verification

`tests/inventory_cli.rs` pins the shape, checks the components, values and nets
against the `.net` file of a build (for the schematic fixture and for
`examples/rpi-pico2`), and checks that no file is written.
