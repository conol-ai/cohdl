# AD5330BRU and AD5340BRU

Analog Devices AD5330/31/40/41, Rev. 0, 20 pages (p. 20 print code
C3828-2.5-4/00, PDF dated May 2000). Input
`inputs/phase3/doc/adi-ad5340-dk.pdf`, captured 2026-12-24 according
to the adjacent .pdf.source.json. Measured SHA-256
`ea1bceadc4bdb6bc9d3360b9422b762ab7dfdc85620c92536e3d20fb6a5eff8b`.
See README.md for the DigiKey URL. Historical mirror only, no verified
direct original or established redistribution grant.

Page 4 lists both orders verbatim at −40 to +105 °C. No suffix added.
No finish, stock or present production claim. Cross-read the top views
against the function tables, in ascending lead order.

| Order | Page | Package and land in soic | Pin sequence |
|---|---|---|---|
| AD5330BRU | 5 | RU-20, ADI_RU20_H110 | BUF NC VREF VOUT GND CS WR GAIN CLR LDAC PD VDD DB0–DB7 |
| AD5340BRU | 7 | RU-24, ADI_RU24_H110 | DB10 DB11 BUF VREF VOUT NC GND CS WR GAIN CLR LDAC PD VDD DB0–DB9 |

Pages 2, 4, 5 and 7 give 2.5–5.5 V operation, 7 V absolute maximum
and parallel 10 uF and 0.1 uF VDD bypassing to GND. Leave NC open.
Page 20 supplies outlines only. See soic docs/adi-ru.md for copper derivation.

Pages 2 and 13–15 specify straight binary in one 8 or 12 bit word.
With CS low the rising WR edge latches data, BUF and GAIN. LDAC low
updates the DAC. CLR low asynchronously clears both registers. BUF high
selects buffered VREF (1 V to VDD), low unbuffered (0.25 V to VDD).
Ideal VOUT = VREF × code × gain / 2^bits, with gain 1 or 2 for GAIN
low or high. The single buffered rail-to-rail output is supply limited
and load dependent. PD low disconnects it. The output role assumes
normal operation. Do not parallel outputs on the assumption of shutdown.
