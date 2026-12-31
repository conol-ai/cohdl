# ADM6316BX46ARJZ-R7

Analog Devices, Rev. H (December 2015), 14 pages. Historical DigiKey
copy `inputs/phase4/doc/adi-adm-dk.pdf` received 2026-12-24 UTC from
<https://media.digikey.com/pdf/Data%20Sheets/Analog%20Devices%20PDFs/ADM6316-22_RevH.pdf>.
SHA-256 `0d5ff0ec2532d86cc665d7b779673af93b998d35ab74e71491cb3667ee023662`.
Redistribution rights unverified. Only the distributor copy was supplied.
Its author metadata, p. 1 title, p. 2 history and p. 14 D04533
footer identify the edition. The publisher reference embedded on p. 1
is `www.analog.com/ADM6316?doc=ADM6316_6317_6318_6319_6320_6321_6322.pdf`
(HTTP product link). No verified direct ADI download or lifecycle
update is available here. Do not infer present availability.

The exact standard model row on p. 12 and code diagram and guide on
pp. 13-14 give A (-40..85 C), RJ-5, Z RoHS, R7 reel of 3000,
M7Q. The historical guide notes a four-reel minimum.
Pages 3-6 and 9-11 give RESET1 active-low push-pull, GND2, MR3
active low (1 us minimum, internal 52 kohm typical), WDI4 and
monitored VCC5 (1..5.5 V). Leave MR open if unused. Toggle WDI
within timeout or leave open to disable. No output pull-up required.
46 means 4.63 V nominal, X gives 71/102/153 ms watchdog. For B
use the consistent 20..40 ms reset bounds. Typical values differ
between p. 3 (28 ms) and p. 11 (30 ms).

Page 13 Fig. 22 puts pin 1 at lower left in the dimensioned view.
Turn clockwise 90 degrees to the p. 6 top view. ADI supplies an outline
without a recommended land. ADI_RJ_5 reuses the logic rectangular pads
and layout (see README). Each pad spans 0.75..1.85 mm from centre,
beyond even the 1.50 mm outer tip. The nominal 0.45 × 0.40 mm contact
fits with 0.20 mm at the heel, 0.45 mm at the toe and 0.10 mm per side.

The DBV5 proxy in logic spans z = 0.075..1.45 mm. Its 1.375 mm
moulding exceeds the 1.30 mm limit in the lower left view. The
[dedicated model](../models/ADI_RJ_5.step.md) uses 0.15 mm clearance
and 1.30 mm moulding at the 1.45 mm maximum. The lower right view
distinguishes the 0.60 mm basic projection from the 0.35..0.55 mm
foot. Only the flat end seats on copper. This model is derived from
the unverified distributor copy for local review.
