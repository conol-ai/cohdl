# MMC5603NJ evidence record

- Library coverage: `MMC5603NJ` and `MAG_MMC5603NJ`.
- Manufacturer document: MEMSIC MMC5603NJ datasheet Rev. B, formally released 2022-01-17.
- Source: <https://www.memsic.com/Public/Uploads/uploadfile/files/20220119/MMC5603NJDatasheetRev.B.pdf>.
- Original PDF SHA-256: `3b64ea625a9928363f847805b88406ffbee7b4b55f3ad7421cd73b5d9d816518`.
- Facts used: four-ball electrical map on page 4; 0.82 x 0.82 mm WLP body and 0.40 mm pitch; page 18 recommendation for four 0.23 mm circular PCB lands.
- Page 17 shows the die and exposed ball heights stacked, dimensioned separately. Their maximum sum is 0.60 mm, using the two printed upper limits 0.43 and 0.17. Nominal sum 0.54 mm. The model uses that unmounted upper envelope. The `40N` suffix reflects die thickness alone.
- Qualification boundary: pin A1 orientation is preserved in top view; production still requires normal WLP assembly and inspection qualification.

The third-party PDF is not redistributed by this repository. Download it from the source above and verify the recorded SHA-256 before auditing the library model.
