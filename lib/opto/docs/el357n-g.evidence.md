# Everlight EL357N-G series — evidence record

Vendored copy: `lib/opto/docs/el357n-g.pdf`. The package draws its SOP-4 land
(`SOP4P254X700X200N`, `src/footprints.cohdl`) from page 7 of the same
document.

- Document: "4 PIN SOP PHOTOTRANSISTOR PHOTOCOUPLER, EL357N-G Series",
  Everlight document DPC-0000014 Rev. 6, release date 2014-06-05.
- URL: <https://www.everlight.com/wp-content/plugins/ItemRelationship/product_files/pdf/EL357N-G.pdf>
  (retrieved 2026-12-02)
- 11 pages. PDF created 2014-06-05T08:56:29Z, modified 2014-06-05T08:56:41Z,
  producer BCL easyPDF 7.00.
- SHA-256 `8c2802c40fbe95b1a2da3c773ea7c4710ef5b8a018f74e67b0e8057dddb302e1`.
- The page footers carry "LifecyclePhase: Preliminary" and "Expired Period:
  Forever"; that is what the manufacturer serves today and it is recorded here
  rather than tidied away.

## What each number used by the library comes from

| Fact | Page |
|---|---|
| 4-pin SOP phototransistor photocoupler, Viso 3750V(rms), CTR 50-600% at IF 5mA / VCE 5V, 2.0mm profile, UL/cUL E214129, VDE 132249 | 1 |
| Pin configuration: 1 Anode, 2 Cathode, 3 Emitter, 4 Collector | 1 |
| Absolute maximum: IF 50mA, IFP 1A (1us), VR 6V, PD 70mW, PC 150mW, IC 50mA, VCEO 80V, VECO 7V, PTOT 200mW, VISO 3750V(rms), TOPR -55 to +110C, TSTG -55 to +125C | 2 |
| Electro-optical: VF 1.2V typ / 1.4V max at IF 20mA, IR 10uA max at VR 4V, ICEO 100nA max, BVCEO 80V min, BVECO 7V min, VCE(sat) 0.1V typ / 0.2V max at IF 20mA / IC 1mA, RIO 5x10^10 ohm min at VIO 500V, CIO 0.6pF typ | 3 |
| CTR ranks: `EL357N` 50-600%, `EL357NA` 80-160, `EL357NB` 130-260, `EL357NC` 200-400, `EL357ND` 300-600, `EL357NE` 100-200, `EL357NF` 150-300, all at IF 5mA / VCE 5V | 3 |
| Package: 4.40mm x 4.10 +/-0.20mm, 2.0mm max height, 2.54mm pitch, 0.40 +/-0.10mm leads, 7.00 +/-0.30mm lead span | 7 |
| Recommended pad layout: four 1.5 x 0.6mm lands, 2.54mm pitch, 4.85mm between facing edges, 7.85mm across outside edges | 7 |
| Reflow profile, IPC/JEDEC J-STD-020D | 10 |

## Two things this sheet makes easy to get wrong

**The ordering code is a gain band again.** `EL357N-G` is the bare series:
50 to 600%, a ratio no design can rely on. The ranked parts (`EL357NA` to
`EL357NF`) bracket narrower windows, and none of them is declared here as an
alternate of this one - the same rule the `PC817` part follows, for the same
reason: a design accepted with a 50-600% part has not been shown to work with
an 80-160% one.

**The land sketch is not to scale.** Page 7 draws the four pads at roughly six
times their stated size against the dimension arrows, measured on a 600 dpi
render: no distance can be read off the picture. The printed numbers close
arithmetically - 4.85mm between facing edges plus two 1.5mm pads is the
7.85mm outside span - so the pad's long axis is the one that crosses the gap
and the row centres are 6.35mm apart. That is the geometry `SOP4P254X700X200N`
declares.
