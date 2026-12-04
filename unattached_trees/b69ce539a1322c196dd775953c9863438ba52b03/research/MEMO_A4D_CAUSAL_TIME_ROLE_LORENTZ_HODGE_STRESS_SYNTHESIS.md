# EXP-A4D-CAUSAL-TIME-ROLE-INTERTWINER — Lorentz/Hodge synthesis

Дата: 2026-09-23. Parent: `CTRL-GRAVITY-DYNAMICS-CLOSURE`.
Режим: STATELESS RESEARCH / SYNTHESIS; самостоятельный меморандум, без изменения lifecycle.

## 1. Решение и ревизия

**Stage A: `CAUSAL-TIME-ROLE-INTERTWINER-MISSING`. Stage B не открыт.**

Совпадение выделенных **координатных** осей доказуемо без параметров: любой сохраняющий знак map в четырёхосный знаковый носитель с единственной положительной меткой отправляет `A` в положительную метку. Буквальный `roleFin` уже предоставляет конкретное `A ↦ 0`. Но текущие владельцы не предоставляют представление, в котором эта метка, архивная ориентация и пизовский индекс истории являются одной физической временной осью. Утверждение о единственной положительной координатной метке не означает единственности времениподобного вектора в пространстве Минковского.

Есть содержательный положительный результат слабее требуемого моста: имеющийся индекс истории `k : ℕ` допускает одновременно циклическое чтение `k mod L` и точное чтение на устойчивой собственной линии буквального пизовского оператора. Это диаграмма двух факторов истории, а не сопряжение циклического сдвига с оператором Пизо. Новая предпосылка нужна для её физической привязки к Role A и листам `Orient`.

Канонический источник: [gvakhrushev/d0_15](https://github.com/gvakhrushev/d0_15).
После успешного `git fetch origin main`:

```text
origin/main = f8f158fcf2dc7a70de3edbdacf6c865856c23a55
HEAD        = f8f158fcf2dc7a70de3edbdacf6c865856c23a55
required    = f8f158fcf2dc7a70de3edbdacf6c865856c23a55
```

Проверка ancestry успешна. Исследованные tracked-исходники совпадали с этой ревизией. Присутствовавший при запуске чужой untracked-файл `03_FORMALIZATION/D0/Geometry/ArchiveFockIntrinsicCommutant.lean` не использован и не изменён. Активные SM/M1 работы не затрагивались. Обозначение `N` далее — глубина архива, `L := archiveFibers N = N+2 ≥ 2`.

Статусы внутри записки: **OWNER** — буквальный интегрированный исходник; **DERIVED** — вывод с приведённым доказательством; **SCRATCH-CHECKED** — дополнительно проверенный изолированный Lean-код из приложения, без регистрации нового owner; **MISSING** — отсутствующее представление/предпосылка; **BLOCKED** — зависимая Stage B не выполнялась.

## 2. A1: буквальный аудит владельцев

Все пути ниже относительно `03_FORMALIZATION/D0/`; номера строк относятся к зафиксированному SHA. Комментарии и названия теорем не расширяют тип их заключения.

| Объект | Owner и буквальный тип/содержание | Граница |
|---|---|---|
| Role и A | `Core/FiniteTypes.lean:9–12`: `Dyad := Fin 2`, `Role := Dyad × Dyad`, `Orient := Bool`, `Omega8 := Role × Orient`; `Core/DyadABCD.lean:5`: `A := (0,0)` | Роль, координата фазы, состояние Fock и временной индекс — разные типы |
| Знак Role | `Algebra/RoleSignature.lean:7–25`: `RoleSig`, `roleSign : RoleSig → Int`, значения `+1,-1,-1,-1`; `role_signature_1_3` | Знак задан на RoleSig; транспорт на Role следует писать явно |
| Role ↔ RoleSig | `Geometry/ArchiveRoleEquivalence.lean:18–40`: `roleRoleSigEquiv : Role ≃ RoleSig`, четыре буквальных равенства ABCD | `role_signature_datum_independent` — конъюнкция размеров и значений знаков, не метатеорема независимости всех физических интерпретаций |
| Координатная рама | `Bridge/T4LocalRoleFrame.lean:15–26`: `roleFin : Role ≃ Fin 4`, `(A,B,C,D) ↦ (0,1,2,3)` | Конкретная рама уже есть; она не уникальна в категории знаковых осей |
| Локальная гладкая рама | тот же файл: `roleVecToModel`, `T4LocalRoleFrame`, `localFrameAt`, `centerFrame`; `Bridge/T4TypedGeometry.lean`: `T4 := (Circle × Circle) × (Circle × Circle)` | Зависит от chart; `roleToModel` — линейная эквивалентность, без поля связи с пизовской динамикой. `SmoothLorentzMetric` — пакет предоставленных данных |
| Минковский объект | `Synthesis/RankCausalCone.lean:29`: `mink4 : ℝ → ℝ → ℝ → ℝ → ℝ`, `a²-b²-c²-d²` | Это форма в четырёх аргументах; отдельного типа `PhysicalCausalAxis` здесь нет |
| e₀ и arrow | `Synthesis/RankCausalConeForcing.lean:36`: `pisot_axis_timelike : 0 < mink4 1 0 0 0`; `rank_modes_spacelike`; `unique_arrow : |psi| < 1`; capstone `rank3_causal_cone_forcing` | `e₀` — обозначение в комментарии для `(1,0,0,0)`. Нет quantified uniqueness времениподобного вектора, отображения из Role, или связи с орбитами `T` |
| Конкретный e₀ другого owner | `Geometry/ExtraRayFrameNoGo.lean`: `timeVector : Fin 4 → ℚ := Pi.single 0 1`, `minkowski : Matrix (Fin 4) (Fin 4) ℚ` | Рациональная версия координатного вектора; не равна по типу `Role`, `TimeIx` или состоянию тора |
| Пизовский оператор | `Dynamics/ToralAutomorphism.lean:12–18`: `TimeIx := Fin 2`, `ZMat2 := Matrix TimeIx TimeIx Int`, `T := !![0,1;1,-1]`; `det_T`, `T_charpoly_quadratic_relation` | `TimeIx` индексирует две компоненты состояния оператора, а не четыре пространственно-временные оси |
| Пизовские числа | `Core/Phi.lean`, `Claims/Time2DPisot.lean`: `phi²=phi+1`, `1<phi<2`, `psi=1-phi`, `|psi|<1` | Собственные значения буквального `T` — `phi⁻¹` и `-phi`, а не `phi` и `psi` |
| Тор | `Dynamics/ToralSFTConjugacyNoGo.lean:31`: `Torus2 := Fin 2 → AddCircle (1 : ℝ)` | Тор состояний не является временной осью; целочисленная матрица индуцирует отображение тора. Полное сопряжение тора с raw GoldenSFT запрещено `torus_not_homeomorphic_goldenSFT` |
| Циклический архив | `Geometry/ArchiveRolePhaseProductCarrier.lean`: `ArchiveRolePhasePoint N := Role → Fin L`; `Geometry/ArchiveRolePhaseGroup.lean`: `ArchiveRolePhaseGroup N := Role → ZMod L`, `archiveRolePhasePointGroupEquiv` | Временная координата-кандидат — `x A : ZMod L`, не сама Role A |
| Перенос | `Geometry/A4DSymRoleCentralDifference.lean:43–56`: `roleStep N r`, `roleTranslatePlus N r x := x + roleStep N r`, обратный перенос | Время не входит в определение; одинаковая алгебра переносов для каждой роли |
| Ориентационные листы | `Orient := Bool`; `Representation/OrientationZoneDescentNoGo.lean`: `flipOmegaPoint (r,o)=(r,!o)`, involutivity и нетривиальность | Нет карты `Orient → {future,past}`. `Omega8` не является тем же типом, что `ArchiveRolePhaseGroup N` |
| История / delay | `Evolution/FeshbachSchurTimeDelayOwner.lean:69–95`: `ArchivePathTerm` с полем `k : Nat`; `tickIndex`, `neumannTerm`, `tick_index_eq_k` | Индекс внутреннего числа обходов; не доказан физический путь `x(k+1)=x(k)+roleStep N A`. Сходимость resolvent не следует из грамматики |
| Пизовское чтение истории | `Evolution/PhiFractalTickDynamics.lean`: `archive_tick_multiplies_by_phi_inv`, `discrete_ladder_closed_form_unit`, `continuous_envelope_restricts_to_ladder`, `continuous_envelope_cocycle` | Owned `ladderAmount k = (phi⁻¹)^k` и вещественная экспоненциальная огибающая; огибающая не есть автоматически физическое пространство-время |
| Составной механизм | `Evolution/StaticToDynamicsOwner.lean`: `static_to_dynamics_owner_closed` | Конъюнкция commutator, числа обходов и отношения лестницы; не добавляет отсутствующей cross-carrier карты |
| Башня | `Geometry/ArchiveRefinementTower.lean`: `archiveProjection`, `archiveProfiniteSystem`, `InverseLimit`, `archive_tower_defines_profinite_object` | Буквальный inverse system конечных множеств с inhabited limit. Не башня совместимых циклических групп времени |
| Tick gauge | `Bridge/InternalConeSpeed.lean`: `FiniteCausalTickSection`; `Bridge/TickGaugeLorentz.lean`: `FiniteLorentzTickGaugeClosure` | Совпадение line/time tick предоставлено полями section; отсутствует связь этих полей с `A`, `Orient` и phase history |

**Результат аудита A2.** Общая категория конечных *помеченных знаковых осей* строится явно, без аргумента «4=4». Но она слабее категории представлений физической причинной истории. На causal-стороне нет интегрированного объекта, объединяющего четырёхосную раму, знак, future/past и пизовский evolution map с законами совместимости. Совместное перечисление этих скаляров в одной конъюнкции такую структуру не строит.

## 3. Полная типизированная диаграмма

В этой секции `I := Fin 4`, `V := I → ℝ`, `e_i := Pi.single i 1` — явная упаковка существующих четырёх аргументов `mink4`, а не обнаруженный новый физический owner. Определим `s_R r := roleSign (roleRoleSigEquiv r)` и `s_I i := if i=0 then 1 else -1`.

```text
Role = Fin 2 × Fin 2 ──roleRoleSigEquiv──≃ RoleSig ──roleSign──→ ℤ
        │ roleFin ≃                                        ↑
        ▼                                                   │ s_R
I = Fin 4 ── i ↦ e_i ──→ V = (Fin 4 → ℝ) ──Q(v)=mink4(v0,v1,v2,v3)──→ ℝ
        │ s_I                    (Q(e_i) = cast(s_I i))
        ▼
        ℤ

ArchiveRolePhasePoint N ──archiveRolePhasePointGroupEquiv──≃ X_N = (Role → ZMod L)
                                                                 │ eval A
                                                                 ▼
                                                                 ZMod L
                                                                 ↑ q_L(k)=k mod L
ArchivePathTerm ──tickIndex──→ ℕ ──natural inclusion──→ ℤ ──────────┘
                                  │ k ↦ F(k)=(p^k,p^(k+1)), p=phi⁻¹
                                  ▼
                         (Fin 2 → ℝ) ──quotient mod ℤ²──→ Torus2
                            T_ℝ ↑                         T̄ ↑
                            F(k+1)=T_ℝ F(k)  [DERIVED]

Omega8 = Role × Orient ──projection──→ Orient = Bool
                                         ⋮ MISSING: orientation representation
                                 {future,past} of the represented causal history

Role A / x(A)-translation ⋯ MISSING: physical representation ⋯ causal e₀ / tick history
```

`q_L` и `F` — явные DERIVED maps. Стрелка от произвольной действительной архивной конфигурации `x` к истории не построена; по отдельной циклической фазе историю восстановить нельзя. `e₀ : V`, `0 : I`, `A : Role`, `p : ℝ`, `T : Matrix (Fin 2) (Fin 2) ℤ` нельзя подставлять друг вместо друга.

Упорядоченность относится к `ℕ`/`ℤ` и выбранному forward semigroup, а не к тору состояний и не к положительности собственных значений всех ветвей. `T` обратим (`det=-1`); contraction сама по себе не означает необратимости полного оператора.

## 4. A3: классификация отождествлений осей

### 4.1. Теорема знаковой уникальности

**DERIVED / SCRATCH-CHECKED.** Пусть `C : Type`, `s_C : C → ℤ`, `c₀ : C`, причём

```text
∀ c, s_C c = 1 ↔ c = c₀,
j : Role → C,
∀ r, s_C (j r) = s_R r.
```

Тогда `j A = c₀`. Доказательство: `s_R A=1`; значит `s_C(j A)=1`; применить единственность положительной метки. Даже биективность и orientation preservation для этого вывода не нужны. Отдельно прямым разбором четырёх пар доказаны `s_R r=1 ↔ r=A` и `s_I(roleFin r)=s_R r`.

**Что это даёт:** необходимое и достаточное положение временной метки у сохраняющего знак *эквивалентного* coordinate frame. **Чего нет в гипотезах:** утверждения, что `C` представляет физические направления конкретной динамики, что `j` — её representation map, что лист Bool — forward arrow.

### 4.2. Все эквивалентности, а не только одна

Для `j : Role ≃ I` сохранение знака эквивалентно `j A=0`: в прямую сторону применить предыдущую теорему; в обратную инъективность исключает `j r=0` при `r≠A`.

Зафиксируем `j₀ := roleFin`. Тогда всякая такая эквивалентность единственным образом имеет вид

\[
j=\tau\circ j_0,\qquad \tau\in\operatorname{Perm}(I),\quad\tau(0)=0.
\]

Это стабилизатор `0`, канонически эквивалентный перестановкам подтипа `{i : I // i≠0}`. На архивной стороне пространственный носитель — `Σ := {r : Role // r≠A}`. Явное перечисление `B,C,D` задаёт его соответствие `SpatialAxis.b,c,d`; оно доказывается разбором Role, не сравнением размеров. Остаток — `S₃` (шесть перестановок).

Если `j` лишь сохраняющая знак функция, а не equivalence, на `B,C,D` возможны произвольные отображения в три отрицательные метки, в том числе коллапсы; это не рамы. Если дополнительно требуется сохранять каждую из четырёх меток ABCD, `roleFin` единственен, но это более сильное условие.

Требование сохранить *только направление времени* не уменьшает `S₃`. Дополнительная ориентация полного упорядоченного базиса оставляет чётные пространственные перестановки (`A₃`). Архивный `Orient=Bool` не доказан ориентацией такого базиса, поэтому автоматически применять это уменьшение нельзя.

### 4.3. Линейные Lorentz frames — другая категория

Для изометрий `Q`, фиксирующих единичный будущий вектор `e₀`, пространственный остаток — `O(3)`; при дополнительной полной ориентации — `SO(3)`. Это классификация линейного пространства, не действие на конечной решётке: произвольное вращение не обязано сохранять узлы и stencil.

Если требуется только сохранение `Q` и будущего конуса, `e₀` вообще не фиксирован. Буквальный rational boost даёт

\[
B e_0=(5/3,4/3,0,0),\quad Q(B e_0)=1,\quad B^T\eta B=\eta.
\]

Owner `ExtraRayFrameNoGo.rationalBoost_preserves_minkowski`, `boostedTime_unit`, `spatialProjector_moves` показывает это без предельных рассуждений. Следовательно, «единственный плюс среди меток базиса» нельзя заменить на «метрика и time orientation выделяют единственный времениподобный вектор». Нужна различённая физическая ось или observer field вместе с правилом её представления.

## 5. A4: развёртка времени

| Кандидат | Точное содержание | Что действительно имеется / чего не хватает |
|---|---|---|
| `ℤ → ZMod L` | `q_L(k)=k mod L`, `q_L(k+1)=q_L(k)+1`, kernel `Lℤ` | Канонический algebraic lift стандартного ориентированного cyclic generator; первые два закона и неинъективность проверены Lean. Физическая интерпретация не следует из quotient |
| Фаза + winding | `k = r+Lw`, `0≤r<L`, `w∈ℤ`; `(r,w) ↦ (r+1,w)` до границы, `(L-1,w) ↦ (0,w+1)` на границе | Эквивалентно `ℤ` по делению с остатком. Winding содержит новую информацию, которую одна фаза не хранит |
| Ориентированные пути | Lift пути из `0` с каждым ребром `+1` уникален: endpoint lift после `k` рёбер равен `k` | Требуется путь/число шагов и начальная lifted point. Вершина в цикле сама это не задаёт |
| Имеющийся delay history | `ArchivePathTerm.k : ℕ`, successor и число архивных обходов; `ladderAmount k=p^k` | Самый малый уже-owned неограниченный forward index. Однако отсутствует закон «один внутренний обход = один Role-A phase step» |
| `archiveProfiniteSystem` | Coherent threads через конечные `ArchivePoints N`, surjective bonding maps | Owned на уровне множеств. Нет совместимого с этими bonding maps action временного generator; это не развёртка нужного цикла |
| Вещественная огибающая | `envAmount A0 t = A0 exp(-t log phi)` с restricted ladder и cocycle | Owned analytic extension скалярного readout, а не доказанная замена архивного времени на `ℝ` или глобального носителя на `ℝ×T³` |

Термин «universal cover» требует аккуратности: дискретное множество `ZMod L` само по себе не имеет здесь топологического universal cover `ℤ`. Имеется quotient групп; при оснащении ориентированными рёбрами цикла — covering graph бесконечной цепью, а после геометрической реализации — обычная развёртка окружности. Для `L=2` необходимо сохранять ориентированные/помеченные рёбра; простой неориентированный граф схлопывает различие двух шагов.

**Почему существующая profinite-башня не решает задачу.** Для unit-generator-compatible homomorphism `ZMod M → ZMod L` необходимо `L | M`: образ соотношения `M·1=0` требует `M·1=0` в целевой группе. Соседние `L=N+2`, `M=N+3` этого не удовлетворяют. Даже для буквального enumerated archive projection `Fin 81 → Fin 16` на первом переходе compatibility с successor нарушается на `80`: сначала wrap `80↦0`, затем projection даёт `0`; сначала projection `80↦0`, затем successor даёт `1`. Это показывает предел *данных bonding maps*, не запрещает строить другую башню по кратностям. Такая новая башня всё равно не выбирает физическую ориентацию; её компактный completion нельзя молча назвать `ℤ`.

**Почему `L→∞` недостаточно.** Owned forward difference имеет масштаб `L`, то есть mesh `1/L`. Окружность с `L` узлами при этом имеет фиксированный период `1`; refinement не увеличивает её длину. Предел `E₁(L)→2π` согласован с фиксированным периодом и не является decompactification. Фиксировать другой шаг и наращивать физический период — отдельный закон масштаба.

**Минимальный честный результат.** Для forward dynamics использовать уже-owned `ℕ`, с явным чтением `q_L`; для двусторонней истории — algebraic group completion `ℤ`. Это математически достаточно для устранения цикличности индекса, но ещё не theorem о физическом времени. Если задан только congruence modulo L, lifts `k↦(1+mL)k` имеют одинаковую фазу и одинаковое направление при `m≥0`; требование одного поднятого ребра на один tick устраняет эту неоднозначность. Его нельзя выводить из одной лишь ориентации. При уже заданном ladder rate один tick зафиксирован на стороне истории; остаётся доказать соответствующее шаговое чтение архивной геометрии.

## 6. A5: сильнейшая проверяемая слабая связь

### 6.1. Два точных фактора одного индекса

Положим `p := phi⁻¹`. Из `phi²=phi+1` следует `p²+p=1`, `0<p<1`. Для буквального `T=[[0,1],[1,-1]]` его вещественная реализация удовлетворяет

\[
T_{\mathbb R}(1,p)=(p,1-p)=p(1,p).
\]

Определим без подгоночных параметров

\[
F(k)=(p^k,p^{k+1}),\quad k\in\mathbb N.
\]

Тогда

\[
F(k+1)=T_{\mathbb R}F(k),\qquad q_L(k+1)=q_L(k)+1.
\]

Это **DERIVED** точная semiconjugacy successor с устойчивой орбитой `T`, одновременно с quotient на архивный цикл; равенство вещественного шага с cast буквального `T` и recurrence проверены в Lean-приложении. Поскольку `0<p<1`, первая компонента строго убывает, и `F` инъективно на `ℕ`. На своём образе это точное представление forward history; на весь `ℝ²` или весь тор оно не претендует. Нормировка `(1,p)` соответствует уже-owned unit ladder `ladderAmount 0=1`, но не выбирает физическое состояние материи.

Модульное чтение `π : ℝ² → (ℝ/ℤ)²` также даёт `πF(k+1)=T̄πF(k)`, поскольку коэффициенты `T` целые. Это одна явно построенная орбита; нет completeness, onto coding тора, Markov partition или типизированного физического coupling к `e₀`. Для `k∈ℤ` тот же результат продолжается через целые степени `p^k`, поскольку `p≠0`; это математическое продолжение, не owned архивные отрицательные Neumann-индексы.

Главная положительная находка: развёртке доступен реальный операторный intertwiner, а не только похожая нумерация тиков. Главная граница: в этой формуле **Role A отсутствует**. Подстановка `A` как физической оси не следует из верности формулы.

### 6.2. Почему циклическое чтение теряет эту связь

Если бы `F` факторизовалось как `g ∘ q_L`, то `F(L)=F(0)`, откуда `p^L=1`, противоречие `0<p<1`, `L>0`. То же доказательство запрещает factorization unit ladder `k↦p^k` через одну циклическую фазу. Это точное obstruction для ненулевого contraction readout; нулевой readout остаётся тривиальным.

Для произвольного invertible dynamics `V : Y ≃ Y` отображения `f : ZMod L → Y`, удовлетворяющие `f(a+1)=V(f(a))`, классифицируются выбором `y₀` с `V^L y₀=y₀`: положить `f([k])=V^k y₀`. На вещественном `T` единственная такая точка — ноль, поскольку оба eigenvalues не корни единицы. На торе есть периодические точки, поэтому запрещать все cycle-to-torus semiconjugacies было бы неверно. Они представляют лишь периодические орбиты, не полную пизовскую историю.

Обратный глобальный factor `g : Torus2 → ZMod L` с `g(T̄x)=g(x)+1` невозможен даже без continuity: `T̄0=0` вынуждает `g(0)=g(0)+1`, противоречие `L≥2`. Это не запрещает кодировать отдельную непериодическую орбиту или использовать другие целевые действия с fixed points.

### 6.3. Запрещённое сопряжение: точное доказательство

На конфигурациях `X_N` перевод `u_A(x)=x+roleStep N A` удовлетворяет `u_A^L=id`. На полях pullback `U_A f(x)=f(u_A x)` также `U_A^L=I`.

Для матрицы `T` положим `v=(1,-phi)`. Тогда

\[
T_{\mathbb R}v=-\phi v,\quad v\ne0,\quad \phi>1.
\]

Если `T^L=I`, то `(-phi)^L=1` на `v`; абсолютные величины дают `phi^L=1`, противоречие. На торе `T̄^L=id` означало бы `(T^L-I)x∈ℤ²` для каждого `x∈ℝ²`; непрерывный линейный образ связного пространства в дискретной решётке тогда нулевой, значит `T^L=I`, то же противоречие.

В любой общей категории, где заявлено invertible `J` и действительно типизируется `J U_A J⁻¹=T`, возведение в L-ю степень даёт `T^L=I`. Значит такое сопряжение невозможно. Это obstruction порядка операторов, а не сравнение мощностей носителей. Сначала необходимо вообще указать, является ли `T` matrix map, torus automorphism или induced field operator; произвольное смешение этих типов уже некорректно.

Отрицательный expanding eigenvalue `-phi` переворачивает знак собственного вектора на каждом шаге. Поэтому forward tick нельзя определять как «положительный expanding eigenvector на каждом шаге». Переход к `T²` убирает этот flip, но меняет шаг и сам требует закона соответствия. Доступная stable-line semiconjugacy использует положительный eigenvalue `p` и этой подмены не делает.

## 7. Недостающая предпосылка и критерий остановки

Чтобы получить требуемое «A — конечный архивный представитель физической времениподобной оси», нужны следующие **законы представления**, а не новая численная константа:

1. **Axis provenance:** конкретный causal history/observer carrier с выделенным будущим направлением и representation архивных направлений в нём; доказательство, что знак Role действительно является pullback его причинной структуры на выделенной раме. Нельзя заменить это выбором `mink4` с уже подписанными аргументами.
2. **Orientation provenance:** карта архивного sheet flip в reversal будущего/прошлого этого представления, с commuting law. Если задан equivariant isomorphism двух свободных `Z₂`-torsors без выбранной точки, остаются два варианта. Но сами target torsor и его relation к dynamics сейчас не предъявлены, поэтому утверждение «остался только один бит» преждевременно.
3. **Clock/phase provenance:** закон, по которому наблюдаемая архивная A-фаза истории после одного owned tick увеличивается на единицу, и lift сохраняет число тиков/направление; нулевая фаза/начальная точка оговаривается явно. Прямое определение `q_L(k)=k mod L` даёт формальный model readout, но ещё не равенство с actual archive readout данной истории.

Эти законы должны быть построены из исходного механизма либо приняты как явно обозначенная representation premise. Формально создать structure с полями этих законов можно; населённость этой structure из текущих owners — и есть отсутствующий theorem, а не его доказательство.

Это **MISSING**, не глобальный `CAUSAL-TIME-ROLE-IDENTIFICATION-NOGO`: построить совместимую модель с такими данными возможно; никакого противоречия самого слабого моста не получено. Доказанные NO-GO относятся к сильному конечному сопряжению, циклическому contraction readout и frame-independent выбору вектора из одной метрики.

`TIME-UNWRAPPING-PREMISE-REQUIRED` не выбран как главный verdict: блокер возникает раньше физической развёртки, в совместном representation. `TIME-AXIS-OWNED-SPATIAL-FRAME-NONUNIQUE` тоже не подходит: owned только coordinate time image, а не physical time representation. Поэтому **Stage A terminally incomplete на данной базе; Stage B остановлен по условию задания**.

## 8. Замороженный Hodge-слой и остановленная Stage B

Это аудит доступных входов и незапущенных требований, не условное выполнение Stage B через ручной выбор времени.

| Вход | Буквальный owner | Допустимое использование |
|---|---|---|
| Cochain carrier | `Geometry/ArchiveCubicalDifferential.lean`: `ArchiveCochainBasis N := X_N × ArchiveFockState`, `ArchiveCochain N := ArchiveCochainBasis N → ℝ` | Геометрическая Fock fibre, не выбранное физическое species/state |
| CAR/Hodge | `ArchiveHodgeCARDirac.lean`: `hodgeCodifferential`, `hodgeCarDirac`, `hodgeCarDirac_self_adjoint`; `ArchiveHodgeCARDiracSquare.lean:570`: `hodgeCarDirac_sq` | `d=Σc†∇⁺`, `δ=-Σc∇⁻`, `D_H²=Δ_difference⊗I`; вопрос hopping/difference не переоткрывается |
| Kernel | `ArchiveHodgeCARDiracKernel.lean:365`: `hodgeCarDirac_kernel_finrank` | Ровно 16, без physical vacuum selector |
| Spatial restriction | `ArchiveHodgeCARDiracShell.lean:143`: `hodgeCarDirac_sq_spatial_of_axisInvariant` | На cochains, инвариантных вдоль A; это не evolution law и не равенство со случайной fixed-time compression |
| First shell | тот же файл: `shellCochain_eigen`, `spatial_shell_rank` (607), `spatial_shell_rank_l2` (685), `shellEnergy_tendsto_two_pi` | `D_H²ψ=E₁²ψ`, span rank 96 при `L≥3`; при `L=2` cosine span rank 48. Полнота всей eigenspace здесь не заявляется |
| Permutations | `Geometry/RoleFockPermutation.lean`: `perm_conj_creation`, `perm_conj_annihilation`, `signedTransport_preserves_degree` | Полное signed `Perm Role` действие уже есть. Оно не превращает time/space swap в симметрию фиксированного знака |
| Twists | `Geometry/ArchiveTwistedHodgeDirac.lean`: `hodgeCarDiracTwisted_sq`, `hodgeCarDiracTwisted_self_adjoint` при соответствующих holonomy hypotheses | Generic family сохраняется; нового `pi₀ ↦ H_pi₀` нет и задача его не требует |
| Metric carrier | `Geometry/A4DRolePairMetricCarrier.lean`: `MetricCarrier N`, `metricCarrierEquiv`, `symmetricShearLift`, `pureSymmetricShear_not_exterior` | Четыре диагональных и шесть независимых симметричных компонент. Это не Lorentz signature/provenance и не stress variation |

**Conditional Hamiltonian/action construction — BLOCKED.** `|D_Σ|`, `D_Σ²`, doubling и transfer operators не выбираются как физическая энергия. Само положительное spectral square root не доказало бы energy provenance. Новое действие `S[N,Nᶦ,h,ψ]` здесь не конструируется: это было бы запрещённым обходом Stage A.

**Metric variation — BLOCKED.** Нет построенного в этой работе единого действия, от которого получены `T₀₀,T₀ᵢ,Tᵢⱼ`; не задаются независимо ни значения компонент, ни знаки/нормировки lapse/shift variations. Наличие матричного metric carrier не есть зависимость matter operator от метрики. Старый research-файл `A4D_CAR_HODGE_METRIC_ACTION.md` содержит исторический blocker о недостающем differential; literal differential теперь есть. Этот старый blocker не переносится в вывод данной работы.

**First-shell stress calculation — BLOCKED.** Точный доступный spectral calculation: каждая построенная `shellCochain` имеет eigenvalue `E₁(L)²` для квадрата Hodge; линейность даёт то же на всём построенном span. Это не утверждение `T₀₀=E₁`, `T₀₀=E₁²` или `T₀ᵢ=kᵢ`. Без energy/current/variation owner физический stress одной моды, пары и mixed projector не определён. Отсутствие определения не означает нулевой stress.

**State-selection boundary.** Отдельно остаются operator stress, expectation в произвольной моде, expectation в симметричной паре, normalized shell-projector state и физическое правило его занятия. Проектор на построенный 96-мерный span математически допустим; считать его проектором на всю lowest eigenspace требует completeness/minimality bridge, а считать `P/96` физической материей — occupation/preparation rule. Ни то ни другое не следует из rank theorem.

Если будущий stress owner будет permutation-covariant и momentum-odd, соответствующие симметрии состояния смогут дать нулевой средний flux и isotropic spatial expectation. Это логические требования к ещё не построенному owner, не нынешний расчёт. Даже из `Tᵢⱼ=p δᵢⱼ` не следует `p=ρ/3`: требуется дополнительная trace/scaling identity для того же действия. Поэтому `p=ρ/3` в данной синтезе **unsupported**, а не выведено из isotropic occupation.

## 9. Gravity-coupling boundary

| Владелец | Реальное заключение | Что не закрывает |
|---|---|---|
| `D0-HODGE-LINKS-001` | `formal_support.csv` связывает cubical differential/Cartan, `SceneSourceStratification`, `SignlessSignedCommonCarrier`, `A1RieszMismatch` | Общий claim ID не строит cross-carrier map archive matter → gravity source |
| Mixed/parent Ward | `Gravity/A4DParentWardStressDescent.lean`: `centeredRoleDivergence_zero_of_parentWard` | Parent Ward, auxiliary EOM, coframe EOM и constraint compatibility входят в hypotheses; не получены из нового matter action |
| `finiteResponse` | `Gravity/A4DLinearizedMetricResponse.lean:76`: `LocalSymRoleField N → LocalSymRoleField N`, Euclidean centered finite response, gauge nullity и соответствующие adjoint identities | Это не Lorentz/nonlinear Einstein tensor. Уже `finiteResponse_zero` при `N=0` показывает отдельный Nyquist boundary centered stencil |
| A1 scene / Riesz | `Gravity/A1RieszMismatch.lean`: `KPlus := ker BPlusLin`, bare block-scalar Riesz mismatch на scene edge cochains над `ℚ` | Не local Role-phase stress; не physical leakage theorem |
| Common-carrier `U` | `Geometry/SignlessSignedCommonCarrier.lean`: `U`, `ULin`, `U_isometry`, `ker_BPlus_iso_ker_BMinus_perp` | Здесь `U` — конкретная карта scene edge carrier, а не универсальное пространство и не archive time translation `U_A`; она не отображает local matter stress в scene gravity |
| Source stratification | `Geometry/SceneSourceStratification.lean`: signed source/kernel relations на `SceneC1` | Source class не равна Lorentz symmetric stress или физическому TT-sector |

Уравнение `finiteResponse N h = κ • T_N` станет формально типизируемым **если** независимо предоставлен `T_N : LocalSymRoleField N`. Сейчас это ещё не полученный matter tensor. Если evolution живёт на `ℕ×X_Σ`/`ℤ×X_Σ`, нужен закон сравнения с finite cyclic site carrier; нельзя просто сделать stress периодическим. Для A1 дополнительно нужен явный map между field tensor carrier и scene edge carrier, с совместимостью источников и Ward identities. Даже такое typing не доказывает sourced Einstein equation или её background solution. Никакие `Λ`, числовая подгонка, TT/perturbation physics не добавлялись.

## 10. Десять отрицательных контролей

| № | Контроль | Результат / граница теста |
|---|---|---|
| 1 | Поменять A и B | Нарушает `s_R A=+1`, `s_R B=-1`; algebraic CAR permutation существует, но не сохраняет фиксированную signature structure. Проверяется значениями владельца |
| 2 | Развернуть время | `k↦-k` сохраняет модульную quotient structure при инверсии generator и Lorentz sign, но меняет forward arrow; `p^k↦p^-k` растёт. Архивный Bool flip не связан с этим законом — exact missing orientation premise |
| 3 | `J U_A J⁻¹=T` | NO-GO по порядку, доказательство §6.3 |
| 4 | Оставить только cyclic phase | `q_L(0)=q_L(L)`, но `p^0≠p^L`; contraction history не факторизуется. `L→∞` с mesh `1/L` сохраняет compact period |
| 5 | Metric-preserving frame move | Owned rational boost сохраняет `η` и меняет `spatialProjector`; Hadamard witness аналогично меняет Euclidean background projector. Независимость projector от frame не получена |
| 6 | Одна momentum mode против ± пары | Spectral eigenvalue одинаков; symmetry содержания различна. Проверяемый stress/current отсутствует: тест физического `T₀ᵢ` **BLOCKED**, значение 0 не присвоено |
| 7 | Anisotropic против isotropic occupation | Оба выбора допускает один и тот же shell span. Rank/eigenvalue их не различают; stress test **BLOCKED** до action/variation owner |
| 8 | Неверное metric coupling | Любое объявление stress без вариационной зависимости одного действия не проходит критерий B6. Если functional вообще не зависит от h, его h-derivative нулевой; этого нельзя подменять желаемым stress. Проверка конкретного coupling **BLOCKED**, поскольку его не строили |
| 9 | Произвольные веса состояния | На одном shell допустимы разные нормированные веса; оператор и его ранг их не выбирают. Проверка state-selection gate не пройдена; численные stress averages **BLOCKED** |
| 10 | `L=2` | Owned `firstShellMomentum_collapse`, `shellSin_eq_zero_l2`, `spatial_shell_rank_l2`: ± метки совпадают, real rank 48. Формулу rank 96 и отдельные ± occupations сюда переносить нельзя |

Контроли 6–9 не помечаются пройденными физическими испытаниями: это зависимые Stage-B проверки, остановленные на входе. Такой статус сохраняет строгий порядок задачи.

## 11. Ответы на 14 итоговых вопросов

| № | Вопрос | Ответ на зафиксированном SHA |
|---|---|---|
| 1 | Role A канонически равна физическому e₀? | Нет theorem физического representation. Каноническое coordinate `A↦0` имеется |
| 2 | Какая theorem вынуждает identification? | `signature_map_forces_A` при typed signature-preserving map и unique positive target label. Она не доказывает physical provenance своих гипотез |
| 3 | Остаточная пространственная свобода? | `S₃` для unsigned labelled frames; `A₃` при дополнительной ориентации полного базиса; `O(3)`/`SO(3)` для линейных изометрий, фиксирующих e₀. Time orientation одна e₀ среди boosted frames не фиксирует |
| 4 | Точный объект развёртки? | Уже-owned forward index `ℕ`; derived quotient `k↦k mod L`; двусторонний algebraic lift `ℤ`, эквивалентный phase+winding. Physical readout law missing |
| 5 | Связь с Pisot evolution? | Точная stable-line semiconjugacy `F(k)=(p^k,p^(k+1))`, `F(k+1)=TF(k)`; после quotient — orbit map в Torus2. Не finite-cycle conjugacy и не full torus coding |
| 6 | Единый finite Lorentz matter action/Hamiltonian? | Не построен: Stage B заблокирован |
| 7 | Genuine lapse/shift/metric dependence? | Для целевого единого объекта не установлена |
| 8 | Все T-компоненты вариации одного объекта? | Нет, такого variation owner здесь нет |
| 9 | Stress одной first-shell eigenmode? | Не определён этим результатом. Owned только eigenvalue `E₁²` у `D_H²` |
| 10 | Stress isotropic shell projector? | Не определён. Mathematical normalized projector не заменяет functional/state-selection provenance |
| 11 | `p=ρ/3`? | Unsupported в текущей цепочке; isotropy сама не даёт trace relation |
| 12 | State-selection premise? | Occupied sector, normalization/occupation weights и physical preparation; pure state требует дополнительных данных внутри degeneracy |
| 13 | Можно связать stress с gravity без нового моста? | Нет. Local finite carrier допускает условную запись при данном `T_N`; unwrapped-time comparison и scene A1 coupling не построены |
| 14 | Точный blocker перед Einstein-type source equation? | Первым — physical axis/orientation/clock representation. Далее — единое matter action с variation/Ward, state selector, сопоставление source carrier и background gravity owner; finiteResponse сам не Lorentz Einstein tensor |

## 12. Lean handoff и проверка

Изолированная проверка выполняется из `03_FORMALIZATION` командой `lake env lean /tmp/A4DTimeRoleHandoff.lean` с pinned `leanprover/lean4:v4.30.0` и существующим cache. Код ниже воспроизводим: сохранить его во временный файл и запустить указанную команду. Это проверка перечисленных лемм, не полная пересборка репозитория и не promotion физического claim. Canonical `D0.All`, formal_support, generated views, manifest, STATUS и Q4/Q5/Q6 не менялись.

Весь код приложения не использует `sorry`, `admit` или новые axioms. `#print axioms` отделяет стандартные Lean foundations от запрещённой недоказанной physical premise. Развёрнутые классификация frames, winding equivalence и no-go из §§4–6 имеют математические доказательства выше; они не выдаются за интегрированные Lean owners.

Дальнейшая формализация должна сначала определить конкретный representation carrier и получить inhabitant законов §7. Добавление `sameAxis : Prop` и поля `proof : sameAxis`, либо structure с `j A=e₀` на входе, не закрывает Stage A. Stage-B теоремы допустимы только после этого шага.

### Проверенный изолированный код

```lean
import D0.Geometry.ArchiveRoleEquivalence
import D0.Geometry.ArchiveRolePhaseGroup
import D0.Bridge.T4LocalRoleFrame
import D0.Claims.Time2DPisot
import D0.Dynamics.ToralAutomorphism

namespace A4DTimeRoleHandoff
open D0 D0.Geometry

def archiveSign (r : Role) : ℤ := roleSign (roleRoleSigEquiv r)
def coordinateSign (i : Fin 4) : ℤ := if i = 0 then 1 else -1

theorem archive_positive_iff (r : Role) : archiveSign r = 1 ↔ r = A := by
  rcases r with ⟨a,b⟩
  fin_cases a <;> fin_cases b <;>
    norm_num [archiveSign, roleRoleSigEquiv, roleSign, A, B, C, D]

theorem roleFin_preserves_sign (r : Role) :
    coordinateSign (D0.Bridge.roleFin r) = archiveSign r := by
  rcases r with ⟨a,b⟩
  fin_cases a <;> fin_cases b <;> rfl

theorem signature_map_forces_A {Axis : Type*} (sign : Axis → ℤ) (e0 : Axis)
    (uniquePositive : ∀ a, sign a = 1 ↔ a = e0)
    (j : Role → Axis) (preserve : ∀ r, sign (j r) = archiveSign r) :
    j A = e0 := by
  apply (uniquePositive (j A)).mp
  rw [preserve]
  rfl

def phase (N : ℕ) (k : ℤ) : ZMod (archiveFibers N) := k

theorem phase_forward (N : ℕ) (k : ℤ) :
    phase N (k + 1) = phase N k + 1 := by simp [phase]

theorem phase_period (N : ℕ) (k : ℤ) :
    phase N (k + (archiveFibers N : ℤ)) = phase N k := by simp [phase]

theorem phase_not_injective (N : ℕ) : ¬ Function.Injective (phase N) := by
  intro h
  have heq := h (phase_period N 0)
  have hp : (0 : ℤ) < archiveFibers N := by unfold archiveFibers; omega
  omega

theorem phi_inverse_eigen_relation : (phi⁻¹ : ℝ)^2 + phi⁻¹ = 1 := by
  have hpos : phi ≠ 0 := ne_of_gt (lt_trans (by norm_num) D0.Claims.phi_bracket.1)
  field_simp
  nlinarith [D0.phi_sq]

theorem positive_contraction_not_periodic (a : ℝ) (ha : 0 < a) (ha1 : a < 1)
    (L : ℕ) (hL : 0 < L) : a ^ L ≠ 1 := by
  exact ne_of_lt (pow_lt_one₀ ha.le ha1 (Nat.ne_of_gt hL))

def pisotRealStep (v : Fin 2 → ℝ) : Fin 2 → ℝ := ![v 1, v 0 - v 1]

theorem pisotRealStep_is_T (v : Fin 2 → ℝ) :
    pisotRealStep v = fun i => ∑ j : Fin 2, (D0.Dynamics.T i j : ℝ) * v j := by
  funext i
  fin_cases i <;> simp [pisotRealStep, D0.Dynamics.T, Fin.sum_univ_two, sub_eq_add_neg]

noncomputable def stableReadout (k : ℕ) : Fin 2 → ℝ := ![(phi⁻¹)^k, (phi⁻¹)^(k+1)]

theorem stableReadout_forward (k : ℕ) :
    pisotRealStep (stableReadout k) = stableReadout (k+1) := by
  funext i
  fin_cases i
  · simp [pisotRealStep, stableReadout]
  · change (phi⁻¹)^k - (phi⁻¹)^(k+1) = (phi⁻¹)^((k+1)+1)
    simp only [pow_succ]
    linear_combination -(phi⁻¹)^k * phi_inverse_eigen_relation

#print axioms pisotRealStep_is_T
#print axioms stableReadout_forward
#print axioms archive_positive_iff
#print axioms roleFin_preserves_sign
#print axioms signature_map_forces_A
#print axioms phase_forward
#print axioms phase_period
#print axioms phase_not_injective
#print axioms phi_inverse_eigen_relation
#print axioms positive_contraction_not_periodic
end A4DTimeRoleHandoff
```

Результат проверки: **exit code 0**, все 10 лемм приняты. `#print axioms` сообщает только `propext`, `Classical.choice`, `Quot.sound` (у части лемм — их подмножество); `sorryAx` отсутствует. SHA-256 приведённого Lean-файла: `747c746902764e3e20cb70a67ba775feb0484b427f5ba35755066200c7949683`.

### Контроль полноты выдачи

Проверены 32 явно указанных пути владельцев; все присутствуют. Мемо содержит все 14 итоговых ответов и статусы всех 10 отрицательных контролей. Полная сборка `D0.All` и lifecycle promotion не выполнялись: это research memo, новые theorem declarations находятся только в воспроизводимом приложении.

## 13. Терминальный результат

```text
STAGE A: CAUSAL-TIME-ROLE-INTERTWINER-MISSING
STAGE B: NOT REACHED — dependency gate closed
```

Вторая строка — отметка неприменимости Stage B, а не один из её verdicts о построенном stress. Имеется точная координатная sign theorem, классификация spatial frames и слабая semiconjugacy истории с устойчивой пизовской орбитой. Отсутствует физический axis/orientation/clock representation. До его получения единое matter action, metric variation, shell stress и Einstein-type source equation не заявляются.
