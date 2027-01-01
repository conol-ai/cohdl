# Littelfuse P6SMB, surface mount TVS

Private input `inputs/phase2/doc/zlf-p6smb-s.pdf`, six pages, revision
BA.06/28/21 (2021-06-28), © Littelfuse. SOS electronic mirror recorded
2026-12-24 UTC in the adjacent .pdf.source.json. The 1,129,804 bytes match
SHA-256 `1c25a0f764672b4db2df7a8de73a5d669b27e90528121ac3c8501e3c96aeb288`.
Page 1 embeds the following manufacturer reference, retained verbatim
including its double extension. It was not fetched or tested.

P6SMB15A P6SMB220A P6SMB220CA P6SMB24A P6SMB33A P6SMB36A P6SMB39A P6SMB43A — <http://www.littelfuse.com/~/media/Electronics/Datasheets/TVS_Diodes/Littelfuse_TVS_Diode_P6SMB_Datasheet.pdf.pdf>

See the [source manifest](README.md#littelfuse-smb-candidate) for the actual
mirror URL, independent DigiKey cross-check, land decisions and
[shunt polarity](README.md#tvs-shunt-polarity).
Redistribution permission unestablished. No PDF or vendor CAD included.

## Electrical characteristics at 25 C

Pages 2 and 6 give the orders below. The number encodes nominal breakdown,
A denotes 5% tolerance and C selects the bidirectional form. Do not use the
number for the standoff rating. For example the two 220 orders stand off
185 V. The 220C mark omits the final A. No extra reel suffix is shown.

| Order | Mark | VR V | VBR min..max V | IT mA | VC max V | IPP A | IR max uA | VBR coefficient max %/C |
|---|---|---|---|---|---|---|---|---|
| P6SMB15A | 15A | 12.80 | 14.30..15.80 | 1 | 21.2 | 28.8 | 1 | 0.076 |
| P6SMB220A | 220A | 185.00 | 209.00..231.00 | 1 | 328.0 | 1.9 | 1 | 0.110 |
| P6SMB220CA | 220C | 185.00 | 209.00..231.00 | 1 | 328.0 | 1.9 | 1 | 0.110 |
| P6SMB24A | 24A | 20.50 | 22.80..25.20 | 1 | 33.2 | 18.4 | 1 | 0.091 |
| P6SMB33A | 33A | 28.20 | 31.40..34.70 | 1 | 45.7 | 13.3 | 1 | 0.094 |
| P6SMB36A | 36A | 30.80 | 34.20..37.80 | 1 | 49.9 | 12.2 | 1 | 0.096 |
| P6SMB39A | 39A | 33.30 | 37.10..41.00 | 1 | 53.9 | 11.3 | 1 | 0.097 |
| P6SMB43A | 43A | 36.80 | 40.90..45.20 | 1 | 59.3 | 10.3 | 1 | 0.098 |

Pages 1–4 define VR as standoff, IR at VR, breakdown at IT and clamp at
the specified peak pulse current. These rows have no stacked-die asterisk.
Use the single-die 600 W peak rating for a non-repetitive 10/1000 us pulse
(Fig. 4), derated above initial Tj 25 C (Fig. 3), with the stated 5 by 5 mm
copper area per terminal. The 0.01% duty figure in the feature list gives
no continuous or repetitive power guarantee. The board must supply thermal
copper beyond the solder lands. Operating Tj is -65 to +150 C.

Pages 1, 5 and 6 show the unidirectional cathode band on the left in top
view, assigned terminal 1 by library convention. Anode is 2. The CA ends
are interchangeable and unbanded. Page 5 specifies DO-214AA J-bend, solder
pads I >= 2.26, J and L >= 2.16, K <= 2.74 mm and seated D 1.99..2.61 mm.
Page 6 shows 3000 per 13-inch reel on 12 mm tape.
