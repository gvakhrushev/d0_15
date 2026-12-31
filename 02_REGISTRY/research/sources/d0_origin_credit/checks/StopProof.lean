import StopTable

/-!
The two integer searches cannot both run forever. If no finite price
refutes the proposed cap, the strict limit produces a finite block
certifying all large indices, and the finite prefix suffices.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far Filter
open scoped Classical Topology

variable {p r k x y : ℝ} {s t : Zone} {l j n b : ℕ}

open D0.Shared

variable (h : Scale p r k)
include h

theorem initial_ratio (s t : Zone) (l : ℕ) :
    Tendsto (fun n => ((entries (l+n) s:ℝ) / entries n t)^2)
      atTop (𝓝 ((factor r s t l)^2)) := by
  have rp : 0 < r := by linarith [h.left]
  have shifted := (ratio h s).comp (tendsto_add_atTop_nat l)
  have main := ((shifted.const_mul (r^l)).div (ratio h t) (amp_pos h t).ne').pow 2
  apply main.congr
  intro n
  simp only [Pi.div_apply,Function.comp_apply,D0.Far.mass,add_comm n l,pow_add]
  have pos : (0:ℝ) < entries n t := by exact_mod_cast D0.ScenePrice.nonempty n t
  field_simp

theorem leaf_ratio (j : ℕ) :
    Tendsto (fun q => (Nat.fib (q+3+j):ℝ) / Nat.fib (q+3))
      atTop (𝓝 (p^j)) := by
  have pp : 0 < p := by linarith [h.lo]
  have den : 0 < 2*p-1 := by linarith [h.lo]
  have m := (fib_ratio h).comp (tendsto_add_atTop_nat 3)
  have hi := ((fib_ratio h).comp ((tendsto_add_atTop_nat j).comp (tendsto_add_atTop_nat 3)))
  have pos : 0 < 1/(2*p-1) := by positivity
  have both := (hi.div m pos.ne').mul_const (p^j)
  rw [div_self pos.ne',one_mul] at both
  apply both.congr
  intro n
  simp only [Pi.div_apply,Function.comp_apply,pow_add]
  have fi : (0:ℝ) < Nat.fib (n+3) := by exact_mod_cast Nat.fib_pos.mpr (by omega : 0 < n+3)
  field_simp

theorem eventual_block (ok : capped s t l j) (pos : 0 < l) :
    ∃ b, ∀ n ≥ b, ∀ q ≥ b, crossCheck s t l j n q := by
  obtain ⟨u,lo,hi⟩ := exists_between (factor_strict h ok pos)
  obtain ⟨a,before⟩ := eventually_atTop.mp
    ((initial_ratio h s t l).eventually (gt_mem_nhds lo))
  obtain ⟨b,after⟩ := eventually_atTop.mp ((leaf_ratio h j).eventually (lt_mem_nhds hi))
  refine ⟨max a b,fun n hn q hq => ?_⟩
  have cross := (before n ((le_max_left _ _).trans hn)).trans (after q ((le_max_right _ _).trans hq))
  have en : (0:ℝ) < entries n t := by exact_mod_cast D0.ScenePrice.nonempty n t
  have fib : (0:ℝ) < Nat.fib (q+3) := by exact_mod_cast Nat.fib_pos.mpr (by omega : 0 < q+3)
  rw [div_pow,div_lt_div_iff₀ (by positivity) fib,mul_comm _ ((entries n t:ℝ)^2)] at cross
  unfold crossCheck
  exact_mod_cast cross.le

omit h

theorem decidable_bound (s t : Zone) (l j : ℕ) (pos : 0 < l) :
    capped s t l j ↔ ∃ b, upperReceipt s t l j b := by
  refine ⟨fun ok => ?_,fun ⟨_,yes⟩ => upper_safe yes⟩
  obtain ⟨p,r,h⟩ := D0.Stationary.roots
  obtain ⟨b,room⟩ := eventual_block h ok pos
  exact ⟨b,fun n _ => ok n,fun i _ q _ => room _ (Nat.le_add_right b i) _ (Nat.le_add_right b q)⟩

theorem halts (s t : Zone) (l j : ℕ) (pos : 0 < l) :
    ∃ n, upperReceipt s t l j n ∨ j + joint t n < joint s (l+n) := by
  by_cases ok : capped s t l j
  · obtain ⟨n,yes⟩ := (decidable_bound s t l j pos).mp ok
    exact ⟨n,Or.inl yes⟩
  unfold capped at ok
  push Not at ok
  obtain ⟨n,late⟩ := ok
  exact ⟨n,Or.inr late⟩

#print axioms D0.Origin.Path.initial_ratio
#print axioms D0.Origin.Path.leaf_ratio
#print axioms D0.Origin.Path.eventual_block
#print axioms D0.Origin.Path.decidable_bound
#print axioms D0.Origin.Path.halts
end D0.Origin.Path
