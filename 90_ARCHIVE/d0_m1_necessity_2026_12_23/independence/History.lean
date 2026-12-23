import Ancestry
import Aperture

/-! Compare one reference preparation with each of its old one-place
changes separately. Distinguishing a pair means that some question on
all inputs, the same at every setting, separates that pair. -/
namespace D0.Independent
open D0.GRFinish Filter Topology
noncomputable section

variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x}

structure History (v : Volume I x) where
  plan : v.Plan
  view : Volume.View plan
  index : ∀ i, (v.row i).Slot ≃ Fin (v.probe i).L × Fin (v.probe i).q.last.card
  query : ∀ i, Fin (v.probe i).q.last.card → Ask
  start : Ask.History

namespace History
variable (s : History v)

def compare (i : I) (j : ℕ) :=
  Volume.keeps (s.view.partAt i) (Ask.data (s.query i) s.start)
    (Ask.data (s.query i) (Ask.change s.start j)) (s.index i)

def heavy (m : ℕ) := ∑ i, (Ask.long (s.query i) s.start m).card

theorem one (i : I) (j : ℕ) :
    s.compare i j ↔ (s.plan i).blind.card <
      (Volume.differs (Ask.data (s.query i) s.start)
        (Ask.data (s.query i) (Ask.change s.start j))).card := by
  rw [compare,Volume.pair_iff,Volume.card]
  simp [Volume.part]
  rfl

theorem finite (b m : ℕ) (h : ∀ i j, j < b → s.compare i j) :
    (v.blind s.plan).card * b ≤ v.base * m + s.heavy m * b := by
  rw [Volume.card,Volume.base,heavy,Finset.sum_mul,Finset.sum_mul,Finset.sum_mul,
    ← Finset.sum_add_distrib]
  refine Finset.sum_le_sum fun i _ => ?_
  have e := Ask.count (s.query i) s.start b m
  rw [Fintype.card_fin] at e
  apply le_trans _ e
  have eq : (s.plan i).blind.card * b = ∑ _ ∈ Finset.range b, (s.plan i).blind.card :=
    by simp [mul_comm]
  rw [eq]
  exact Finset.sum_le_sum fun j g => ((s.one i j).mp (h i j (Finset.mem_range.mp g))).le

theorem bound (c m : ℕ) (few : s.heavy m * (2*c) < v.base)
    (h : ∀ i j, j < 2*c*(m+1) → s.compare i j) :
    Volume.stable s.view c := by
  rw [Volume.cutoff]
  have e := s.finite (2*c*(m+1)) m h
  apply (Nat.mul_lt_mul_right (show 0 < 2*(m+1) by positivity)).mp
  calc
    _ = (v.blind s.plan).card * (2*c*(m+1)) := by ring
    _ ≤ _ := e
    _ = v.base*m + s.heavy m * (2*c) * (m+1) := by ring
    _ < v.base*m + v.base*(m+1) :=
      Nat.add_lt_add_left (Nat.mul_lt_mul_of_pos_right few (Nat.succ_pos _)) _
    _ ≤ _ := by nlinarith

variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {a : ∀ n, Volume (J n) (y n)} (f : ∀ n, History (a n))

/-- Count distinct old inputs reached on the reference run. There is
no bound on the mean, and the estimate averages over all probes. -/
def finiteReading := ∀ c : ℕ, ∃ m : ℕ, ∀ᶠ n in atTop, (f n).heavy m * c < (a n).base

def retained := ∀ j : ℕ, ∀ᶠ n in atTop, ∀ i, (f n).compare i j

theorem verifiable (read : finiteReading f) (old : retained f) : Volume.robust a := by
  refine ⟨fun n => (f n).plan,fun n => (f n).view,fun c => ?_⟩
  obtain ⟨m,tail⟩ := read (2*c)
  have all : ∀ᶠ n in atTop, ∀ j ∈ Finset.range (2*c*(m+1)), ∀ i, (f n).compare i j :=
    (Filter.eventually_all_finset _).mpr (fun j _ => old j)
  filter_upwards [tail,all] with n b h
  exact (f n).bound c m b fun i j k => h j (Finset.mem_range.mpr k) i

end History

namespace Registers
variable {F : Family} {d : Ledger F} (r : Registers d)

theorem original (t : F.Tape) (f : ∀ n, History (r.a t n))
    (read : History.finiteReading f) (old : History.retained f) :
    F.stationary t := r.force t (History.verifiable f read old)

end Registers
end
end D0.Independent
