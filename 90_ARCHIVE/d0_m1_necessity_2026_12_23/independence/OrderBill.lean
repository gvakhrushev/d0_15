import DirectFee

/-! Full ordinary (unaveraged) determinant contrast. The sum over
the code group is eliminated in a proof, never added to the clock. -/
namespace D0.Independent.Join
open D0.Independent.CommonCode D0.Independent.Fold D0.Independent.Charge
noncomputable section
open scoped Classical
variable {I D R S : Type} [Fintype I] [DecidableEq I] {L : Law (PairName I)}

def incoming (p q v : Equiv.Perm (Word I)) : Equiv.Perm (PairName I) :=
  Equiv.prodCongr (p.trans (v.trans q.symm)) v

/-- Both complete lists are active at the open boundary. One
crossing there suffices even for nonconstant costs of preparation. -/
structure OpenTest (s t : Step L) (p q v : Equiv.Perm (Word I)) : Prop where
  earlier : s.earlier.tested L t.earlier
  later : s.later.tested L t.later
  source : s.enter.Link t.enter (incoming p q v)
  target : s.leave.Link t.leave (together v)

theorem crossed {s t : Step L} {p q v : Equiv.Perm (Word I)}
    (o : OpenTest s t p q v) (j : ℝ → ℝ) : s.opening p j = t.opening q j := by
  refine Fintype.sum_equiv (p.trans (v.trans q.symm)) _ _ fun a => ?_
  refine Fintype.sum_equiv v _ _ fun b => ?_
  have i : t.enter.head (q.symm (v (p a)),v b) = s.enter.head (a,b) :=
    Cut.agrees o.source (a,b)
  have f : t.leave.head (v (p a),v b) = s.leave.head (p a,b) :=
    Cut.agrees o.target (p a,b)
  simp only [Equiv.trans_apply,Equiv.apply_symm_apply,v.injective.eq_iff,
    Step.raw,Step.base,i,f,Reference.neighboring o.earlier o.later]

variable [Fintype R]

def price (s : R → Step L) (j : ℝ → ℝ) := ∑ r, (s r).fixedFee j

def values (s : R → Step L) (j : ℝ → ℝ) := fun r => (s r).fee j

def inside (p : Equiv.Perm (Word I)) (dir : R → Bool) (s : R → Step L) (j : ℝ → ℝ) :=
  once p dir (values s j) 1

theorem ordinary (s : R → Step L) (h : ∀ r, (s r).Uniform)
    (p : Equiv.Perm (Word I)) (dir : R → Bool) (j : ℝ → ℝ)
    (g : Equiv.Perm (Word I)) (hg : g ∈ wires I) :
    once p dir (values s j) g = inside p dir s j := by
  unfold inside once values
  refine Finset.sum_congr rfl fun r _ => Finset.sum_congr rfl fun b _ => ?_
  simp only [g.injective.eq_iff,Equiv.Perm.one_apply,(s r).ordinary (h r) j g hg]

theorem relocated (s t : R → Step L) (p v : Equiv.Perm (Word I)) (dir : R → Bool)
    (h : ∀ r, (s r).Matched (t r) v) (j : ℝ → ℝ) :
    inside p dir t j = inside (placed v.symm p) dir s j := by
  unfold inside
  rw [← on_wire p v.symm]
  unfold once values
  refine Finset.sum_congr rfl fun r _ => Finset.sum_congr rfl fun b _ => ?_
  have e (x y : Word I) : (t r).fee j x y = (s r).fee j (v.symm x) (v.symm y) := by
    simpa only [Equiv.apply_symm_apply] using
      (s r).move_fee (t r) (h r) j (v.symm x) (v.symm y)
  simp only [one_mul,Equiv.Perm.one_apply,v.symm.injective.eq_iff,e]

variable [Nonempty I] [Fintype D]

theorem paid (s : R → Step L) (h : ∀ r, (s r).Uniform) (c : Setup I D)
    {p q : Equiv.Perm (Word I)} (u : c.Circuit p) (w : c.Circuit q)
    (dir : R → Bool) (j : ℝ → ℝ) :
    inside q dir s j - inside p dir s j =
      -price s j * ((Setup.fixed q).card - ((Setup.fixed p).card:ℝ)) := by
  have z := identity c u w dir (values s j)
  have e (g : wires I) : difference p q dir (values s j) g.val =
      inside q dir s j - inside p dir s j := by
    rw [difference,ordinary s h q dir j g.val g.property,ordinary s h p dir j g.val g.property]
  have a : total (values s j) = Fintype.card (wires I) * price s j := by
    simp only [total,values,price,Finset.mul_sum]
    exact Finset.sum_congr rfl fun r _ => (s r).sum_rate (h r) j
  simp only [e,a,Finset.sum_const,Finset.card_univ,nsmul_eq_mul] at z
  apply mul_left_cancel₀ (show (Fintype.card (wires I):ℝ) ≠ 0 from by positivity)
  rw [z]
  ring

variable [Fintype S]

def due (p : Equiv.Perm (Word I)) (start : S → Bool) (dir : R → Bool)
    (a : S → Step L) (s : R → Step L) (j : ℝ → ℝ) :=
  (∑ i, (a i).opening (edge p (start i)) j) + inside p dir s j

theorem net (c : Setup I D) {p q v : Equiv.Perm (Word I)}
    (u : c.Circuit p) (w : c.Circuit (placed v.symm q))
    (start : S → Bool) (dir : R → Bool)
    (a b : S → Step L) (s t : R → Step L)
    (first : ∀ i, OpenTest (a i) (b i) (edge p (start i)) (edge q (start i)) v)
    (here : ∀ r, (s r).Uniform) (there : ∀ r, (s r).Matched (t r) v)
    (j : ℝ → ℝ) :
    due q start dir b t j - due p start dir a s j =
      -price s j * ((Setup.fixed q).card - ((Setup.fixed p).card:ℝ)) := by
  have f (i : S) := crossed (first i) j
  unfold due
  simp only [f,add_sub_add_left_eq_sub]
  rw [relocated s t q v dir there j,paid s here c u w,number]

end
end D0.Independent.Join
