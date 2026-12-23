import D0PhiQuantize

/-!
One signed count suffices. The readout comes from the actual tagged
receipts on every copy, with all signs and old releases. No new output
bit carrying the address of the input has been supplied to the lines.
-/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution D0.M1Test Filter Topology
noncomputable section

def goldenPaper (x : Path) (k : ℕ) (a : Tagged k) : Request :=
  paper (inputAt x a.1.val) k a

theorem golden_kept (x : Path) (k : ℕ) :
    restriction (keepTags k) * detector (goldenPaper x (k+1)) =
      detector (goldenPaper x k) * restriction (keepTags k) ∧
    restriction (keepTags k) * response (goldenPaper x (k+1)) =
      response (goldenPaper x k) * restriction (keepTags k) :=
  natural _ _ _ (fun _ => rfl)

def goldenRead (x : Path) (k : ℕ) (u : Inputs k) : ℝ :=
  ∑ t : Fin (copies k), ∑ j : Fin 3,
    let a : Tagged k := ⟨Fin.last k,u,t⟩
    response (goldenPaper x k) (a,j) (a,j)

theorem read_current (x : Path) (k : ℕ) (u : Inputs k) :
    goldenRead x k u = readPaper (inputAt x k) k u := by
  unfold goldenRead readPaper
  apply Finset.sum_congr rfl
  intro t _
  let a : Tagged k := ⟨Fin.last k,u,t⟩
  exact (read_price (goldenPaper x k) a []).trans (read_price (paper (inputAt x k) k) a []).symm

theorem golden_charge (x : Path) (k : ℕ) (c : Fin (k+1)) (i : Fin 74) (s : Bool) :
    let r := measureAt (inputAt x k) k i s
    (∑ t : Fin (copies k), (trace (transaction (inputAt x k) k (c,i,s) t)).1.length : ℕ) =
        r.left.card ∧
    goldenRead x k (c,i,s) = r.left.card := by
  rw [read_current]
  exact both_meters _ k c i s

theorem golden_bill (x : Path) (k : ℕ) (v : Bank k) :
    (billStage (inputAt x k) k).paid v = ∑ c : Fin (k+1), ∑ i : Fin 74,
      (goldenRead x k (c,i,true) - goldenRead x k (c,i,false)) * v c i := by
  simp only [read_current,whole_bill]

theorem golden_calibration (x : Path) (k : ℕ) :
    (billStage (inputAt x k) k).normalized =
      (component (-stamped x k)).comp (D0.M1Test.project k) := by
  rw [calibrated_meter,Stage.pull]
  change (component (-lower (inputAt x k) (bits k))).comp (D0.M1Test.project k) = _
  rw [input_exact]

theorem golden_count (x : Path) (k : ℕ) :
    goldenRead x k (0,0,false) = (copies k : ℝ) + stamp x k := by
  rw [read_current,read_count,counts]
  simp [input_count]

def goldenLog : Log where
  size := copies
  depth k := k+1
  read k u := ⟨stamp (stretch u) k, Nat.lt_succ_of_lt (stamp_lt _ _)⟩
  keep k x y e := by
    have hit := (stamp_front _ _ (k+1)).mp (congrArg Fin.val e)
    rw [back _ le_rfl,back _ le_rfl] at hit
    apply Fin.ext
    apply (stamp_front _ _ k).mpr
    rw [back _ le_rfl,back _ le_rfl]
    exact funext fun i => congrFun hit i.castSucc

theorem golden_seen (x : Path) (k : ℕ) : (seen goldenLog k x).val = stamp x k :=
  (stamp_front _ _ k).mpr (back x le_rfl)

theorem only_paid_record (k : ℕ) (x y : Path) :
    (goldenRead x k (0,0,false) = goldenRead y k (0,0,false) ↔
      seen goldenLog k x = seen goldenLog k y) ∧
    (seen goldenLog k x = seen goldenLog k y ↔ front (k+1) x = front (k+1) y) := by
  simp only [golden_count,add_right_inj,Nat.cast_inj,Fin.ext_iff,golden_seen,stamp_front,and_self]

theorem golden_separation : separates goldenLog ∧ resolved goldenLog goldPrice := by
  constructor
  · intro x y h
    funext i
    exact congrFun ((only_paid_record i _ _).2.mp (h i)) (Fin.last i)
  · intro ε pos
    have small := (tendsto_pow_atTop_nhds_zero_of_lt_one p_pos.le p_bounds.2).comp
      (tendsto_atTop_mono (fun k => Nat.le_succ k) tendsto_id)
    filter_upwards [small.eventually (gt_mem_nhds pos)] with k tiny
    intro x y same
    exact ((gold_diameter k).1 x y
      ((stamp_front x y k).mpr ((only_paid_record _ _ _).2.mp same))).trans_lt tiny

theorem true_gold_diameter (k : ℕ) :
    (∀ x y, goldenRead x k (0,0,false) = goldenRead y k (0,0,false) →
      dist (goldPrice x) (goldPrice y) ≤ p^(k+1)) ∧
    (∃ x y, goldenRead x k (0,0,false) = goldenRead y k (0,0,false) ∧
      dist (goldPrice x) (goldPrice y) = p^(k+1)) := by
  simp only [golden_count,add_right_inj,Nat.cast_inj]
  exact gold_diameter k

end
end D0.PhiTest
