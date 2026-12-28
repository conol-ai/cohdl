# Radial aluminum electrolytics

This first local candidate (0.1.0) covers eight Rubycon ZLJ standard long-lead
orders and three Vishay BCcomponents 136 RVI orders on ten plated lands.
See the [order tables and assembly limits](docs/README.md). No alternates or
stock claims. Identifiers prefix the exact code with `C_` and replace decimal
points with `P`. The BOM preserves the original punctuation.

```cohdl
inst bulk: electrolytic_capacitor::C_35ZLJ1200M12P5X25
```

Connect A (square pad 1, +) to the higher potential and B (round pad 2, -)
to the lower potential. Verify the sleeve mark before insertion. Check DC
plus peak ripple against the rated voltage and avoid reversal. The extra
specs give rated RMS ripple at 105 C and impedance limits at two temperatures,
all at 100 kHz. Apply the appropriate frequency and thermal limits separately.

**Keep the vent path open.** For these ZLJ sizes allow at least 2 mm above
the vent, keep routing away from the seal and exclude extra holes beneath.
For 136 RVI reserve the full outward column until Vishay confirms clearance.
The model ends at the maximum seated case height. Check seating gap, tail
length, retention, creepage, heat and enclosure clearances on both faces.
No model includes vent travel or lead ends below the board.
