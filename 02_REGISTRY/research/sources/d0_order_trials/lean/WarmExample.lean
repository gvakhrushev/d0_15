import WarmScene
import Demo

/-!
A single nonempty paid history for every requested finite window.
The positions can be chosen independently of the named future.
A second run or a new two-tick grant is not used to cross the cut.
-/
noncomputable section
namespace D0.Calendar
open D0.ScenePrice D0.Spot D0.Meter

theorem written {z : Zone} {n : ℕ} {a : ℝ} (h : (price z n:ℝ) ≤ a) :
    Receipt (entries n z) a := by
  obtain ⟨t,cap,all⟩ := full_tree (price z n+2) (fun i x => i = (x : Fin (entries n z)).val)
  refine ⟨t,?_,?_⟩
  · intro x
    refine ⟨_,all x.val (lt_of_lt_of_le x.isLt (fits z n)),fun y => ?_⟩
    exact ⟨Fin.ext,by rintro rfl; rfl⟩
  · have q : (t.work:ℝ) ≤ (price z n:ℝ)+2 := by exact_mod_cast cap
    linarith

variable {h k j T : ℕ} {v : ℝ} (path : ℕ → Vertex)

def opened (d : ℕ) := finish (fresh (path 0)) (plan (fresh (path 0)) path d)

theorem remaining (d : ℕ) (old : request path d) (n : ℕ) :
    price (path 0).1 d + later (opened path d) n = price (path 0).1 (d+n) := by
  obtain ⟨_,track⟩ := live (begins (path 0)) (v:=path) rfl old
  have a := track.receipt n
  change later (fresh (path 0)) d + later (opened path d) n =
    later (fresh (path 0)) (d+n) at a
  rwa [initial_price,initial_price] at a

/-- Take any named old preparation of the chosen length. At its end,
every legal future of each requested length is a possible observation. -/
def meter (c : Windows (price (path 0).1) v T h k) (hj : j ≤ T)
    (old : request path (h+k))
    (u : ℕ → Vertex) (start : u 0 = path (h+k)) (next : request u j) :
    Reading device (opened path (h+k))
      (fun q : Tape => (opened path (h+k)).depth+j ≤ q.depth)
      (fun n => entries n (path 0).1) (price (path 0).1) v h k j := by
  let q := opened path (h+k)
  let z := (path 0).1
  obtain ⟨ok,t⟩ := live (begins (path 0)) (v:=path) rfl old
  have paid : solventAt q := solvent _ (begins (path 0)) ok
  have link : q.point q.depth = u 0 := by
    rw [start,show q.depth = (fresh (path 0)).depth+(h+k) from t.count]
    exact (t.added (h+k) le_rfl).2
  obtain ⟨go,term⟩ := live paid link next
  have a : price z (h+k) = price z h + high v k := c.first k (by omega)
  have b : price z (h+(k+j)) = price z h + high v (k+j) := c.first _ (by omega)
  have d : price z h + high v k + later q j = price z (h+(k+j)) := by
    rw [← a, ← Nat.add_assoc]
    exact remaining path _ old _
  have bill : device.totalPrice q (plan q u j) = (later q j:ℝ) :=
    attained paid link next
  refine ⟨plan q u j,go,term.count.ge,price z h,high v k,le_rfl,
    written ?_,le_rfl,?_,?_⟩
  · exact_mod_cast a.le
  · change (high v k:ℝ) + device.totalPrice q (plan q u j) ≤ _
    rw [bill]
    exact_mod_cast (show high v k + later q j ≤ high v (k+j) by omega)
  · intro w live' goal
    have low : (later q j:ℝ) ≤ device.totalPrice q w :=
      D0.Meter.lower paid live' goal
    apply written
    have e : (price z h:ℝ) + high v k + later q j = price z (h+(k+j)) := by
      exact_mod_cast d
    change (price z (h+(k+j)):ℝ) ≤ (price z h:ℝ) + ((high v k:ℝ)+device.totalPrice q w)
    linarith

#print axioms written
#print axioms remaining
#print axioms meter
end D0.Calendar
