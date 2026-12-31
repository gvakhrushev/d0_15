import FlatSix
import NetLaw

/-!
A fixed short-list specification leaves the choice of a particular
reader open. Stretch overly short leaves without changing a single
answer, the maximum deadline or any alarm guarantee. The extra signs
are real costs. They cannot be silently dropped when auditing a price.
-/
noncomputable section
namespace D0.Origin.Debit
open D0.ScenePrice D0.Bias D0.JointTest D0.OneReader D0.Stationary D0.Far
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter
open scoped Classical

variable {A : Type}

theorem pad (t : Ticket A) (b : ℕ) : ∃ l : Ticket A, l.work ≤ max b t.work ∧
    (∀ g k, Fits g l k → b ≤ k+1) ∧ ∀ g k, b ≤ k → Fits g t k → Fits g l k := by
  induction t generalizing b with
  | stop f =>
    obtain ⟨l,cap,any,low⟩ := Blind.flat b (fun _ => f)
    refine ⟨l,cap.trans (le_max_left _ _),low,fun g k le eq => ?_⟩
    have same : f = g := funext fun x => propext (eq x)
    rw [← same]
    exact D0.TwoPrices.afford_more (any 0 (D0.TwoPrices.positive b)) le
  | fork x y ix iy =>
    obtain ⟨l,lc,lo,ok⟩ := ix (b-1)
    obtain ⟨r,rc,ro,go⟩ := iy (b-2)
    refine ⟨.fork l r,by simp only [Ticket.work]; omega,?_,?_⟩
    · intro g k path
      rcases path with ⟨_,a⟩|⟨_,a⟩
      · have := lo _ _ a; omega
      · have := ro _ _ a; omega
    · intro g k le path
      rcases path with ⟨p,a⟩|⟨p,a⟩
      · exact Or.inl ⟨p,ok _ _ (by omega) a⟩
      · exact Or.inr ⟨p,go _ _ (by omega) a⟩

theorem delayed_tree (t : Ticket A) {h l : ℕ} (cap : t.work ≤ h) (le : l ≤ h) :
    ∃ v : Ticket A, v.work ≤ h ∧ (∀ g k, Fits g v k → l ≤ k+1) ∧
      (∀ f, Fits f t h → Fits f v h) ∧ ∀ g, Fits g t l → Fits g v l := by
  obtain ⟨v,hi,low,yes⟩ := pad t l
  exact ⟨v,hi.trans (max_le le cap),low,fun f => yes _ _ le,fun g => yes _ _ le_rfl⟩

variable {p r k : ℝ} {z : Zone} {d L : ℕ}

theorem padded (h : Scale p r k) (hd : 0 < d) (hi : 0 < L) (s : Zone) :
    ∃ t, OneReader.fits_all d s L t ∧
      ∀ u g n, Fits g (t u) n → ceiling d L u ≤ L+n+1 := by
  obtain ⟨t,full⟩ := OneReader.table h hd hi s
  choose v nice using fun u => delayed_tree (t u) (full u).1 (Nat.sub_le (ceiling d L u) L)
  refine ⟨v,fun u => ⟨(nice u).1,fun w => (nice u).2.2.1 _ ((full u).2.1 w),
    fun w alarm => (nice u).2.2.2 _ ((full u).2.2 w alarm)⟩,?_⟩
  intro u g n hit
  have := (nice u).2.1 g n hit
  omega

theorem marker (h : Scale p r k) (hd : 0 < d) (hi : 0 < L) (s : Zone)
    (t : Ticket (Packet d (steps L) s)) (ok : Knows t)
    (floor : ∀ g n, Fits g t n → ceiling d L s ≤ L+n+1) (w : Packet d (steps L) s) :
    k*(d*steps L:ℕ)+5 < least t ok w + (L:ℝ) := by
  have use := floor _ _ (Nat.find_spec (ok w))
  unfold ceiling at use
  have b : (price s (d*steps L):ℝ)+7 ≤ least t ok w + (L:ℝ) := by
    exact_mod_cast (show price s (d*steps L)+7 ≤ least t ok w + L by unfold least; omega)
  linarith [Work.margin h s (hi.trans_le (blocks hd hi))]

#print axioms D0.Origin.Debit.pad
#print axioms D0.Origin.Debit.delayed_tree
#print axioms D0.Origin.Debit.padded
#print axioms D0.Origin.Debit.marker
end D0.Origin.Debit
