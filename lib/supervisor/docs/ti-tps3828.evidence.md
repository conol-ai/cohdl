# TPS3828-50DBVR

TI SLVS165O, April 1998 revised March 2025, 34 pages.
`inputs/phase4/doc/ti-tps3828.pdf` recorded 2026-12-24 UTC from
<https://www.ti.com/lit/ds/symlink/tps3828.pdf>.
SHA-256 `178af015417c5e7beb7c6d3b824cead3910cd17c46cdac666660019cdf2ff575`.
Redistribution rights unverified. Pages 20 and 25 give PDHI,
DBV five leads, Active, Production (5 August 2026), -40..85 C,
3000 large T&R. The NRND rows have a different suffix. Pages 28
and 30 (23 September 2026) include 180 and 178 mm reels, Q3.

Pages 3-8 and 14-15 give active-low open-drain RESET1 (provide
a pull-up to VDD), GND2, active-low MR3 with internal pull-up
(open allowed), WDI4, monitored VDD5 (1.1..5.5 V). Falling
threshold 4.46/4.55/4.64 V over temperature. Reset delay
120/200/300 ms, watchdog 0.9/1.6/2.5 s under p. 8 conditions.
Service on falling edges. Floating WDI disables the watchdog.
Transitions during reset can latch RESET low on this version.
Isolate WDI if the driving system keeps toggling during reset.

Pages 31-33, DBV0005A 4214839/K (08/2024), confirm the pin order,
1.45 mm height limit, pitch, span and paste example for the
shared five-lead land in README. Retain the existing square corners.
