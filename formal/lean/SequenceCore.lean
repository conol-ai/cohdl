/-
SequenceCore — semantics of a CoHDL sequence block, shared by both boards.
Generated models supply the items, net counts and assumptions. Board-specific netlist
bridges supply the pull levels.

Semantics (the boundary is restated in formal/README.md):
  * State: one bit per item (input present / rail up / controller running) and a
    2-bit drive per driven net: 0 = released (float), 1 = low, 2 = high.
  * `settle`: items are evaluated top to bottom, once, each guard reading the
    already-settled items above it (the compiler rejects forward references,
    E1508), so the pass is a function, not a fixpoint search.
      input           unchanged (the environment switches it by an event)
      rail N = E      up iff E
      rail N: s, e    stays up iff it was up and s and e hold; rises only by event
      controller C    keeps running iff it ran and its supply holds; a controller
                      that is not running releases every net it drives
    The level of a driven net is its drive, or — released — its netlist pull
    (`Model.pulls`, computed from the `Design` by `Design.pullOf`).
  * Events: an input switches on/off, a soft rail rises, a controller boots or
    halts, a controller drives one of its nets to low/high/release. Every event
    is followed by `settle`.
  * `assume` (firmware contract): a drive event to one of the listed values is
    allowed only in states where the condition holds. An invariant states which
    assumptions it relies on (`under`); with none, the hardware alone.
  * Reachable: from `settle 0` (everything off) by allowed events, any order,
    any interleaving, unbounded length.
-/
import Std.Data.TreeSet.Lemmas

namespace CohdlVerify.Seq

/-- Level / drive codes. -/
def float : Nat := 0
def low : Nat := 1
def high : Nat := 2

/-- A level-valued expression: `NET.level`, `NET.drive`, or a literal. -/
inductive LExp where
  | lvl (n : Nat)
  | drv (n : Nat)
  | lit (v : Nat)
  deriving DecidableEq, Repr

/-- A proposition over one state. -/
inductive BExp where
  | item (i : Nat)
  | tt
  | ff
  | not (a : BExp)
  | and (a b : BExp)
  | or (a b : BExp)
  | imp (a b : BExp)
  | beq (a b : BExp)
  | bne (a b : BExp)
  | leq (a b : LExp)
  | lne (a b : LExp)
  deriving DecidableEq, Repr

inductive Item where
  | input
  | rail (e : BExp)
  | soft (supply enable : BExp)
  | ctrl (supply : BExp) (drives : List Nat)
  deriving DecidableEq, Repr

structure Assume where
  net : Nat
  values : List Nat
  cond : BExp
  deriving DecidableEq, Repr

structure Model where
  items : List Item
  /-- number of driven nets -/
  nets : Nat
  /-- the released level of each driven net (from the netlist) -/
  pulls : List Nat
  assumes : List Assume
  deriving Repr

def setBit (s i : Nat) (b : Bool) : Nat :=
  if s.testBit i == b then s else if b then s + 2 ^ i else s - 2 ^ i

namespace Model
variable (m : Model)

def base : Nat := m.items.length
def width : Nat := m.items.length + 2 * m.nets

def drvOf (s n : Nat) : Nat := (s / 2 ^ (m.base + 2 * n)) % 4

def setDrv (s n v : Nat) : Nat :=
  s - m.drvOf s n * 2 ^ (m.base + 2 * n) + v * 2 ^ (m.base + 2 * n)

def lvlOf (s n : Nat) : Nat :=
  let d := m.drvOf s n
  if d == 0 then m.pulls.getD n float else d

def evalL (s : Nat) : LExp → Nat
  | .lvl n => m.lvlOf s n
  | .drv n => m.drvOf s n
  | .lit v => v

def evalB (s : Nat) : BExp → Bool
  | .item i => s.testBit i
  | .tt => true
  | .ff => false
  | .not a => !evalB s a
  | .and a b => evalB s a && evalB s b
  | .or a b => evalB s a || evalB s b
  | .imp a b => !evalB s a || evalB s b
  | .beq a b => evalB s a == evalB s b
  | .bne a b => evalB s a != evalB s b
  | .leq a b => m.evalL s a == m.evalL s b
  | .lne a b => m.evalL s a != m.evalL s b

def releaseAll (s : Nat) : List Nat → Nat
  | [] => s
  | n :: ns => releaseAll (m.setDrv s n float) ns

def settleItem (s i : Nat) : Item → Nat
  | .input => s
  | .rail e => setBit s i (m.evalB s e)
  | .soft a b => setBit s i (s.testBit i && m.evalB s a && m.evalB s b)
  | .ctrl a ds =>
    let on := s.testBit i && m.evalB s a
    let s := setBit s i on
    if on then s else m.releaseAll s ds

def settleFrom : List Item → Nat → Nat → Nat
  | [], _, s => s
  | it :: rest, i, s => settleFrom rest (i + 1) (m.settleItem s i it)

def settle (s : Nat) : Nat := m.settleFrom m.items 0 s

def init : Nat := m.settle 0

end Model

inductive Ev where
  | setIn (i : Nat) (b : Bool)
  | rise (i : Nat)
  | boot (i : Nat)
  | halt (i : Nat)
  | drive (n v : Nat)
  deriving DecidableEq, Repr

namespace Model
variable (m : Model)

def applyRaw (s : Nat) : Ev → Nat
  | .setIn i b => setBit s i b
  | .rise i => setBit s i true
  | .boot i => setBit s i true
  | .halt i => setBit s i false
  | .drive n v => m.setDrv s n v

def apply (s : Nat) (e : Ev) : Nat := m.settle (m.applyRaw s e)

def itemEvents : List Item → Nat → List Ev
  | [], _ => []
  | .input :: r, i => .setIn i true :: .setIn i false :: itemEvents r (i + 1)
  | .rail _ :: r, i => itemEvents r (i + 1)
  | .soft _ _ :: r, i => .rise i :: itemEvents r (i + 1)
  | .ctrl _ _ :: r, i => .boot i :: .halt i :: itemEvents r (i + 1)

def events : List Ev :=
  itemEvents m.items 0 ++
    (List.range m.nets).flatMap fun n => [.drive n float, .drive n low, .drive n high]

/-- Firmware contract: the assumptions with indices `A` are in force. -/
def allowed (A : List Nat) (s : Nat) : Ev → Bool
  | .drive n v => A.all fun a => match m.assumes[a]? with
    | some x => !(x.net == n && x.values.contains v) || m.evalB s x.cond
    | none => true
  | _ => true

end Model

inductive Reachable (m : Model) (A : List Nat) : Nat → Prop
  | init : Reachable m A m.init
  | step {s : Nat} (e : Ev) : e ∈ m.events → Reachable m A s → m.allowed A s e = true →
      Reachable m A (m.apply s e)

/-- An invariant holds in every reachable state. -/
def Holds (m : Model) (A : List Nat) (inv : BExp) : Prop :=
  ∀ s, Reachable m A s → m.evalB s inv = true

/-! ### Sparse certificates

The worklist proposes a finite set. Only closure, inclusion of the initial state
and the invariants are used in the proof. The checker visits the explicit state
list and uses a bounded index to look up successors. -/

/-- Limit the dense index to 1 KiB even for a state with a very high bit set.
This threshold affects lookup cost only. -/
def bitmapLimit : Nat := 8192

/-- A bounded low-code bitmap and a sparse set for larger encodings.
Both are membership indexes for the explicit list of visited states.
The invariant prevents a cached hit from skipping an unchecked state. -/
structure StateSet where
  entries : List Nat
  small : Nat
  large : Std.TreeSet Nat
  low_mem : ∀ i, small.testBit i = true → i ∈ entries
  high_mem : ∀ i, i ∈ large → i ∈ entries

instance : EmptyCollection StateSet :=
  ⟨⟨[], 0, ∅, by simp, by simp⟩⟩

def StateSet.toList (r : StateSet) := r.entries.reverse
def StateSet.size (r : StateSet) := r.entries.length

def StateSet.contains (r : StateSet) (i : Nat) : Bool :=
  if i < bitmapLimit then r.small.testBit i else r.large.contains i

theorem StateSet.mem_entries (r : StateSet) {i : Nat} (h : r.contains i = true) :
    i ∈ r.entries := by
  unfold StateSet.contains at h
  split at h
  · exact r.low_mem i h
  · exact r.high_mem i h

private def StateSet.record (r : StateSet) (i : Nat) : StateSet :=
  if i < bitmapLimit then
    ⟨i :: r.entries, r.small ||| 2 ^ i, r.large, by
      intro j h
      simp only [Nat.testBit_or, Nat.testBit_two_pow, Bool.or_eq_true, decide_eq_true_eq] at h
      exact List.mem_cons.mpr (h.symm.imp Eq.symm (r.low_mem j)), by
      exact fun j h => List.mem_cons_of_mem _ (r.high_mem j h)⟩
  else
    ⟨i :: r.entries, r.small, r.large.insert i, by
      exact fun j h => List.mem_cons_of_mem _ (r.low_mem j h), by
      intro j h
      rcases Std.TreeSet.mem_insert.mp h with he | hm
      · have : i = j := by simpa using he
        exact List.mem_cons.mpr (.inl this.symm)
      · exact List.mem_cons_of_mem _ (r.high_mem j hm)⟩

def StateSet.insert (r : StateSet) (i : Nat) : StateSet :=
  if r.contains i then r else r.record i

def closedOk (m : Model) (A : List Nat) (invs : List BExp) (R : StateSet) : Bool :=
  R.contains m.init && R.entries.all fun s =>
    decide (s < 2 ^ m.width) && invs.all (m.evalB s ·) &&
      m.events.all fun e => !m.allowed A s e || R.contains (m.apply s e)

/-- One certificate discharges every invariant with the same assumptions. -/
theorem closed_sound (m : Model) (A : List Nat) (invs : List BExp) (R : StateSet)
    (h : closedOk m A invs R = true) : ∀ inv ∈ invs, Holds m A inv := by
  simp only [closedOk, Bool.and_eq_true, List.all_eq_true] at h
  have mem : ∀ s, Reachable m A s → R.contains s = true := by
    intro s hs
    induction hs with
    | init => exact h.1
    | @step s e he _ hal ih =>
      have ht := (h.2 s (R.mem_entries ih)).2 e he
      simp only [hal, Bool.not_true, Bool.false_or] at ht
      exact ht
  intro inv hinv s hs
  exact (h.2 s (R.mem_entries (mem s hs))).1.2 inv hinv

/-- Visit each discovered state at most once. Exhausting fuel can leave an
incomplete candidate, which still has to pass the independent closure check. -/
def worklist (m : Model) (A : List Nat) : Nat → List Nat → StateSet → StateSet
  | 0, _, seen => seen
  | _, [], seen => seen
  | f + 1, s :: todo, seen =>
    let step := fun (acc : List Nat × StateSet) (e : Ev) =>
      if m.allowed A s e then
        let t := m.apply s e
        if acc.2.contains t then acc else (t :: acc.1, acc.2.record t)
      else acc
    let r := m.events.foldl step (todo, seen)
    worklist m A f r.1 r.2

def reachWithFuel (m : Model) (A : List Nat) (fuel : Nat) : StateSet :=
  worklist m A fuel [m.init] ((∅ : StateSet).insert m.init)

def reach (m : Model) (A : List Nat) : StateSet :=
  reachWithFuel m A (2 ^ m.width)

/-- The certificate the kernel computes itself: `reach`. -/
theorem holds_of_reach (m : Model) (A : List Nat) (invs : List BExp)
    (h : closedOk m A invs (reach m A) = true) : ∀ inv ∈ invs, Holds m A inv :=
  closed_sound m A invs _ h

/-! ### Refutation by trace -/

def run (m : Model) (A : List Nat) : Nat → List Ev → Option Nat
  | s, [] => some s
  | s, e :: es => if e ∈ m.events ∧ m.allowed A s e = true then run m A (m.apply s e) es else none

theorem run_reachable {m : Model} {A : List Nat} :
    ∀ {s t : Nat} (es : List Ev), Reachable m A s → run m A s es = some t → Reachable m A t
  | s, t, [], hs, h => by simp only [run, Option.some.injEq] at h; exact h ▸ hs
  | s, t, e :: es, hs, h => by
    simp only [run] at h
    split at h
    · rename_i hc
      exact run_reachable es (Reachable.step e hc.1 hs hc.2) h
    · exact absurd h (by simp)

/-- A trace of allowed events from power-off ending in a state that violates the
invariant refutes it. -/
def traceRefutes (m : Model) (A : List Nat) (inv : BExp) (es : List Ev) : Bool :=
  match run m A m.init es with
  | some t => !m.evalB t inv
  | none => false

theorem refute_of_trace (m : Model) (A : List Nat) (inv : BExp) (es : List Ev)
    (h : traceRefutes m A inv es = true) : ¬ Holds m A inv := by
  intro hold
  unfold traceRefutes at h
  split at h
  · rename_i t ht
    have := hold t (run_reachable es Reachable.init ht)
    simp [this] at h
  · exact absurd h (by simp)

end CohdlVerify.Seq
