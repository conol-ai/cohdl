# Kycon KUSBX-SL-CS1N14-B

## Identity

Read [the A3 drawing, p. 1](https://www.kycon.com/Pub_Eng_Draw/KUSBX-SL-CS1N14-B.pdf) and the 3D
entry on the [Kycon part page](https://cloud.kycon.com/website/ajaxps1.html?pno=KUSBX-SL-CS1N14-B) on 2026-12-18.
The revision table gives ECO 20-018, 2020-07-08. Use the drawing
revision in the title block. The document metadata is older.
See [the USB manifest](README.md#kycon-flag-receptacle) for hashes.
Both files stay external. The body uses original primitives.

The [manufacturer STEP](https://cloud.kycon.com/3D/KUSBX-SL-CS1N14-B_A.STEP) carries the
legacy BTR suffix internally. Revision A0.2 removed T&R from the
order code. We used this file for dimensional checks after registering
all 14 terminals and all four tabs to the current drawing. The part
uses the A3 order code. No packing variant or alternate is implied.

## PCB coordinates in millimetres

View the mounting side, +Y down the page. Put the origin midway
between the four shield slots. The mouth stands on its shorter
edge. The plug enters from +Y, parallel to the board.

- A12 at (−0.39, −2.95) and B1 at (+0.39, −2.50) begin the two
  staggered rows. The pitch in each row is 0.90 and the span is 5.40.
  The end contacts A1 and B12 sit at +2.45 and +2.90. Keep the 0.45
  stagger and the resulting −0.025 offset of the array midpoint.
- Use Ø0.40 finished holes in Ø0.60 copper. The nominal ring is
  0.10. Check the board shop's plating, registration and mask web.
- Plated slots at X = ±1.43, Y = ±2.40 measure 0.60 × 1.60.
  The copper length 1.90 gives a 0.15 end ring. Carrying it around
  gives the selected 0.90 copper width. Two split anchors expand
  to 1.80 before insertion. Retain the specified finished slot and
  confirm insertion force, spring travel and PCB thickness on samples.
- The forward slot centres plus 8.10 give the face at +10.50. This
  agrees with B12 plus 7.60. The 3.0 projection places the nominal
  PCB edge at **+7.50**. Verify the edge in the finished outline.
  Subtract 14.55 from the face to get the rear at −4.05. Check plug,
  enclosure and assembly clearances separately.
- A6/B6 share D+ and A7/B7 share D−. The four VBUS and four ground
  contacts follow the A3 pin table. Keep the two CC paths separate.
  Wire the shield deliberately. No SBU or high-speed contacts are
  provided. The 3 A maximum does not specify an operating voltage.

## Model registration

In the supplier file the mating plane is Z = 0. The two exposed
support flats on the insulator are at Y = −0.10. The signal tips at
−1.80 and shield tips at −2.60 therefore extend 1.70 and 2.50 below
the board, matching A3. Sections of the 14 tails and four retaining
legs at that end establish the mapping to land (x, y, height) as
`(X, Z + 10.50, Y + 0.10)`. The opening in a section 0.50 behind
the face spans 2.56 × 8.34. Its centre lies at Y = 4.47 in CAD, or
4.57 above the PCB. The top of the shell is 9.04 above the PCB.

The outer shell measures 3.16 across. Use the larger 3.80 width over
the rear clip, within 3.65 ±0.25 on A3. The model uses nominal extents.
The outside plates, shoulder, contact springs and moulded details
are schematic. See [insert construction](README.md#type-c-model-dimensions).
Tails end flush with the board in the illustration. The board holes
and mating and insertion tolerances require independent inspection.
