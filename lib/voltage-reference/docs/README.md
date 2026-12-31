# Source manifest

Both reading copies are Analog Devices, Inc., *REF19x Series, Precision
Micropower, Low Dropout Voltage References*. Revision months come from
p. 3 and the p. 28 document codes. Capture times are UTC from the supplied
source records. The [evidence record](adi-ref19x.evidence.md) applies to
all five device and part pairs.

| Input | Revision and coverage | Recorded source | SHA-256 |
|---|---|---|---|
| `adi-l-octopart.pdf`, 464535 bytes, 29 PDF pages | Rev. L, September 2011, D00371-0-9/11(L). REF191ES, REF192FSZ and REF195FSZ on p. 27, REF196GSZ and REF198FSZ on p. 28 | [Octopart archive](https://datasheet.octopart.com/REF195GSZ-Analog-Devices-datasheet-102640990.pdf), 2026-12-28 03:11:17 | `96ffdecc7742fedc4929962ba56fc774ae48b0e34dad738052dada90436b5676` |
| `adi-dis.pdf`, 710877 bytes, 28 PDF pages | Rev. J, March 2008, D00371-0-3/08(J). Historical comparison of the same five codes plus REF193GS on pp. 27-28 | [DigiKey archive](https://media.digikey.com/pdf/Data%20Sheets/Analog%20Devices%20PDFs/REF19x.pdf), 2026-12-28 03:09:56 | `d9b6e23e6fe29503b6d8a23ba2cff29d11e023172a75184972fb4ef5dd713472` |

The supplied record for the [ADI endpoint](https://www.analog.com/media/en/technical-documentation/data-sheets/REF19xSeries.pdf)
shows status 000 and zero bytes. The archive copies carry ADI authorship,
revision history, matching family pin diagrams and document identifiers.
Rev. L has 28 ADI pages followed by a Mouser distributor sheet. Use the
printed ADI pages, which align with PDF positions 1-28 in this copy.
The archive filename mentions REF195GSZ but the sheet covers the family.
Neither the appendix nor PDF metadata dates establish a release or stock status.

## Review limits

Only evidence ships here. The two PDFs are restricted to private reading.
Redistribution permission and the archive's qualification as a fallback
remain for maintainer review. No explicit vendor ban or approved exception
is asserted. Refer to the evidence record for the combined size test.

The `soic` 0.4.7 dependency owns the KiCad-derived land and generated
STEP. No ADI CAD was used. The height inventory records the 1.75 mm
maximum for these five orders from Rev. L Fig. 36 and pp. 27–28.
See the package cross-check in the evidence record. Review the seated
body before release.
Confirm assembly process and lifecycle independently. REF193GS remains
on hold with no substitution.
