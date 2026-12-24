import Generated.Drive
import CohdlVerify.Contracts.Board

namespace Theorems
open CohdlVerify Generated

set_option maxHeartbeats 6000000

theorem symbols : symOk driveSymbols = true := by decide +kernel
theorem unique : drive.refsUnique && drive.netNamesUnique := by decide +kernel
theorem connected : drive.netsNonEmpty && drive.nodesResolve := by decide +kernel
theorem single_net : drive.padsSingleNet = true := by decide +kernel
theorem input : Board.input drive = true := by decide +kernel
theorem diagnostics : Board.diagnostics drive = true := by decide +kernel
theorem supplies : Board.supplies drive = true := by decide +kernel
theorem control : Board.control drive = true := by decide +kernel
theorem position : Board.position drive = true := by decide +kernel
theorem can : Board.can drive = true := by decide +kernel

theorem phase_u : Board.leg drive "u" "U" "J5" "U7" "Q2" "Q1" "C32" "U6" "C31" "C46" "C47"
    "R20" "R18" "R19" "R15" "R16" "R17" = true := by decide +kernel
theorem phase_v : Board.leg drive "v" "V" "J6" "U9" "Q4" "Q3" "C37" "U8" "C36" "C48" "C49"
    "R26" "R24" "R25" "R21" "R22" "R23" = true := by decide +kernel
theorem phase_w : Board.leg drive "w" "W" "J7" "U11" "Q6" "Q5" "C42" "U10" "C41" "C50" "C51"
    "R32" "R30" "R31" "R27" "R28" "R29" = true := by decide +kernel

end Theorems
