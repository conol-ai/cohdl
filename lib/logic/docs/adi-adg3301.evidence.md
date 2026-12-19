# ADG3301 KS from Analog Devices

[Analog Devices ADG3301](https://www.analog.com/media/en/technical-documentation/data-sheets/ADG3301.pdf), Rev. 0, December 2005, 20 pages.
Used for `ADG3301BKSZ-REEL`, `ADG3301BKSZ-REEL7`. Checked 2026-12-17.
The [distributor copy](https://datasheet.lcsc.com/datasheet/pdf/23c516545d42d48bc7f8715fcfc4023c.pdf?productCode=C143926) has SHA-256
`69a23acf68f27e7527cafd561c9444654ec9d244effe00029f6c1b72d8a92684`. Page numbers below refer to this revision.
The current manufacturer link can serve a later revision.

The PDF stays with the publisher under LIBRARY.md section 2,
condition 1. See the link to ADI terms of use, section 2.3(a), in
the local source manifest for restrictions on reproduction.

## Connection and supply limits

Figure 2 and Table 3 on p. 7 show the package from above. Pins 1, 2
and 3 down the left are VCCA, A and GND. Pins 4, 5 and 6 up the
right are EN, Y and VCCY. EN high enables two-way transfer. Driving it
low puts A and Y in high impedance. The ordering guide on p. 19 lists
both KS-6 packings, marked S0H.

The device rating of 5.5 V is the **upper rail ceiling**. The design
must still enforce 1.15 V ≤ VCCA ≤ VCCY and 1.65 V ≤ VCCY ≤ 5.5 V.
A is referenced to VCCA, Y to VCCY. Check power sequencing and use
local decoupling on both supplies (pp. 16, 18). The input driver needs
at most 150 ohms output impedance and at least 36 mA peak capability
(p. 16). This describes the driver requirement, not a load rating.
Evaluate weak pull-ups and capacitive loads separately.

## KS-6 copper and solid

Figure 39 on p. 19 gives the outline. Rotate its top view clockwise
by 90° on the page. The pin 1 corner is now upper left as in Figure 2,
with increasing board y downward. The 0.65 mm pitch is basic. In mm,
the moulding is 1.15–1.35 across by 1.80–2.20 along the rows. The
lead span is 1.80–2.40, lead width 0.15–0.30, foot length 0.10–0.30.
The 0.80–1.10 dimension is overall height, distinct from the
0.70–1.00 moulding thickness. At the highest envelope the underside
sits 0.10 above the board.

The land is derived from the outline. It is a library choice, not an
ADI solder pattern. Each pad is 0.95 × 0.40, centred at x = ±1.00
and y = −0.65, 0, +0.65. Radial copper runs from 0.525 to 1.475.
A centred lead extends from no farther inward than 1.80/2 − 0.30 =
0.60 to no farther outward than 2.40/2 = 1.20. The pad has 0.05 per
side beyond a maximum-width terminal and 0.25 gaps along the rows.
The 3.50 × 2.80 courtyard keeps at least 0.25 beyond the pads and
largest stated moulding. Recheck registration, mask and paste for
the assembly process.
