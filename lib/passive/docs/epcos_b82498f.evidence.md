# EPCOS SIMID 0805-F wirewound inductors

EPCOS, SMT Inductors, SIMID Series B82498F, SIMID 0805-F,
`B82498–F****–*–2–7659`, 11 November 2004, seven pages.
The supplied [DigiKey mirror](https://media.digikey.com/pdf/Data%20Sheets/Epcos%20PDFs/B82498F.pdf)
is the only recorded URL. The offline inputs provide no manufacturer URL
or evidence of currency. Verify the current specification and packing with
the manufacturer before procurement.

- Local file `inputs/phase2/doc/yb-82498f.pdf`, 79,789 bytes, SHA-256
  `41718c2204676ccfaaa701706637bb7e721ef643f4f0d8dbab22d052079a6847`.
- Adjacent `yb-82498f.pdf.source.json`, timestamp 2026-12-24T18:36:30.049077Z,
  SHA-256 `3a9db5502598ec30aa8ab808ba580fd13baea47b65b4f0f64e5c410cdc29d44e`.
  The recorded URL and final URL agree. The local digest matches the record.
- LIBRARY.md §2 condition 3 applies. Redistribution rights are also
  unestablished. Only derived facts are included. The page images show the
  EPCOS logo, series, date and document identifier. Read inequality signs
  and the drawing from the images because text extraction loses symbols.

## Exact order codes

The public symbol is `IND_EPCOS_` followed by the full MPN. The three
digits after the core digit give two significant figures and a decimal
exponent in nH for these rows. Page 4 note 2 replaces the plus sign with
J (±5%). Page 5 prints J directly. Retain all three trailing zeros.

| MPN | Page and core | Code | L (nH) | fL (MHz) | Q min | fQ (MHz) | IR (mA) | DCR max (ohm) | SRF min (MHz) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| B82498F1222J000 | 5 ferrite | 222 | 2200 | 7.96 | 20 | 7.96 | 130 | 1.60 | 330 |
| B82498F3151J000 | 4 ceramic | 151 | 150 | 100 | 45 | 250 | 400 | 0.42 | 1150 |
| B82498F3331J000 | 4 ceramic | 331 | 330 | 100 | 45 | 250 | 220 | 1.50 | 800 |
| B82498F3470J000 | 4 ceramic | 470 | 47 | 200 | 65 | 500 | 600 | 0.13 | 2000 |

Page 2 defines IR as maximum permissible DC at rated temperature 125 °C
with temperature rise ≤25 K and the inductance decrease criterion printed
as ΔL/L₀ ≤ ±10%. Page 7 shows ambient derating toward zero at 150 °C.
Do not treat IR as a separate saturation rating. DCR is measured at
20 °C ambient with current below IR. SRF uses HP 8720D. L and Q use
HP 4291A and fixture 16197 at their separate frequencies above, with
a 2.0 × 1.2 × 0.8 mm short, pad distance printed as 0.9 + 0.1 mm and
200 pH short inductance disregarded. These are sheet characteristics.
Only inductance is a typed ChipInductor spec. Other limits are metadata.

Page 1 describes unmarked parts, Ag/Pd/Pt thick-film terminals, reflow
and wave soldering, and 8 mm blister tape on a 178 mm reel. Pages 4–5
label the order column 180 mm. Reel diameter remains unresolved.
No packing substitution, alternate or supplier binding is made.

## Land and model

Page 3 shows two opposite contacts with no polarity or numbering.
Use required passive A/1 on the left and B/2 on the right in board top
view (+x right, +y down). The layout is symmetric about both axes.
The soldering area (0.5 ±0.1 by 1.3 ±0.1 mm) describes the component.
The welding area (30% of contact area) is excluded from solderability
assessment. Neither defines the PCB pad.

For the PCB take the page 3 recommended nominal outer span 3.2 ±0.4,
gap 1.0 ±0.1 and transverse width 1.5 ±0.2 mm. Each rectangular land
is (3.2 − 1.0)/2 by 1.5 mm, centred at x = ±(3.2 + 1.0)/4, y = 0.
Both are undrilled SMD with standard copper, paste and mask layers.
Review actual mask and stencil settings with the assembler. The 1 mm
gap exceeds the repository's 0.075 mm chip spacing reference.

The library adds 0.25 mm per edge beyond the union of copper and
maximum body, giving a centred 3.7 × 2.2 mm courtyard. Reference at
(0, −2.1) mm and omission of a polarity mark are library choices.
Page 3 front and end views bound the overall epoxy-covered envelope
at 2.3 × 1.7 × 1.4 mm. The generated solid uses these maxima from
the seating plane. It represents clearance only. No vendor, KiCad or
supplier model was supplied for this geometry. No external CAD was used.
