# Package drawings — evidence record

Source of the generated bodies in `../models/` named below (RFC-035 library sweep), from `tools/model_data/chip_drawn.json`. Bodies drawn from the maker's own outline in the datasheet vendored in the land's package (SHA-256 recorded), each solid derived view by view; every value read and confirmed by CoHDL against the rendered page. The generator refuses to run unless the land's pads are exactly the drawing's terminal positions recorded here.

## Documents

- XFCN: PZ127V-11-XX-0720 1.27mm Pin Header drawing, REV A1 (2024-06-17), the copy LCSC serves for C541879 (fetched 2026-12-02, SHA-256 equal to the one `docs/xfcn-pz127v-11-04-0720.evidence.md` recorded; deleted after reading); <https://datasheet.lcsc.com/datasheet/pdf/d235e62233ad54b54d9e8641381a1659.pdf>, read and hashed, not vendored, SHA-256 `febe17bae503c6abf777a69386350fd4b5bb964b093a446397b8574a03e4e647`. Title-block tolerances: X +/-0.50, .X +/-0.25, .XX +/-0.15; dimensions with their own tolerance carry it. Image, read from the page rendered at 150 dpi.

## Lands

- `FP_XFCN_PZ127V_4P` (PZ127V-11-XX-0720 1.27mm Pin Header drawing, REV A1 (2024-06-17), the copy LCSC serves for C541879 (fetched 2026-12-02, SHA-256 equal to the one `docs/xfcn-pz127v-11-04-0720.evidence.md` recorded p. 1): L x W x H [5.08, 2.0, 4.9] mm (4.68..5.08 x 1.75..2.25 x 4.45..5.35). [p. 1, dimension table, row 04] A = 3.81 +/-0.2 (pin 1 to pin 4 centres) and B = 5.08 -0.4/+0 (the insulator length); A is the land's pad span exactly, so the insulator is centred on the pin row, its length along the land's x. [top view; .X +/-0.25] the insulator is 2.0 mm wide; [front view; .X +/-0.25] it is 1.0 mm tall and sits on the board. [side view] the pins are 0.40 x 0.40 square and stand 3.9 +/-0.2 above the insulator; the 2.3 +/-0.2 tails below the board are not modelled (a body sits on the board). The overall height is the stack 1.0 +/-0.25 + 3.9 +/-0.2 = 4.9, range 4.45..5.35. [top view] pin 1 at the left end, as the land's pad 1; the land carries the one part PZ127V-11-04-0720, the drawing's own 4-pin row.
