# Vishay Sfernice TSM4 YL

Source for all rows below: [TSM4 51009](https://www.vishay.com/docs/51009/tsm4.pdf),
Rev. 02-Apr-2026, six pages. Supplied privately as
`inputs/phase3/doc/vishay-tsm4.pdf`, 122637 bytes, SHA-256
`1d22a7ad4ab10a8eb89f60ec3e11a59c71e01e5e585b664c35fc82d7a18e8b34`.
The matching sidecar reports this URL as both requested and final
on 2026-12-24. Redistribution rights unestablished. See [source policy](README.md#vishay-sfernice-tsm4-yl).

## Orders and limits

Pages 1, 3, 4 and 5 give the YL top adjust style, two significant
digits followed by a decimal exponent in ohms, K for ±10%, R05 for
a reel of **200** YL units (250 applies to YJ). No custom suffix.
Every row uses `FP_Vishay_TSM4YL`. Page 3 gives the two ceilings in
the last columns for the linear track. Each row has its own voltage
rating for D001. The 300 V element limit on p. 2 is higher than any
working voltage here.

The table preserves the printed values. D001 uses the
[derived full-track limit](README.md#full-track-voltage-on-rv-orders).
In three rows the printed current is more restrictive than both the
working voltage and the nominal power bound. Use 22 mA × 500 ohms =
11 V, 3.5 mA × 20 kohms = 70 V and 2.2 mA × 50 kohms = 110 V.
Keep the other six working voltages. Do not infer extra digits from
the rounded columns or apply the load-life test duty cycle to operation.

| CERN | MPN | Ohms | Working V | Through element mA |
|---|---|---:|---:|---:|
| R11513 | TSM4YL101KR05 | 100 | 5.00 | 50 |
| R11514 | TSM4YL102KR05 | 1000 | 15.8 | 15.8 |
| R11515 | TSM4YL103KR05 | 10000 | 50.0 | 5.0 |
| R11516 | TSM4YL104KR05 | 100000 | 158 | 1.6 |
| R11517 | TSM4YL202KR05 | 2000 | 22.3 | 11.2 |
| R11518 | TSM4YL203KR05 | 20000 | 70.7 | 3.5 |
| R11519 | TSM4YL501KR05 | 500 | 11.2 | 22 |
| R11520 | TSM4YL502KR05 | 5000 | 35.3 | 7.1 |
| R11521 | TSM4YL503KR05 | 50000 | 112 | 2.2 |

Page 2 specifies sealed IP67 cermet, MSL 1, −65 to +150 °C.
TCR ±100 ppm/°C on p. 2 is tabulated as typical over −55 to +125 °C
on p. 3. Do not extend that interval. Electrical travel is 12 turns
nominal, mechanical travel 12 ±2 turns, clutch action at the stops,
operating torque up to 1.8 N·cm. End resistance 1 ohm typical,
contact resistance variation 1% or 3 ohms typical. The initial wiper
position is approximate (50%). From above the screw, clockwise moves
b (2) toward c (3), decreasing R2–3 and increasing R1–2. Counterclockwise
moves it toward a (1). Wiper voltage depends on the polarity applied.

Use all limits simultaneously. Page 2 and the selected p. 3 rows allow
250 mW through 85 °C ambient, then a linear decline to zero at 150 °C
(multiply by (150 − T)/65 above 85 °C). For an unloaded divider check
V²/R and V/R at minimum actual resistance including tolerance and drift.
At −10% alone, 5 V across the 100 ohm order gives 278 mW and 55.6 mA.
Even at nominal resistance the rounded 11.2 V and 112 V entries imply
250.88 mW each. Reduce voltage to meet **both** budgets. For a loaded
tap or rheostat check local track dissipation, wiper limits and faults
separately. The table gives element current only. D001 cannot perform
these checks. Confirm working clearances, reflow profile (p. 2 refers
to profile 2) and tool access in the application.

## Component side, millimetres

Page 1 YL elevation numbers the near pair 1 left and 3 right as viewed
from the pair. The plan with visible screw shows the single return on
the far side. Keep X right and Y down on this plan. Origin is midway
between the recommended rows on the wiper centreline. Preserve the
**2.50** recommended land pitch even though the leads are 2.54 apart.

| Contact | Centre X, Y | Rectangular copper W × H |
|---|---|---|
| 1 a CCW | −1.25, +2.55 | 1.3 × 1.9 |
| 2 b tap | 0, −2.55 | 2 × 1.9 |
| 3 c CW | +1.25, +2.55 | 1.3 × 1.9 |

The recommended 5.1 row distance comes from the soldering sketch.
Use default SMD mask and paste and no drills. Library choices are a
6.6 × 8 courtyard (copper reaches ±1.90 and ±3.50, nominal case half
width 2.40), pin 1 dot at left, side strokes and reference above.
Batch 031 flags historical symbol and land checksum discrepancies.
The 11-turn description and 3.8 row distance in the historical material
are unsuitable for this transcription. Recheck existing board fit.

### Seated envelope

Use the p. 1 YL drawing with general ±0.25. The summary 5 × 5 × 3.7
cannot set YL height. Elevation gives width 4.8, total height 5.3
including 0.2 standoff and case height 5.1. Plan gives body depth
3.5 and lead span 5.7. Model the 5.55 upper height once, with nominal
standoff, nominal plan and centred returns (1.1 each side).
Model 0.13 stock as flat feet with simplified heel connections,
widths 0.8 at X = ±1.27 and 1.3 at X = 0. The screw centre is
(2.4 − 1.2, 2.85 − 3.5). A split 1.5 diameter mark occupies the last
0.01 of the envelope to show orientation. The 0.6 × 0.5 slot is
symbolic in the model. Verify driver fit, access, fillets, bends and
placement tolerance separately. The model omits solder and does not
bound the in-plane tolerance extremes.
