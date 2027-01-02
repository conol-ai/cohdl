# RFC-035 library sweep: 3D model licence verdicts

One row per source the model waterfall consults. A file is vendored into a
package only when its source's row says redistribution inside a published
package is permitted; otherwise the source is used as a **measurement** at
most, and the body that ships is generated (`tools/gen_models.py`, MIT).
"Unreadable" means the terms could not be fetched: it is treated as no.

Rung order (owner ruling): 1 manufacturer's own model, 2 KiCad's model,
3 EasyEDA/LCSC (always a measurement), 4 a body generated from the
datasheet or the measured extents. Independently of the licence, no file
over 1 MB is vendored (RFC-035 open question 5).

| Source | Where its models come from | Terms (URL) | Governing clause (verbatim) | Verdict | Used as |
|---|---|---|---|---|---|
| USB-IF | No model. [Type-C specification R2.0, Figs. 3-1 and 3-3](https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019_0.pdf#page=42) | Copyright notice on pp. 42–44, 47 | “All rights reserved.” | No redistribution of the document, artwork or CAD | Supplemental interface dimensions for the two generated USB-C receptacles. [Scope and hash](../../lib/usb/docs/README.md#type-c-model-dimensions) |
| KiCad 3D model library | gitlab.com/kicad/libraries/kicad-packages3D, pinned `706ebf8` | <https://gitlab.com/kicad/libraries/kicad-packages3D/-/raw/master/LICENSE.md> | "The KiCad libraries are licensed under the Creative Commons CC-BY-SA 4.0 License, with the following exception: To the extent that the creation of electronic designs that use 'Licensed Material' can be considered to be 'Adapted Material', then the copyright holder waives article 3 of the license with respect to these designs and any generated files which use data provided as part of the 'Licensed Material'." / "if you wish to redistribute the KiCad libraries, or parts thereof (including in modified form) as a collection then the exception above does not apply. Redistributed library collections must be shared under the same license agreement." | Permits, with conditions: files stay CC-BY-SA-4.0, `LICENSE.kicad.md` travels with them, package licence `MIT AND CC-BY-SA-4.0`; vendored only beside the land each is bound to, never as a model collection | Rung 2, vendored (passive) |
| Espressif | github.com/espressif/kicad-libraries `3dmodels/espressif.3dshapes/`, `d5b68fd` | <https://github.com/espressif/kicad-libraries/blob/main/LICENSE.md> | "The libraries provided in this repository are licensed under the Creative Commons CC-BY-SA 4.0 License, with the following exception: To the extent that the creation of electronic designs that use 'Licensed Material' can be considered to be 'Adapted Material', then the copyright holder waives article 3 of the license with respect to these designs and any generated files which use data provided as part of the 'Licensed Material'." | Permits (KiCad's terms) — but every file is 1.8–19.9 MB, over the size policy | Rung 1, measured; bodies generated (`@espressif/esp32` 0.4.0) |
| KiCad files named for a vendor's part (e.g. `Hirose_FH12-26S…`, `USB_C_Receptacle_GCT_USB4105…`, `SW_Tactile…CK_PTS636…`, `Johanson_2450AT18x100`) | kicad-packages3D, `706ebf8` | KiCad's LICENSE.md (row above) | STEP headers name KiCad tooling, not the vendor: `kicad StepUp`/`ksu MCAD` (U.FL, USB4105, Micro-B, PTS636, Johanson), `Open CASCADE Shape Model` via FreeCAD (FH12, SK6812MINI-E), KiCad's generator (`'KiCAD','kicad'`, TS-1088, Nexperia CFP3); the U.FL header carries a contributor's local path. KiCad's repository does not record per file whether a vendor-named model was drawn from the datasheet or converted from the vendor's own CAD. | KiCad's licence covers KiCad's redistribution of its file, but cannot grant rights the vendor never gave if the geometry came from vendor CAD. So: where the vendor forbids or is unreadable, the KiCad file is a measurement only (owner ruling) and a body is generated; where the vendor publishes no models at all (Johanson, OPSCO), the file cannot have come from vendor CAD and KiCad's licence governs. | Per vendor row |
| SnapEDA / SnapMagic | snapeda.com | <https://www.snapeda.com/about/terms/> | §5.1(f): may not "distribute or share any parts of the Site, Design Files, or Site Materials within any other software"; `5.1(g): may not "distribute more than 10 Design Files to or through any one location, without prior written permission from SnapMagic" | Forbids | Never vendored |
| Ultra Librarian | ultralibrarian.com | <https://www.ultralibrarian.com/terms-of-service> (404) | — | Unreadable → treated as no | Never vendored |
| GrabCAD | grabcad.com | <https://grabcad.com/terms> (403) | — | Unreadable → treated as no | Never vendored |
| EasyEDA / LCSC | easyeda.com, lcsc.com | <https://easyeda.com/page/terms> (500); <https://www.lcsc.com/help/terms-and-conditions> | LCSC: "Nothing herein shall be construed to grant any rights or license to use any software or other intellectual property" | No licence granted | Rung 3: measurement only; bodies generated |
| Samsung Electro-Mechanics | `.stp` download on product pages (Design Tool Guide) | <https://m.samsungsem.com/global/guide/terms-of-use.do>; guide <https://weblib.samsungsem.com/resources/file/Design_tool_guide_eng.pdf> | Art. 10.2: "Users shall not reproduce, transmit, publish, distribute, broadcast, or, otherwise, use for profit-making purposes or allow a third party to use any information or intellectual property that belongs to the Company's representative Web site … without prior consent from the Company's representative Web site." (Reconstructed from fetched fragments; re-read live before formal citation. The weblib site's own terms page returns 404.) | Forbids — **clause reconstructed from fetched fragments, not relied upon for permission; treated as no** | Never vendored; measurement at most |
| Yageo (incl. KEMET) | Reportedly linked from datasheets ("Click here for the 3D model"); not opened | <https://yageogroup.com/en/Terms/TermsOfUse>, <https://yageogroup.com/en/us/terms-of-use.html> | Both pages render no body text without JavaScript | Unreadable → treated as no | Datasheet dimensions only |
| Zhuhai Hongjiacheng (HJC; LCSC brand owner) | No official site found; no models | <https://www.lcsc.com/brand-detail/15352.html> | — | No models published / unreadable → no | Datasheet dimensions only |
| JSCJ (Jiangsu Changjing) | No download area; no models | <https://en.jscj-elec.com/> | Footer only: "Copyright ©2023 JSCJ"; no terms page | No models published | Datasheet dimensions only |
| OPSCO Optoelectronics | Download centre: datasheets/manuals only | <https://www.opscoled.com/index/download/index.html> | Footer copyright only; no terms page | No models published | Datasheet dimensions only |
| Nationstar (Foshan NationStar) | Brochure PDFs only (page 1 of 3 checked) | <https://www.nationstar.com/home/channel/Product_Information_Access> | Footer copyright only; no terms page | No models published (pages 2–3 unchecked) | Datasheet dimensions only |
| Shenzhen Chengxing (Xinglight; LCSC brand owner) | No official site found (xinglight.com is a parked domain); no models | <https://www.lcsc.com/brand-detail/12469.html> | — | No models published / unreadable → no | Datasheet dimensions only |
| Diodes Incorporated | Package drawings on diodes.com (some reportedly with STEP; unconfirmed) | <https://www.diodes.com/about/company/terms-and-conditions/copyright/> (403) | Search excerpt: may "use the Information internally for the purpose of evaluating Diodes' products, or designing, developing, and manufacturing products that incorporate Diodes' products", with the credit line "Courtesy of Diodes Incorporated." | Forbids (internal use only; excerpt, live page 403) — **excerpt-only, not relied upon for permission; treated as no** | Datasheet dimensions only |
| Nexperia | SamacSys (third party) | <https://www.nexperia.com/about/terms-and-policies/terms-of-use> (403) | — | Unreadable → treated as no | Datasheet dimensions only |
| Texas Instruments | Ultra Librarian (third party) | <https://www.ti.com/ko-kr/legal/terms-of-use.html> (read; EN page 404) | "TI grants you permission to download, reproduce, display, and distribute TI Services solely for non-commercial or personal use, provided that you do not modify such TI Services" | Forbids (non-commercial/personal only) | Datasheet dimensions only |
| STMicroelectronics | Ultra Librarian / SnapMagic (third parties) | <https://www.st.com/content/st_com/en/common/terms-of-use.html> (timed out) | Search excerpt: "ST does not grant you any permission to use the Materials other than the permission expressly stated in these Terms of Use"; access "solely for your personal use, to view and browse through the ST Sites or order products" | No permission (excerpt) → treated as no — **excerpt-only, not relied upon for permission; treated as no** | Datasheet dimensions only |
| Analog Devices / Maxim | Ultra Librarian, SamacSys (third parties) | <https://www.analog.com/en/about-adi/legal-and-risk-oversight.html> (timed out) | Search excerpt (older terms): "to view, print out or download a single copy of the ADI Information, solely for internal non-commercial or informational use" | No permission (excerpt) → treated as no — **excerpt-only, not relied upon for permission; treated as no** | Datasheet dimensions only |
| Littelfuse (incl. C&K) | SamacSys; form-gated landing pages; ckswitches.com redirects here | <https://www.littelfuse.com/legal/website-terms-of-use> (403) | Search excerpt: "You may download content displayed on this Website for non-commercial, personal use only"; a non-production copy adds "you may not … publicly distribute any Littelfuse information, services, materials" | Forbids (excerpt, live page 403) — **excerpt-only, not relied upon for permission; treated as no** | Datasheet dimensions only |
| Johanson Technology | No 3D/STEP downloads found (S-parameter models only) | <https://www.johansontechnology.com/downloads/designer-libraries-s-parameters/> (read) | "© All rights reserved." only | No models published | Datasheet dimensions only |
| Molex | molex.com product pages (also SnapMagic) | <https://www.molex.com/en-us/about/legal> (timed out) | Search excerpt: "Content from the Website may be downloaded and used only for the purpose of evaluating Molex's products for use in an application." | Forbids (excerpt) — **excerpt-only, not relied upon for permission; treated as no** | Datasheet dimensions only |
| Hirose Electric | hirose.com product pages (403); TraceParts, SnapEDA | <https://www.hirose.com/en/product/faq/detail/q_num/q24/> (403) | Hirose readme, second-hand copy (search excerpt): "3D-model may not be distributed, modified, posted or otherwise used without the express written permission of Hirose Electric" | Forbids (second-hand; own site unreadable) — **excerpt-only, not relied upon for permission; treated as no** | Datasheet dimensions only |
| GCT | gct.co generator (403); CADENAS PARTcommunity, TraceParts | gct.co (403); CADENAS terms <https://www.cadenas.de/en/legal/partcommunity-b2b/terms-of-use> (read) | CADENAS (third party, not GCT): "the retrieved data may not be ceded to third parties, distributed, or communicated to the public." | GCT's own terms unreadable → no | Datasheet dimensions only |
| XUNPU | No official CAD found | <https://en.xunpu.com.cn/> (HTTP 520) | — | Unreadable → treated as no | Datasheet dimensions only |
| Würth Elektronik | github.com/WurthElektronik/KiCad-Library | <https://github.com/WurthElektronik/KiCad-Library/blob/master/License_Terms_WE_KiCad_library.pdf> (read) | "limited, non-exclusive, non-transferable, non-sublicensable … license"; "You shall be allowed to modify the Models. You shall be allowed to share the modified Models … No more extensive rights to use and exploit the Models are granted to you."; modified copies must be marked and "attribute WE eiSos as the provider of the original Model" | Unmodified redistribution not granted; modified copies may be shared, marked and attributed | Not vendored (modification is not done); datasheet dimensions and the ten pad positions and F.Fab registration on the manufacturer’s 693070010811 footprint. No library artwork or STEP is included. |
| JAE | jae.com product pages / request form | <https://www.jae.com/en/terms/> (403) | Search summary (not verbatim): data "may not be altered or shared with outside parties", for "the individual who requested it", "dimension confirmation and reference" only | Forbids (summary; live page 403) — **excerpt-only, not relied upon for permission; treated as no** | Datasheet dimensions only |
| NXP Semiconductors | nxp.com (models not looked for: the terms decide first) | <https://www.nxp.com/company/about-nxp/terms-of-use:TERMSOFUSE> (read 2026-12-02) | "may be reproduced or distributed in unmodified form for personal non-commercial use only"; "Any other use of the Content, including without limitation distribution, reproduction" (Restrictions on Use of Content) | No | Datasheet dimensions only |
| onsemi | onsemi.com (models not looked for: the terms decide first) | <https://www.onsemi.com/terms-of-use> (read 2026-12-02; `/site-terms` serves the home page) | "No information from this Site may be reproduced or transmitted in any form, in whole or in part, by any means", except one copy "for non-commercial personal use" | No | Datasheet dimensions only |
| Infineon | infineon.com | <https://www.infineon.com/legal>, <https://www.infineon.com/legal/usage-terms> (both served ~150 kB of navigation; no usage text found in the readable part, the tail unreadable); `/cms/en/about-infineon/company/terms-of-use/` 404 | No clause read: no permission text found in what the site served | Unreadable → treated as no; nothing relied upon for permission | Datasheet dimensions only |
| HRO (Korean Hroparts Elec) | hroparts.com | <https://www.hroparts.com> refused twice (connection reset, then refused): site refused automated fetch | No clause read: no permission text found in what the site served | Unreadable → treated as no; nothing relied upon for permission | Datasheet dimensions only |
| NSIWAY | NS4150B V1.4 page 9 | No CAD permission relied upon | — | Do not ship third-party CAD | Dimensions and a hash of the maker's page |
| ETA Solutions | ETA5060-V2.6 pp. 2, 10 | No CAD permission relied upon | — | Do not ship third-party CAD | Dimensions from the package document |
| MEMSIC | MMC5603NJ Rev. B pp. 17–18 | No CAD permission relied upon | — | Do not ship third-party CAD | Dimensions from the package document |
| Murata | JENF243A-0018AJ-01 pp. 3–4, 8 | No CAD permission relied upon | — | Do not ship third-party CAD | Dimensions from the package document |
| Luat (Hezhou) | Air780E and Air780EG hardware manuals and pinned PCB decals | No third-party model used | — | Do not ship third-party solids | Dimensions and land registration only |
| KEMET | T2076_T52X-530 pp. 8, 22 and 32 | No third-party model used | — | Do not ship third-party solids | Dimensions and land registration only |
| Kycon | [Flag receptacle](https://cloud.kycon.com/3D/KUSBX-SL-CS1N14-B_A.STEP), retrieved 2026-12-18 | [Manufacturer](https://cloud.kycon.com/website/generalpolicy.html) | No CAD redistribution grant identified | Do not ship third-party files | [Measurements and datum checks only](../../lib/usb/docs/kycon-kusbx-sl-cs1n14-b.evidence.md) |
| Amphenol | [12402076E512A](https://cdn.amphenol-cs.com/media/wysiwyg/files/3d/sc12402076.zip), retrieved 2026-12-18 | [Manufacturer terms](https://www.amphenol-cs.com/terms-conditions) | No redistribution relied upon | Do not ship vendor files | [Original model from drawing, with post and contact measurements](../../lib/usb/docs/amphenol-12402076.evidence.md) |
| LEMO | ECP.2S.306.CLV, pp. 2–3 and catalogue sections P1 and P24 | [Manufacturer](https://www.lemo.com/int_en/pdf/ECP.2S.306.CLV.pdf) | No CAD relied upon | Keep originals external | [Panel and PCB envelope for the H15 assembly](../../lib/connectors/docs/lemo-ecp-2s-306.evidence.md) |
| TE Connectivity | [2345986-1 customer view](https://www.te.com/en/product-2345986-1.html), retrieved 2026-12-18 | [TE copyright](https://www.te.com/en/policies-agreements/copyright.html) | No redistribution relied upon | Keep originals external | [Original model with stake and terminal measurements](../../lib/usb/docs/te-2345986-1.evidence.md) |
| Truphone | Extended MFF2 mechanical table pp. 6–7, ETSI TS 102 671 Table 6.3, VIoT-Flex p. 4 assembly example | No third-party CAD used | — | No source files copied | Measurements only. Public URLs and digests in the land record |
| Abracon | 456603 Rev B sheet 4 and ABM8 Table 2 | No third-party CAD used | — | No third-party solids | Local PDF package dimensions |
| Torex Semiconductor | XC6206 ETR0305_004b p. 13 | No CAD permission relied upon | — | Do not ship third-party CAD | Dimensions from the package document |
| TDK / InvenSense | DS-ICS-40300-00 Rev. 1.3 and DS-000357 Rev. 1.0 | No CAD permission relied upon | — | Do not ship third-party CAD | Dimensions from the land, stencil and package drawings |

**Standalone Espressif module drawings.** The WROOM-32E plan check in `tools/esp32_drawing.py` and the C5-MINI-1 and S3-WROOM-1 records
in `tools/esp32_data/registered_modules.json` cite individual Espressif
downloads, separate from the KiCad library above. Only dimensions measured
against the published drawings and the contact arrays are used. The new
boxes are generated here. The downloaded files are not distributed and
the library's licence is not assumed to extend to them.

**Reading this table.** Apart from KiCad's and Espressif's libraries, no manufacturer permits redistributing its own models unmodified, and most deliver CAD through third parties whose terms forbid it (SnapEDA) or could not be read (Ultra Librarian). The manufacturer rung therefore yields measurements, not files. Several clauses above come from search-engine excerpts because the live pages returned 403 or timed out; each says so, and none of them is relied on to vendor anything — an unreadable or second-hand clause is treated as no.

**KiCad models of named manufacturers' parts** (for example KiCad's Hirose FH12, GCT USB4105 or C&K PTS636 bodies) are KiCad-library files under KiCad's licence, but by owner ruling a land whose manufacturer forbids redistribution of its own model does not take KiCad's file either: the manufacturer's drawing is measured and a body is generated.

### Additional socket drawings

The GCT USB4120 and USB4135, Same Sky UJC-H-G-SMT-2-P6-TR, ATTEND
112A-TAAR-R03, Samtec ZF5S, SEI and SSW, JST PH and Hirose DF40 bodies
use printed mechanical
dimensions only (rung 4). No third-party model file, mesh or CAD-derived section
was used. The `usb` and `connectors` source manifests give the drawing
identities, restrictions and checksums.

## Where the 447 lands stand (waterfall outcome)

| Outcome | Lands | Which |
|---|---:|---|
| Vendored from the manufacturer (rung 1) | 0 | No manufacturer read permits redistributing its own model, except Espressif, whose files all exceed the 1 MB size policy |
| Vendored from KiCad (rung 2) | 30 | KiCad's own files at the pinned commit, where the land's datasheet range validates them; the list is `tools/model_data/kicad_lands.json` (passive's 14 chip lands, SOD/SMx diodes, SOD-323, the Johanson antenna, the Winbond 208-mil SOIC under a quarter turn, three Espressif chip QFNs, and from the datasheet-on-disk bulk TI's DRC0010J VSON-10, Winbond's W25Q128JV WSON-8 6x5 and Richtek's RT9080 TSOT-23-5) |
| Measured from the manufacturer's model, then generated (rung 1 as measurement, rung 4) | 31 | 28 `@espressif/esp32` modules and three receptacles (Kycon, Amphenol 12402076, TE 2345986) |
| Generated from the manufacturer's package table (rung 4) | 338 | bodies generated from a manufacturer's own package table or drawing, the PDFs either read and hashed but not vendored, or (the datasheet-on-disk bulk) read from the copy already vendored on `main`: ST's LQFP, BGA and WLCSP lands (ledgers `tools/model_data/st_lqfp.json`, `st_bga.json`, `st_wlcsp_progress.json`) and each later block, up to Sharp's PC817 through-hole outline (the `dip` land) and the two 1005 thermistor chips (Murata, Vishay), whose evidence record sits in its package's `docs/` |
| `no-body` | 45 | 9 mounting holes and test points; 22 unpopulated lands, 3 PCB contact interfaces and 2 unreferenced `qfn` copies of lands whose same-named `@contrib/led-driver` and `@contrib/keyscan` lands carry the parts; 7 vendor lands whose own drawing gives no complete envelope (`@contrib/charger` `FP_TI_RGT0016C` and dcdc `FP_TI_RGT0016C` from the same TI drawing 4222419/E, `SIP3P254X508X1016N`, `SIP5P254X1270X1016N` and `YMD5P254X2032X1170N`; switches `FP_OMRON_B3F_100X` and `FP_ALPS_SKTD`); dcdc `FP_TI_DRL0008A`, whose drawing gives the envelope but which has no leaded spec transcribed yet, and dcdc `FP_TI_DLC0008B`, whose drawing gives the envelope but which has no VSON-HR leaded spec transcribed yet |
| Pending | 3 | listed in `tools/models_pending.txt`, every entry tagged `evidence missing:` (2), `unresolvable:` (1) or `refused:` (0) |

The manufacturer rung is, for every vendor read so far, a **measurement source and never a shipped file**: the licence verdicts above leave no vendor model that may be redistributed unmodified within the size policy. A generated body built from a manufacturer's own measured model or drawing is therefore the first-choice outcome for vendor-specific parts, not a second-best one; it is exact to the source it was measured from and carries no third-party licence.

## Analog Devices KS-6, UJ-5 and RT-5

The KS-6 and UJ-5 bodies use dimensions from ADG3301 Rev. 0 p. 19
and ADP150 Rev. D p. 18. The RT-5 in AD7414/AD7415 Rev. E p. 16
fits the existing five-lead DBV land and solid. Only measurements
from the drawings are used. The STEP files are generated locally
without third-party CAD. No ADI PDF ships with these changes.
See [ADI terms of use, section 2.3(a)](https://www.analog.com/en/who-we-are/legal-and-risk-oversight.html) and the evidence in
`logic`, `ldo` and `temperature-sensor`.

## Connector drawings checked on 2026-12-17

These generated bodies use measurements in published drawings.
No supplier STEP geometry or third-party artwork is copied. The
source records distinguish nominal outlines from stated maxima and
identify which placement and contact details are schematic.

- [amphenol-fci-10132328](../../lib/usb/docs/amphenol-fci-10132328.evidence.md)
- [amphenol-musbr-m5c1](../../lib/usb/docs/amphenol-musbr-m5c1.evidence.md)
- [erni-smc-127](../../lib/connectors/docs/erni-smc-127.evidence.md)
- [erni-smc-244836](../../lib/connectors/docs/erni-smc-244836.evidence.md)
- [erni-smc-individual](../../lib/connectors/docs/erni-smc-individual.evidence.md)
- [gct-dcj200-10](../../lib/connectors/docs/gct-dcj200-10.evidence.md)
- [hirose-bm28](../../lib/connectors/docs/hirose-bm28.evidence.md)
- [hirose-fh-land-patterns](../../lib/connectors/docs/hirose-fh-land-patterns.evidence.md)
- [hirose-fh29dj-80](../../lib/connectors/docs/hirose-fh29dj-80.evidence.md)
- [microsd-separate-switches](../../lib/connectors/docs/microsd-separate-switches.evidence.md)
- [mill-max-816-821](../../lib/connectors/docs/mill-max-816-821.evidence.md)
- [molex-105450-201267](../../lib/usb/docs/molex-105450-201267.evidence.md)
- [molex-200485](../../lib/connectors/docs/molex-200485.evidence.md)
- [molex-216989-0001](../../lib/usb/docs/molex-216989-0001.evidence.md)
- [molex-505110-4091](../../lib/connectors/docs/molex-505110-4091.evidence.md)
- [molex-52030-0629](../../lib/connectors/docs/molex-52030-0629.evidence.md)
- [molex-52610-0871](../../lib/connectors/docs/molex-52610-0871.evidence.md)
- [molex-52806](../../lib/connectors/docs/molex-52806.evidence.md)
- [molex-78788](../../lib/connectors/docs/molex-78788.evidence.md)
- [molex-79109](../../lib/connectors/docs/molex-79109.evidence.md)
- [molex-la75-7](../../lib/connectors/docs/molex-la75-7.evidence.md)
- [panasonic-a4s-and-flex](../../lib/connectors/docs/panasonic-a4s-and-flex.evidence.md)
- [stewart-ss65100-038f](../../lib/connectors/docs/stewart-ss65100-038f.evidence.md)
- [switchcraft-l712ras](../../lib/connectors/docs/switchcraft-l712ras.evidence.md)
- [te-2-1445091-3](../../lib/connectors/docs/te-2-1445091-3.evidence.md)
- [te-2-84953-0](../../lib/connectors/docs/te-2-84953-0.evidence.md)
- [te-mini-sas-1761987-7](../../lib/connectors/docs/te-mini-sas-1761987-7.evidence.md)
- [wurth-632723](../../lib/usb/docs/wurth-632723.evidence.md)
- [wurth-691709710308](../../lib/connectors/docs/wurth-691709710308.evidence.md)

## FD4P connectors checked on 2026-12-18

The two [FD4P models](../../lib/connectors/docs/molex-220363.evidence.md)
are generated from dimensions on Molex 2203631000-SD Rev A. Each
source record identifies the particular download used for its part.
No supplier CAD or drawing is included.

## Molex 47309-2651

The [card socket](../../lib/connectors/docs/molex-47309-2651.evidence.md)
uses measurements from SD-47309-001 H and original generated solids
(rung 4). No vendor model or drawing is included.

## Two additional top-mount receptacles

The [TE six-contact](../../lib/usb/docs/te-2479774-1.evidence.md)
and [Amphenol hybrid](../../lib/usb/docs/afci-10133476-10001lf.evidence.md)
use dimensions from their respective drawings and original solids
(rung 4). Drawings and vendor geometry stay outside the library.

## Three receptacles requiring a board profile

[Amphenol M1C1](../../lib/usb/docs/amphenol-musbr-m1c1.evidence.md),
[Molex 1054550101](../../lib/usb/docs/molex-1054550101.evidence.md)
and [Same Sky UJ31](../../lib/usb/docs/samesky-uj31.evidence.md)
use original solids drawn from dimensions (rung 4). No right
to reuse CAD is assumed. No vendor model, third-party footprint
or drawing is distributed. See the
[source record](../../lib/usb/docs/README.md#board-edge-receptacles)
for the exact files read.
