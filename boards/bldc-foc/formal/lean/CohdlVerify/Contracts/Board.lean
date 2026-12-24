import CohdlVerify.ClauseSem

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

def r10 (d : Design) (r a b : String) : Bool :=
  pins d r "RC0603FR-0710KL" [a,b]

def rails : List Sym := [sym! "VDD", sym! "VDRV", sym! "LINK", sym! "VIN", sym! "FUSED"]

def input (d : Design) : Bool :=
  terminal d "J8" "VIN" && terminal d "J4" "GND" &&
  terminal d "J2" "LINK" && terminal d "J3" "GND" &&
  pins d "F1" "0881060UR" ["VIN","FUSED"] &&
  pins d "D2" "STPS60150CT" ["FUSED","LINK","FUSED"] &&
  pins d "D3" "TVS3300DRVR" ["STACK_H","STACK_H","STACK_H","LINK","LINK","LINK","STACK_H"] &&
  pins d "D5" "TVS3300DRVRG4" ["STACK_L","STACK_L","STACK_L","STACK_H","STACK_H","STACK_H","STACK_L"] &&
  pins d "D4" "TVS0500DRVR" ["GND","GND","GND","STACK_L","STACK_L","STACK_L","GND"] &&
  pins d "R33" "RC0805FR-0733K2L" ["LINK","STACK_H"] &&
  pins d "R34" "RC0805FR-0733K2L" ["STACK_H","STACK_L"] &&
  pins d "R35" "RC0805FR-074K99L" ["STACK_L","GND"] &&
  ["C2","C3","C4","C5"].all fun c => pins d c "EEU-FC2A471" ["LINK","GND"]

def diagnostics (d : Design) : Bool :=
  pins d "R3" "RC0603FR-07180KL" ["LINK","DIV"] &&
  pins d "R4" "RC0603FR-07180KL" ["DIV","MON"] &&
  r10 d "R7" "MON" "GND" && r10 d "R14" "VDD" "TEMP" &&
  pins d "RT1" "NTCG163JF103HT1" ["TEMP","GND"] && r10 d "R9" "GOOD" "VDD"

def supplies (d : Design) : Bool :=
  pins d "U4" "LM5164DDAR"
    ["GND","LINK","LINK","rails::RON","rails::FB","GOOD","rails::BST","rails::SW12","GND"] &&
  pins d "L1" "MSS1246T-683MLB" ["rails::SW12","VDRV"] &&
  pins d "R11" "RC0603FR-07100KL" ["rails::RON","GND"] &&
  pins d "R12" "RC0603FR-07453KL" ["VDRV","rails::FB"] &&
  pins d "R8" "RC0603FR-0749K9L" ["rails::FB","GND"] &&
  pins d "R10" "RC0603FR-07453KL" ["rails::SW12","rails::RIPPLE"] &&
  pins d "C10" "CC0603KRX7R9BB222" ["rails::BST","rails::SW12"] &&
  pins d "C11" "CC0603KRX7R9BB332" ["rails::RIPPLE","VDRV"] &&
  pins d "C12" "CC0603JRNPO9BN560" ["rails::RIPPLE","rails::FB"] &&
  pins d "U5" "TPS62162DSGR" ["GND","VDRV","VDRV","GND","GND","VDD","rails::SW3","","GND"] &&
  pins d "L2" "XFL3012-222MEC" ["rails::SW3","VDD"] &&
  pins d "C18" "TMK325B7226KMHT" ["VDD","GND"]

-- ST DS12589 tables 12, 13. ADC1 inputs 1–4 and 15, DAC1 channel 1,
-- SPI1, TIM1 CH1..3 and complements, FDCAN1, SWD and HSE.
def control (d : Design) : Bool :=
  pins d "U2" "STM32G431CBT6"
    ["VDD","","","","XIN","XOUT","NRST","IU","IV","IW","MON","BIAS",
     "SCK","MISO","MOSI","TEMP","ARM_CMD","","GND","VDD","VDD","","GND","VDD",
     "","","UL","VL","WL","UH","VH","WH","CAN_RX","CAN_TX","GND","VDD",
     "SWDIO","SWCLK","","","","IRQ","CS","GOOD","BOOT","","GND","VDD"] &&
  pins d "Y1" "ABM8-272-T3" ["XIN","GND","XOUT","GND"] &&
  pins d "R36" "RC0603FR-07470RL" ["ARM_CMD","ARM"] &&
  r10 d "R1" "ARM" "GND" && r10 d "R13" "BOOT" "GND" &&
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
  pins d "R2" "RC1206FR-07120RL" [h,l]

def leg (d : Design) (localName phase jack driver upper lower bootstrap amp bulk hbHF vddHF
    shunt highR lowR highBleed lowBleed filterR : String) : Bool :=
  let n := fun s => localName ++ "::" ++ s
  let ph := "PH_" ++ phase
  terminal d jack ph &&
  pins d driver "2EDL23N06PJXUMA1"
    ["VDRV",phase ++ "H",phase ++ "L","ARM","GND",n "KELVIN",n "LO","","",ph,n "HO",n "BOOST","",""] &&
  pins d bootstrap "CGA6N3X7R2A225K230AB" [n "BOOST",ph] &&
  pins d bulk "TMK325B7226KMHT" ["VDRV","GND"] &&
  pins d hbHF "CC0603KRX7R9BB102" [n "BOOST",ph] &&
  pins d vddHF "CC0402KRX7R9BB102" ["VDRV","GND"] &&
  pins d highR "RC0603FR-074R7L" [n "HO",n "GH"] &&
  pins d lowR "RC0603FR-074R7L" [n "LO",n "GL"] &&
  r10 d highBleed (n "GH") ph && r10 d lowBleed (n "GL") (n "KELVIN") &&
  pins d upper "CSD19536KCS" [n "GH","LINK",ph] &&
  pins d lower "CSD19536KCS" [n "GL",ph,n "KELVIN"] &&
  pins d shunt "WSLP39211L000FEA" [n "KELVIN","GND"] &&
  pins d amp "INA181A1IDBVR" [n "RAW","GND",n "KELVIN","GND","BIAS","VDD"] &&
  pins d filterR "RC0603FR-07100RL" [n "RAW","I" ++ phase]

end CohdlVerify.Board
