# Texas Instruments TCA6416APWR (K01763)

SCPS194F, 2023-01, 45 PDF pages. TCA6416APWR manual URL per supplied metadata <https://www.ti.com/lit/ds/symlink/tca6416a.pdf>.
Offline file inputs/phase4/doc/ti-tca6416a.pdf and adjacent .source.json
dated 2026-12-24. Measured SHA-256
a7deab846f35a9f1377c260b3e517fbac90683416bab1aa28028b45e53fc292b.
No independent download. TI's notice on p. 45 prohibits other reproduction
and display. No redistribution permission established (LIBRARY.md §2,
condition 1).

The 2026-07-29 addendum p. 34 lists TCA6416APWR as Active, Production,
TSSOP PW24, 2000 large tape and reel, marking PH416A, −40 to 85 °C.
Pages 36–37 confirm 2000 per reel, pin-one quadrant Q1 on p. 36.
This is the recorded lifecycle at that revision only.
Pages 38–40 show PW0024A, 4220208/A (February 2017), outline,
land and stencil. See [PW review](README.md) for dimensions, frame,
process choices and STEP limitations.

## PW pin and operating checks

Pages 3–4 give INT 1, VCCI 2, RESET 3, P00–P07 4–11, GND 12,
P10–P17 13–20, ADDR 21, SCL 22, SDA 23 and VCCP 24.
After reset both ports are inputs, push-pull when enabled as outputs.
Configuration and output latches default to FF per bank, polarity to
00, input values follow the pins (pp. 22–23). Read the originating port to
clear its active-low open-drain interrupt (pp. 19–20). Pull SCL and SDA
up to VCCI. SDA both receives and sinks ACK/read data.

ADDR straps directly to GND or VCCP (0x20 or 0x21, pp. 20–21). Keep
stable through transactions. Table 5-1 allows INT and undriven RESET
pull-ups to VCCI or VCCP. Prefer VCCI per p. 17 and check thresholds.
RESET low for at least 4 ns (pp. 9, 19) restores defaults. POR follows
VCCP. Raise VCCP before VCCI to avoid stuck-low SDA (pp. 20, 29).
Bias possibly floating port inputs (p. 27 note E).

Section 6.3 p. 6 applies separately to VCCI (controller) and VCCP
(ports). Each takes 1.65–5.5 V for −40 ≤ TA ≤ 85 °C and 1.65–3.6 V
for 85 < TA ≤ 125 °C. Absolute limit 6.5 V (p. 5). Above 85 °C, 3.600 V
meets the family supply limit, 3.601 V and 5.5 V exceed it on either
rail. D001 accepts all three under the 5.5 V rating for the listed
order range. The high-temperature table does not qualify this order
above the addendum's 85 °C ceiling.

Input high starts at 0.7 times VCCI on SCL, SDA and RESET, or 0.7 times
VCCP on ADDR and P ports. Low ranges from −0.5 V to 0.3 times the
corresponding rail. SCL and SDA must stay at or below VCCI. RESET,
ADDR and P inputs have a 5.5 V high limit even where supply limits
are lower. Check the actual receiver and rail combination.
