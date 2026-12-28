# UCC27518AQDBVRQ1, UCC27519AQDBVRQ1

UCC27518AQDBVRQ1, UCC27519AQDBVRQ1 | ti-ucc27518a-q1.pdf | SLVSC90B, revised August 2015 | 32 pages | <https://www.ti.com/lit/ds/symlink/ucc27518a-q1.pdf> | SHA-256 `d84f5c403b793483357314bfe04a06892ded3c409dd650c5f74f7da8f307a5b8`

Private reading copy `inputs/phase4/doc/ti-ucc27518a-q1.pdf`. The adjacent
.pdf.source.json records the URL and capture on 2026-12-24 at 13:56:32 UTC.
Hash verified locally. Redistribution rights unestablished. Page numbers
count from the first PDF page. No live availability check.

The local hash check does not authenticate the vendor copy.
Under LIBRARY.md §2, condition 4, gate-driver keeps all three PDFs
out of the package because adding `di-3003.pdf`, `ti-ucc27518a-q1.pdf`
and `ti-ucc27533.pdf` together exceeds the package growth limit.
See TI's Important Notice and Disclaimer on p. 32 for restrictions
on reproduction and display.

Pages 26–28. Both exact rows are Active, Production in the 10-Nov-2025
addendum, DBV SOT-23 five pins, large tape and reel, 3000, Q3 pin 1
in the 24-Apr-2020 materials table. Use the order's −40..125 C limit
for selection. Page 5 allows ambient to 140 C and p. 6 characterizes
that range. Obtain confirmation before relying on the higher endpoint.

Pages 4, 14 and 16–17 give the following top views and logic.

- K01922 UCC27518AQDBVRQ1 (EAFQ). EN 1, GND 2, IN− 3 (IN_N,
  200 kohm pull-up to VDD), OUT 4, VDD 5. Enabled low input drives high.
- K01923 UCC27519AQDBVRQ1 (519Q). EN 1, GND 2, IN+ 3 (IN_P,
  230 kohm pull-down to GND), OUT 4, VDD 5. Enabled high input drives high.

For each, EN pulls up to VDD through 200 kohm. Open EN enables
standard operation if disable control is unnecessary. Low EN,
floating signal or UVLO forces OUT low. Drive the signal explicitly.
Both paths use one OUT, despite the OUTA/B stress labels on p. 5.
Pages 6 and 16 specify 4 A peak source and sink at 12 V (0.22 uF,
1 kHz on p. 6). Page 5 lists 0.3 A continuous absolute maximum.

Pages 5–6. Recommended VDD 4.5..18 V, IN and EN 0..18 V relative
to GND. VDD absolute 20 V. Allow for VON up to 4.67 V over the
electrical table range before assuming startup. At 12 V typical
IN rising/falling thresholds are 55/39 percent of VDD, EN 2.1/1.25 V.
Check margins separately. D001 checks only a single ceiling.

## DBV0005A, pp. 29–31

4214839/K, August 2024, mm. Top view 1–3 down the left, 4–5 up
the right. Reuse sot::TI_DBV0005A_R005_NSMD. Example 1.10 by 0.60,
R0.05 pads, pitch 0.95, rows 2.60 apart. Process choices include
0.05 mask relief (NSMD max 0.07), full paste per 0.125 stencil
example and 4.8 by 3.8 courtyard. Check registration and paste release.

Model span 2.8 within 2.6..3, mould 1.6 by 2.9 within 1.45..1.75
by 2.75..3.05. Overall 1.20 within 0.90..1.45, stand-off 0.10
within 0..0.15 TYP, plastic exactly REF 1.10. Lead width 0.40
within 0.30..0.50, gauge 0.15 within 0.08..0.22, seated length
0.45 within 0.30..0.60. Reserve 1.45 plus assembly margin, 0.25
above the model. Bypass VDD to GND locally and minimize both gate
charge and discharge loops through the switch return.
