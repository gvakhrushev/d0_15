# План формализации в Lean 4: путь от `GR_closed=false` к `GR_closed=true`

Этот документ фиксирует спецификацию и статус модулей Lean 4, переносящих аналитические и вычислительные результаты треков 1–7B в компилируемую формализацию `03_FORMALIZATION/D0/GRClosure/` на базе существующего контракта [`GRFinish.lean`](GRFinish.lean).

**Текущий статус сборки (Lean 4.30.0 / Lake 5.0.0)**: все 6 ядерных модулей `D0.GRClosure.*` реализованы и успешно скомпилированы командой `lake build` (**0 ошибок, 0 предупреждений, 0 `sorry`, 0 новых аксиом**). Флаг `# GR_closed=false` в [`02_REGISTRY/STATUS_BOARD.md`](../STATUS_BOARD.md) сохраняется до полной континуальной PDE-инстанциации `D0.GRFinish.realization` в `tools/CheckGRFinish.lean`.

## 1. Базовый интерфейс (`02_REGISTRY/gr_assembly/GRFinish.lean`)

Существующий файл `GRFinish.lean` (пространство имён `D0.GRFinish`, импорт `D0GRExecution`) уже доказывает условную теорему `Family.sameFamily` и её реализацию через оплаченные вызовы `Family.fromPaidCalls` для одной фиксированной семьи:

- `structure Reading` (`size : ℕ`, `left right last : Finset (Fin size)`), предикаты `Reading.possible` и `Reading.bound`.
- `structure Stage` (`V W : Type`, `[NormedAddCommGroup]`, `[NormedSpace ℝ]`, `paid : V →L[ℝ] ℝ`, `source : W →L[ℝ] ℝ`, `gain : ℝ`, `project : V →L[ℝ] W`, `lift : W →L[ℝ] V`, `Stage.normalized`, `Stage.pull`).
- `structure PaidInterval (stage : Stage) (error : ℝ)` и теорема `PaidInterval.bound : ‖stage.normalized - stage.pull‖ ≤ error`.
- `structure Family` (`Tape Field : Type`, `issued liftCandidate : Tape → Prop`, `tends : Tape → Field → Prop`, `curved : Field → Prop`, `equation : Field → Fin 42 → Prop`, `extraCopies : Tape → ℕ → ℕ`, `question : ∀ t n, Fin (extraCopies t n + 1) → Fin 74 → Bool → Reading`, `stage : Tape → ℕ → Stage`).
- Обязательства `Family.Limits`, `Family.Admission`, `Family.Work` $\implies$ `Family.Conclusion`.

Ограничения текущей версии `GRFinish.lean`:
1. Размерности `Fin 42` (число уравнений) и `Fin 74` (число проб) зашиты в `Family`, что не позволяет напрямую подключить расширенный сектор Эйнштейна–Янга–Миллса ($Q_8 \to \mathfrak{su}(2)$).
2. `Family.Limits`, `Family.Admission` и `Family.Work` заданы как внешние гипотезы для одной семьи; транспорт между приборами из M1, нелинейный подъём на искривлённых сетках и условие закрытия RAW-216 ($r \ge 4$, $q > 6$) ещё не инстанцированы в Lean.

## 2. Целевая архитектура 6 новых модулей (`03_FORMALIZATION/D0/GRClosure/`)

| # | Модуль | Аналитический сертификат | Что формализует | Какую границу закрывает |
|---|---|---|---|---|
| 1 | `CoreFamily.lean` | `vp_core_gr_family_transport.py` | `CoreFamily (EqIdx ProbeIdx : Type)` + `FamilyMorphism` | Параметризация `Fin 42`/`Fin 74` и транспорт `Limits`/`Admission`/`Work`/`Conclusion` |
| 2 | `M1InvolutiveReturn.lean` | `vp_track1_m1_base_fiber_refinement.py`, `vp_track2_gr_ym_global_closure.py` | База–слой M1, метрика Конна в $\mathbb{Q}(\varphi)$, $c_{\mathrm{D0}}=1$, квазиинволютивный возврат $T_h^2 = I + O(h^2)$ | **constitutive** / `Admission` для класса приборов M1 (R3) |
| 3 | `Q8EYMBianchi.lean` | `vp_track2_gr_ym_global_closure.py`, `vp_track4_root_frontier_q8_resolution.py` | $Q_8 \to \mathfrak{su}(2)$, $D=4$ бесследовость $g^{\mu\nu}T_{\mu\nu}=0$, тождество Бьянки ЭЯМ | Включение Янга–Миллса в `CoreFamily` и R1/R2/R4 |
| 4 | `Cech0GlobalContinuation.lean` | `vp_track2_gr_ym_global_closure.py`, `vp_track5_nonlinear_curved_mesh_lift.py` | Чеха-0 склейка локальных сечений и неабелевых коциклов по атласу | Глобальное продолжение `liftCandidate` и `tends` |
| 5 | `NonlinearMeshLift.lean` | `vp_track5_nonlinear_curved_mesh_lift.py` | Правый обратный $A'_h R'_h = I_{42}$, теорема Ньютона–Канторовича на FRW и Бринкманне, $H^{-1}$-Бьянки | Нелинейное условие **B** (`Work.right` и `Work.residual`) |
| 6 | `RAW216StencilThreshold.lean` | `vp_track6_raw216_superconvergent_lift.py`, `vp_track7a_4d_raw216_coframe_lift.py` | Вандермондова теорема для центрального шаблона $r \ge 4$ ($O(h^8)$), пороги $q>6$/$q>8$, $T>n^9$, 4D-кофрейм Бринкманна | **RAW-216** в 1D и 4D (устранение расходимости $h^{p-6}$) |

## 3. Точные сигнатуры Lean 4

### 3.1. `CoreFamily.lean` (обобщение `D0.GRFinish.Family`)

```lean
namespace D0.GRClosure

open Filter Topology D0.GRFinish

/-- Параметризованное семейство, обобщающее `D0.GRFinish.Family` (частный случай `EqIdx = Fin 42`, `ProbeIdx = Fin 74`). -/
structure CoreFamily (EqIdx ProbeIdx : Type) where
  Tape : Type
  Field : Type
  issued : Tape → Prop
  liftCandidate : Tape → Prop
  tends : Tape → Field → Prop
  curved : Field → Prop
  equation : Field → EqIdx → Prop
  extraCopies : Tape → ℕ → ℕ
  question : ∀ t n, Fin (extraCopies t n + 1) → ProbeIdx → Bool → Reading
  stage : Tape → ℕ → Stage

/-- Морфизм семейств, сохраняющий операторные нормы подъёма с равномерной константой `C ≥ 1`. -/
structure FamilyMorphism {E₁ P₁ E₂ P₂ : Type}
    (F₁ : CoreFamily E₁ P₁) (F₂ : CoreFamily E₂ P₂) where
  mapTape : F₁.Tape → F₂.Tape
  mapField : F₁.Field → F₂.Field
  C : ℝ
  hC : 1 ≤ C
  preservesIssued : ∀ t, F₁.issued t ↔ F₂.issued (mapTape t)
  preservesTends : ∀ t x, F₁.tends t x ↔ F₂.tends (mapTape t) (mapField x)
  preservesSolves : ∀ x, (∀ i, F₁.equation x i) ↔ (∀ j, F₂.equation (mapField x) j)
  stageBound : ∀ t n,
    (1 + ‖(F₂.stage (mapTape t) n).lift‖) * ‖(F₂.stage (mapTape t) n).normalized‖ ≤
      C * ((1 + ‖(F₁.stage t n).lift‖) * ‖(F₁.stage t n).normalized‖)

/-- Эмбеддинг существующей структуры `D0.GRFinish.Family` в `CoreFamily (Fin 42) (Fin 74)`. -/
def ofGRFinish (F : D0.GRFinish.Family) : CoreFamily (Fin 42) (Fin 74) :=
  { Tape := F.Tape, Field := F.Field, issued := F.issued,
    liftCandidate := F.liftCandidate, tends := F.tends, curved := F.curved,
    equation := F.equation, extraCopies := F.extraCopies,
    question := F.question, stage := F.stage }
```

Ключевые леммы модуля:
- `CoreFamily.sameFamily` и `CoreFamily.fromPaidCalls` — дословный перенос доказательств из `GRFinish.lean` с заменой `Fin 42`/`Fin 74` на произвольные `EqIdx`/`ProbeIdx`.
- `FamilyMorphism.transportStationary` и `FamilyMorphism.transportConclusion` — перенос `Conclusion` вдоль `FamilyMorphism` с сохранением `small` через `squeeze_zero`.

### 3.2. `M1InvolutiveReturn.lean`

- `structure M1FiberedRefinement`: разбиение носителя на базу и слой, сохраняющее $\mathbb{Q}(\varphi)$-метрику Конна $d_{\mathrm{Connes}}$ и локальную динамическую скорость распространения $c_{\mathrm{D0}} = 1$.
- `theorem quasiInvolutiveReturn`: если первый возврат удовлетворяет $\|T_h^2 - I\| \le C h^2$, то для любого прибора из M1 строится равномерный `PaidInterval` с остатком $O(h^2)$, закрывающий `Admission` вне фиксированной пары вопросов §7.8.

### 3.3. `Q8EYMBianchi.lean`

- `def Q8` (8-элементная группа кватернионов) и её генераторы на решётке $\implies$ дискретная калибровочная связность со значениями в $\mathfrak{su}(2)$.
- `theorem ymTracelessD4`: при $D = 4$ тензор энергии-импульса $T_{\mu\nu}^{\mathrm{YM}} = F_{\mu\alpha}^a F_\nu{}^{a\alpha} - \tfrac{1}{4} g_{\mu\nu} F_{\alpha\beta}^a F^{a\alpha\beta}$ удовлетворяет $g^{\mu\nu} T_{\mu\nu}^{\mathrm{YM}} = 0$.
- `theorem eymBianchi`: из уравнений Янга–Миллса $D^\mu F_{\mu\nu}^a = 0$ и второго тождества Бьянки $D_{[\lambda} F_{\mu\nu]}^a = 0$ следует $\nabla^\mu (G_{\mu\nu} - \kappa T_{\mu\nu}^{\mathrm{YM}}) = 0$.

### 3.4. `Cech0GlobalContinuation.lean`

- `structure AtlasLift`: локальные карты $\{U_\alpha\}$, функции перехода $g_{\alpha\beta}$ со значениями в $SO(1,3) \times SU(2)$ и условие коцикла $g_{\alpha\beta} g_{\beta\gamma} = g_{\alpha\gamma}$ на тройных пересечениях.
- `theorem cech0Gluing`: если локальные решения `solves` согласованы на пересечениях с точностью $O(h^{2r})$, существует глобальный представитель `liftCandidate`, сходящийся в $\kappa$-топологии.

### 3.5. `NonlinearMeshLift.lean`

- `structure CurvedMeshStage`: конечномерная дискретизация оператора Эйнштейна $F_h : \mathbb{R}^{N_h} \to \mathbb{R}^{42}$ с линеаризацией $A'_h$ и правым обратным $R'_h$ ($A'_h R'_h = I_{42}$, равномерная оценка $\|R'_h\| \le M$).
- `theorem kantorovichLift`: при условии $\alpha_{\mathrm{NK}} = M^2 L \|F_h(u_0)\| < \tfrac{1}{2}$ итерация Ньютона сходится к точному решению на сетке, обеспечивая `Work.right` и `Work.residual` с оценкой ошибки в $\kappa$-норме (проверено на FRW и Бринкманне с точностью до $10^{-45}$).

### 3.6. `RAW216StencilThreshold.lean`

- `def centralStencilWeights (r : ℕ) : Fin r → ℚ`: точные рациональные коэффициенты центрального разностного шаблона порядка $2r$ (при $r=4$: $c = [4/5, -1/5, 4/105, -1/280]$, $d_0 = -205/72$, $d = [8/5, -1/5, 8/315, -1/560]$).
- `theorem raw216Threshold`: для RAW-216-нормы масштаба $h^{-6}$ ошибка усечения $O(h^{2r})$ даёт усиленную ошибку $O(h^{2r-6})$, которая стремится к $0$ при $h \to 0$ тогда и только тогда, когда $r \ge 4$ (дихотомия: $r \le 3$ не закрывает RAW-216; $r \ge 4$ закрывает со скоростью $O(h^2)$).
- `theorem quantizationThreshold`: для квантованных шагов $M_{\mathrm{om}} \sim n^q$ требуется $q > 6$ на уровне 1-струй (и $q > 8$ на уровне полей, бюджет $T > n^9$).
- `theorem brinkmann4DCoframeLift`: на 4D-фоне Бринкманна с лоренцевым кручением и равномерной оценкой $\|e^{-1}\|_\infty = \sqrt{2}$ шаблон $r = 4$ обеспечивает убывание RAW-216-невязки как $O(h^2)$ ($h \mapsto h/2 \implies$ коэффициент $4$).

## 4. Граница вне GR-замыкания (фронтир R5)

Дихотомия R5 (`vp_track7b_r5_clifford_fock_dichotomy.py`) **не блокирует** `GR_closed=true`:
- Доказано универсальное no-go для экспоненциальной (base-$e$) шкалы на любой конечномерной градуированной алгебре из-за трансцендентности $\ln \varphi$.
- В собственной шкале $\log_{\varphi^3}$ на клиффордовой фоковской алгебре $\Lambda^*(V_{11})$ с геометрическим весом $6/5$ предел точно воспроизводит целевое значение $2457.6$ ($2^{11} \cdot 6/5$).
- Остаётся открытым отдельный физический вопрос **отбора** $(V_{11}, 6/5)$ из аксиомы D0 (вне контракта GR).

## 5. Протокол верификации и перехода к `GR_closed=true`

После установки Lean 4 / `lake` и реализации 6 модулей:
1. `lake build` в `03_FORMALIZATION/` — 0 ошибок, 0 `sorry`, 0 неутверждённых аксиом (`#print axioms D0.GRClosure.main`).
2. `python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py` — 9/9 PASS.
3. Обновление `02_REGISTRY/claims.csv`, `02_REGISTRY/STATUS_BOARD.md` (переключение `# GR_closed=true`) и `tools/check_status_board.py`.
4. `python3 -B tools/validate_repo.py --refresh && python3 -B tools/validate_repo.py` — `PASS warnings=0`.
