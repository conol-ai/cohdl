# Amphenol MUSBRM5C1M0 vertical rugged receptacle

[Amphenol PCN-C1409 including P-MUSBR-M5C1-XX revision G](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/321/PCN-C1409_MUSBR-M_Tail_Length.pdf) (5 pages, SHA-256 `9d1cdb2d41ab261ed6651e3114bd755f0eefe9c9589a810c9a9616c60deffeed`).

Checked on 2026-12-17. See [the USB source manifest](README.md)
for the maker URL, the checksum of the copy read here and the
shipping decision (LIBRARY.md section 2, condition 3 for the
seven new USB drawing files). Dimensions are in mm in the mounting-side
view. The shell, interface and aperture come from the drawing.
The illustrative insert uses the Type-C construction described
in [the model notes](README.md#type-c-model-dimensions). Contact
springs, latches and forming details are simplified. Ignore the
insert for fit and tolerance analysis. Verify the cutout, board edge
and plug clearances in the application.

## Drawing selection

PCN-C1409 page 1 explicitly names MUSBR-M5C1-M0. Use M5C1 on
PDF pp. 4–5. M is the M2.5 × 0.45 option, 0 means no dust cover.
M1C1 on pp. 2–3 is the right-angle design. The two PCB patterns
differ at the shield stakes. Do not reuse its land for the M5.

The PCN changes the nominal contact length from 3.10 to 2.60
starting with date code 1916. Use the revised through hole
pattern with the later tails. Contact tails are 2.60 ±0.30
long and the two ground tails 2.75 ±0.25. Check lead projection,
board thickness and access on the underside. Verify current
production against [the manufacturer's later revision H](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/p-musbr-m5c1-xx.pdf)
before release. Keep the PDF checksum for G separate.

## Component-side layout

The first and last contacts in row A are 11.45 apart and those in
row B are 10.70 apart. The A5/A8 and B5/B8 sites move inward
toward Y = 0. G1–G6 share the central mid-plate ground. SH1/SH2
are both on the shell. Wire all ground returns as required by the
application. Do not treat the separate library pins for the shell
and mid-plate as evidence of insulation.

Use the drawing's 0.93 ±0.05 round lands and 0.53 ±0.05
finished holes, including the six G sites. The closest nominal
copper gaps are 0.17 in a row and about 0.1666 on the eight
diagonals (0.75 across, 0.80 between rows). The specified
ground slots are 0.65 ±0.05
by 2.90 on 17.00 centers. The 1.15 by 3.40 copper around each
slot gives a nominal 0.25 annulus. Check process capability,
plating compensation and annular rings on the final artwork.

## Panel and height

The face projects 14.95 REF along +Z, not the tail-inclusive
17.70. Panel fastener centers are at ±9.25 in X. Both screw
bores are blind. The separate outside panel drawing gives two 2.80
holes and a 10.55 × 5.55 opening with 1.25 radii. Do not put
those panel features on the PCB. The STEP illustrates placement,
not a screw or gasket interference test. Keep the tall face and
access to the fasteners clear.

## Manufacturer and source references

- `MUSBRM5C1M0` [Amphenol](https://www.amphenol-cs.com/product/musbrm5c1m0.html)
- `MUSBRM5C1M0` [drawing p. 5](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/321/PCN-C1409_MUSBR-M_Tail_Length.pdf) SHA-256 `9d1cdb2d41ab261ed6651e3114bd755f0eefe9c9589a810c9a9616c60deffeed`
