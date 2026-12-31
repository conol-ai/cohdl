import ClauseCheck

namespace PowerPath
open CohdlVerify Clauses.Drive
open ClauseCheck.Drive.auto

/-- All fitted capacitors, including the parts expanded from arrays.
The rating test chooses a budget using the physical A and B terminals. -/
theorem capacitor_ratings :
    let d := Generated.drive
    let parts := d.parts.filter fun p => p.fitted && p.capF?.isSome
    let budget := Board.capacitorBudget design.logic_max design.gate_max design.node_max
    parts.length = 51 ∧ parts.all (fun p => d.capacitorRated selectedSpecs budget p.refId) = true := by
  decide +kernel

-- Freeze the reviewed operating assumption independently of the generator.
-- No target output range may be hidden in the premise of gate_path.
theorem divider_model (o : Obs) : design.regulated o ↔
    (design.link_min ≤ o.v "LINK" ∧ o.v "LINK" ≤ design.bus_max) ∧
    (o.v "rails::FB" * (1 + 453000 * (100 - 1) / (49900 * (100 + 1))) ≤ o.v "VDRV" ∧
     o.v "VDRV" ≤ o.v "rails::FB" * (1 + 453000 * (100 + 1) / (49900 * (100 - 1)))) := Iff.rfl

-- These proofs take only the named operating assumptions. In particular,
-- Board.operating already contains the voltage targets and is never a premise.
theorem gate_path (o : Obs) (mode : design.regulated o) (fb : U4.reference o) :
    (design.gate_min ≤ o.v "VDRV" ∧ o.v "VDRV" ≤ design.gate_max) ∧
    U5.supply o ∧ design.R4_bridge o := by
  have path := rails_feedback_path_proved o mode
  have gate := rails_gate_proved o ⟨path, fb⟩
  have hu := u_powered_proved o ⟨mode, gate⟩
  have hv := v_powered_proved o ⟨mode, gate⟩
  have hw := w_powered_proved o ⟨mode, gate⟩
  exact ⟨gate.2, U5_supply_proved o ⟨path, gate⟩,
    design_R4_bridge_proved o ⟨mode, gate, u_bridge_proved o hu,
      v_bridge_proved o hv, w_bridge_proved o hw⟩⟩

theorem logic_path (o : Obs) (mode : design.regulated o) (fb : U4.reference o)
    (initial : U5.initial o) :
    (design.logic_min ≤ o.v "VDD" ∧ o.v "VDD" ≤ design.logic_max) ∧
    U2.supply o ∧ design.R9_supplies o := by
  have logic := rails_logic_proved o ⟨rails_feedback_path_proved o mode, fb, initial⟩
  exact ⟨logic.2, U2_supply_proved o logic,
    design_R9_supplies_proved o ⟨mode, rails_capacitors_proved o trivial, logic⟩⟩

-- Check composition through the five logic consumers, without assuming
-- their port windows or allowing the CAN load to justify its own supply.
theorem consumers (o : Obs) (mode : design.regulated o) (fb : U4.reference o)
    (initial : U5.initial o) :
    U6.supply o ∧ U8.supply o ∧ U10.supply o ∧ U3.supply o ∧ U1.supply o ∧
    design.R6_feedback o ∧ design.R7_position o ∧ (U1.dominant o → design.R8_can_fd o) := by
  have logic := rails_logic_proved o ⟨rails_feedback_path_proved o mode, fb, initial⟩
  have hu := u_logic_powered_proved o logic
  have hv := v_logic_powered_proved o logic
  have hw := w_logic_powered_proved o logic
  have rotor := encoder_powered_proved o logic
  have bus := comm_powered_proved o logic
  exact ⟨U6_supply_proved o hu, U8_supply_proved o hv, U10_supply_proved o hw,
    U3_supply_proved o rotor, U1_supply_proved o bus,
    design_R6_feedback_proved o ⟨u_measurement_proved o hu, v_measurement_proved o hv,
      w_measurement_proved o hw⟩, design_R7_position_proved o (encoder_angle_proved o rotor),
    fun load => design_R8_can_fd_proved o (comm_end_node_proved o ⟨bus, load⟩)⟩

private def logicFault (v : Rat) : Obs :=
  { sample with v := fun n => if n == "VDD" then v else sample.v n }

private def logicRejected (o : Obs) : Prop :=
  design.regulated o ∧ U4.reference o ∧ ¬ U5.initial o ∧ ¬ U2.supply o ∧
  ¬ U6.supply o ∧ ¬ U8.supply o ∧ ¬ U10.supply o ∧ ¬ U3.supply o ∧ ¬ U1.supply o

theorem missing_logic : logicRejected (logicFault 0) := by
  unfold logicRejected design.regulated rails.feedback_path U4.reference U5.initial
    U2.supply U6.supply U8.supply U10.supply U3.supply U1.supply
  decide +kernel

theorem excessive_logic : logicRejected (logicFault 12) := by
  unfold logicRejected design.regulated rails.feedback_path U4.reference U5.initial
    U2.supply U6.supply U8.supply U10.supply U3.supply U1.supply
  decide +kernel

-- Hold the feedback observation and all other sample values fixed.
-- Without the divider relation both faulty outputs would remain possible.
private def fault (v : Rat) : Obs :=
  { sample with v := fun n => if n == "VDRV" then v else sample.v n }

private def rejected (o : Obs) : Prop :=
  U4.reference o ∧ U4.timing o ∧ ¬ design.regulated o ∧ ¬ rails.gate o ∧
  ¬ U5.supply o ∧ ¬ U7.drive o ∧ ¬ U9.drive o ∧ ¬ U11.drive o

theorem missing_rail : rejected (fault 0) := by
  unfold rejected design.regulated rails.feedback_path rails.gate rails.divider_parts U4.reference U4.timing
    U5.supply U7.drive U9.drive U11.drive U7.supply U9.supply U11.supply U4.installed
  decide +kernel

theorem excessive_rail : rejected (fault 18) := by
  unfold rejected design.regulated rails.feedback_path rails.gate rails.divider_parts U4.reference U4.timing
    U5.supply U7.drive U9.drive U11.drive U7.supply U9.supply U11.supply U4.installed
  decide +kernel

-- Test the nominal leakage budget at the upper resistance corner. This
-- observation satisfies every trusted premise and the actual R5 statement.
-- Extending the nominal 1.5 mV claim to every fitted R1 would be false.
private def leakLimit : Obs :=
  { sample with i := fun r p =>
    if r == "U2" && p == "PB1" then -150 / 1000000000 else sample.i r p }

private def releaseRise : Rat :=
  (0 - leakLimit.i "U2" "PB1") * t.«R1.resistance» * (100 + t.«R1.tolerance») / 100

theorem release_corner :
    Flat leakLimit ∧ design.R5_blanking leakLimit ∧ releaseRise = 1515 / 1000000 ∧
    design.reset_error < releaseRise ∧ releaseRise < 7 / 10 := by
  have h : Flat leakLimit := by
    unfold Flat U1.dominant U2.released U4.reference U5.initial design.regulated rails.feedback_path
    decide +kernel
  exact ⟨h, ClauseCheck.Drive.composed.design_R5_blanking_proved _ h, by decide +kernel⟩

end PowerPath
