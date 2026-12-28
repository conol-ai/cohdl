# R01366 · USBLC6-2P6

STMicroelectronics DS4260 Rev 7, December 2021, 20 pages.
USBLC6-2P6 <https://www.st.com/resource/en/datasheet/usblc6-2.pdf>
Local reading copy already in this package, `docs/st-usblc6-2-datasheet.pdf`.
SHA-256 `bc30154f310cd631043214ed52571daefe04270587ec55072d49a23bd18b9068`.
No additional redistribution or independent origin authentication.

Page 18 assigns P6 to SOT-666 (mark F). The mark can rotate 90 degrees.
Use the actual index and verify reel direction and machine zero before assembly.
The pocket view on pp. 16–17 has the dot lower left with holes above.
Turn clockwise to the p. 1 functional top view, pin 1 upper left.
Connect pads 1 and 6 together on the PCB for I/O1, and 3 and 4 for I/O2.
Each pair has one logical signal. Keep the two lines separate. Connect
2 to ground and 5 to VBUS. Keep the line, supply and ground routes short
at the connector (section 2). Same-net membership still needs routed copper.

Page 2 gives 3.5 pF maximum per line to ground at 1.65 V, leakage at
5.25 V and VBUS breakdown of at least 6 V at 1 mA. No recommended DC
maximum follows from those tests. Check the operating rail separately.

## ST_SOT666_DS4260

Figures 20–21, pp. 14–15. With x right and y down, turn the land rows
clockwise. Pitch 0.50 mm, 0.99 by 0.30 copper, 0.62 inner gap, 2.60
outer span. Centres at x ±0.805, y −0.50, 0, +0.50. Nominal
copper gap along pitch 0.20. Maximum body length 1.70, height 0.62.
Library choices in mm are the centred 3.60 by 2.30 courtyard and
off-pad index dot. Mask and paste follow copper by default.
Confirm mask web, lead tolerance (b up to 0.34), paste and reflow with
the assembler. No supplier rotation or production clearance inferred.
