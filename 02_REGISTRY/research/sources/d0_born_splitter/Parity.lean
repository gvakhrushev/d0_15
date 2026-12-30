import Spin
import Digits

/-! An obstruction on *all* finite words of the four-address book
apparatus. Reduce the sum of the four signed real components at each
address modulo twice the real algebraic integers. A common nonzero
component remains at 00, even if a block is interrupted. -/
set_option autoImplicit false
noncomputable section
namespace D0Audit.Splitter.Board.Parity
open Letter
variable {t p x y : ℝ} {a b : Spin} {z : Scene} {u v : Addr → ℝ}

def Same (x y : ℝ) := IsIntegral ℤ ((x-y)/2)

theorem self (x : ℝ) : Same x x := by simp [Same,isIntegral_zero]

theorem Same.chain {w : ℝ} (h : Same x y) (k : Same y w) : Same x w := by
  unfold Same at *
  rw [show (x-w)/2 = (x-y)/2 + (y-w)/2 by ring]
  exact h.add k

theorem Same.combine {x' y' : ℝ} (h : Same x y) (k : Same x' y')
    (ht : IsIntegral ℤ t) (hp : IsIntegral ℤ p) : Same (t*x+p*x') (t*y+p*y') := by
  unfold Same at *
  rw [show (t*x+p*x'-(t*y+p*y'))/2 = t*((x-y)/2) + p*((x'-y')/2) by ring]
  exact (ht.mul h).add (hp.mul k)

def trace (a : Spin) := a.1.re + a.1.im + a.2.re + a.2.im
def whole (a : Spin) := IntegralPair a.1 ∧ IntegralPair a.2

structure Match (z : Scene) (u : Addr → ℝ) : Prop where
  integral : ∀ i, whole (z i)
  congr : ∀ i, Same (trace (z i)) (u i)

theorem respectX (h : whole a) : whole (fromBook 2 a) ∧ Same (trace (fromBook 2 a)) (trace a) := by
  obtain ⟨⟨u,v⟩,w,r⟩ := h
  rw [spinX]
  constructor
  · simp [whole,IntegralPair,u,v,w,r]
  unfold Same
  rw [show (trace (Complex.I*a.1,-Complex.I*a.2)-trace a)/2 = -(a.1.im+a.2.re)
      by simp [trace]; ring]
  exact (v.add w).neg

theorem respectY (h : whole a) : whole (fromBook 4 a) ∧ Same (trace (fromBook 4 a)) (trace a) := by
  obtain ⟨⟨u,v⟩,w,r⟩ := h
  rw [spinY]
  constructor
  · simp [whole,IntegralPair,u,v,w,r]
  unfold Same
  rw [show (trace (-a.2,a.1)-trace a)/2 = -(a.2.re+a.2.im)
      by simp [trace]; ring]
  exact (w.add r).neg

theorem respectI (h : whole a) (k : Addr) :
    whole (useI k a) ∧ Same (trace (useI k a)) (trace a) := by
  unfold useI
  split
  · exact respectX h
  exact ⟨h,self _⟩

theorem Match.spin (h : Match z u) (l : Letter) (n : l ≠ mixArms) (m : l ≠ .record) :
    Match (tick t p l z) u := by
  have step (i : Addr) : whole (tick t p l z i) ∧ Same (trace (tick t p l z i)) (trace (z i)) := by
    have X := respectI (h.integral i) i
    have Y := respectY (h.integral i)
    cases l with
    | mixArms => exact (n rfl).elim
    | record => exact (m rfl).elim
    | localI => exact X
    | commonJ => exact Y
    | first => simp only [tick]; split <;> assumption
    | second => simp only [tick]; split <;> assumption
  exact ⟨fun i => (step i).1, fun i => (step i).2.chain (h.congr i)⟩

def flip (u : Addr → ℝ) := u ∘ Equiv.swap 2 3

theorem Match.write (h : Match z u) : Match (tick t p .record z) (flip u) :=
  ⟨fun i => h.integral (Equiv.swap 2 3 i), fun i => h.congr (Equiv.swap 2 3 i)⟩

def M (t p : ℝ) (u : Addr → ℝ) : Addr → ℝ :=
  ![t*u 0-p*u 2,t*u 1-p*u 3,p*u 0+t*u 2,p*u 1+t*u 3]

def pair (t p : ℝ) (a b : Spin) : Spin :=
  (t*a.1+p*b.1,t*a.2+p*b.2)

theorem pair_integral (ht : IsIntegral ℤ t) (hp : IsIntegral ℤ p) (ha : whole a) (hb : whole b) :
    whole (pair t p a b) := by
  simp [whole,pair,IntegralPair]
  exact ⟨⟨(ht.mul ha.1.1).add (hp.mul hb.1.1), (ht.mul ha.1.2).add (hp.mul hb.1.2)⟩,
    (ht.mul ha.2.1).add (hp.mul hb.2.1), (ht.mul ha.2.2).add (hp.mul hb.2.2)⟩

theorem pair_trace (t p : ℝ) (a b : Spin) : trace (pair t p a b) = t*trace a+p*trace b := by
  simp [trace,pair]
  ring

theorem Match.mix (h : Match z u) (ht : IsIntegral ℤ t) (hp : IsIntegral ℤ p) :
    Match (tick t p mixArms z) (M t p u) := by
  have lower (i j : Addr) : whole (pair t (-p) (z i) (z j)) ∧
      Same (trace (pair t (-p) (z i) (z j))) (t*u i-p*u j) := by
    refine ⟨pair_integral ht hp.neg (h.integral i) (h.integral j),?_⟩
    rw [pair_trace]
    simpa [sub_eq_add_neg] using (h.congr i).combine (h.congr j) ht hp.neg
  have upper (i j : Addr) : whole (pair p t (z i) (z j)) ∧
      Same (trace (pair p t (z i) (z j))) (p*u i+t*u j) := by
    refine ⟨pair_integral hp ht (h.integral i) (h.integral j),?_⟩
    rw [pair_trace]
    exact (h.congr i).combine (h.congr j) hp ht
  have part (k : Addr) : whole (tick t p mixArms z k) ∧
      Same (trace (tick t p mixArms z k)) (M t p u k) := by
    fin_cases k
    · simpa [tick,parallel,pair,M,sub_eq_add_neg] using lower 0 2
    · simpa [tick,parallel,pair,M,sub_eq_add_neg] using lower 1 3
    · exact upper 0 2
    · exact upper 1 3
  exact ⟨fun i => (part i).1,fun i => (part i).2⟩

theorem Match.back (h : Match z (M t p (M t p u))) (hu : ∀ i, IsIntegral ℤ (u i))
    (ht : IsIntegral ℤ t) (hp : IsIntegral ℤ p) (norm : t^2+p^2=1) : Match z u := by
  have lo (i j : Addr) : Same (t*(t*u i-p*u j)-p*(p*u i+t*u j)) (u i) := by
    unfold Same
    rw [show (t*(t*u i-p*u j)-p*(p*u i+t*u j)-u i)/2 = -p*(p*u i+t*u j)
        by linear_combination (u i)/2 * norm]
    exact hp.neg.mul ((hp.mul (hu i)).add (ht.mul (hu j)))
  have hi (i j : Addr) : Same (p*(t*u i-p*u j)+t*(p*u i+t*u j)) (u j) := by
    unfold Same
    rw [show (p*(t*u i-p*u j)+t*(p*u i+t*u j)-u j)/2 = p*(t*u i-p*u j)
        by linear_combination (u j)/2 * norm]
    exact hp.mul ((ht.mul (hu i)).sub (hp.mul (hu j)))
  refine ⟨h.integral, fun i => (h.congr i).chain ?_⟩
  fin_cases i
  · exact lo 0 2
  · exact lo 1 3
  · exact hi 0 2
  · exact hi 1 3

def seed : Addr → ℝ := ![1,0,0,0]
def next (t p : ℝ) := M t p seed
def written (t p : ℝ) := flip (next t p)
def spread (t p : ℝ) := M t p (written t p)

theorem entries (t p : ℝ) : next t p = ![t,0,p,0] ∧ written t p = ![t,0,0,p] := by
  constructor <;> funext i <;> fin_cases i <;>
    simp +decide [next,written,flip,Equiv.swap_apply_def,M,seed]

theorem spread_eq (t p : ℝ) : spread t p = ![t^2,-p^2,p*t,t*p] := by
  rw [spread,(entries t p).2]
  funext i
  fin_cases i <;> simp [M] <;> ring

def Cases (t p : ℝ) (z : Scene) :=
  Match z seed ∨ Match z (next t p) ∨ Match z (written t p) ∨ Match z (spread t p)

theorem initial (t p : ℝ) : Cases t p (slice start) := by
  left
  constructor
  · intro i
    fin_cases i <;> simp [whole,IntegralPair,slice,start,isIntegral_one,isIntegral_zero]
  intro i
  fin_cases i <;> simp [Same,trace,slice,start,seed,isIntegral_zero]

theorem Cases.written_back (h : Cases t p z) : Cases t p (tick t p .record z) := by
  have a : flip seed = seed := by funext i; fin_cases i <;> rfl
  have b : flip (written t p) = next t p := by funext i; fin_cases i <;> rfl
  have c : flip (spread t p) = spread t p := by
    rw [spread_eq]
    funext i
    fin_cases i <;> simp +decide [flip,Equiv.swap_apply_def,mul_comm]
  rcases h with h | h | h | h
  · exact .inl (a ▸ h.write)
  · exact .inr (.inr (.inl h.write))
  · exact .inr (.inl (b ▸ h.write))
  · exact .inr (.inr (.inr (c ▸ h.write)))

theorem Cases.mixed (h : Cases t p z) (ht : IsIntegral ℤ t) (hp : IsIntegral ℤ p)
    (norm : t^2+p^2=1) : Cases t p (tick t p .mixArms z) := by
  have first : ∀ i, IsIntegral ℤ (seed i) := by
    intro i
    fin_cases i <;> simp [seed,isIntegral_one,isIntegral_zero]
  have last : ∀ i, IsIntegral ℤ (written t p i) := by
    rw [(entries t p).2]
    intro i
    fin_cases i <;> simp [ht,hp,isIntegral_zero]
  rcases h with h | h | h | h
  · exact .inr (.inl (h.mix ht hp))
  · exact .inl (Match.back (h.mix ht hp) first ht hp norm)
  · exact .inr (.inr (.inr (h.mix ht hp)))
  · exact .inr (.inr (.inl (Match.back (h.mix ht hp) last ht hp norm)))

theorem Cases.step (h : Cases t p z) (ht : IsIntegral ℤ t) (hp : IsIntegral ℤ p)
    (norm : t^2+p^2=1) (u : Letter) : Cases t p (tick t p u z) := by
  by_cases n : u = .mixArms
  · subst u
    exact h.mixed ht hp norm
  by_cases m : u = .record
  · subst u
    exact h.written_back
  rcases h with h | h | h | h
  · exact .inl (h.spin u n m)
  · exact .inr (.inl (h.spin u n m))
  · exact .inr (.inr (.inl (h.spin u n m)))
  · exact .inr (.inr (.inr (h.spin u n m)))

theorem Cases.word (h : Cases t p z) (ht : IsIntegral ℤ t) (hp : IsIntegral ℤ p)
    (norm : t^2+p^2=1) (l : List Letter) : Cases t p (play t p l z) := by
  induction l generalizing z with
  | nil => exact h
  | cons a l ih => exact ih (h.step ht hp norm a)

theorem Same.unit_nonzero (h : Same x y) {c : ℝ} (hc : IsIntegral ℤ c)
    (unit : c*y = 1) : x ≠ 0 := by
  rintro rfl
  apply not_half
  rw [show (1:ℝ)/2 = -(c*((0-y)/2)) by linear_combination -unit/2]
  exact (hc.mul h).neg

theorem Cases.live (h : Cases t p z) (root : p+p^2=1) (sqT : t^2=p) :
    trace (z 0) ≠ 0 := by
  obtain ⟨ht,hp⟩ := golden_integral root sqT
  have pi := (isIntegral_one : IsIntegral ℤ (1:ℝ)).add hp
  have pt : (1+p)*p = 1 := by linarith
  have ti : t*(1+p)*t = 1 := by rw [mul_right_comm, ← pow_two, sqT]; linarith
  rcases h with h | h | h | h
  · exact (h.congr 0).unit_nonzero isIntegral_one (by simp [seed])
  · rw [(entries t p).1] at h
    exact (h.congr 0).unit_nonzero (ht.mul pi) ti
  · rw [(entries t p).2] at h
    exact (h.congr 0).unit_nonzero (ht.mul pi) ti
  · rw [spread_eq,sqT] at h
    exact (h.congr 0).unit_nonzero pi pt

theorem trace_live (root : p+p^2=1) (sqT : t^2=p) (w : List Letter) :
    trace (play t p w (slice start) 0) ≠ 0 := by
  obtain ⟨ht,hp⟩ := golden_integral root sqT
  exact ((initial t p).word ht hp (by rw [sqT,root]) w).live root sqT

/-- This includes endpoints with spin outside the original two-real slice. -/
theorem spin_live (root : p+p^2=1) (sqT : t^2=p) (w : List Letter) :
    play t p w (slice start) 0 ≠ (0,0) := by
  intro off
  exact trace_live root sqT w (by rw [off]; simp [trace])

theorem never_dark (root : p+p^2=1) (sqT : t^2=p) {w : List Letter} {v : Vector}
    (history : play t p w (slice start) = slice v) : 0 < sq (v 0) := by
  have nz : v 0 ≠ 0 := fun off => spin_live root sqT w (by rw [history]; simp [slice,off])
  exact sq_pos_of_ne_zero (norm_ne_zero_iff.mpr nz)

end D0Audit.Splitter.Board.Parity
