# K01564 · INA194AIDBVT

Texas Instruments SBOS307G, May 2004 revised January 2015, 35 pages.
INA194AIDBVT <https://www.ti.com/lit/ds/symlink/ina194.pdf>
Local reading copy `inputs/phase4/doc/ti-ina194.pdf`, SHA-256
`305554c39c24188d951909f5a21db3a997ed06c9672c691c5a9c44cc60ff120e`.
Origin and redistribution permission unverified. No PDF included.

LIBRARY.md §2, condition 4 applies. Adding `ti-ina194.pdf` and
`ti-lmp8645hv.pdf` as one batch would make the `current-sense`
package more than 50 times its size without them.

Page 26, 11 November 2025 addendum, lists the exact order Active,
Production, DBV-5, small tape and reel of 250, -40..125 C, BJI.
Pages 28 and 30 show two reel/box combinations (Q3). Confirm the
actual reel before feeder setup. No current availability claim.

Pages 1, 3-5 and 12. Pinout 1 gives OUT1, GND2, VIN+3 at the source
end of the shunt, VIN-4 at the load, V+5 (2.7..18 V). The common-mode
range -16..80 V includes negative common mode. This does not confer
linear reverse-current operation. Page 4 separately prints +/-18 V
analog input and differential stress rows, -16..80 V common mode
and a 5 mA note. Resolve any conflict with TI before using those
extremes. Never turn the stress rows into a measurement span.

Use 50 V/V times the positive shunt drop. At 3.3 V supply even 100 mV
would demand 5 V and clip. Allow swing margin under actual load.
Page 5's full-scale row includes a misplaced -16 and the common-mode
row repeats it. Do not derive a limit from that row or apply p. 12's
500 mV family statement irrespective of gain. Page 5 tests gain error
at 20..100 mV. Below 20 mV, pp. 17-20 show degraded accuracy,
including substantial output at zero current. Bypass with 0.1 uF
close to V+ and GND (pp. 12, 20).

Pages 32-34, DBV0005A 4214839/K August 2024. Centred top view with
+y down, pins 1..3 down left, 4..5 up right. Use the sot rounded
1.10 x 0.60 R0.05 contacts on 2.60 rows and 0.95 pitch. No pad for
the optional stub. Full paste (0.125 stencil example), chosen 0.05
NSMD expansion within 0.07 max, 0.25 mask web. The 4.8 x 3.8 court
leaves 0.55 beyond copper and 0.375 beyond the longest body per side.

The shared STEP has span 2.8 (2.6..3.0), body 1.6 x 2.9
(1.45..1.75 x 2.75..3.05), A1 0.10 (0..0.15 typical), A2 1.10
(reference) and A 1.20 (0.90..1.45). Reserve 1.45 plus margin.
The logic proxy's 1.375 mould misses the reference. Here the feet
span 0.95..1.40 radially within copper 0.75..1.85, length 0.45
(0.3..0.6), width 0.40 (0.3..0.5), gauge 0.15 (0.08..0.22). All mm.
