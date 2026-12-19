# ADP150 3V3 UJ from Analog Devices

[Analog Devices ADP150](https://www.analog.com/media/en/technical-documentation/data-sheets/ADP150.pdf), Rev. D, August 2020, 19 pages.
Used for `ADP150AUJZ-3.3-R7`. Checked 2026-12-17.
The [distributor copy](https://datasheet.lcsc.com/datasheet/pdf/564bce851d4b7319dbfc8b10ed5b0798.pdf?productCode=C658749) has SHA-256
`65e03524399787163c36e92c857c5d77e4ecdfd637d2a235b54185f94a02daf6`. Page numbers below refer to this revision.
The current manufacturer link can serve a later revision.

The PDF stays with the publisher under LIBRARY.md section 2,
condition 1. See the link to ADI terms of use, section 2.3(a), in
the local source manifest for restrictions on reproduction.

## Exact variant and limits

The ordering guide on p. 19 pairs `ADP150AUJZ-3.3-R7` (LEJ) with
3.3 V and the five-lead UJ-5 option. The similarly named four-ball
device and automotive option are separate parts. The distributor link
identifies a copy of the family sheet. Its store item does not select
the output voltage.

Figure 3 and Table 5 on p. 6 give the top view. Pins 1, 2 and 3 down
the left are VIN, GND and EN. Pins 4 and 5 up the right are NC
(no internal connection) and VOUT. Leave pad 4 unconnected. Drive EN
high to enable output, or tie it to VIN for automatic startup. Bypass
VIN and VOUT to GND with at least 1 µF each. Check the effective
capacitance under bias.

The family input range is 2.2–5.5 V. A 3.3 V output needs headroom.
The output accuracy test in Table 1 on p. 3 starts 0.4 V above VOUT.
Check dropout and thermal limits at the intended load, up to 150 mA.

## UJ-5 copper and solid

Figure 49 on p. 18 specifies a 2.90 × 1.60 mm moulding with 2.80 mm
basic lead span, 0.95 mm basic pitch and 1.00 mm maximum height.
Moulding thickness is 0.70–0.90 and stand-off is 0.10 maximum.
The body therefore starts at 0.10 in the tallest envelope. A standard
1.45 mm model would overstate this height by 0.45 mm.

Rotate the outline top view clockwise by 90° to match Figure 3. Pin 1
is upper left. Board y increases down the page. The library uses
rectangular 1.05 × 0.60 mm pads centred at x = ±1.275. The left row
has y = −0.95, 0 and +0.95, the right row omits the centre. Copper
runs radially from 0.75 to 1.80. A 0.30–0.60 foot ending at the
basic 1.40 puts its heel at 0.80–1.10. Lead width 0.30–0.50 leaves
at least 0.05 per side at nominal centres, with a 0.35 pad gap.
These are derived lands. ADI specifies no stencil or PCB tolerance
here. Confirm both with the intended assembler. The 4.10 × 3.40
courtyard covers pads and body with 0.25 clearance.
