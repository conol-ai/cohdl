/- Exact rational enclosures used by generated proofs. Each rule proves
   bounds on the original term. No evaluation outside Lean is assumed. -/
namespace ContractBounds

structure Within (x lo hi : Rat) : Prop where
  lower : lo ≤ x
  upper : x ≤ hi

variable {x y a b c d : Rat}

theorem point (x : Rat) : Within x x x := ⟨Rat.le_refl, Rat.le_refl⟩

theorem cancel (x : Rat) : Within (x - x) 0 0 := by
  rw [Rat.sub_self]
  exact point 0

theorem transfer {v : Rat} (p : Within x a b) (q : Within y c d)
    (hl : x ≤ v) (hu : v ≤ y) : Within v a d :=
  ⟨Rat.le_trans p.lower hl, Rat.le_trans hu q.upper⟩

theorem forWitness {P : Rat → Prop} {Q : Prop} (h : ∃ v, a ≤ v ∧ v ≤ b ∧ P v)
    (all : ∀ v, a ≤ v → v ≤ b → P v → Q) : Q := by
  obtain ⟨v, hl, hu, body⟩ := h
  exact all v hl hu body

theorem add (p : Within x a b) (q : Within y c d) : Within (x + y) (a + c) (b + d) :=
  ⟨Rat.le_trans (Rat.add_le_add_right.mpr p.lower) (Rat.add_le_add_left.mpr q.lower),
   Rat.le_trans (Rat.add_le_add_right.mpr p.upper) (Rat.add_le_add_left.mpr q.upper)⟩

theorem neg (p : Within x a b) : Within (-x) (-b) (-a) :=
  ⟨Rat.neg_le_neg p.upper, Rat.neg_le_neg p.lower⟩

theorem sub (p : Within x a b) (q : Within y c d) : Within (x - y) (a - d) (b - c) := by
  simp only [Rat.sub_eq_add_neg]
  exact add p (neg q)

theorem scale (p : Within x a b) (k : Rat) :
    Within (x * k) (if 0 ≤ k then a * k else b * k)
                   (if 0 ≤ k then b * k else a * k) := by
  by_cases h : 0 ≤ k
  · rw [if_pos h, if_pos h]
    exact ⟨Rat.mul_le_mul_of_nonneg_right p.lower h, Rat.mul_le_mul_of_nonneg_right p.upper h⟩
  · rw [if_neg h, if_neg h]
    have hk : 0 ≤ -k := by
      have hn := Rat.neg_le_neg (Rat.le_of_lt (Rat.not_le.mp h))
      simpa using hn
    constructor
    · have hu := Rat.mul_le_mul_of_nonneg_right p.upper hk
      rw [Rat.mul_neg, Rat.mul_neg, Rat.neg_le_neg_iff] at hu
      exact hu
    · have hl := Rat.mul_le_mul_of_nonneg_right p.lower hk
      rw [Rat.mul_neg, Rat.mul_neg, Rat.neg_le_neg_iff] at hl
      exact hl

theorem leftScale (k : Rat) (p : Within x a b) :
    Within (k * x) (if 0 ≤ k then a * k else b * k)
                   (if 0 ≤ k then b * k else a * k) := by
  rw [Rat.mul_comm k x]
  exact scale p k

theorem divide (p : Within x a b) (k : Rat) (_ : k ≠ 0) :
    Within (x / k) (if 0 ≤ k⁻¹ then a * k⁻¹ else b * k⁻¹)
                   (if 0 ≤ k⁻¹ then b * k⁻¹ else a * k⁻¹) := by
  rw [Rat.div_def]
  exact scale p k⁻¹

-- First enclose x*c and x*d, then select the correct endpoint for
-- multiplication by x. Neither interval needs a known sign.
def lowerAt (a b k : Rat) := if 0 ≤ k then a * k else b * k
def upperAt (a b k : Rat) := if 0 ≤ k then b * k else a * k

theorem hull (p : Within x a b) (q : Within y c d) (cond : Prop) [Decidable cond] :
    Within (if cond then x else y) (min a c) (max b d) := by
  have l : min a c ≤ a ∧ min a c ≤ c := by
    rw [Rat.min_def]
    split
    · exact ⟨Rat.le_refl, by assumption⟩
    · exact ⟨Rat.le_of_lt (Rat.not_le.mp (by assumption)), Rat.le_refl⟩
  have u : b ≤ max b d ∧ d ≤ max b d := by
    rw [Rat.max_def]
    split
    · exact ⟨by assumption, Rat.le_refl⟩
    · exact ⟨Rat.le_refl, Rat.le_of_lt (Rat.not_le.mp (by assumption))⟩
  split
  · exact ⟨Rat.le_trans l.1 p.lower, Rat.le_trans p.upper u.1⟩
  · exact ⟨Rat.le_trans l.2 q.lower, Rat.le_trans q.upper u.2⟩

theorem mul (p : Within x a b) (q : Within y c d) :
    Within (x * y) (min (lowerAt a b c) (lowerAt a b d))
                   (max (upperAt a b c) (upperAt a b d)) := by
  have z := leftScale x q
  have lo := hull (scale p c) (scale p d) (0 ≤ x)
  have hi := hull (scale p c) (scale p d) (¬ 0 ≤ x)
  rw [Rat.mul_comm x c, Rat.mul_comm x d] at lo hi
  refine ⟨Rat.le_trans lo.lower z.lower, Rat.le_trans z.upper ?_⟩
  simpa only [ite_not, upperAt] using hi.upper

theorem invAntitone (h : x ≤ y) (p : 0 < x) (q : 0 < y) : y⁻¹ ≤ x⁻¹ := by
  apply Rat.le_of_mul_le_mul_left _ p
  have u := Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt (Rat.inv_pos.mpr q))
  rw [Rat.mul_inv_cancel _ (Rat.ne_of_lt q).symm] at u
  rw [Rat.mul_inv_cancel _ (Rat.ne_of_lt p).symm]
  exact u

theorem invNeg (p : x < 0) : (-x)⁻¹ = -x⁻¹ := by
  apply Rat.inv_eq_of_mul_eq_one
  rw [Rat.neg_mul, Rat.mul_neg, Rat.neg_neg, Rat.mul_inv_cancel _ (Rat.ne_of_lt p)]

theorem reciprocal (p : Within x a b) (sign : 0 < a ∨ b < 0) :
    Within x⁻¹ b⁻¹ a⁻¹ := by
  rcases sign with ha | hb
  · have hx := Rat.not_le.mp fun h => Rat.not_le.mpr ha (Rat.le_trans p.lower h)
    have hb := Rat.not_le.mp fun h => Rat.not_le.mpr hx (Rat.le_trans p.upper h)
    exact ⟨invAntitone p.upper hx hb, invAntitone p.lower ha hx⟩
  · have hx := Rat.not_le.mp fun h => Rat.not_le.mpr hb (Rat.le_trans h p.upper)
    have ha := Rat.not_le.mp fun h => Rat.not_le.mpr hx (Rat.le_trans h p.lower)
    have pos {v : Rat} (h : v < 0) : 0 < -v := by simpa using Rat.neg_lt_neg h
    have l := invAntitone (Rat.neg_le_neg p.upper) (pos hb) (pos hx)
    have u := invAntitone (Rat.neg_le_neg p.lower) (pos hx) (pos ha)
    rw [invNeg hx, invNeg hb, Rat.neg_le_neg_iff] at l
    rw [invNeg ha, invNeg hx, Rat.neg_le_neg_iff] at u
    exact ⟨l, u⟩

theorem ratio (p : Within x a b) (q : Within y c d) (sign : 0 < c ∨ d < 0) :
    Within (x / y) (min (lowerAt a b d⁻¹) (lowerAt a b c⁻¹))
                   (max (upperAt a b d⁻¹) (upperAt a b c⁻¹)) := by
  rw [Rat.div_def]
  exact mul p (reciprocal q sign)

theorem le (p : Within x a b) (q : Within y c d) (h : b ≤ c) : x ≤ y :=
  Rat.le_trans p.upper (Rat.le_trans h q.lower)

theorem lt (p : Within x a b) (q : Within y c d) (h : b < c) : x < y :=
  Rat.not_le.mp fun hy => Rat.not_le.mpr h (Rat.le_trans q.lower (Rat.le_trans hy p.upper))

theorem ne (p : Within x a b) (q : Within y c d) (h : b < c ∨ d < a) : x ≠ y :=
  h.elim (fun l => Rat.ne_of_lt (lt p q l)) (fun r => (Rat.ne_of_lt (lt q p r)).symm)

-- An interval for each occurrence separately loses correlations. In a
-- one-variable affine expression carry the equation all the way through
-- subtraction of the two sides, then enclose the resulting difference.
structure Affine (t value k b : Rat) : Prop where
  eval : value = t * k + b

namespace Affine
variable {t l u : Rat}

theorem input (v : Rat) : Affine v v 1 0 :=
  ⟨by rw [Rat.mul_one, Rat.add_zero]⟩

theorem literal (v : Rat) : Affine t v 0 v :=
  ⟨by rw [Rat.mul_zero, Rat.zero_add]⟩

theorem cancel (v : Rat) : Affine t (v - v) 0 0 := by
  rw [Rat.sub_self]
  exact literal 0

theorem add (p : Affine t x a b) (q : Affine t y c d) :
    Affine t (x + y) (a + c) (b + d) := by
  constructor
  rw [p.eval, q.eval, Rat.mul_add, Rat.add_assoc, ← Rat.add_assoc b, Rat.add_comm b,
    Rat.add_assoc, Rat.add_assoc]

theorem neg (p : Affine t x a b) : Affine t (-x) (-a) (-b) := by
  constructor
  rw [p.eval, Rat.neg_add, Rat.mul_neg]

theorem sub (p : Affine t x a b) (q : Affine t y c d) :
    Affine t (x - y) (a - c) (b - d) := by
  simp only [Rat.sub_eq_add_neg]
  exact add p (neg q)

theorem scale (p : Affine t x a b) (k : Rat) :
    Affine t (x * k) (a * k) (b * k) := by
  constructor
  rw [p.eval, Rat.add_mul, Rat.mul_assoc]

theorem leftScale (k : Rat) (p : Affine t x a b) :
    Affine t (k * x) (a * k) (b * k) := by
  rw [Rat.mul_comm k x]
  exact scale p k

theorem divide (p : Affine t x a b) (k : Rat) (_ : k ≠ 0) :
    Affine t (x / k) (a * k⁻¹) (b * k⁻¹) := by
  rw [Rat.div_def]
  exact scale p k⁻¹

def minDiff (l u a b c d : Rat) : Rat := lowerAt l u (c - a) + (d - b)

theorem lower (r : Within t l u) (p : Affine t x a b) (q : Affine t y c d) :
    minDiff l u a b c d ≤ y - x := by
  rw [(sub q p).eval]
  exact (ContractBounds.add (ContractBounds.scale r (c - a)) (point (d - b))).lower

theorem le (r : Within t l u) (p : Affine t x a b) (q : Affine t y c d)
    (h : 0 ≤ minDiff l u a b c d) : x ≤ y :=
  (Rat.le_iff_sub_nonneg x y).mpr (Rat.le_trans h (lower r p q))

theorem lt (r : Within t l u) (p : Affine t x a b) (q : Affine t y c d)
    (h : 0 < minDiff l u a b c d) : x < y :=
  (Rat.lt_iff_sub_pos x y).mpr <|
    Rat.not_le.mp fun e => Rat.not_le.mpr h (Rat.le_trans (lower r p q) e)

theorem eq (r : Within t l u) (p : Affine t x a b) (q : Affine t y c d)
    (h : 0 ≤ minDiff l u a b c d ∧ 0 ≤ minDiff l u c d a b) : x = y :=
  Rat.le_antisymm (le r p q h.1) (le r q p h.2)

theorem ne (r : Within t l u) (p : Affine t x a b) (q : Affine t y c d)
    (h : 0 < minDiff l u a b c d ∨ 0 < minDiff l u c d a b) : x ≠ y :=
  h.elim (fun l => Rat.ne_of_lt (lt r p q l)) (fun u => (Rat.ne_of_lt (lt r q p u)).symm)

end Affine

-- Both numbers in the repair report must equal the original operands.
theorem refute {rel : Rat → Rat → Prop} (claim : rel x y)
    (left right : Rat) (hl : x = left) (hr : y = right) (bad : ¬ rel left right) : False := by
  rw [hl, hr] at claim
  exact bad claim

end ContractBounds
