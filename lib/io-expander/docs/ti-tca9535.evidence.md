# Texas Instruments TCA9535PWR (K01774)

SCPS201F, 2026-09, 50 PDF pages. TCA9535PWR manual URL per supplied metadata <https://www.ti.com/lit/ds/symlink/tca9535.pdf>.
Offline file inputs/phase4/doc/ti-tca9535.pdf and adjacent .source.json
dated 2026-12-24. Measured SHA-256
f98f7289df3edb710c102e28510861539006fe75f3cf3d417b2b1edf809f5009.
No independent download. TI's notice on p. 50 prohibits other reproduction
and display. No redistribution permission established (LIBRARY.md §2,
condition 1).

The 2026-10-23 addendum p. 34 lists TCA9535PWR as Active, Production,
TSSOP PW24, 2000 large tape and reel, marking PW535, −40 to 85 °C.
Pages 36–37 confirm 2000 per reel, pin-one quadrant Q1 on p. 36.
This is the recorded lifecycle at that revision only.
Pages 42–44 show PW0024A, 4220208/A (February 2017), outline,
land and stencil. See [PW review](README.md) for dimensions, frame,
process choices and STEP limitations.

## PW pin and operating checks

Pages 3–4 give INT 1, A1 2, A2 3, P00–P07 4–11, GND 12,
P10–P17 13–20, A0 21, SCL 22, SDA 23 and VCC 24.
After reset both ports are inputs, push-pull when enabled as outputs.
Configuration and output latches default to FF per bank, polarity to
00, input values follow the pins (pp. 23–24). Read the originating port to
clear its active-low open-drain interrupt (p. 17). Pull SCL and SDA
up to VCC. SDA both receives and sinks ACK/read data.

Table 4-1 labels SDA input but the low output current limits and
protocol require bidirectional operation (pp. 6–8, 20–21). Pull INT
up to VCC and bias unused ports through about 10 kohm to either rail
(p. 4 note 1). A2:A1:A0 strap directly to VCC or GND for 0x20–0x27
(p. 23). Pin 3 is A2. Reset by power cycling, no RESET input
(pp. 18, 28–29).

Section 5.3 p. 6 gives VCC 1.65–5.5 V (absolute 6 V p. 5). Its 125 °C
family limit exceeds the order row's 85 °C. Use the order limit.
Input low −0.5 to 0.3 VCC, high from 0.7 VCC up to VCC on SCL/SDA
or 5.5 V on straps and P inputs.
