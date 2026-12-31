# timer 0.1.0

Local candidate for CoHDL 0.11.0 or later. The shared DDC model in
supervisor 0.1.0 awaits human review under its existing batch
`analog-ddc-r01859`. The manifest also pins logic and sot so that
the library audit loads the complete supervisor dependency set.

D001 compares annotated net voltages against the 5.5 V operating
ceiling. Verify lower limits, pin differentials, pull-ups, direct
straps, REXT, pulse timing and gate polarity independently. Review
the [source manifest](README.md) before layout or release.
