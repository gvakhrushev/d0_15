import Fine
import Mathlib.Data.ZMod.Basic
import Mathlib.NumberTheory.Real.Irrational
import Mathlib.Tactic.LinearCombination

/-!
No appeal to equidistribution. Show directly that the scene clock
cannot be a rational multiple of the address clock.
-/
noncomputable section
namespace D0.Far
open D0.Stationary

theorem no_fraction (a b : ℤ) (rel : a^3 = 359*a*b^2+2574*b^3) : b = 0 := by
  induction b using WellFounded.induction (measure (fun z : ℤ => z.natAbs)).wf generalizing a with
  | h b ih =>
    by_contra hb
    have test : ∀ x y : ZMod 5, x^3 = 359*x*y^2+2574*y^3 → x = 0 ∧ y = 0 := by decide
    have red := congrArg (fun z : ℤ => (z : ZMod 5)) rel
    push_cast at red
    obtain ⟨u,v⟩ := test a b red
    obtain ⟨x,hx⟩ := (ZMod.intCast_zmod_eq_zero_iff_dvd a 5).mp u
    obtain ⟨y,hy⟩ := (ZMod.intCast_zmod_eq_zero_iff_dvd b 5).mp v
    norm_num at hx hy
    have small : y.natAbs < b.natAbs := by
      have pos : y ≠ 0 := by intro e; subst y; simp [hy] at hb
      rw [hy,Int.natAbs_mul]
      norm_num
      omega
    have eq : x^3 = 359*x*y^2+2574*y^3 := by
      rw [hx,hy] at rel
      linarith
    exact hb (by rw [hy,ih y small x eq,mul_zero])

variable {p r k : ℝ} (h : Scale p r k)

include h in
theorem linear (a b : ℤ) (e : a = (b:ℝ)*r) : b = 0 ∧ a = 0 := by
  have eq : (a:ℝ)^3 = 359*a*b^2+2574*b^3 := by
    rw [e,mul_pow,h.root]
    ring
  have small := no_fraction a b (by exact_mod_cast eq)
  rw [small,Int.cast_zero,zero_mul] at e
  exact ⟨small,by exact_mod_cast e⟩

include h in
theorem constant (a b c : ℤ) (e : (a:ℝ)*r^2+b*r+c=0) : c=0 := by
  have lin : ((2574*a^2-b*c:ℤ):ℝ) = ((b^2-a*c-359*a^2:ℤ):ℝ)*r := by
    push_cast
    linear_combination -(a:ℝ)^2 * h.root + ((a:ℝ)*r-b)*e
  obtain ⟨eq,zero⟩ := linear h _ _ lin
  have root' : b^3 = 359*b*a^2+2574*a^3 := by
    linear_combination b*eq - a*zero
  have ha := no_fraction b a root'
  rw [ha,Int.cast_zero,zero_mul,zero_add] at e
  have ee : ((-c:ℤ):ℝ) = (b:ℝ)*r := by push_cast; linarith
  have := (linear h _ _ ee).2
  omega

include h in
theorem power (n : ℕ) : ∃ a b c : ℤ, r^(n+1) = a*r^2+b*r+2*c := by
  induction n with
  | zero => exact ⟨0,1,0,by simp⟩
  | succ n ih =>
    obtain ⟨a,b,c,e⟩ := ih
    refine ⟨b,359*a+2*c,1287*a,?_⟩
    push_cast
    rw [pow_succ r (n+1),e]
    linear_combination (a:ℝ)*h.root

include h in
theorem companions (a : ℕ) : ∃ b : ℤ, p^a + (1-p)^a = (b:ℝ) := by
  induction a using Nat.twoStepInduction with
  | zero => exact ⟨2, by norm_num⟩
  | one => exact ⟨1, by simp⟩
  | more n a b =>
    obtain ⟨x,hx⟩ := a
    obtain ⟨y,hy⟩ := b
    refine ⟨x+y,?_⟩
    rw [Int.cast_add,← hx,← hy,pow_add,pow_add (1-p),pow_succ p n,pow_succ (1-p) n]
    linear_combination (p^n+(1-p)^n)*h.golden

include h in
theorem distinct (u v : ℕ) (hv : v ≠ 0) : p^u ≠ r^v := by
  intro same
  have unit : ∃ z : ℤ, (-1:ℝ)^u = (2*z+1:ℤ) := by
    clear same
    induction u with
    | zero => exact ⟨0,by simp⟩
    | succ u ih =>
      obtain ⟨z,e⟩ := ih
      refine ⟨-z-1,?_⟩
      rw [pow_succ,e]
      push_cast
      ring
  obtain ⟨z,hz⟩ := unit
  obtain ⟨t,e⟩ := companions h u
  have eq : r^v*((t:ℝ)-r^v)=2*z+1 := by
    rw [← same,← e,add_sub_cancel_left,← mul_pow,show p*(1-p)=-1 by linarith [h.golden]]
    simpa using hz
  obtain ⟨j,rfl⟩ := Nat.exists_eq_succ_of_ne_zero hv
  rw [Nat.succ_eq_add_one] at eq
  obtain ⟨a,b,c,w⟩ := power h j
  obtain ⟨d,f,g,v⟩ := power h (j+1+j)
  rw [show j+1+j+1=(j+1)*2 by omega,pow_mul] at v
  have zero : ((t*a-d:ℤ):ℝ)*r^2+((t*b-f:ℤ):ℝ)*r+((2*(t*c-g-z)-1:ℤ):ℝ)=0 := by
    push_cast
    linear_combination eq - (t:ℝ)*w + v
  have := constant h _ _ _ zero
  omega

include h in
theorem irrational : Irrational k := by
  rintro ⟨q,same⟩
  have positive : (0:ℝ) < q := same.symm ▸ (show 0 < k by linarith [(bounds h).1])
  have pn : 0 ≤ q.num := Rat.num_nonneg.mpr (by exact_mod_cast positive.le)
  have plus : k*(q.den:ℝ) = q.num.toNat := by
    rw [← same,Rat.cast_def,div_mul_cancel₀ _ (by exact_mod_cast q.den_ne_zero)]
    exact_mod_cast (Int.toNat_of_nonneg pn).symm
  exact distinct h _ _ q.den_ne_zero (by
    rw [← Real.rpow_natCast,← plus,Real.rpow_mul (by linarith [h.lo] : 0 ≤ p),h.rate,
      Real.rpow_natCast])

#print axioms no_fraction
#print axioms constant
#print axioms distinct
#print axioms irrational
end D0.Far
