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
| Bourns SinglFuse SF-0603F | [Rev. L p. 2](../../lib/fuse/docs/bourns_sf0603f.evidence.md) | No CAD terms relied on | Dimensional facts only | No third-party solids | Rung 4, 0.55 mm upper limit |
| Bourns SRR1260 and SDR0302 | [SRR1260 p. 1](../../lib/passive/docs/bourns_srr1260.evidence.md) and [SDR0302 p. 1](../../lib/passive/docs/bourns_sdr0302.evidence.md) | No CAD terms relied on | Dimensional facts only | No third-party solids | Rung 4, separate shield and drum envelopes |
| Ohmite LVK25 | [Rev. 7/20-1, printed p. 13](../../lib/passive/docs/ohmite_lvk25.evidence.md) via mirror | No CAD terms relied on | Dimensional facts only | No third-party solids | Rung 4, four terminal regions at the upper height limit |
| Coilcraft DO3316P | [Document 179-2](../../lib/passive/docs/coilcraft_do3316p.evidence.md) | No CAD terms relied on | Dimensional facts only | No third-party solids | Rung 4, L-finish maximum clearance envelope |
| TE Connectivity 3522 | [9-1773463-7 Rev. G 02/2025, p. 2](../../lib/passive/docs/te_3522.evidence.md) | No CAD terms relied on | Dimensional facts only | No third-party solids | Rung 4. Body and terminations drawn locally from the dimensioned views. The YR1B axial stock has no qualified installed profile. |
| Panasonic ERJP06 and ERJP08 | [AOA0000C331, p. 4](../../lib/passive/docs/panasonic_erjp.evidence.md) | No CAD grant relied on | Dimensional facts only | No third-party solids | Rung 4, nominal plan with maximum height envelope |
| Nexperia BZV55 | [Rev. 5, pp. 8–9](../../lib/diode/docs/nexperia-bzv55.evidence.md) | No CAD grant relied on | Dimensional facts only | No third-party solids | Rung 4, cylindrical envelope with cathode cue |
| TRACO Power | No CAD used. [TEL 8WI, p. 4](../../lib/dcdc/docs/traco-tel8wi.evidence.md), [TVN 3, p. 4](../../lib/dcdc/docs/traco-tvn3.evidence.md), [TMR 6 drawing, p4](../../lib/dcdc/docs/traco-tmr6.evidence.md) and [TSR 1 drawing, p3](../../lib/dcdc/docs/traco-tsr1.evidence.md) | No redistribution terms established | No grant relied on | Keep the distributor copies private | Rung 4, original above-board models from dimensions |
| Murata Power Solutions | [MEJ2 A01](../../lib/dcdc/docs/murata-mej2.evidence.md) and [MEV3 C02](../../lib/dcdc/docs/murata-mev3.evidence.md), p7 | No redistribution grant established | No CAD used | Keep both mirror PDFs private | Rung 4, three above-board envelopes generated from drawing dimensions |
| Panasonic EXB38V | No CAD supplied | [EXB 2020-03-13](../../lib/resistor-network/docs/panasonic-exb.evidence.md) p. 3 | No redistribution grant established | Private PDF | Rung 4, convex package dimensions |
| Vishay Foil Resistors SMN | No CAD supplied | [4134-EN Rev 22-Oct-2020](../../lib/resistor-network/docs/smn-4134.evidence.md) Fig. 3 | No redistribution grant established | Private mirror copies | Rung 4, outline dimensions |
| Bourns CAY16 | No CAD supplied | [CAT/CAY 16 Rev. 02/23](https://www.bourns.com/docs/product-datasheets/catcaya69e4f2c90e165f58a72ff000066632f.pdf) p. 2 | No redistribution grant established | Private PDF, no external model | Rung 4, [drawing dimensions](../../lib/resistor-network/docs/bournscay.evidence.md) |
| Bourns 4816P | No CAD supplied | [4800P Rev. 04/24](https://www.bourns.com/docs/Product-Datasheets/4800P.pdf) p. 1 | No redistribution grant established in the supplied material | PDF retained privately, no external model used | Rung 4, [drawing dimensions](../../lib/resistor-network/docs/bourns4800p.evidence.md) |
| Rubycon ZLJ | [Rev.75, PDF pp. 81–84](../../lib/electrolytic-capacitor/docs/rubycon-zlj.evidence.md) | No CAD grant in the supplied inputs | No grant established | Exclude PDF and third-party CAD | Rung 4, seven seated maximum case envelopes |
| Vishay BCcomponents 136 RVI | [28321, 16-Mar-2021](../../lib/electrolytic-capacitor/docs/vishay-136rvi.evidence.md) | No CAD grant in the supplied inputs | No grant established | Exclude PDF and third-party CAD | Rung 4, three seated maximum case envelopes |
| Panasonic ECHU(X) | [K1 and J1 reference drawings](../../lib/film-capacitor/docs/README.md#panasonic-echux-reference-drawings), issue 12 | No CAD grant in the supplied inputs | No grant established | Exclude PDF and third-party CAD | Rung 4, original chip envelopes from dimensions |
| KEMET R60 | [F3103_R60](../../lib/film-capacitor/docs/README.md#kemet-r60), 2025-11-18 | No CAD grant in the supplied inputs | No grant established | Exclude PDF and third-party CAD | Rung 4, original boxes from dimensions |
| TDK / EPCOS B32652 and B32654 | [15 mm](../../lib/film-capacitor/docs/README.md#tdk-b32652) and [27.5 mm](../../lib/film-capacitor/docs/README.md#tdk-b32654), March 2017 via DigiKey | Cover p. 1 | Prior express consent required for dissemination. No CAD grant established | Exclude PDF and third-party CAD. Verify archive and rights before release | Rung 4, five seated maximum envelopes |
| TDK / EPCOS B32653 | [March 2017 via DigiKey](../../lib/film-capacitor/docs/README.md#tdk-b32653) | Cover p. 1 | “without EPCOS' prior express consent is prohibited” | Exclude PDF and third-party CAD. Verify archival source before release | Rung 4, original boxes at maxima |
| Vishay Roederstein MKP1848C | [26015](../../lib/film-capacitor/docs/README.md#vishay-mkp1848c), 09-Aug-2023 | No CAD grant in the supplied inputs | No grant established | Exclude PDF and third-party CAD | Rung 4, original boxes from dimensions |
| WIMA | Main Catalogue 2026, 03.26. [Source register](../../lib/film-capacitor/docs/README.md) | No CAD or redistribution terms in the offline inputs | No grant established | Keep PDFs and third-party CAD out of the package | Rung 4, original boxes from tabulated dimensions |
| TDK Electronics AG, B325 | September 2019 sheet via Tayda. [Source register](../../lib/film-capacitor/docs/README.md#tdk-b325) | Cover, p. 1. No CAD grant established | “without TDK Electronics’ prior express consent is prohibited” | Keep PDF and third-party CAD out. Confirm source before release | Rung 4, original boxes at the stated maxima |
| Vishay Dale IHLP-2525CZ-01 | [34104 p. 1](../../lib/passive/docs/vishay_ihlp2525cz_01.evidence.md) | No CAD or licence supplied | — | Redistribution rights unconfirmed | Generated maximum-height box |
| Wurth Elektronik WE-TI 8095 | [744772022 and 744772033 p. 1 each via DigiKey](../../lib/passive/docs/we_ti_8095.evidence.md) | No CAD or licence supplied | — | Redistribution rights unconfirmed | Generated maximum-height octagonal body |
| EPCOS B82498F | [SIMID 0805-F, 11 Nov 2004 p. 3 via DigiKey](../../lib/passive/docs/epcos_b82498f.evidence.md) | No CAD or licence supplied | — | No external CAD shipped | Generated maximum envelope from the drawing |
| Bourns CV201210 | [Rev. 04/21 p. 1](../../lib/passive/docs/cv201210.evidence.md) | No CAD licence supplied | — | No redistribution permission established | Original maximum-height box |
| Panasonic ERJ3EK | [AOA0000C304 p. 4](../../lib/passive/docs/panasonic_erj3ek.evidence.md) | No CAD or licence supplied | — | Redistribution rights unconfirmed | Generated maximum-height box |
| Vishay D11 and D12 | [20035 p. 11](../../lib/passive/docs/vishay_dcrcw.evidence.md) | No CAD or licence supplied | — | Redistribution rights unconfirmed | Two generated maximum-height boxes |
| Vishay Dale WSL1206 and WSL2512 | [30100 p. 2](../../lib/passive/docs/vishay_wsl.evidence.md) | No CAD or licence supplied | — | Redistribution rights unconfirmed | Two generated maximum-height boxes |
| Vishay Draloric CRCW-HP e3 | [20043 p. 9](../../lib/passive/docs/vishay_crcwhp.evidence.md) | No CAD or licence supplied | — | No redistribution permission established | Four generated maximum-height boxes |
| Vishay CRCW2512 and WSL2512 | [20035 p. 11 and 30100 p. 2](../../lib/passive/docs/vishay_2512.evidence.md) | No CAD licence supplied | — | No redistribution permission established | Original maximum-height boxes |
| Coilcraft 0805CS | [Document 100, p. 2](../../lib/passive/docs/coilcraft_0805cs.evidence.md) | No CAD terms in the supplied drawing | — | No permission established for CAD redistribution | Generated maximum envelope from datasheet dimensions only |
| Vishay Sfernice TSM4 YL | [51009 Rev. 02-Apr-2026, p. 1](../../lib/trimmer/docs/vishay-tsm4yl.evidence.md) | No external CAD used | No CAD licence relied upon | Drawing dimensions only, PDF redistribution rights unestablished | Rung 4, seated envelope |
| Bourns 3006P and 3059Y | [3006 Rev. 11/26](../../lib/trimmer/docs/bourns3006.evidence.md) and [3059 Rev. 07/25](../../lib/trimmer/docs/bourns3059.evidence.md), p. 1 | No external CAD used | No CAD licence relied upon | Drawing dimensions only, PDF redistribution rights unestablished | Rung 4 for 3006P, pending transverse datum for 3059Y |
| Bourns 3314G | [3314 Rev. 07/24, p. 1](../../lib/trimmer/docs/bourns3314.evidence.md) | No external CAD used | No CAD licence relied upon | Drawing dimensions only, no redistribution of source files | Rung 4, two generated slot variants |
| Bourns 3223W and 3224G/J/W/X | [3223 Rev. 06/24](../../lib/trimmer/docs/bourns3223.evidence.md) and [3224 Rev. 10/26](../../lib/trimmer/docs/bourns3224.evidence.md), p. 1 | No external CAD used | No CAD licence relied upon | Dimensions only, PDF redistribution rights unestablished | Rung 4, five generated envelopes |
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
| KEMET | T2076_T52X-530 (2026-12-03) pp. 9–10, 37–38, 40–41, 43–44 | T520 A, B, V and T527 I generated from dimensions | — | No third-party solids | See `lib/polymer-capacitor/docs/kem-t520.evidence.md` |
| KEMET | T2076_T52X-530 (2026-12-03) pp. 9, 37, 40, 43–44 | T520 D and T521 V generated from dimensions, T521 A shares the T520 A body | — | No third-party solids | See `lib/polymer-capacitor/docs/kem-t520d-t521.evidence.md` |
| Kycon | [Flag receptacle](https://cloud.kycon.com/3D/KUSBX-SL-CS1N14-B_A.STEP), retrieved 2026-12-18 | [Manufacturer](https://cloud.kycon.com/website/generalpolicy.html) | No CAD redistribution grant identified | Do not ship third-party files | [Measurements and datum checks only](../../lib/usb/docs/kycon-kusbx-sl-cs1n14-b.evidence.md) |
| Amphenol | [12402076E512A](https://cdn.amphenol-cs.com/media/wysiwyg/files/3d/sc12402076.zip), retrieved 2026-12-18 | [Manufacturer terms](https://www.amphenol-cs.com/terms-conditions) | No redistribution relied upon | Do not ship vendor files | [Original model from drawing, with post and contact measurements](../../lib/usb/docs/amphenol-12402076.evidence.md) |
| LEMO | ECP.2S.306.CLV, pp. 2–3 and catalogue sections P1 and P24 | [Manufacturer](https://www.lemo.com/int_en/pdf/ECP.2S.306.CLV.pdf) | No CAD relied upon | Keep originals external | [Panel and PCB envelope for the H15 assembly](../../lib/connectors/docs/lemo-ecp-2s-306.evidence.md) |
| TE Connectivity | [2345986-1 customer view](https://www.te.com/en/product-2345986-1.html), retrieved 2026-12-18 | [TE copyright](https://www.te.com/en/policies-agreements/copyright.html) | No redistribution relied upon | Keep originals external | [Original model with stake and terminal measurements](../../lib/usb/docs/te-2345986-1.evidence.md) |
| Truphone | Extended MFF2 mechanical table pp. 6–7, ETSI TS 102 671 Table 6.3, VIoT-Flex p. 4 assembly example | No third-party CAD used | — | No source files copied | Measurements only. Public URLs and digests in the land record |
| Abracon | 456603 Rev B sheet 4 and ABM8 Table 2 | No third-party CAD used | — | No third-party solids | Local PDF package dimensions |
| Torex Semiconductor | XC6206 ETR0305_004b p. 13 | No CAD permission relied upon | — | Do not ship third-party CAD | Dimensions from the package document |
| TDK / InvenSense | DS-ICS-40300-00 Rev. 1.3 and DS-000357 Rev. 1.0 | No CAD permission relied upon | — | Do not ship third-party CAD | Dimensions from the land, stencil and package drawings |
| Bourns | SMAJ Rev. 09/20 p. 3 | No CAD permission relied upon | No redistribution grant established | Keep PDF and vendor CAD out | [Outline dimensions only](../../lib/diode/docs/bourns-smaj.evidence.md) |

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

## Where the 777 lands stand (waterfall outcome)

| Outcome | Lands | Which |
|---|---:|---|
| Vendored from the manufacturer (rung 1) | 0 | No manufacturer read permits redistributing its own model, except Espressif, whose files all exceed the 1 MB size policy |
| Vendored from KiCad (rung 2) | 30 | KiCad's own files at the pinned commit, where the land's datasheet range validates them; the list is `tools/model_data/kicad_lands.json` (passive's 14 chip lands, SOD/SMx diodes, SOD-323, the Johanson antenna, the Winbond 208-mil SOIC under a quarter turn, three Espressif chip QFNs, and from the datasheet-on-disk bulk TI's DRC0010J VSON-10, Winbond's W25Q128JV WSON-8 6x5 and Richtek's RT9080 TSOT-23-5) |
| Measured from the manufacturer's model, then generated (rung 1 as measurement, rung 4) | 31 | 28 `@espressif/esp32` modules and three receptacles (Kycon, Amphenol 12402076, TE 2345986) |
| Generated from the manufacturer's package table (rung 4) | 630 | Original solids from package tables and drawings. Each record identifies its source and assumptions. This includes the resistor networks, headers, wound components, capacitors and semiconductor packages below. |
| `no-body` | 36 | 9 mounting holes and test points; 22 unpopulated lands, 3 PCB contact interfaces and 2 unreferenced `qfn` copies of lands whose same-named `@contrib/led-driver` and `@contrib/keyscan` lands carry the parts |
| Pending | 50 | listed in `tools/models_pending.txt`, every entry tagged `evidence missing:` (33), `unresolvable:` (17) or `refused:` (0) |

The manufacturer rung is, for every vendor read so far, a **measurement source and never a shipped file**: the licence verdicts above leave no vendor model that may be redistributed unmodified within the size policy. A generated body built from a manufacturer's own measured model or drawing is therefore the first-choice outcome for vendor-specific parts, not a second-best one; it is exact to the source it was measured from and carries no third-party licence.

## Bourns fuses and inductors, Ohmite shunts

No manufacturer solid is used. As a screening check, the installed KiCad
library's `Fuse_0603_1608Metric`, `L_Bourns_SRR1260` and
`R_Shunt_Ohmite_LVK25` STEP bodies reach 0.45, 6.00 and 0.60 mm
respectively. The new lands require 0.55, 6.50 and 0.70 mm for the
tallest known order. There was no SDR0302 file under that name in the
installed library. Each generated body uses the nominal plan and the
upper height limit of its own drawing. Reserve the plan tolerances
separately. The drawings establish the outside envelope without needing
any dimensions from another source's CAD.

## ERJP, BZV55, TEL 8WI and TVN 3

The two ERJP drawings call for a 0.70 mm height envelope. The generic
0805 and 1206 resistor models in this tree reach 0.45 and 0.55 mm.
The MiniMELF body in KiCad 10.0.7 reaches 1.40 mm against a 1.45 mm
minimum diameter. None of those models supplies geometry for the new lands.
The TRACO modules use the named revisions in the table and include the
space above the mounting face only. Reserve the lead length separately
on the other face. No third-party CAD or vendor artwork ships in this set.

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

## Analog Devices RU-20 / RU-24 and Microchip OT (C04-091B)

Only dimensions read from the ADI Rev. 0 archive and Microchip
DS21703L / DS22124C were available for these orders. Redistribution
permission for the documents and vendor CAD has not been established.
No vendor file, third-party body or distributor geometry is included.
The RU drawings state a maximum height only. No pinned OT model or
separate measurement was supplied. Use the generated MIT bodies from
the outline tables (rung 4). See the land records in soic and sot.

## 318BQ, 419A-02, 419BL and Diodes SOT26

No redistributable vendor CAD, validated KiCad file or independent
model measurements accompanied the supplied sheets. The four MIT
envelopes use only dimension tables (rung 4). See the individual
outline records in sot for local filenames, pages and SHA-256.
Redistribution permission for the PDFs is unestablished.

## TI DBV0006A rounded NSMD land

The MIT model uses dimensions from 4214840/G in SBVS050N (rung 4).
No vendor geometry ships. The previous DBV6 audit found the KiCad
body taller than the drawing permits. See the [outline record](../../lib/sot/docs/ti-dbv0006a.evidence.md)
for the reading copy and digest. PDF redistribution rights remain unverified.

## Analog Devices RJ-5

The [ADM6316 record](../../lib/supervisor/docs/adi-adm6316.evidence.md)
identifies the unverified DigiKey copy of Rev. H. Only dimensions from
p. 13 Fig. 22 inform the original MIT model (rung 4). No PDF or third-party
CAD ships. Redistribution rights for the reading copy remain unverified.

## SOT25 and DBV6 height variants for regulators

The [SOT25](../../lib/ldo/docs/ap2112k-1v8.evidence.md) and
[DBV6](../../lib/sot/docs/ti-dbv0006a-ref110.evidence.md) bodies
are original MIT solids from drawing dimensions (rung 4). No external
geometry is included. The existing Diodes PDF is unchanged. The TI
reading copy stays private because redistribution rights are unverified.

## SOT26 formed leads for ZXGD3003E6TA

The [DS33458 drawing record](../../lib/sot/docs/di-sot26-ds33458.evidence.md)
supports the original MIT body (rung 4). Only dimensions were used.
Redistribution rights for the private PDF are unverified. No external CAD ships.

## TI DRL0005A for SN74LVC1G32DRLR

The [4220753/E record](../../lib/sot/docs/ti-drl0005a.evidence.md)
supports an original MIT model from package dimensions (rung 4).
No third-party geometry or PDF is included. The reproduction notice
is on physical page 51 of the SCES219W reading copy.

## Original S5 and Micrel M5

The [LTC1728](../../lib/supervisor/docs/ltc1728.evidence.md) and
[MIC5219](../../lib/ldo/docs/micrel-mic5219.evidence.md) drawings
independently support the same generated geometry as RJ-5 (rung 4).
No external CAD or PDF is shipped. Reading-copy redistribution rights
are unverified. [ST 74V1G66](../../lib/analog-switch/docs/st-74v1g66.evidence.md)
remains pending clarification of the seating stack.

## TI DGS and thin DDC for shunt monitors

The [DGS](../../lib/soic/docs/ti-dgs0010a.evidence.md) and
[DDC](../../lib/sot/docs/ti-ddc0006a.evidence.md) in odsense-k01568-k09178
use original MIT solids generated from dimensional facts (rung 4).
No new distribution rights assumed for TI files or third-party CAD.

## IQD CFPS clock oscillators

The [CFPS land](../../lib/osc/docs/README.md#cfps-land-and-assembly-choices)
uses an original maximum envelope from the IQD drawings (rung 4).
Only private sheet captures were available. No CAD redistribution rights
were established. Maximum-only dimensions cannot validate an external model.

## Samtec vertical headers

Seven [HTSW and TSW models](../../lib/connectors/docs/samtec-vertical.evidence.md)
use dimensioned posts and insulator envelopes from BQ and DS (rung 4).
No vendor, KiCad or distributor 3D source was supplied for these headers.
The local drawings carry proprietary notices and no redistribution grant.
Only original geometry and source records are included. The moulded FTSH
shroud needs an assembly section before generating its body.

The [40 additional HTSW strips](../../lib/connectors/docs/samtec-htsw.evidence.md)
use the same BQ private print and original rung 4 construction. No
third-party geometry or redistribution permission was supplied.
The [three larger 5566 A orders](../../lib/connectors/docs/molex-5566-a.evidence.md)
still require dimensioned cavity and terminal sections.

The [37 TSW orders](../../lib/connectors/docs/samtec-tsw.evidence.md)
share 31 original rung 4 bodies based on private drawing DS. No external
model was supplied. The drawing requires written consent and stays private.

The [28 SSW orders](../../lib/connectors/docs/samtec-ssw-single.evidence.md)
add 18 drawing-based bodies and reuse one existing seven-way body.
The supplied CM and SSW-S copies stay private. No external model
or redistribution permission was supplied.

The [BCS](../../lib/connectors/docs/samtec-bcs.evidence.md) and
[CES](../../lib/connectors/docs/samtec-ces.evidence.md) orders add
16 original rung 4 bodies. No vendor model, pinned KiCad model or
supplier measurement was available in the permitted inputs. The CK
and AE drawings restrict reproduction. All source copies stay private.

The [single MTLW post](../../lib/connectors/docs/samtec-mtlw.evidence.md)
uses original solids from F-226 dimensions (rung 4). No vendor model,
pinned KiCad model or supplier measurement was supplied. No external
content is redistributed. The layout and assembly notices restrict copying.

The [seven SSM sockets](../../lib/connectors/docs/samtec-ssm-dv.evidence.md)
use original solids from F-226 with AR dimensions (rung 4). The
permitted inputs contain no vendor model, pinned KiCad model or
supplier measurement. The drawings restrict copying. All source
copies stay private.

The [TMM and TSM vertical orders](../../lib/connectors/docs/README.md#samtec-tmm-sm-and-tsm-headers)
use seven original reference envelopes (rung 4) based on CM and BX.
No licensed model, pinned KiCad body or supplier measurement was in
scope. The drawings reserve reproduction rights. Copies stay private.

The [BCS-108-L-S-PE socket](../../lib/connectors/docs/samtec-bcs-pe.evidence.md)
remains pending. The private drawings locate the solder holes and post
passages but omit the formed contact section dimensions. The available
sources include no vendor model, pinned KiCad body or supplier measurement.

## TVS in SMA and SMB

The two [Bourns SMAJ](../../lib/diode/docs/bourns-smaj.evidence.md) and
two [ST SM6T](../../lib/diode/docs/st-sm6t.evidence.md) bodies use original
solids from dimension tables (rung 4). Both shared KiCad bodies fall below
the respective maximum seated heights. Neither vendor drawing is included.

The two Littelfuse SMB bodies use original solids from the matching
[P6SMB](../../lib/diode/docs/littelfuse-p6smb.evidence.md) and
[SMBJ](../../lib/diode/docs/littelfuse-smbj.evidence.md) tables (rung 4).
No licensed vendor model or assembler measurement was available offline.
The pinned KiCad D_SMB is 2.15 mm tall, below the 2.61 mm seated maximum.
No source drawing or external CAD is included.

The two [Littelfuse SMAJ](../../lib/diode/docs/littelfuse-smaj.evidence.md)
bodies use the metric table on page 4 of the 2011 sheet (rung 4).
The pinned KiCad D_SMA measures 2.22 mm against D max 2.29 mm.
No redistributable vendor model or assembler measurement was available
offline. Only the original generated solids ship.

## Littelfuse SMCJ in DO-214AB

Two [SMCJ](../../lib/diode/docs/littelfuse-smcj.evidence.md) models
use original solids drawn from the p. 5 limits (rung 4). The pinned
KiCad D_SMC is 2.31 mm high compared with a 2.62 mm seated maximum.
It cannot serve as the full clearance envelope. No licensed supplier
model or measured placement was available. There is a flush band on
the unidirectional model only. No third-party PDF or CAD is included.
