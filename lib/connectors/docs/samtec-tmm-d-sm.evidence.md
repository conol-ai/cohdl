# TMM double vertical SMT headers

[Private source manifest](README.md#samtec-tmm-sm-and-tsm-headers)
with revisions, hashes, URLs and copying restrictions.

| ID | Order | Pairs | Contacts | Post mm | Coplanarity mm |
|---|---|---:|---:|---:|---:|
| R04935 | TMM-106-01-L-D-SM | 6 | 12 | 3.20 | 0.10 |
| R04937 | TMM-108-01-G-D-SM | 8 | 16 | 3.20 | 0.10 |
| R04945 | TMM-115-06-L-D-SM-P | 15 | 30 | 4.27 | 0.15 |
| R04946 | TMM-120-01-L-D-SM | 20 | 40 | 3.20 | 0.15 |

ztmm-draw CM pp. 1–2, Figs. 1–3 and Tables 2–3. Black LCP, phosphor
bronze. L has 10 microinch selective gold and matte tin tails. CM
specifies G with 20 microinch gold on contact and 3 on tail despite
its absence from the short catalogue list. No stock inference.
Post tolerance +0.127/−0.051 mm. Style 06 is sheared to 3.00 mm
(+0.05/−0.20) before forming. B references 7.67 and 12.09 mm are
in-process lengths. Final tip span 7.06 mm maximum for both.

P on R04945 is the PPP-28 pickup pad, 8.00 by 5.004 mm REF, rising
5.33 mm REF from the housing top. Reserve handling space, then remove
before mating. No alignment option, omitted position, metal pickup
or reel suffix on these orders. ztmm-sm F-226 p. 1 lists CLT-BE
for 06 and e.g. SQT, SQW and SMM for 01. Verify engagement and
electrical limits with the selected mate. The voltage table depends
on the pairing and the two-pin current has no named mate. No D001 limit.

## PCB and installed envelope

ztmm-layout C p. 1 Fig. 1 Table 1 NONE row and CM plan. Component
side, +Y down, first pair at left, odd below even. At pair k from 1,
x = 2k−N−1 mm. Use metric width 1.02 mm, length (7.57−0.97)/2,
centre offset (7.57+0.97)/4 mm. No A holes or enlarged A gap.
C p. 3 uses matching paste with .006 inch stencil. End bars, P1 dot,
reference below and (2N + 1.6) by 9.4 mm courtyard are library choices.

Model after pickup removal, CM Fig. 1. Housing 2N (+0/−0.25) by
3.937 REF mm. Posts 0.5 square on 2 mm row spacing. The nominal
1.27 mm bend datum plus 1.499 REF body plus exposed post gives
5.969 or 7.039 mm reference height. Square bends approximate the
feet. Check real coplanarity, insertion depth and installed height.
