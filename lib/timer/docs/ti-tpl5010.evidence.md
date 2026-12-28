# TPL5010DDCT

TI SNAS651A, January 2015 revised September 2018, 27 physical pages.
Private input `inputs/phase4/doc/ti-tpl5010.pdf`, SHA-256
`a62ae27e1c3dd0cef4549fe4e7d10c637359804a09c74791e4814f6aa26a0f39`.
See [source manifest and mechanical audit](README.md) for the TI
manual URL and local-copy limitations.

K01824 uses the literal Part Number TPL5010DDCT. The p. 20
[TI order row](https://www.ti.com/product/TPL5010/part-details/TPL5010DDCT)
dated 10 November 2025 lists Active, Production, SOT-23-THIN
(DDC), six pins, 250 small tape and reel, marking ZAKX.
Pages 22-23 (15 May 2026) confirm 250 and pin 1 in Q3.
Pages 24-26 match the shared DDC0006A drawing and land.
The shorter manufacturer field TPL5010DDC has no such exact row.
No alias, substitution or stock claim follows.

## Connections and timing

Page 4 shows supply VDD 1, ground GND 2, DELAY/M_RST 3 and DONE 4 as inputs
to the timing and watchdog functions, WAKE 5 as an output and
RSTn 6 as an active-low open-drain output. The R01824 symbol
report calls pin 6 an input. Follow TI and review any inherited
schematic. Fit a pull-up (100 kohm recommended, p. 10).

Page 5 recommends 1.8..5.5 V, -40..105 C. Absolute limits include
VDD-GND -0.3..6 V, input voltage on any pin -0.3..VDD+0.3 V,
input current -5..5 mA and at most 6 V between any pair of pins
(note 2). Check each separately. Page 18 recommends 0.1 uF X7R
at the supply and short resistor, WAKE and reset traces.

Pages 6-7 and 9-12 give 100 ms..7200 s intervals. Use 500 ohm
to 170 kohm to ground, 1% or better. POR reads it once (100 ms
typical, 120 ms maximum). Driving pin 3 to VDD during startup
interrupts conversion until release. After conversion a manual
reset requires a high (VIH minimum 1.5 V) for at least 20 ms
in a 30 ms observation. This clears the counters, lowers WAKE
and asserts reset. Restart follows release and the reset pulse.

RSTn stays low through POR and measurement. Reset and WAKE pulse
widths are typically 320 and 20 ms respectively. No WAKE starts
the first interval or the interval following a missed DONE.
Use the first DONE rising edge per interval (low <=0.3 VDD,
high >=0.7 VDD, pulse >=100 ns). It clears the watchdog alone
and ends any active WAKE pulse. Allow at least 20 ms before the
next scheduled WAKE or expect reset. See p. 7 for tDDONE referenced
to falling RSTn or rising WAKE (100 ns minimum delay, tIP minus
20 ms maximum).

## PDF disposition

LIBRARY section 2 condition 4 applies to ti-tpl5010.pdf and
ti-tpl5110.pdf assessed together. Page 27, Important Notice and
Disclaimer, limits use to application development with the described
TI products and prohibits other reproduction and display. Treat
public bundling of this manual as outside that grant (condition 1).
Recheck applicable rights before publication.
