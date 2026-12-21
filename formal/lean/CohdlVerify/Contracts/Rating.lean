/-
How a pin may be stressed. Shared vocabulary for the per-device contracts.
-/
import CohdlVerify.Design

namespace CohdlVerify

inductive Rating where
  /-- absolute-maximum voltage to GND -/
  | absMax (v : Rat)
  /-- `Vi ≤ V(own supply) + offset`; satisfied by any voltage that comes from that
  same supply, which is the only case the extractor feeds it -/
  | relSupply (offset : Rat)
  /-- the pin is a supply *output*: no input rating applies (see T8) -/
  | supplyOutput

end CohdlVerify
