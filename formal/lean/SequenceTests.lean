import SequenceCore

namespace SequenceTests
open CohdlVerify.Seq

def atBoundary : StateSet :=
  [0, bitmapLimit - 1, bitmapLimit, 2 ^ 40, 0, bitmapLimit, bitmapLimit - 1, 2 ^ 40].foldl
    StateSet.insert ∅

theorem index_boundary :
    atBoundary.toList = [0, bitmapLimit - 1, bitmapLimit, 2 ^ 40] ∧
    atBoundary.size = 4 ∧
    [0, bitmapLimit - 1, bitmapLimit, 2 ^ 40].all atBoundary.contains = true ∧
    [1, bitmapLimit - 2, bitmapLimit + 1, 2 ^ 40 - 1].any atBoundary.contains = false := by
  decide +kernel

/-- Forty bits, but only two settled configurations. Switching the input
sets or clears every rail, including the highest state bit. -/
def wide : Model := ⟨.input :: List.replicate 39 (.rail (.item 0)), 0, [], []⟩

def together : BExp := .beq (.item 0) (.item 39)

theorem two_states : (reach wide []).toList = [0, 2 ^ 40 - 1] := by decide +kernel

theorem tracks_input : Holds wide [] together :=
  holds_of_reach wide [] [together] (by decide +kernel) together (by simp)

/-- All per-state checks pass vacuously on an empty certificate. -/
theorem missing_init : closedOk wide [] [together] ∅ = false := by decide +kernel

theorem missing_successor :
    closedOk wide [] [together] (reachWithFuel wide [] 0) = false := by decide +kernel

/-- A second, closed copy of the two states with an unused bit set. The width
check alone rejects these encodings. -/
def oversized := ((reach wide []).insert (2 ^ 40)).insert (2 ^ 41 - 1)

theorem out_of_range : closedOk wide [] [together] oversized = false := by decide +kernel

theorem bad_invariant :
    closedOk wide [] [together, .not (.item 39)] (reach wide []) = false := by decide +kernel

theorem switch_on : ¬ Holds wide [] (.not (.item 39)) :=
  refute_of_trace wide [] _ [.setIn 0 true] (by decide +kernel)

/-- The controller can drive high only in the unrestricted model. -/
def guarded : Model := ⟨[.ctrl .tt [0]], 1, [low], [⟨0, [high], .ff⟩]⟩

def releasedOrLow : BExp := .lne (.drv 0) (.lit high)

theorem under_guard : Holds guarded [0] releasedOrLow :=
  holds_of_reach guarded [0] [releasedOrLow] (by decide +kernel) releasedOrLow (by simp)

theorem cannot_reuse_guarded_certificate :
    closedOk guarded [] [.tt] (reach guarded [0]) = false := by decide +kernel

theorem unguarded : ¬ Holds guarded [] releasedOrLow :=
  refute_of_trace guarded [] _ [.boot 0, .drive 0 high] (by decide +kernel)

-- In contrast to the tied rails above, each input can change independently.
-- The last bit is derived and must agree with the first and last inputs.
def dense (n : Nat) : Model :=
  ⟨List.replicate n .input ++ [.rail (.and (.item 0) (.item (n - 1)))], 0, [], []⟩

def denseInvariant (n : Nat) : BExp :=
  .beq (.item n) (.and (.item 0) (.item (n - 1)))

def denseCheck (n : Nat) : Bool :=
  let m := dense n
  let r := reach m []
  r.size == 2 ^ n && closedOk m [] [denseInvariant n] r

theorem dense_complete : denseCheck 4 = true := by decide +kernel

theorem dense_truncated :
    closedOk (dense 4) [] [denseInvariant 4] (reachWithFuel (dense 4) [] 2) = false := by decide +kernel

end SequenceTests
