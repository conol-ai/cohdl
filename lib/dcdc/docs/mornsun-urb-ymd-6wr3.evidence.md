# Mornsun URB_YMD-6WR3 isolated DC/DC modules evidence

- Manufacturer: MORNSUN Guangzhou Science & Technology.
- Exact order codes: `URB2403YMD-6WR3`, `URB2405YMD-6WR3`, `URB2409YMD-6WR3`,
  `URB2412YMD-6WR3`, `URB2415YMD-6WR3`, `URB2424YMD-6WR3`,
  `URB4803YMD-6WR3`, `URB4805YMD-6WR3`, `URB4812YMD-6WR3`,
  `URB4815YMD-6WR3`, `URB4824YMD-6WR3`.
- Manufacturer datasheet: "URA_YMD-6WR3 & URB_YMD-6WR3 Series", revision
  `2026.09.18--B/7`, 7 pages, downloaded 2026-12-21 from the maker's own site:
  <https://www.mornsun-power.com/public/uploads/pdf/URB_YMD-6WR3.pdf>
- Datasheet SHA-256:
  `999c7a3188f6d69bca1470335a73d5e4eef4d7b6223eb571a76d85027af6e8f4`,
  1,883,198 bytes, redistributed beside this record as
  `mornsun-urb-ymd-6wr3.pdf` (`tools/datasheet_ship.py lib/dcdc` reports
  `ships`, 1.1x).
- The file's `/CreationDate` is 2026-09-24 and the printed revision is
  `2026.09.18--B/7`: the revision in the manifest is the printed one.
- Function: 6 W isolated single-output DC/DC converter module with a 4:1
  input range, in the maker's YMD through-hole case (page 1, "Features":
  "6W isolated DC-DC converter", "4:1 wide input voltage range",
  "Efficiency up to 88 %", "1500VDC input to output isolation",
  "-40 C to +85 C", "Input under-voltage protection, output short-circuit,
  over-current, over-voltage protection", "Meet CLASS A of CISPR32/EN55032
  EMI standards").
- Datasheet facts:
  - pages 1-2, "Selection Guide", the rows carried here. 24 VDC nominal input
    (9-36, 40 maximum): `URB2403YMD-6WR3` 3.3 VDC at 1500 mA maximum / 0 mA
    minimum, 75/77 % efficiency at those loads, 1800 uF maximum capacitive
    load; `URB2405YMD-6WR3` 5 VDC, 1200/0 mA, 79/82 %, 1000 uF;
    `URB2409YMD-6WR3` 9 VDC, 667/0 mA, 82/84 %, 680 uF;
    `URB2412YMD-6WR3` 12 VDC, 500/0 mA, 83/85 %, 470 uF;
    `URB2415YMD-6WR3` 15 VDC, 400/0 mA, 84/86 %, 220 uF;
    `URB2424YMD-6WR3` 24 VDC, 250/0 mA, 84/86 %, 100 uF. 48 VDC nominal
    input (18-75, 80 maximum): `URB4803YMD-6WR3` 3.3 VDC, 1500/0 mA,
    77/79 %, 1800 uF; `URB4805YMD-6WR3` 5 VDC, 1200/0 mA, 81/83 %, 1000 uF;
    `URB4812YMD-6WR3` 12 VDC, 500/0 mA, 85/87 %, 470 uF;
    `URB4815YMD-6WR3` 15 VDC, 400/0 mA, 86/88 %, 220 uF;
    `URB4824YMD-6WR3` 24 VDC, 250/0 mA, 86/88 %, 100 uF. The current column
    prints maximum/minimum; the minimum load of every code here is 0.
  - page 2, notes to the table: the A2S (chassis) and A4S (DIN-rail) mounting
    codes add input reverse-polarity protection, which raises start-up and
    minimum input voltage by 1 V and lowers efficiency by 2 %; exceeding the
    maximum input voltage may cause permanent damage; the maximum capacitive
    load is the same for Vo1 and Vo2.
  - page 2, "Input Specifications": surge voltage (1 s maximum) -0.7 to 50 V
    for the 24 V series and -0.7 to 100 V for the 48 V series; start-up
    voltage 9 V maximum and 18 V maximum; input under-voltage protection
    5.5/6.5 V (24 V) and 12/15.5 V (48 V); pi input filter; hot plug
    unavailable.
  - pages 3-4, isolation: input-output electric strength 1500 VDC for one
    minute; isolation capacitance 1000 pF typical; operating temperature
    -40 to +85 C, storage -55 to +125 C.
  - page 5, application circuits: 24 V input with 100 uF/50 V input and
    10 uF/50 V output capacitors; 48 V input with 10-47 uF/100 V input and
    10 uF/50 V output; "The products do not support parallel connection of
    their output".
  - page 6, "Pin-Out": the Single column is 1 GND, 2 Vin, 3 +Vo, 4 No Pin,
    5 0V; the Dual column is 1 GND, 2 Vin, 3 +Vo, 4 0V, 5 -Vo.
  - page 6, "Dimensions and Recommended Layout": front view gives the case
    height 11.70 mm, the pin length below the case 4.10 mm and five pins of
    dia 1.00 mm; the bottom view gives the case 25.40 x 25.40 mm, pins 1 and
    2 down one side 5.08 mm apart centred on the lengthwise centreline, and
    pins 3, 4 and 5 down the other side 20.32 mm away, with pin 4 on the
    centreline and pins 3 and 5 10.16 mm either side of it (printed as
    20.32 mm from pin 3 to pin 5). The note under the drawing gives pin
    diameter +/-0.10 mm and general tolerance +/-0.50 mm.
  - page 6, the maker's "Top View (PCB Layout)": 2.54 x 2.54 mm grid, holes
    dia 1.50 [dia 0.059], five holes numbered 1 above 2 on the left and
    5 above 4 above 3 on the right (the bottom view is drawn looking at the
    underside, so its left and right are this view's mirrored ones).
- Geometry cross-check: a 600 dpi render of page 6 measures the case side at
  1028 px (25.40 mm at 40.47 px/mm). Against that scale the pin 1 to pin 2
  spacing is 204 px (5.05 mm against the printed 5.08), pin 3 to pin 5 is
  823 px (20.33 mm against 20.32), the two columns are 817 px apart (20.18 mm
  against 20.32, 0.7 % short), pin 4 sits on the body's horizontal centre
  line to the pixel, pins 1 and 2 sit 2.50 and 2.55 mm either side of it
  (printed 2.54) and the columns 10.07 and 10.11 mm either side of the body
  centre (printed 10.16). The pins draw 44 px across (1.09 mm against the
  printed dia 1.00 mm).
- Hole and ring: the sheet prints the hole (dia 1.50) and the grid, not a
  copper diameter, so the 2.3 mm pad is this library's - the same 0.4 mm
  annulus as the through-hole SIP lands in this package and the DIP land in
  `lib/dip`. Pin 4 keeps its hole: the single-output models print "No Pin"
  there, and the shared land lets a dual model join it later.
- Courtyard: 25.9 x 25.9 mm - the 25.40 mm square case plus 0.25 mm on every
  side - symmetric about the pad centre, which is the body centre.
- Left out: the dual-output URA_YMD-6WR3 codes (pin 4 0V, pin 5 -Vo - their
  own device) and the A2S/A4S mounting codes named in the page 2 notes.
- Not written: the digest for `mornsun-urb-ymd-6wr3.pdf` is not written yet.
