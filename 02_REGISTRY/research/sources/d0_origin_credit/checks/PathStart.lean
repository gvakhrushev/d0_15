import PathRoom

/-!
Every finite order can be the beginning of a concrete sequence
satisfying the tests. Shift an actual occurrence in the explicitly
constructed sequence. Only endpoints are lost in the averages.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open Filter
open scoped Classical Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω} {v : Ω}
  {p r k : ℝ} {N w d i j n K L M c b : ℕ} {P : VerificationProtocol}
  {t u : Dictionary d d} {z z' : Zone}

open Serial
variable {R : Type} {emit : R → List Bool} {A : Stream d ℕ} {work : Expenses ℕ}

variable {F : ∀ d : ℕ, D0.Bias.Stream d ℕ} {s : Zone} {g q : ℕ}

open D0.Meter
variable {y : ℕ → Vertex} {f g : ℕ → ℕ}
open D0.Foundation.M1ClassAdmissibility
variable {b₀ a₀ : Run device Unit} {H U : ℕ → ℕ}
variable {B : Stream 1 ℕ} {j₀ : Fin 502} {l₀ : Fin 457}

def alignedAt (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) :=
  ∀ d i, (F d).jump i = i+d

def fromIndex (al : alignedAt F) (m d : ℕ) : Stream d ℕ where
  loc i := (F d).loc (i+m)
  run i := (F d).run (i+m)
  jump i := i+d
  link i := by
    rw [show i+d+m=i+m+d by omega,← al d (i+m)]
    exact (F d).link _

theorem indexed (al : alignedAt F) (rec : Record F) (m : ℕ) :
    Record (fromIndex al m) ∧ alignedAt (fromIndex al m) := by
  refine ⟨⟨fun i => rec.extend (i+m),?_⟩,fun _ _ => rfl⟩
  intro i q
  change strip q (item F (q+1) (i+m)) = item F q (i+1+m)
  rw [rec.next,show i+m+1=i+1+m by omega]

theorem from_limit (al : alignedAt F) (m : ℕ) (a : Orders q z)
    (stat : Tendsto (empirical F z a) atTop (𝓝 (D0.Bias.weight r q z a * share r z))) :
    Tendsto (empirical (fromIndex al m) z a) atTop (𝓝 (D0.Bias.weight r q z a * share r z)) := by
  have low (i) : |occurs F z a i| ≤ 1 := by
    rw [abs_of_nonneg (possible F a i).1]
    exact (possible F a i).2
  have both := (shift_limit low m).add stat
  rw [zero_add] at both
  apply both.congr
  intro n
  simp only [empirical,sub_div,sub_add_cancel]
  rfl

theorem begins_word (h : Scale p r k) (a : Orders q z) :
    ∃ F : ∀ d : ℕ, D0.Bias.Stream d ℕ, Record F ∧ alignedAt F ∧ diffuse F r ∧
      item F q 0 = ⟨z,a⟩ := by
  let G := made .a h
  obtain ⟨rec,al,scales,light⟩ := generated .a h
  have fast : verified (account (any_choice h (legal rec) (top_choice k))) G
      archive spell (Expenses.flat ℕ 0) := band_passes h checks rec light (top_choice k)
  have trials := probes h scales fast.2.2.2
  have ready := extends_all Serial.internal.1
  obtain ⟨m,_,hit⟩ := again h checks ready fast.2.1 rec trials a 0
  let F := fromIndex (F:=G) al m
  have out := indexed al rec m
  have ok : item F q 0 = ⟨z,a⟩ := by
    change item G q (0+m) = _
    rw [zero_add]
    exact hit
  exact ⟨F,out.1,out.2,diffuse_of_law h (fun b =>
    from_limit al m b (entire h checks ready fast.2.1 rec trials b)),ok⟩

theorem begins_with (h : Scale p r k) (a : Orders q z) :
    ∃ F : ∀ d : ℕ, D0.Bias.Stream d ℕ, Record F ∧ alignedAt F ∧ diffuse F r ∧
      (routeOf F 0).1 = z ∧ (routeOf F q).1 = arriving q z a := by
  obtain ⟨F,rec,al,light,ok⟩ := begins_word h a
  refine ⟨F,rec,al,light,?_,?_⟩
  · rw [route_zone rec,← same_zone rec 0 q,ok]
  have eq : (item F q (0+q)).1 = arriving q z a := by
    have last : (item F q (0+q)).1 = arriving q (item F q 0).1 (item F q 0).2 :=
      by rw [← al q 0]; exact (F q).link 0
    rw [ok] at last
    exact last
  rw [zero_add] at eq
  rw [route_zone rec,← same_zone rec q q,eq]

#print axioms D0.Origin.Path.indexed
#print axioms D0.Origin.Path.from_limit
#print axioms D0.Origin.Path.begins_word
#print axioms D0.Origin.Path.begins_with
end D0.Origin.Path
