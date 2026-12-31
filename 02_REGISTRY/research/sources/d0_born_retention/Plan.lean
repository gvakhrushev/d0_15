import Approx

/-! Open targets with error margins, selected using the signal and the budget alone. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

variable {H : Type} {D : Device Addr H} {t p η δ : ℝ} (A : Bench D t p)
    (law : ∀ h i, D.out h i = ‖D.amp h i‖ ^ 2) {s h : H} {i j k : Addr}

theorem room_at_limit {y : ℕ → ℝ} {x b : ℝ} (lim : Tendsto y atTop (𝓝 (1 - x)))
    (live : η < x) (low : 2*x + η < 1) (room : x/2 < b) :
    ∀ᶠ n in atTop, x + η < y n ∧ 1+η < 2*x+y n ∧ 1+η < 2*y n ∧ (1-y n)/2 < b := by
  filter_upwards [lim.eventually (lt_mem_nhds (show x+η < 1-x by linarith)),
    lim.eventually (lt_mem_nhds (show 1+η-2*x < 1-x by linarith)),
    lim.eventually (lt_mem_nhds (show (1+η)/2 < 1-x by linarith)),
    lim.eventually (lt_mem_nhds (show 1-2*b < 1-x by linarith))] with n a b c d
  exact ⟨a,by linarith,by linarith,by linarith⟩

include law in
theorem end_probe (init : D.amp s = start) (h : H) (i0 : i ≠ 0) (n : ℕ)
    (live : η < D.out h i) (low : 2*D.out h i + η < 1)
    (tiny : D.out h i < halfCell n ^ 2) :
    ∃ g, Follows A i h g ∧ Margin D i g η ∧ record n (D.amp g) = record n (D.amp s) := by
  obtain ⟨u,leg,amp,lim⟩ := approach A law h i0
  have inside : ∀ᶠ m in atTop, ∀ a, dist (D.amp (u m) a) (D.amp s a) < halfCell n := by
    apply eventually_all.mpr
    intro a
    exact ((amp a).dist tendsto_const_nhds).eventually
      (gt_mem_nhds (peak_near init h i0 n tiny (law h i) a))
  have room : D.out h i / 2 < 1 := by linarith [(D.prob h i).2]
  obtain ⟨m,ok,cell,a,b,_⟩ := (leg.and (inside.and (room_at_limit lim live low room))).exists
  have eq := unchanged law ok
  exact ⟨_,ok,.inr ⟨0,i0,by rwa [eq],by rwa [eq]⟩,cell_basis (BoardControl.basis init) cell⟩

include law in
theorem fork_probe (ik : i ≠ k) (jk : j ≠ k) (ij : i ≠ j) {b : ℝ}
    (live : η < D.out h i) (low : 2*D.out h i + η < 1)
    (room : D.out h i/2 < b) (delta : 0 < δ) :
    ∃ v g, Follows A i h v ∧ Follows A k v g ∧ Margin D i v η ∧ Margin D k g η ∧
      D.out g i < b ∧ D.out g j < b ∧ 1 - D.out g i - D.out g j - D.out g k < δ := by
  obtain ⟨u,leg,_,lim⟩ := approach A law h ik
  obtain ⟨m,ok,a,z,big,target⟩ := (leg.and (room_at_limit lim live low room)).exists
  obtain ⟨g,run,l,r,small⟩ := split_towards A law (u m) ik.symm jk.symm ij target delta
  have eq := unchanged law ok
  exact ⟨_,g,ok,run,.inr ⟨k,ik,by rwa [eq],by rwa [eq]⟩,
    .inl (by rwa [unchanged law run]),l,r,small⟩

include law in
theorem begin_probe (init : D.amp s = start)
    (ik : i ≠ k) (jk : j ≠ k) (ij : i ≠ j) (i0 : i ≠ 0)
    (pos : 0 ≤ η) (small : η < 1) (delta : 0 < δ) :
    ∃ g v, Follows A i s v ∧ Follows A k v g ∧
      (2*D.out g i + η < 1 ∧ 2*D.out g j + η < 1 ∧ D.out g k < η+δ ∧
      1 - D.out g i - D.out g j - D.out g k < δ) := by
  obtain ⟨d,lo,hi⟩ := exists_between
    (show η < min 1 (η+δ) from lt_min small (by linarith))
  obtain ⟨top,tiny⟩ := lt_min_iff.mp hi
  have idle : transfer k j d i = D.amp s i := by simp [transfer,ik,ij,BoardControl.basis init,i0]
  obtain ⟨u,leg,amp⟩ := steer A s i _ idle (transfer_unit jk.symm (pos.trans lo.le) top.le)
  have lim : Tendsto (fun n => D.out (u n) k) atTop (𝓝 d) := by
    have eq : ‖transfer k j d k‖ ^ 2 = d := by
      change sq _ = _
      simp [transfer,sq_posAmp (pos.trans lo.le)]
    simp_rw [law]
    convert (amp k).norm.pow 2 using 1
    rw [eq]
  obtain ⟨m,fst,a,b⟩ := (leg.and ((lim.eventually (lt_mem_nhds lo)).and
    (lim.eventually (gt_mem_nhds tiny)))).exists
  obtain ⟨g,snd,l,r,tail⟩ := split_towards A law (u m) ik.symm jk.symm ij
    (b := (1-η)/2) (by linarith) delta
  exact ⟨g,u m,fst,snd,by linarith,by linarith,by rwa [unchanged law snd],tail⟩

end D0Audit.Splitter.Board.Retention
