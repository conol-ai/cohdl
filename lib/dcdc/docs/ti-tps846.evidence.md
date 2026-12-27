# Texas Instruments TPS84620RUQR

SLVSA43F, October 2010, revised April 2018, 41 PDF pages.
Offline input `inputs/phase4/doc/ti-tps846.pdf`. Its adjacent
`.pdf.source.json` records retrieval on 2026-12-24 from
TPS84620RUQR <https://www.ti.com/lit/ds/symlink/tps84620.pdf>.
Verified local SHA-256
`291fe4d873f0d613596f0f242599a76be233b661272e2c6a9d25f962f1d365df`.
No live authentication or vendor CAD used. Section 2 batch
`ti-lm2611.pdf`, `ti-tlv62565.pdf`, `ti-tps846.pdf` meets none of
conditions 2, 3 or 4. Apply condition 1 to redistribution of the PDF.
Page 41, Important Notice and Disclaimer (updated October 2025),
paragraphs 1 and 3 explicitly include datasheets, limit use to developing
applications with the described TI products and prohibit other reproduction
and display. Bundling the PDF in a public registry would reproduce it for
general distribution. Keep it private and recheck rights before publication.

Page 34, option addendum dated 18 September 2026, lists TPS84620RUQR
as Active, Production, B1QFN RUQ 47, 500 large T&R. Packing on pp36-37
agrees. This is a dated catalog observation only.

Pages 1, 4-5 and 7-8 give a synchronous buck module with power
switches and inductor inside. VIN bias 4.5 to 14.5 V, switching input
PVIN up to 14.5 V. Observe footnote 1, VIN > 4.5 V and PVIN at least
max(1.7 V, VOUT + 0.5 V). Both absolute maxima are 16 V (p2).
Output 1.2 to 5.5 V, up to 6 A subject to thermal derating. Check
the actual capacitor tables and effective capacitances. Page 5 notes
4-5 call for at least 100 uF on a common input, 4.7 uF ceramic at
VIN with split supplies and at least one 47 uF ceramic within the
output-dependent total. See also Tables 5 and 7.

Table 2 and p8 top view govern all 47 terminals. Keep the 13 DNCs
individually isolated and soldered. Tie INH/UVLO 8 and 9 together
when controlled, open enables (p21). PWRGD is open drain, use a
10 to 100 kohm pull-up to at most 5.5 V when monitored (p19).
Connect SENSE+ (44) to VOUT at the module or load (p12).

VADJ (43) is a required passive programming terminal (p7 Table 2).
Connect RSET directly between 43 and AGND **45** (p12 section 9.1,
p18 Figures 25 and 26). Check this path on the board. A net with only
a test point on VADJ can pass compilation, as can a DNC tied to AGND.

SS/TR (6) accepts a tracking voltage and RT/CLK (35) accepts an
external clock, so both are inputs (p7 Table 2). Ground STSEL (7)
for internal slow start or leave it open for tracking (pp7, 23, 25-26).
For clock synchronization see p24 section 9.13. When RRT is required,
connect it directly from 35 to AGND **34** (p12). At 2.5 V Table 3
lists 1000 kohm while Table 4 says open. Resolve with TI before
using that setting. No timing resistor is inferred here.

Page 2 VDIFF names no unique exposed pad. Do not short PH or VOUT
to ground. Confirm applicability with TI. Page 3 thermal data has an
LMZ31506H heading, so do not assign its thermal metrics to this module.
Review p2 date-code restrictions before reflow, especially before 1814.
Use the p38 height over the introductory shorthand. Pages 38-40,
RUQ0047A 4226440/A (February 2021), give outline, lands and stencil.
**Add masked copper at 45 before fabrication.** See [board work](ruq0047a.md).
