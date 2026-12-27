# supervisor 0.1.0

Local review candidate. Five-pin TI parts use the existing land and
model from logic 0.2.6. Models require CoHDL 0.11.0 or later and
await human seating review. No supplier mapping or assembly approval.
The local TI DDC land has a generated model in batch `analog-ddc-r01859`.

The same local candidate adds eleven independent orders. The shared
five-lead model in logic and DDC model here retain their geometry.
The TPS3808 orders use the new rounded DBV6 land in sot 0.3.4,
review batch `odreset-dbv6-k01864`. Check the historical ADI edition
and the LM3724 reel note in the respective records before sourcing.

ADM6316BX46ARJZ-R7 alone uses ADI_RJ_5, batch `odreset-rj5-k00354`.
Its separate body respects the RJ-5 moulding thickness and foot length.
The copper, mask, paste, courtyard, origin and silk match the logic land.
The DigiKey copy remains unverified.

Both historical LTC1728 orders move to LTC_S5_17278FA on identical
copper. Refresh footprint and STEP references together. Reserve 1.45 mm
plus assembly allowance. The model shows the original S5 at maximum
height. Confirm the actual lot before using thin-package dimensions.
Seating review is open in mouldfix-s5-m5.

For the TPS3808 orders the nominal model height is 1.175 mm. Reserve 1.45 mm
plus assembly clearance. See the DBV entry in the sot documentation.
