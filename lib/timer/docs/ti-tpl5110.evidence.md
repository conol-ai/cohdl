# TPL5110DDCR

TI SNAS650A, January 2015 revised September 2018, 27 physical pages.
Private input `inputs/phase4/doc/ti-tpl5110.pdf`, SHA-256
`1f1b280beedd244762edca079316e22ebd62f7f02cdbf0ce91ecee2820246f18`.
See [source manifest and mechanical audit](README.md) for the TI
manual URL and local-copy limitations.

K01825 uses the literal Part Number TPL5110DDCR. The p. 20
[TI order row](https://www.ti.com/product/TPL5110/part-details/TPL5110DDCR)
dated 10 November 2025 lists Active, Production, SOT-23-THIN
(DDC), six pins, 3000 large tape and reel, marking ZALX.
Pages 22-23 (5 September 2025) confirm 3000 and pin 1 in Q3.
Pages 24-26 match the shared DDC0006A drawing and land.
The shorter manufacturer field TPL5110DDC has no such exact row.
No alias, substitution or stock claim follows.

## Connections and timing

Page 3 shows VDD 1, GND 2, inputs DELAY/M_DRV 3 and DONE 4,
gate output DRV 5 and mode input EN/ONE_SHOT 6. Retain both
functions of pins 3 and 6 despite truncated R01825 labels.
Hard-wire pin 6 to VDD for timer operation or GND for one-shot.
The mode applies after resistance measurement (p. 9). A separate
logic rail of matching voltage does not satisfy the strap.

Page 4 recommends 1.8..5.5 V, -40..105 C. Absolute limits include
VDD-GND -0.3..6 V, input voltage on any pin -0.3..VDD+0.3 V,
input current -5..5 mA and at most 6 V between any pair of pins
(note 2). Check each separately. Page 17 recommends 0.1 uF X7R
at the supply and short timing, strap and gate traces.

Pages 5-6 and 8-12 give 100 ms..7200 s intervals. Use 500 ohm
to 170 kohm to ground, 1% or better. POR reads it once (100 ms
typical, 120 ms maximum). Driving pin 3 to VDD during startup
interrupts conversion until release.

DRV defaults high after measurement. Low turns on the external
MOSFET at interval start. Without DONE the normal
on-time is tIP minus 50 ms. In timer mode the final 50 ms are
off before the next cycle. One-shot starts once at power-up,
with subsequent starts by manual request. The first valid DONE
rising edge during the on window drives DRV high and cuts power
(low <=0.3 VDD, high >=0.7 VDD, pulse >=100 ns). See p. 6 for
tDDONE from falling DRV (100 ns minimum delay, tDRV maximum).

A manual request on pin 3 needs a high (VIH minimum 1.5 V) for
at least 20 ms in a 30 ms observation. A new request while DRV
is already low is ignored. An accepted request resets the counters
and asserts DRV within the next 10 ms. Holding the request high
can extend the on-time and masks DONE. Counters restart on release.

## PDF disposition

LIBRARY section 2 condition 4 applies to ti-tpl5010.pdf and
ti-tpl5110.pdf assessed together. Page 27, Important Notice and
Disclaimer, limits use to application development with the described
TI products and prohibits other reproduction and display. Treat
public bundling of this manual as outside that grant (condition 1).
Recheck applicable rights before publication.
