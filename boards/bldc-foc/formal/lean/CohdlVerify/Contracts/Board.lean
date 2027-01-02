import CohdlVerify.ClauseSem
import SequenceWiring

/- Independent acceptance wiring, in physical pad order. An empty entry
means NC. Use actual manufacturer pin numbers even where the CoHDL symbol
groups multiple pads. Stable designators are part of this review baseline. -/
namespace CohdlVerify.Board

-- Powered control electronics, bridge disabled, dominant CAN test load.
def operating (o : Obs) (nom gateLo gateHi logicLo logicHi canMax : Rat) : Prop :=
  o.v "VIN" = nom ∧ 0 < o.v "LINK" ∧ o.v "LINK" < nom ∧
  gateLo ≤ o.v "VDRV" ∧ o.v "VDRV" ≤ gateHi ∧
  logicLo ≤ o.v "VDD" ∧ o.v "VDD" ≤ logicHi ∧
  o.v "ARM" = 0 ∧ o.i "U1" "VCC" = 1 / 20 ∧ o.i "U1" "VCC" ≤ canMax

def pins (d : Design) (ref mpn : String) (nets : List String) : Bool :=
  let r := sym ref
  (d.part? r).any (fun p => p.fitted && p.mpnId == sym mpn) &&
  nets.zipIdx.all fun (n, i) =>
    d.netOf? r (sym (toString (i+1))) == (if n.isEmpty then none else some (sym n))

def terminal (d : Design) (ref n : String) : Bool :=
  pins d ref "74650074" [n,n,n,n]

def link (d : Design) (ref mpn a b : String) : Bool :=
  (Component.mk ref mpn).bridges d (sym a) (sym b)

def r10 (d : Design) (r a b : String) : Bool :=
  link d r "RC0603FR-0710KL" a b

def rails : List Sym := [sym! "VDD", sym! "VDRV", sym! "LINK", sym! "VIN", sym! "FUSED"]

-- Reviewed differential voltage budgets. Only the difference across the
-- floating bootstrap matters here. Unknown combinations fail closed.
def capacitorBudget (logic gate bus : Rat) (a b : Sym) : Option Rat :=
  if b == sym! "GND" then
    if a == sym! "LINK" then some bus
    else if a == sym! "VDRV" then some gate
    else if [sym! "VDD", sym! "ARM", sym! "NRST", sym! "TEMP", sym! "MON",
             sym! "XIN", sym! "XOUT", sym! "IU", sym! "IV", sym! "IW"].contains a
      then some logic
    else none
  else if [(sym! "rails::BST", sym! "rails::SW12"), (sym! "rails::RIPPLE", sym! "VDRV"),
           (sym! "rails::RIPPLE", sym! "rails::FB"), (sym! "u::BOOST", sym! "PH_U"),
           (sym! "v::BOOST", sym! "PH_V"), (sym! "w::BOOST", sym! "PH_W")].contains (a, b)
    then some gate
  else none

def input (d : Design) : Bool :=
  terminal d "J8" "VIN" && terminal d "J4" "GND" &&
  terminal d "J2" "LINK" && terminal d "J3" "GND" &&
  pins d "F1" "0881060UR" ["VIN","FUSED"] &&
  pins d "D2" "STPS60150CT" ["FUSED","LINK","FUSED"] &&
  pins d "D3" "TVS3300DRVR" ["STACK_H","STACK_H","STACK_H","LINK","LINK","LINK","STACK_H"] &&
  pins d "D5" "TVS3300DRVRG4" ["STACK_L","STACK_L","STACK_L","STACK_H","STACK_H","STACK_H","STACK_L"] &&
  pins d "D4" "TVS0500DRVR" ["GND","GND","GND","STACK_L","STACK_L","STACK_L","GND"] &&
  link d "R33" "RC0805FR-0733K2L" "LINK" "STACK_H" &&
  link d "R34" "RC0805FR-0733K2L" "STACK_H" "STACK_L" &&
  link d "R35" "RC0805FR-074K99L" "STACK_L" "GND" &&
  ["C2","C3","C4","C5"].all fun c => pins d c "EEU-FC2A471" ["LINK","GND"]

def diagnostics (d : Design) : Bool :=
  link d "R3" "RC0603FR-07180KL" "LINK" "DIV" &&
  link d "R4" "RC0603FR-07180KL" "DIV" "MON" &&
  r10 d "R7" "MON" "GND" && r10 d "R14" "VDD" "TEMP" &&
  pins d "RT1" "NTCG163JF103HT1" ["TEMP","GND"] && r10 d "R9" "GOOD" "VDD"

def supplies (d : Design) : Bool :=
  pins d "U4" "LM5164DDAR"
    ["GND","LINK","LINK","rails::RON","rails::FB","GOOD","rails::BST","rails::SW12","GND"] &&
  link d "L1" "MSS1246T-683MLB" "rails::SW12" "VDRV" &&
  link d "R11" "RC0603FR-07100KL" "rails::RON" "GND" &&
  link d "R12" "RC0603FR-07453KL" "VDRV" "rails::FB" &&
  link d "R8" "RC0603FR-0749K9L" "rails::FB" "GND" &&
  link d "R10" "RC0603FR-07453KL" "rails::SW12" "rails::RIPPLE" &&
  link d "C10" "CC0603KRX7R9BB222" "rails::BST" "rails::SW12" &&
  link d "C11" "CC0603KRX7R9BB332" "rails::RIPPLE" "VDRV" &&
  link d "C12" "CC0603JRNPO9BN560" "rails::RIPPLE" "rails::FB" &&
  pins d "U5" "TPS62162DSGR" ["GND","VDRV","VDRV","GND","GND","VDD","rails::SW3","","GND"] &&
  link d "L2" "XFL3012-222MEC" "rails::SW3" "VDD" &&
  ["C13","C14"].all (fun c => link d c "CGA6N3X7R2A225K230AB" "LINK" "GND") &&
  ["C15","C16"].all (fun c => link d c "TMK325B7226KMHT" "VDRV" "GND") &&
  link d "C17" "CC0805KRX5R8BB106" "VDRV" "GND" &&
  link d "C18" "TMK325B7226KMHT" "VDD" "GND"

-- A series resistor hides remote pulls from the direct pull query. Both
-- sides of the reset path must have exactly the reviewed pad population.
def exactNodes (d : Design) (net : Sym) (expected : List Node) : Bool :=
  let actual := d.nodesOn net
  actual.length == expected.length && expected.all actual.contains

def armNodes (d : Design) : Bool :=
  let cmd := sym! "ARM_CMD"
  let arm := sym! "ARM"
  let r := sym! "R36"
  let first := d.netOf? r pad1 == some cmd
  let pull := if d.netOf? (sym! "R1") pad1 == some arm then pad1 else pad2
  let cap := if d.netOf? (sym! "C1") pad1 == some arm then pad1 else pad2
  r10 d "R1" "ARM" "GND" &&
  link d "C1" "CC0603JRNPO9BN102" "ARM" "GND" &&
  exactNodes d cmd [⟨sym! "U2", sym! "17"⟩, ⟨r, if first then pad1 else pad2⟩] &&
  exactNodes d (sym! "ARM")
    [⟨r, if first then pad2 else pad1⟩, ⟨sym! "R1", pull⟩, ⟨sym! "C1", cap⟩, ⟨sym! "TP2", pad1⟩,
     ⟨sym! "U7", sym! "4"⟩, ⟨sym! "U9", sym! "4"⟩, ⟨sym! "U11", sym! "4"⟩]

-- ST DS12589 tables 12, 13. ADC1 inputs 1–4 and 15, DAC1 channel 1,
-- SPI1, TIM1 CH1..3 and complements, FDCAN1, SWD and HSE.
def control (d : Design) : Bool :=
  armNodes d &&
  pins d "U2" "STM32G431CBT6"
    ["VDD","","","","XIN","XOUT","NRST","IU","IV","IW","MON","BIAS",
     "SCK","MISO","MOSI","TEMP","ARM_CMD","","GND","VDD","VDD","","GND","VDD",
     "","","UL","VL","WL","UH","VH","WH","CAN_RX","CAN_TX","GND","VDD",
     "SWDIO","SWCLK","","","","IRQ","CS","GOOD","BOOT","","GND","VDD"] &&
  pins d "Y1" "ABM8-272-T3" ["XIN","GND","XOUT","GND"] &&
  link d "R36" "RC0603FR-07470RL" "ARM_CMD" "ARM" &&
  r10 d "R13" "BOOT" "GND" &&
  pins d "J9" "SSW-103-22-SM-D-VS" ["VDD","GND","SWCLK","SWDIO","NRST","BOOT"]

def position (d : Design) : Bool :=
  pins d "U3" "TMAG5170A1QDGKR" ["SCK","MOSI","MISO","CS","VDD","GND","GND","IRQ"] &&
  r10 d "R5" "VDD" "CS" && r10 d "R6" "VDD" "IRQ"

def can (d : Design) : Bool :=
  let h := "comm::CANH"
  let l := "comm::CANL"
  pins d "U1" "TCAN3413DR" ["CAN_TX","GND","VDD","CAN_RX","VDD",l,h,"GND"] &&
  pins d "D1" "ESD2CANFD24DBZRQ1" [h,l,"GND"] &&
  pins d "J1" "43045-0412" [h,l,"GND","GND"] &&
  link d "R2" "RC1206FR-07120RL" h l

def leg (d : Design) (localName phase jack driver upper lower bootstrap amp bulk hbHF vddHF
    shunt highR lowR highBleed lowBleed filterR : String) : Bool :=
  let n := fun s => localName ++ "::" ++ s
  let ph := "PH_" ++ phase
  terminal d jack ph &&
  pins d driver "2EDL23N06PJXUMA1"
    ["VDRV",phase ++ "H",phase ++ "L","ARM","GND",n "KELVIN",n "LO","","",ph,n "HO",n "BOOST","",""] &&
  link d bootstrap "CGA6N3X7R2A225K230AB" (n "BOOST") ph &&
  link d bulk "TMK325B7226KMHT" "VDRV" "GND" &&
  link d hbHF "CC0603KRX7R9BB102" (n "BOOST") ph &&
  link d vddHF "CC0402KRX7R9BB102" "VDRV" "GND" &&
  link d highR "RC0603FR-074R7L" (n "HO") (n "GH") &&
  link d lowR "RC0603FR-074R7L" (n "LO") (n "GL") &&
  r10 d highBleed (n "GH") ph && r10 d lowBleed (n "GL") (n "KELVIN") &&
  pins d upper "CSD19536KCS" [n "GH","LINK",ph] &&
  pins d lower "CSD19536KCS" [n "GL",ph,n "KELVIN"] &&
  link d shunt "WSLP39211L000FEA" (n "KELVIN") "GND" &&
  pins d amp "INA181A1IDBVR" [n "RAW","GND",n "KELVIN","GND","BIAS","VDD"] &&
  link d filterR "RC0603FR-07100RL" (n "RAW") ("I" ++ phase)

/-- The selected buck switches reach their rails through L1 and L2. The
low-voltage regulator senses the output after L2. PB1 drives through R36. -/
def startupRoles : List Seq.Role := [
  .input "LINK",
  .switched "VDRV" ⟨"U4", "LM5164DDAR"⟩ (.pin "VIN" "2") (.pin "EN" "3")
    (.via (.pin "SW" "8") "rails::SW12" ⟨"L1", "MSS1246T-683MLB"⟩) [],
  .switched "VDD" ⟨"U5", "TPS62162DSGR"⟩ (.pin "VIN" "2") (.pin "EN" "3")
    (.via (.pin "SW" "7") "rails::SW3" ⟨"L2", "XFL3012-222MEC"⟩) [.pin "VOS" "6"],
  .controller ⟨"U2", "STM32G431CBT6"⟩
    [.multi "VDD" ["24", "36", "48"], .pin "VDDA" "21", .pin "VBAT" "1", .pin "VREFP" "20"]
    [("ARM", .via (.pin "PB1" "17") "ARM_CMD" ⟨"R36", "RC0603FR-07470RL"⟩)]
]

def startupWiring (d : Design) (m : Seq.Model) (w : Seq.Wiring) : Bool :=
  w.check d m startupRoles && armNodes d

end CohdlVerify.Board
