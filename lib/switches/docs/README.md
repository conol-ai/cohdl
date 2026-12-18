# Switch source manifest

The `.evidence.md` file is a repository-authored evidence record. Its SHA-256
identifies the upstream manufacturer drawing, which is not redistributed here.

| Local file | Exact item | Source | SHA-256 |
|---|---|---|---|
| `xunpu-ts-1088r-02026.evidence.md` | XUNPU `TS-1088R-02026` | LCSC C455280 manufacturer drawing | `fbcea844b292de8d0377a6b6023cca960ec9907c43e9849f1dad22680ab06383` |
| `ck-pts636.evidence.md` | C&K `PTS636SM25SMTRLFS` | PTS636 Series datasheet, VL 03/14/25, 7 pages | `3de81710d500f0d55da6fee16d49893d8fe163d644e4d4779ec565066737df54` |
| `max16054.evidence.md` | Analog Devices/Maxim `MAX16054AZT+T` | Maxim datasheet 19-4128 Rev 0 | `7dfb9962d107623f1d618a3e66a93484f12c724e3b5160cfa85c5d5297f248b0` |
| `omron-b3f.evidence.md` | Omron `B3F-1000` family | Tactile Switch B3F, `A070-E1-08`, 9 pages | `be9cf69e5f43fb7689448a2097c19858e5643c0e2e49cd77d018881543e27a1f` |

The ordering suffix selects 2.0 mm height, 260 gf actuation and no locating
post. The circuit drawing identifies a normally-open SPST contact. Copper is
transcribed from the manufacturer PCB welding drawing.

## Omron B3F 6 x 6 mm tactile switches (`switches` 0.1.6)

The library's first four-lead through-hole switch: Omron's 6 x 6 mm `B3F`
family, the 4.3 mm flat-plunger models with silver contacts. All four codes
share one body, one land and one SPST-NO contact; the ordering code picks the
operating force.

| Part | MPN | Force | Land |
|---|---|---|---|
| `SW_OMRON_B3F_1000` | `B3F-1000` | 0.98 N, ivory plunger | `FP_OMRON_B3F_100X` |
| `SW_OMRON_B3F_1002` | `B3F-1002` | 1.47 N, yellow | `FP_OMRON_B3F_100X` |
| `SW_OMRON_B3F_1005` | `B3F-1005` | 2.55 N, orange | `FP_OMRON_B3F_100X` |
| `SW_OMRON_B3F_1006` | `B3F-1006` | 4.9 N, red | `FP_OMRON_B3F_100X` |

**Two rows, two contacts.** Omron's "Terminal Arrangement/Internal
Connections (Top View)" joins 4 to 3 and 2 to 1, so the two pins of a row are
one side of the contact and the plunger bridges the rows (page 4).
`TactileSwitchSPST_4Lead` therefore puts pads 1 and 2 on `P1` and pads 3 and 4
on `P2`, and the footprint numbers the pads for a top view - pin 1 front left,
2 front right, 3 back left, 4 back right. The drawing numbers its terminals in
a bottom view, so a top view mirrors them left to right; the two pins of a row
are interchangeable anyway.

**The land is KiCad's, the pattern is Omron's.** The sheet prints "PCB
Processing Dimensions (Reference Only) (Top View) (PCB thickness, t=1.6)":
four 1 +/-0.1 mm holes on a 6.5 +/-0.1 mm by 4.5 +/-0.1 mm pattern (page 4).
KiCad's manufacturer-specific `SW_TH_Tactile_Omron_B3F-100x` (Button_Switch_THT,
footprint format 20260206) uses the same pattern with 1.7 mm pads on 1.0 mm
drills and an 8.7 x 6.7 mm courtyard, and its description cites the same Omron
URL, so this package takes its pad size and courtyard from there rather than
inventing a copper ring.

**The 5.0 mm column is left out.** Page 1 puts `B3F-1020` through `B3F-1026` in
the same drawing with a note that their height is 5.0 +/-0.2 mm. Same land, same
pads, different body height: they belong here when someone needs them, not
before.

**No 3D body.** `models/FP_OMRON_B3F_100X.no-body.md` records the reason: the
sheet dimensions the moulded body and the leads separately, and no printed
envelope covers both, so a body box would either understate the height or
carry an invented lead width.

**The datasheet stays out of the package.** `tools/datasheet_ship.py
lib/switches` puts it at 84 times the package's own 8,580 bytes, past Rule B
condition 4, and conditions 3 and 4 judge the candidates as one set. The
evidence record carries the URL, the document number and the SHA-256 instead,
as this package already does for its three other parts.

## Manufacturer name in 0.1.3

`PUSHBUTTON_CTRL_MAX16054AZT_T` now names its manufacturer `Analog Devices`, not `Analog Devices/Maxim Integrated`. That is the spelling `@contrib/audio-amp` already uses for Analog Devices, and the one supplier pages use, so the part matches them without a manufacturer alias (#73, row 36). The part, its pins and its land are unchanged.
