import Register

/-! A fixed blind test. Three freshly prepared batches: unchanged,
continued, then either one privately selected. The observer only sees
the counts on one address. No fitted threshold, message prior or
knowledge of the rival law enters the decoder. -/
set_option autoImplicit false
noncomputable section
namespace D0Audit.Splitter.Blind

/-- Exact finite expectation under independent Bernoulli repetitions.
The recursion conditions on a fresh binary observation. -/
def count (p : ℝ) : ℕ → (ℕ → ℝ) → ℝ
  | 0, f => f 0
  | n+1, f => (1-p)*count p n f + p*count p n (fun i => f (i+1))

variable {p q : ℝ}

theorem constant (p : ℝ) (n : ℕ) (c : ℝ) : count p n (fun _ => c) = c := by
  induction n with
  | zero => rfl
  | succ n ih => rw [count,ih]; ring

theorem add (p : ℝ) (n : ℕ) (f g : ℕ → ℝ) :
    count p n (fun i => f i + g i) = count p n f + count p n g := by
  induction n generalizing f g with
  | zero => rfl
  | succ n ih =>
    rw [count,count,count,ih,ih (fun i => f (i+1)) (fun i => g (i+1))]
    ring

theorem compare (hp : p ∈ Set.Icc (0:ℝ) 1) (n : ℕ) (f : ℕ → ℝ) (k a c : ℝ)
    (pointwise : ∀ i, k*f i ≤ 6*((i:ℝ)-a)^2+c) :
    k*count p n f ≤ 6*(n*p*(1-p)+(n*p-a)^2)+c := by
  induction n generalizing f a with
  | zero => simpa [count] using pointwise 0
  | succ n ih =>
    have lo := ih f a pointwise
    have hi := ih (fun i => f (i+1)) (a-1) (by
      intro i
      have h := pointwise (i+1)
      push_cast at h
      convert h using 1
      ring)
    rw [count]
    push_cast
    have pos := sub_nonneg.mpr hp.2
    have posp := hp.1
    linear_combination (1-p)*lo + p*hi

/-- Ties go to the first reference. -/
def decode (a b c : ℕ) : Bool :=
  decide (|(c:ℝ)-b| < |(c:ℝ)-a|)

def mistake (secret : Bool) (a b c : ℕ) : ℝ :=
  if decode a b c = secret then 0 else 1

def actual (p q : ℝ) (secret : Bool) := if secret then q else p

def risk (p q : ℝ) (n : ℕ) (secret : Bool) :=
  count p n (fun a => count q n (fun b =>
    count (actual p q secret) n (mistake secret a b)))

theorem separated {A B a b c : ℝ} (miss : |c-b| ≤ |c-a|) :
    (A-B)^2 ≤ 6*(a-A)^2 + 6*(b-B)^2 + 6*(c-A)^2 := by
  have gap : |A-B| ≤ |a-A| + |b-B| + 2*|c-A| := by
    have h1 := abs_sub_le A c B
    have h2 := abs_sub_le c b B
    have h3 := abs_sub_le c A a
    rw [abs_sub_comm A a] at h3
    rw [abs_sub_comm A c] at h1
    linarith
  apply le_trans (b := (|a-A| + |b-B| + 2*|c-A|)^2)
  · rw [← sq_abs (A-B)]
    exact pow_le_pow_left₀ (abs_nonneg _) gap 2
  have bound (x y z : ℝ) : (x+y+2*z)^2 ≤ 6*x^2+6*y^2+6*z^2 := by
    linear_combination sq_nonneg (x-y) + sq_nonneg (2*x-z) + sq_nonneg (2*y-z)
  simpa only [sq_abs] using bound |a-A| |b-B| |c-A|

theorem point (p q : ℝ) (secret : Bool) (n a b c : ℕ) :
    (n*p-n*q)^2 * mistake secret a b c ≤
      6*((c:ℝ)-n*actual p q secret)^2 + (6*((b:ℝ)-n*q)^2 + 6*((a:ℝ)-n*p)^2) := by
  have ok : 0 ≤ 6*((c:ℝ)-n*actual p q secret)^2 +
      (6*((b:ℝ)-n*q)^2 + 6*((a:ℝ)-n*p)^2) := by positivity
  unfold mistake
  split
  · rwa [mul_zero]
  rename_i bad
  rw [mul_one]
  cases secret
  · simp [decode] at bad
    change _ ≤ 6*((c:ℝ)-n*p)^2 + _
    linarith [separated (A := n*p) (B := n*q) bad.le]
  simp [decode] at bad
  change _ ≤ 6*((c:ℝ)-n*q)^2 + _
  linarith [separated (A := n*q) (B := n*p) bad]

theorem risk_bound (hp : p ∈ Set.Icc (0:ℝ) 1) (hq : q ∈ Set.Icc (0:ℝ) 1)
    (n : ℕ) (secret : Bool) :
    (n*(p-q))^2 * risk p q n secret ≤ 9*n/2 := by
  let r := actual p q secret
  have hr : r ∈ Set.Icc (0:ℝ) 1 := by unfold r actual; split <;> assumption
  let k := (n*p-n*q)^2
  let third (a b : ℕ) := count r n (mistake secret a b)
  have c (a b : ℕ) : k*third a b ≤ 6*((b:ℝ)-n*q)^2 +
      (6*(n*r*(1-r)) + 6*((a:ℝ)-n*p)^2) := by
    have h := compare hr n (mistake secret a b) k (n*r)
      (6*((b:ℝ)-n*q)^2 + 6*((a:ℝ)-n*p)^2) (point p q secret n a b)
    unfold third
    linarith
  have b (a : ℕ) : k*count q n (third a) ≤ 6*((a:ℝ)-n*p)^2 +
      (6*(n*r*(1-r)) + 6*(n*q*(1-q))) := by
    have h := compare hq n (third a) k (n*q)
      (6*(n*r*(1-r)) + 6*((a:ℝ)-n*p)^2) (c a)
    linarith
  have all := compare hp n (fun a => count q n (third a)) k (n*p)
    (6*(n*r*(1-r)) + 6*(n*q*(1-q))) b
  rw [mul_sub]
  change k*count p n (fun a => count q n (third a)) ≤ _
  have var (x : ℝ) : (n:ℝ)*x*(1-x) ≤ n/4 := by
    linear_combination (n:ℝ)/4 * sq_nonneg (2*x-1)
  linarith [var p,var q,var r]

theorem common (p : ℝ) (n : ℕ) :
    risk p p n false + risk p p n true = 1 := by
  have err (i j k : ℕ) : mistake false i j k + mistake true i j k = 1 := by
    unfold mistake
    cases decode i j k <;> simp
  simp only [risk,actual,if_true,Bool.false_eq_true,if_false]
  rw [← add]
  simp only [← add,err,constant]

/-- The same finite comparison must work for either hidden choice. -/
def Reliable (p q : ℝ) := ∀ ε : ℝ, 0 < ε → ∃ N : ℕ,
    ∀ n ≥ N, ∀ secret : Bool, risk p q n secret < ε

theorem reliable_iff (hp : p ∈ Set.Icc (0:ℝ) 1) (hq : q ∈ Set.Icc (0:ℝ) 1) :
    Reliable p q ↔ p ≠ q := by
  constructor
  · rintro yes rfl
    obtain ⟨n,h⟩ := yes (1/2) (by norm_num)
    linarith [h n le_rfl true,h n le_rfl false,common p n]
  intro diff ε pos
  have gap := sq_pos_of_ne_zero (sub_ne_zero.mpr diff)
  obtain ⟨N,hN⟩ := exists_nat_gt (9 / (2*(p-q)^2*ε))
  refine ⟨N,fun n large secret => ?_⟩
  have fine := lt_of_lt_of_le hN (Nat.cast_le.mpr large : (N:ℝ) ≤ n)
  have hn := lt_trans (by positivity : (0:ℝ) < 9 / (2*(p-q)^2*ε)) fine
  have big := (div_lt_iff₀ (by positivity)).mp fine
  have scale : 0 < (n*(p-q))^2 := sq_pos_of_ne_zero
    (mul_ne_zero hn.ne' (sub_ne_zero.mpr diff))
  apply lt_of_mul_lt_mul_left _ scale.le
  apply lt_of_le_of_lt (risk_bound hp hq n secret)
  linear_combination (n:ℝ)/2 * big

end D0Audit.Splitter.Blind

namespace D0Audit.Splitter.Board.Bench
open MeasureTheory
variable {Ω H : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
    {D : Device Addr H} {t p : ℝ} (A : Bench D t p) {s : H}

/-- A private choice between stopping and continuing, tested solely by
the repeated binary answer at k. The declared signal there is identical. -/
def Channel : Prop := ∃ (h : H) (i j : Addr) (imag : Bool) (k : Addr),
  high i ≠ high j ∧ needed i j imag ∧ k ≠ i ∧ k ≠ j ∧
  ((program i j imag).flatMap expand).length ≤ 12 ∧
  D.amp (A.block h i j imag) k = D.amp h k ∧
  Blind.Reliable (D.out h k) (D.out (A.block h i j imag) k)

omit [MeasurableSpace Ω] [IsProbabilityMeasure μ] in
theorem channel_iff : A.Channel ↔ ¬ A.Quiet := by
  constructor
  · rintro ⟨h,i,j,m,k,edge,use,ki,kj,_,_,sent⟩ quiet
    have diff := (Blind.reliable_iff (D.prob _ _) (D.prob _ _)).mp sent
    exact diff (quiet h i j edge m use k ki kj).symm
  intro broken
  unfold Quiet at broken
  push Not at broken
  obtain ⟨h,i,j,edge,m,use,k,ki,kj,changed⟩ := broken
  exact ⟨h,i,j,m,k,edge,use,ki,kj,length_bound i j m edge,A.outside h edge m use ki kj,
    (Blind.reliable_iff (D.prob _ _) (D.prob _ _)).mpr (Ne.symm changed)⟩

/-- A wrong answer on *any* input would transmit a bit using one
untouched address. The alternative need not be a function of the signal. -/
theorem wrong_iff_channel (P : D.Protocol μ) (initial : D.amp s = start)
    (firstRead : P.Finishes s) (secondRead : P.Finishes (A.mixed s))
    (yes : D.out s 0 = 1) (order : D.out (A.mixed s) 0 ≤ D.out (A.mixed s) 1 + D.out (A.mixed s) 3) :
    (∃ u i, D.out u i ≠ ‖D.amp u i‖ ^ 2) ↔ A.Channel := by
  rw [A.channel_iff]
  constructor
  · rintro ⟨u,i,bad⟩ isolated
    let B : BoardControl D t p := ⟨A,isolated⟩
    exact bad (B.square_from_board P initial firstRead secondRead yes order u i)
  intro leak
  by_contra! all
  exact leak (A.square_quiet all)

end D0Audit.Splitter.Board.Bench
