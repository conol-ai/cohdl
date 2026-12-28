# K09178 · LMP8645HVMKE/NOPB

Texas Instruments SNOSB29H, November 2009 revised May 2022, 30 pages.
LMP8645HVMKE/NOPB <https://www.ti.com/lit/ds/symlink/lmp8645hv.pdf>
Local reading copy `inputs/phase4/doc/ti-lmp8645hv.pdf`, SHA-256
`da1b5602d344ef3098d3e18c9186e5b896591addf603ca8dd3babe9677eb1db6`.
Origin and redistribution permission unverified. No PDF included.

LIBRARY.md §2, condition 4 applies. Adding `ti-ina194.pdf` and
`ti-lmp8645hv.pdf` as one batch would make the `current-sense`
package more than 50 times its size without them.

Page 23, 6 February 2026 addendum, exact order Active, Production,
SOT-23-THIN DDC-6, 250 small tape and reel, -40..125 C, AK6A.
Pages 25-26 confirm DDC, Q3. No current availability claim.
Figure 5-1 says DD. Use p. 3 Table 5-1 and its top view numbering,
with DDC established by the explicit order and mechanical pages.

Pages 1, 3-7, 11-15 and 20-21. Single-ended VOUT1, V-2, supply-side
+IN3, load-side -IN4, RG5 and V+6. Connect the shunt Kelvin pair.
VS = V+ minus V- is 2.7..12 V. Bypass locally with 0.1 uF.
HV common mode -2..76 V permits negative common mode. Measure a
positive differential. The 13.2 V supply, -6..80 V input and 6 V
differential stress limits are separate. Check clearance at bus voltage.

TI lists RG (pin 5) as I/O for an external gain resistor (p. 3, Table 5-1).
Figure 7-1 and equations 1-3 (p. 11) show a current of VSENSE / RIN
flowing through RGAIN to ground. VOUT (pin 1) buffers the resulting voltage.
Under the programming-resistor convention in LIBRARY.md, RG is a required
`passive` pin. Keep RGAIN close and return it directly to the ground pin
(p. 21). Do not drive RG externally. Avoid adding capacitance to this
high-impedance node (p. 12).

Nominal gain = 200 uA/V times RGAIN = RGAIN / 5 kohm.
The 1..100 V/V setting range and 600 mV typical sense entry
(VCM 12 V, RG 5 kohm) cannot be combined arbitrarily. Apply
equations 4-6 to VSENSE times gain. Stay below the loaded output
limit throughout. Also cap at 1.3 V for VCM -2..1.8 V, and at
VCM minus VSENSE minus 0.25 V for VCM 1.8 V through VS. Respect both
at the boundary. For example 50 kohm gives 10 V/V, so at low common
mode even 150 mV demands 1.5 V and violates the first constraint.

Pages 27-29 give DDC0006A 4214841/E. Use the dedicated sot NSMD
variant and seated model described in its ti-ddc0006a.evidence.md.
