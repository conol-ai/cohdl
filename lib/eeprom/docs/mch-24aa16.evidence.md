# 24AA16T-E/OT

DS21703L (December 2012, p. 34), 40 pages, supplied
`inputs/phase3/doc/mch-24aa16.pdf`. Measured SHA-256
`28b29227a64b3e991b5275a8fab8084835e299027c972d01b49a4bc551956175`
matches the adjacent .pdf.source.json dated 2026-12-24.
See README.md for the recorded URL. No established redistribution grant.

- Page 37 ordering fields combine 24AA16T (16 Kbit, tape and reel),
  E (−40 to +125 °C) and OT (five-lead SOT-23, reel only).
  This combination follows the code table. The printed OT example
  uses I. Page 1 lists both grades for 24AA16. The temperature label
  alone establishes neither automotive qualification nor availability.
- Pages 1, 2 and 5 give 1.7–5.5 V operation (6.5 V absolute),
  400 kHz maximum reduced to 100 kHz below 2.5 V. Pin diagram
  and OT column agree on 1 SCL input, 2 VSS, 3 SDA open-drain I/O
  requiring pull-up to VCC, 4 VCC and 5 WP input. Tie WP to VSS
  for writes or VCC to protect all 000–7FF hex. Reads still work.
- Pages 7–9 give 1010 B2 B1 B0 plus R/W. Seven-bit addresses
  0x50–0x57 select eight different 256-byte blocks. The next byte
  gives the low address. No address straps. Keep writes within
  16-byte pages. No factory MAC identity assumed.
- Pages 29–30 give C04-091B and C04-2091A. See sot docs/mch-ot5.md.
