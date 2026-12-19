# AD7415 0 RT from Analog Devices

[Analog Devices AD7414/AD7415](https://www.analog.com/media/en/technical-documentation/data-sheets/ad7414_7415.pdf), Rev. E, April 2005, 20 pages.
Used for `AD7415ARTZ-0REEL7`, `AD7415ARTZ-0500RL7`. Checked 2026-12-17.
The [distributor copy](https://media.digikey.com/pdf/Data%20Sheets/Analog%20Devices%20PDFs/AD7414_7415.pdf) has SHA-256
`6b7b0375dc7ee1ff337167ef1e249ec741a306f14c085f4c57b852bf4ca1ba5c`. Page numbers below refer to this revision.
The current manufacturer link can serve a later revision.

The PDF stays with the publisher under LIBRARY.md section 2,
condition 1. See the link to ADI terms of use, section 2.3(a), in
the local source manifest for restrictions on reproduction.

## Address selection and temperature grade

Use the AD7415-0 five-terminal column, not the AD7414 pin diagram.
Figure 5 and Tables 3–4 on p. 6 put AS, GND and VDD on pins 1–3
and SCL and SDA on pins 4 and 5. SDA is bidirectional with an open-drain
output. Provide bus pull-ups. Leave AS floating for 7-bit address 0x48,
or strap it low for 0x49 or high for 0x4A. ADI recommends 1 kΩ when
strapping it. There is no ALERT terminal. The -1 suffix selects a
different address group.

VDD is 2.7–5.5 V. In the p. 3 accuracy table, ±0.5 °C is typical
at 3 V and +40 °C. The specified maximum over −40 to +125 °C at 3 V
is ±3 °C. Use the supply and temperature conditions of each row.
The p. 17 ordering guide identifies `AD7415ARTZ-0REEL7` (3,000)
and `AD7415ARTZ-0500RL7` (500) in RT-5. Only these two packings are
declared. The final 1 in the typeset table is a footnote.

## Compatibility with the existing five-lead land

Figure 22 on p. 16 shows RT-5. Rotate its top view clockwise by
90° to put pin 1 upper left with positive board y down. The 2.90 ×
1.60 mm basic body, 2.80 lead span, 0.95 pitch, 0.30–0.50 lead width
and 1.45 maximum height match the existing DBV model. Pin counts
on the left and right are three and two. The lead foot extends
0.30–0.60 inward from 1.40. The existing copper spans radial
0.75–1.85 with 0.60 width and 0.35 gap. The nominal heel at 0.80
or farther out and the tip at 1.40 fit this land.

Use `logic::SOT5P95X300X145N` from logic 0.2.5. Its centred 4.20 ×
3.40 courtyard leaves at least 0.25 around this body and the copper.
There is no new footprint or 3D file in this package.
