# TFM vertical SMT with alignment pins

R04911 TFM-105-02-L-D-A and R04918 TFM-125-02-L-D-A have 5 and
25 positions per row. The [manifest](README.md#samtec-vertical-smt)
records Samtec URLs and SHA-256 for supplied private copies at
inputs/phase3/doc, .source.json records dated 2026-12-24 UTC.
The prints restrict reproduction without written consent. No
redistribution permission has been established for the catalogue.

## Order and limits

ytfm-m.pdf GB pp. 1–3, 7 of 8, Figs. 1, 2, 8 and Table 1. Both
counts are valid for surface mount 02, double row D, L selective
15 microinch gold on phosphor bronze with matte tin tails, black LCP.
A selects moulded alignment pins, not SA, LC, WT, SN or DS.
K in section B-B is .226 ±.006 inch measured at the bend. Allow
.004 inch coplanarity at both counts. Confirm installed height,
access and mating clearance on the actual assembly.

ytfm-d.pdf D-218 pp. 1–2 of 2 confirms the order columns and A
option. The 250 VAC rating and 3.2 A per contact (two powered)
are for TFM with SFM. No unconditional DC limit is given for D001.
Do not transfer automotive ratings or assume procurement status.

## PCB

ytfm-dp.pdf Q pp. 1–2 of 4, Table 1, inch callouts. Centred top
view, +Y down, 01 below 02 at left, pairs advance by .050 inch.
GB Fig. 2 shows the underside. Use the mounting face in Q for
chirality. Rectangles .029 wide by (.250 − .020)/2 long, at
Y = ±(.250 + .020)/4 inch. Paste 1:1 with .006 inch external stencil.

GB Fig. 8 shows .050 diameter REF pegs extending .045 REF. Q gives
two .056 inch NPTHs (1.4224 mm), Y = 0 and spacing N × .050 + .075
inch, hence X = ±4.1275 or ±16.8275 mm. Nominal diametral clearance
.1524 mm. Check finished hole, tolerance stack and underside clearance.
No electrical terminals or paste at the pegs.

Reserve the full Q keep-out rectangle (C = .125 inch plus N × .050
by .225 inch) for the connector, including its own lands and pegs.
The 11.75 or 37.15 by 8.6 mm courtyard adds handling and marking
space. Enforce the keep-out in board review. The courtyard alone
cannot exclude routing. The slotted wall, key notch and peg root
sections need more detail for a seated model.
