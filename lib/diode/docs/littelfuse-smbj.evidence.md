# Littelfuse SMBJ, surface mount TVS

Private input `inputs/phase2/doc/zlf-smbj-r.pdf`, six pages, revision
06/03/20 (2020-06-03), © Littelfuse. Robu media bucket recorded
2026-12-24 UTC in the adjacent .pdf.source.json. The 1,003,455 bytes match
SHA-256 `9d10744da0da3b4b5400bbc060bd1c0ccc6e20de92c5c37eb46b34c03001607a`.
No manufacturer datasheet URL was found in this copy. Its footer disclaimer
link is unrelated to retrieval. See the [source manifest](README.md#littelfuse-smb-candidate)
for the actual mirror URL, independent DigiKey cross-check, land decisions
and [shunt polarity](README.md#tvs-shunt-polarity).
Redistribution permission unestablished. No PDF or vendor CAD included.

## Electrical characteristics at 25 C

Pages 2 and 6 give the orders below. The number encodes VR, A denotes 5%
breakdown tolerance and C selects the bidirectional form. Keep the decimal
point in SMBJ7.0A. Its test current is 10 mA and the low-voltage doubling
of the leakage limit applies only to bidirectional types. No extra reel
suffix is shown.

| Order | Mark | VR V | VBR min..max V | IT mA | VC max V | IPP A | IR max uA | VBR coefficient max %/C |
|---|---|---|---|---|---|---|---|---|
| SMBJ14CA | BK | 14.0 | 15.60..17.20 | 1 | 23.2 | 25.9 | 1 | 0.080 |
| SMBJ22CA | BX | 22.0 | 24.40..26.90 | 1 | 35.5 | 16.9 | 1 | 0.092 |
| SMBJ28CA | CG | 28.0 | 31.10..34.40 | 1 | 45.4 | 13.3 | 1 | 0.094 |
| SMBJ33A | MM | 33.0 | 36.70..40.60 | 1 | 53.3 | 11.3 | 1 | 0.097 |
| SMBJ48CA | CX | 48.0 | 53.30..58.90 | 1 | 77.4 | 7.8 | 1 | 0.101 |
| SMBJ7.0A | KM | 7.0 | 7.78..8.60 | 10 | 12.0 | 50.0 | 200 | 0.058 |
| SMBJ75A | NR | 75.0 | 83.30..92.10 | 1 | 121.0 | 5.0 | 1 | 0.106 |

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
