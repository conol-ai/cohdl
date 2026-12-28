# TMM single vertical SMT headers

R04934 TMM-105-06-L-S-SM has five positions over 8 mm centre span.
R04942 TMM-110-06-L-S-SM has ten over 18 mm.
[Source manifest](README.md#samtec-tmm-sm-and-tsm-headers) for private
copies, dates, restrictions, URLs and hashes.

## Order and engagement

ztmm-draw CM pp. 1–2, Fig. 1 and Tables 2–3. Single row, style 06
with 4.27 mm exposed post (+0.127/−0.051 mm), L selective 10 microinch
gold with matte tin tails, black LCP and phosphor bronze. Tail shearing
to 3.00 mm (+0.05/−0.20) is in process. The 12.09 mm B reference
precedes forming. The final transverse tip span is 4.83 mm REF.
Coplanarity 0.10 mm for both lengths. No omission or pickup option.
A alignment is unavailable on S. No drill.

ztmm-sm F-226 p. 1 pairs 06 with CLT-BE. Check insertion, stack and
back entry against the intended mate. Voltage rows describe other
pairings and the two-pin current lacks a mate. No general D001 limit.

## Component view and model

ztmm-layout C Fig. 2 p. 2 sets P1 at lower right, P2 above and one
pitch left. This is CM's single plan turned 180 degrees. With +Y down,
x = N−1−2(i−1) mm, odd y = +(5.59−3.56)/2 mm, even y negative.
Use the printed metric dimensions. ztmm-thl TMM-S C p. 1 shows the
same SMT stagger, 2 mm pitch, 3.56 length and 5.59 span and supplies
the omitted width of 1.02 mm. C p. 4 matches paste to copper and
calls for .006 inch stencil.

Process choices here are end bars, a dot by P1, centred courtyard
(2N + 1.6) by 7.4 mm and reference below. The seated model uses
CM Fig. 1, 2N (+0/−0.25) by 1.981 REF housing plan, 0.5 square
posts, a 1.27 mm bend datum plus 1.499 REF body plus post giving
7.039 mm reference height. Rectangular feet simplify the radii.
Check stack tolerances independently. No installed maximum claimed.
