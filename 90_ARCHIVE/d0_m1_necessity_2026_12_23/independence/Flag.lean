import Decoder

/-! Two independent copies with the same endpoint relation, compared
with two copies without a shared endpoint relation. A refusal can be
one of the two values. No prespecified choice of their names. -/
namespace D0.Independent
open Filter Topology
open scoped Classical BigOperators
noncomputable section

structure Flag where
  b : ℝ
  c : ℝ
  bounded : |b| + |c| ≤ 1

namespace Flag
variable (u v : Flag)

theorem bias : |u.b| ≤ 1 := le_of_add_le_of_nonneg_left u.bounded (abs_nonneg _)
theorem power : |u.c| ≤ 1 := le_of_add_le_of_nonneg_right u.bounded (abs_nonneg _)

def fresh := (1-u.b*v.b)/2
def again := (1-u.b*v.b-u.c*v.c)/2
def error := (1-u.c*v.c)/2

theorem independent : u.again v = u.fresh v - u.c*v.c/2 := by unfold again fresh; ring

theorem floor : 1 - |u.b| ≤ 2*u.fresh v := by
  have h : u.b*v.b ≤ |u.b| := (le_abs_self _).trans
    ((abs_mul _ _).trans_le (mul_le_of_le_one_right (abs_nonneg _) v.bias))
  unfold fresh
  linarith

theorem loss : u.fresh v * (1-|v.c|) ≤ u.again v := by
  have c : |u.c| ≤ 2*u.fresh v := by linarith [u.bounded,u.floor v]
  have w := (le_abs_self (u.c*v.c)).trans
    ((abs_mul _ _).trans_le (mul_le_mul_of_nonneg_right c (abs_nonneg _)))
  rw [u.independent]
  linarith

theorem cost : (1-|u.b|)*(1-|v.c|) ≤ 2*u.again v := by
  have h := mul_le_mul_of_nonneg_right (u.floor v) (sub_nonneg.mpr v.power)
  linarith only [h,u.loss v]

theorem nonneg : 0 ≤ u.again v := by
  linarith only [u.cost v,mul_nonneg (sub_nonneg.mpr u.bias) (sub_nonneg.mpr v.power)]

theorem between : 1 - |v.c| ≤ 2*u.error v := by
  have h : u.c*v.c ≤ |v.c| := (le_abs_self _).trans
    ((abs_mul _ _).trans_le (mul_le_of_le_one_left (abs_nonneg _) u.power))
  unfold error
  linarith

theorem err_nonneg : 0 ≤ u.error v := by
  linarith [u.between v,v.power]

theorem drift : |u.b-v.b| ≤ 2*u.again v := by
  have k := (le_abs_self (u.c*v.c)).trans
    ((abs_mul _ _).trans_le (mul_le_mul (show |u.c| ≤ 1 - |u.b| by linarith [u.bounded])
      (show |v.c| ≤ 1 - |v.b| by linarith [v.bounded]) (abs_nonneg _) (sub_nonneg.mpr u.bias)))
  have small : u.c*v.c ≤ (1-u.b)*(1+v.b) := by
    refine k.trans (mul_le_mul (sub_le_sub_left (le_abs_self _) _) ?_
      (sub_nonneg.mpr v.bias) (by linarith [le_abs_self u.b,u.bias]))
    linarith [neg_le_abs v.b]
  have other : u.c*v.c ≤ (1+u.b)*(1-v.b) := by
    refine k.trans (mul_le_mul ?_ (sub_le_sub_left (le_abs_self _) _)
      (sub_nonneg.mpr v.bias) (by linarith [neg_le_abs u.b,u.bias]))
    linarith [neg_le_abs u.b]
  unfold again
  exact abs_le.mpr ⟨by linarith,by linarith⟩

end Flag

namespace Layout
variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x}
  (b : Layout v) (p : v.Plan) (y : b.Listener)

def biasAt (r : b.Draw) := 𝔼 a : b.Start, y.f r (b.served p r a)
def bias := 𝔼 r : b.Draw, b.biasAt p y r

theorem bounded_at (r : b.Draw) :
    |b.biasAt p y r| + |b.signalAt p y r| ≤ 1 := by
  obtain ⟨j⟩ := b.settings
  have mean : (𝔼 a : b.Start, Marks.sign a) = 0 := by
    simpa using Marks.cancel j (fun _ => 1) (fun _ => rfl)
  let f := fun a : b.Start => y.f r (b.served p r a)
  have one (a : b.Start) : |f a| ≤ 1 := y.bounded _ _
  have h (a : b.Start) :
      |f a + Marks.sign a * f a| ≤ 1 + Marks.sign a ∧
      |f a - Marks.sign a * f a| ≤ 1 - Marks.sign a := by
    obtain ⟨small,top⟩ := abs_le.mp (one a)
    have eq := Marks.unit a
    rcases le_total 0 (Marks.sign a) with w|w
    · rw [abs_of_nonneg w] at eq
      rw [eq]
      constructor <;> rw [abs_le] <;> constructor <;> linarith
    rw [abs_of_nonpos w] at eq
    have e : Marks.sign a = -1 := by linarith
    rw [e]
    constructor <;> rw [abs_le] <;> constructor <;> linarith
  have aux (g w : b.Start → ℝ) (e : ∀ a, |g a| ≤ w a) :
      |𝔼 a, g a| ≤ 𝔼 a, w a := by
    rw [abs_le,← Finset.expect_neg_distrib]
    exact ⟨Finset.expect_le_expect fun i _ => (abs_le.mp (e i)).1,
      Finset.expect_le_expect fun i _ => (abs_le.mp (e i)).2⟩
  have sum := aux _ _ (fun a => (h a).1)
  have sub := aux _ _ (fun a => (h a).2)
  rw [Finset.expect_add_distrib,Finset.expect_add_distrib,Fintype.expect_const,
    mean,add_zero,abs_le] at sum
  rw [Finset.expect_sub_distrib,Finset.expect_sub_distrib,Fintype.expect_const,
    mean,sub_zero,abs_le] at sub
  change |𝔼 a, f a| + |𝔼 a, Marks.sign a * f a| ≤ 1
  rw [abs_eq_max_neg,abs_eq_max_neg,← max_add_add_right,max_le_iff,
    ← max_add_add_left,← max_add_add_left,max_le_iff,max_le_iff]
  exact ⟨⟨sum.2,by linarith⟩,⟨by linarith,by linarith⟩⟩

def flag : Flag where
  b := b.bias p y
  c := b.coefficient p y
  bounded := by
    letI := b.takes
    have w (g : b.Draw → ℝ) : |𝔼 r, g r| ≤ 𝔼 r, |g r| := by
      rw [abs_le,← Finset.expect_neg_distrib]
      exact ⟨Finset.expect_le_expect fun i _ => neg_abs_le _,
        Finset.expect_le_expect fun i _ => le_abs_self _⟩
    refine (add_le_add (w (b.biasAt p y)) (w (b.signalAt p y))).trans ?_
    rw [← Finset.expect_add_distrib]
    exact Finset.expect_le Finset.univ_nonempty fun r _ => b.bounded_at p y r

end Layout
end
end D0.Independent
