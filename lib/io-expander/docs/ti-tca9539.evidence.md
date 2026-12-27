# Texas Instruments TCA9539PWR (K01777)

SCPS202C, 2016-05, 49 PDF pages. TCA9539PWR manual URL per supplied metadata <https://www.ti.com/lit/ds/symlink/tca9539.pdf>.
Offline file inputs/phase4/doc/ti-tca9539.pdf and adjacent .source.json
dated 2026-12-24. Measured SHA-256
fec29f61c247a467417a4c35ff616ee16379ac4ce95a6c1c8a6d6fe97ef010b9.
No independent download. TI's notice on p. 49 prohibits other reproduction
and display. No redistribution permission established (LIBRARY.md §2,
condition 1).

The 2025-11-10 addendum p. 34 lists TCA9539PWR as Active, Production,
TSSOP PW24, 2000 large tape and reel, marking PW539, −40 to 85 °C.
Pages 36–37 confirm 2000 per reel, pin-one quadrant Q1 on p. 36.
This is the recorded lifecycle at that revision only.
Pages 46–48 show PW0024A, 4220208/A (February 2017), outline,
land and stencil. See [PW review](README.md) for dimensions, frame,
process choices and STEP limitations.

## PW pin and operating checks

Pages 3–4 give INT 1, A1 2, RESET 3, P00–P07 4–11, GND 12,
P10–P17 13–20, A0 21, SCL 22, SDA 23 and VCC 24.
After reset both ports are inputs, push-pull when enabled as outputs.
Configuration and output latches default to FF per bank, polarity to
00, input values follow the pins (pp. 21–22). Read the originating port to
clear its active-low open-drain interrupt (pp. 18–19). Pull SCL and SDA
up to VCC. SDA both receives and sinks ACK/read data.

Strap A1:A0 directly to VCC or GND for 0x74–0x77 (p. 21). Pin 3 is
active-low RESET, minimum low pulse 6 ns (pp. 8, 18). Pull INT and
undriven RESET up to VCC. POR restores defaults. No internal port
pull-ups (p. 16), so provide defined levels for undriven inputs.

Section 6.3 p. 5 gives VCC 1.65–5.5 V, −40 to 85 °C (absolute supply
limit 6 V). Input low −0.5 to 0.3 VCC, high from 0.7 VCC up to VCC
on SCL/SDA or 5.5 V on straps, RESET and P inputs.
