import D0Cross

/-!
The scalar that reaches the transverse row of the inverse coframe is
actually rounded on the threshold grid. All computations below keep its sign.
-/
namespace D0.Response
noncomputable section

def roundAt (T x : ℝ) : ℝ := (⌊T*x+1/2⌋ : ℤ) / T

theorem nearby_integer (T u v : ℝ) (p : 0 < T) (exact : ∃ j : ℤ, T*v = j)
    (near : |T*(u-v)| < 1/2) : roundAt T u = v := by
  obtain ⟨j,eq⟩ := exact
  have lo := (abs_lt.mp near).1
  have hi := (abs_lt.mp near).2
  have f : ⌊T*u+1/2⌋ = j := Int.floor_eq_iff.mpr ⟨by linarith,by linarith⟩
  unfold roundAt
  rw [f,← eq,mul_div_cancel_left₀ _ p.ne']

/-- w is a transverse component of the actual loop, c an entry of row v,
B one of the two entries of row u. The same proof works for both delta. -/
theorem rounded_plane (T s delta c B w : ℝ)
    (p : 0 < T) (mult : T*delta^2 = s)
    (digit : |B| = 1) (entry : |c| ≤ 1)
    (small : |delta*c| ≤ 1/2) (loop : s*|w| ≤ 1/8)
    (grid : ∃ j : ℤ, T*(-delta*B*w) = j) :
    delta*B*w - (1+delta*c)*roundAt T (-delta*B*w/(1+delta*c)) =
      (2+delta*c)*delta*B*w := by
  have den : 1/2 ≤ 1+delta*c := by linarith [(abs_le.mp small).1]
  have pos : 0 < 1+delta*c := by linarith
  have ps : 0 ≤ s := mult ▸ mul_nonneg p.le (sq_nonneg delta)
  have near : |T*((-delta*B*w)/(1+delta*c) - -delta*B*w)| < 1/2 := by
    have compute : T*((-delta*B*w)/(1+delta*c) - -delta*B*w) =
        s*B*w*c/(1+delta*c) := by
      rw [← mult]
      field_simp
      ring
    rw [compute,abs_div,abs_of_pos pos,abs_mul,abs_mul,abs_mul,abs_of_nonneg ps,digit,
      mul_one,div_lt_iff₀ pos]
    have bound := mul_le_mul_of_nonneg_left entry (mul_nonneg ps (abs_nonneg w))
    linarith
  rw [nearby_integer _ _ _ p grid near]
  ring

/-- Centre formula. Taking an average before checking the two versions
would remove the measured correction. -/
theorem oriented_pair (z c M : ℝ) (signal : 0 < z) (entry : 0 < c) (step : c < M) :
    let left := z*(1-c/(2*M))
    let right := z*(1+c/(2*M))
    0 < left ∧ left < z ∧ z < right ∧ right-left = z*c/M := by
  have p := entry.trans step
  have u : 0 < c/(2*M) := by positivity
  have v : c/(2*M) < 1 := (div_lt_iff₀ (by positivity : 0 < 2*M)).mpr (by linarith)
  dsimp only
  refine ⟨mul_pos signal (by linarith),?_,?_,?_⟩
  · nlinarith
  · nlinarith
  · field_simp
    ring

end
end D0.Response
