# D0 Level-II — Post-PR-29 Work Plan

**Date:** 2026-09-20
**Author:** Accio (post-PR-29 review/audit study)
**Scope:** План работы для собственного контура (workers + reviewer cycle), **без** дорогого исследовательского агента (его A1-мемо идёт параллельно отдельным каналом).

**Входные управляющие артефакты (PR #29, `cbfcb72`):**

- `02_REGISTRY/frontier/LEVEL2_TRUTH_REPAIR_01.md` — GREEN/AMBER/RED аудит после Brown S3 merge
- `02_REGISTRY/frontier/LEVEL2_WORKER_QUEUE_AFTER_TRUTH_REPAIR.md` — очередь для обычных воркеров (W-B1…W-I1)
- `02_REGISTRY/frontier/RESEARCH_BRIEF_A1_VARIATIONAL_BIANCHI.md` — бриф **только** для дорогого агента (не меня)

**Текущее состояние (обновлено по завершении Phase 0, Phase 1, Phase 2, Phase 3, Phase 4):**

| Поле | Значение |
|---|---|
| Локальная ветка | `main` |
| HEAD локально | `aefc450` (коммиты PR #29 `cbfcb72` + все таски W-I1..W-D4 + A1-T1..A1-T6 влиты) |
| origin/main | `d394ebda8` |
| Выполненные задачи | **Phase 0** (D1/D2), **Phase 1** (W-I1, W-A0b, W-B1, W-C1, W-D1, W-D2, W-B2), **Phase 2** (W-D3, W-D4), **Phase 3** (W-A1), **Phase 4** (Reviewer cycle #2 / Truth Repair #2) |
| Claims закрытые | `D0-METRIC-SPECTRAL-STAGE-001`, `D0-STAGE-INTER-STAGE-BRIDGE-001`, `D0-GRAVITY-VARIATIONAL-A2-TYPES-001`, `D0-CLIFFORD-THREE-INDEPENDENT-FAMILIES-001`, `D0-CARRIER-CENSUS-001`, `D0-ARCHIVE-CAR-DIRAC-OWNER-001`, `D0-ARCHIVE-CAR-DIRAC-SQUARE-001`, `D0-ARCHIVE-PRODUCT-SPECTRUM-CONVERGENCE-001`, `D0-CLIFFORD-SINGLE-GAUGE-SECTOR-001`, `D0-ARCHIVE-PSEUDOINVERSE-TWIST-OWNER-001`, `D0-ARCHIVE-TWIST-DISPLACEMENT-BOUND-001`, `D0-ARCHIVE-CONCRETE-SPECTRAL-PROPINQUITY-001`, `D0-ARCHIVE-LATREMOLIERE-TORUS-INSTANTIATION-001`, `D0-A2-COMPENSATOR-NOETHER-RESEARCH-001` |
| Валидаторы | `validate_repo.py` PASS warnings=0, `claim_scope_lint.py` clean, `lake build D0.All` 0 errors |
| Следующие этапы | **Phase 5 (Level-II Wave 3)**: W3-C1 (Common Carrier `RESEARCH_BRIEF_C1_COMMON_CARRIER.md`), W3-D1b (CAR Dirac Spectral), W3-G1 (Coupling on Common Carrier) |

---

## Phase 0 — Sync + дозакрытие хвоста Wave 1

**Цель:** подтянуть локальный main до `cbfcb72` (PR #29) и довести `research/l2-d1-d2-spectral-stage` до merge.

**Шаги:**

1. `git fetch origin main`
2. На ветке `research/l2-d1-d2-spectral-stage`:
   - Перебазировать (или merge) поверх `origin/main` (`cbfcb72`)
   - Убедиться, что `MetricSpectralStage.lean` собирается (`lake build D0.All`)
   - Перенести изменения в `02_REGISTRY/claims.csv`: добавить два ряда
     - `D0-METRIC-SPECTRAL-STAGE-001` с реальным exported theorem (например, `E_n(ι_n(a)) = a` или эквивалентный conditional-expectation statement)
     - `D0-STAGE-INTER-STAGE-BRIDGE-001` с явным bridge statement
   - Обновить `03_FORMALIZATION/D0/TheoremLedger/ClaimMap.lean` соответствующими `@[reducible]`/theorem-обёртками, как требует post-truth-repair дисциплина (см. PR #29, который правил именно `ClaimMap.lean`)
3. Прогнать `python3 tools/validate_repo.py` — должно остаться PASS warnings=0
4. Открыть PR `research/l2-d1-d2-spectral-stage → main`
5. В описании PR строка ровно в этой форме:
   > Literal exported theorem: `<math-precise statement of what the Lean proposition proves>`.
6. Ревью по правилу из `LEVEL2_TRUTH_REPAIR_01.md` §"Reviewer acceptance rule"

**Exit criteria Phase 0:**
- HEAD = `cbfcb72` + D1/D2 merge commit
- 860 claims (858 + 2 D1/D2)
- `validate_repo.py` PASS, `lake build` green

---

## Phase 1 — Параллельные воркер-таски (W-B1, W-B2, W-C1, W-D1, W-D2, W-A0b, W-I1)

**Цель:** закрыть AMBER → CORE продвижения и GREEN-обогащение материала. Каждый таск самодостаточен, может идти параллельно отдельным воркер-агентом.

**Правило приёмки (для ревьюера после каждого PR):**
> Каждый load-bearing claim в PR должен иметь фразу **«Literal exported theorem: ⟨Lean proposition⟩»**.
> Если финальную registry note нельзя скопировать дословно из literal exported proposition — claim возвращается на PROOF-TARGET / FORMALISM / NO-GO согласно таблицам ниже.

### 1.1. W-I1 — инструмент: claim-scope guard (сначала)
**Branch:** `tooling/l2-claim-scope-guard`
**Продукт:** неавторский lint, **warning-only** (не hard fail) с эвристиками:
- owner theorem = `rfl`/arithmetic, а note содержит «spectrum» / «kernel» / «Lie» / «convergence» / «unique»
- claim release = CORE, но theorem target = константа, определённая строкой выше
- module comments рекламируют operator equality, отсутствующую в theorem type
**Где живёт:** `tools/claim_scope_lint.py` + интеграция в `validate_repo.py` (как warning-стадия до hard fail)
**DoD:** report-only, не заменяет reviewer judgment; запускается в CI

### 1.2. W-A0b — landing zone для дорогого агента (параллельно с A1-мемо)
**Branch:** `research/l2-a0b-variational-types`
**Не решает концептуальную A1.** Только типы:
- edge-variable space, symmetric-matrix embedding, measure carrier, pairings
- `S_A2(h, ρ) := 2 * Σ_{i<j} h_ij² / (ρ_i ρ_j)` в Lean для произвольного `SimpleGraph`
- fixed-ρ gradient formula `G_A2^{ij} = 4 h_ij/(ρ_i ρ_j)`
- raw divergence formula `(Div G_A2)_i = 4 d_i(M)`
- определения `M_ij`, `d_i(M)`, `D_M`, `L_M` и точное completion identity `G_A2 = 4 D_M − 2 (2 L_M)`
- **Запрещено:** называть `2 L_M` физическим variational response

**DoD:** готовый Lean landing zone, в который дорогой агент сможет положить либо `G_phys`-формулу, либо строгий no-go theorem

### 1.3. W-B1 — реальные family subspaces S₁, S₂, S₃
**Branch:** `research/l2-b1-explicit-family-subspaces`
**Inputs:** `D0.Algebra.SedenionClifford8`, `D0.Algebra.SedenionBrownS3`, `D0.Algebra.CliffordThreeFamilies`
**Что строим:**
1. Реальный source carrier `V` над комплексификацией Clifford rep
2. `S₁` = explicit span/ideal из конкретного проектора/базиса
3. Brown order-3 оператор `P_ψ` на `V`
4. `S₂ := P_ψ(S₁)`, `S₃ := P_ψ²(S₁)`
5. Размерности из реальных subspaces, не из констант `semiSpinorDimPerGen/fullGenDimPerGen`
6. Direct-sum independence: `finrank(S₁ ⊔ S₂ ⊔ S₃) = Σ finrank`, или zero-intersection theorems

**Negative controls:**
- `S₂ := S₁` должно ломать rank theorem
- Не-Brown генератор не должен автоматически наследовать вывод

**DoD:** `D0-CLIFFORD-THREE-INDEPENDENT-FAMILIES-001` → `LEAN_PROVED`, где literal theorem содержит фактические subspaces + rank statement. **`Generation := Fin 3` запрещён как evidence**

### 1.4. W-B2 — реальный single gauge sector
**Branch:** `research/l2-b2-gauge-lie-action`
**Dependency:** желателен W-B1; генераторная алгебра может стартовать параллельно
**Что строим:**
1. Явные генераторы su(3), su(2), u(1) на Clifford carrier
2. Требуемая commutator/bracket table или изоморфная Lie representation
3. Действие сохраняет каждый physical family sector
4. Brown-family intertwining/commutation: `P_ψ T_a P_ψ⁻¹ = T_a`, или корректный common-gauge statement
5. Конструкция не вводит три независимые копии

**DoD:** `D0-CLIFFORD-SINGLE-GAUGE-SECTOR-001` → `LEAN_PROVED`, literal theorem содержит Lie relations + same-action/S3 relation. **8+3+1=12 явно недостаточно**

### 1.5. W-C1 — cochain census из реальной K(9,11,13)
**Branch:** `research/l2-c1-derived-cochain-census`
**Что строим:**
1. Реальные типы `C₀`, `C₁`, `C₂` из вершин / рёбер / треугольников сцены
2. Доказательство `|C₀|=33`, `|C₁|=359`, `|C₂|=1287` из этих типов
3. Реальные boundary/coboundary maps
4. `d₁ ∘ d₀ = 0` (или boundary² = 0 в выбранной ориентации)
5. rank/nullity `32, 327, 960` из операторов/топологии, не из объявленных констант
6. Только после этого — тест минимальности `C₁` для common matter/gravity carrier

**DoD:** `D0-CARRIER-CENSUS-001` может быть повышен с FORMALISM до CORE-FORMALIZED **только** из derived carrier theorems. «Unique minimal common carrier» требует отдельной universal/minimality теоремы

### 1.6. W-D1 — реальный CAR Dirac и `D_L² = Δ_L^(4) ⊗ I`
**Branch:** `research/l2-d1-car-dirac-operator`
**Inputs:** `ArchiveCARFockCarrier`, `ArchiveCARRelations`, `ArchiveNaturalTwistedDirac`, `ArchiveRoleProductLaplacian`
**Что строим:**
1. Конечный Hilbert/module carrier явно
2. `D_L` как реальный matrix/operator на конечных разностях и CAR creation/annihilation
3. Сопряжённый и `D_L* = D_L`
4. Поэлементно / операторно: `D_L² = Δ_L^(4) ⊗ I_{16}` с точной нормализацией product Laplacian
5. Kernel / parity / heat-trace — только как corollaries после square theorem

**Negative controls:**
- неправильный знак в одном CAR term ломает square identity
- неправильный масштаб производной даёт видимую нормализационную несогласованность

**DoD:** `D0-ARCHIVE-CAR-DIRAC-OWNER-001` и `D0-ARCHIVE-CAR-DIRAC-SQUARE-001` → LEAN_PROVED первыми. Zero-mode / parity / spectrum / heat-trace остаются PROOF-TARGET, пока отдельно не выведены

### 1.7. W-D2 — fixed-mode product spectral convergence
**Branch:** `research/l2-d2-product-spectrum-convergence`
**Что строим:**
1. Для фиксированного целого `k` и достаточно большого `L`: точная sine approximation inequality
   $$|4\pi^2 k^2 - 4 L^2 \sin^2(\pi k/L)| \le C k^4/L^2$$
   с явной валидной константой
2. Суммирование по 4 Role coordinates
3. Сходимость каждого фиксированного 4D mode
4. Реальная heat-trace product factorization из tensor/product eigenvalue set
5. heat-trace limit interchange — отдельным шагом, если нет dominated/uniform оценок

**DoD:** `D0-ARCHIVE-PRODUCT-SPECTRUM-CONVERGENCE-001` → LEAN_PROVED, literal theorem содержит **inequality и limit**, а не просто defined discrepancy function

---

## Phase 2 — Зависимые воркер-таски (после W-D1)

### 2.1. W-D3 — pseudoinverse twist: реальный оператор
**Branch:** `research/l2-d3-pseudoinverse-twist`
**Dependency:** W-D1 (реальный `D_L`)
**Что строим:**
1. На одном carrier: `π(a)`, `E_L(a)`, `D_L⁺`, `ρ_L(a) := π(a) + E_L(a) D_L⁺`
2. `E_L(a) P_0 = 0`
3. Точный twisted commutator
4. Operator norm и Lip seminorm, реально используемые в теореме
5. `‖ρ_L(a) − π(a)‖ ≤ (8/L) · L_L(a)`, или вернуть корректную константу
6. `ε`-сходимость к identity из настоящей norm inequality

**DoD:** оба pseudoinverse-twist ряда закрываются только с operator-level statements

### 2.2. W-D4 — настоящее применение Latremoliere theorem
**Branch:** `research/l2-d4-spectral-propinquity-application`
**Dependencies:** W-D1, W-D3 (W-D2 полезен)
**Что строим:**
1. Закрепить точный Latremoliere theorem (paper/version/theorem number)
2. Закодировать его гипотезы как `structure` с полями = PROPOSITIONS/proofs, **не** `Bool/Nat` ярлыки
3. Инстанцировать каждое поле D0-теоремами
4. Явно применить external theorem/bridge
5. Экспортировать literal bound с настоящим spectral propinquity `Λ`
6. Только после этого — common-limit Cauchy inequality

**DoD:** `D0-ARCHIVE-LATREMOLIERE-TORUS-INSTANTIATION-001` и `D0-ARCHIVE-CONCRETE-SPECTRAL-PROPINQUITY-001` → LEAN_PROVED

---

## Phase 3 — Интеграция A1-мемо (когда придёт от дорогого агента)

**Управляющий файл:** `02_REGISTRY/frontier/RESEARCH_BRIEF_A1_VARIATIONAL_BIANCHI.md` (уже в `main`)

**Когда дорогой агент вернёт мемо, я:**

1. Классифицирую возврат:
   - **A:** каноническая constrained/Noether variational theorem, дающая divergence-free finite response
   - **B:** sharp no-go theorem, устраняющий весь mechanism class
2. Независимо от исхода:
   - Если A: интегрирую `G_phys` (или corrected action) в W-A0b landing zone → новый branch `research/l2-a1-variational-bianchi-merge`
   - Если B: открываю новый PROOF-TARGET на «новый carrier/action», формулирую `A1b` воркер-очередь
3. В обоих случаях — добавить **новый** claim в `claims.csv` с правильным статусом (CORE-FORMALIZED если A, NO-GO / NO_GO_PROVED если B)
4. **Запрещено:** подменять мемо компиляцией Lean, делать вид, что я «проверил» математику, написанную дорогим агентом, без независимой проверки результата через differential attack

**Этот шаг выполняется строго после получения мемо.** Пока — никаких действий.

---

## Phase 4 — Reviewer cycle #2 (Truth Repair #2)

**Триггер:** ≥ 3 новых PR-а воркеров закрыты

**Что делаю:**

1. На новом `main`:
   - `git log` после `cbfcb72`
   - Для каждого load-bearing claim проверить **literal exported theorem** vs registry note
2. Сгенерировать `02_REGISTRY/frontier/LEVEL2_TRUTH_REPAIR_02.md` с тем же форматом GREEN/AMBER/RED
3. Сгенерировать `02_REGISTRY/frontier/LEVEL2_WORKER_QUEUE_AFTER_TRUTH_REPAIR_02.md` с очередью Phase 5
4. Если A1-мемо вернулся — дополнить `02_REGISTRY/frontier/RESEARCH_BRIEF_A1B_<NEXT>.md` (или пере-использовать существующий)
5. Не блокировать открытые worker-ветки — правки в реестре идут после merge

**Acceptance rule (из LEVEL2_TRUTH_REPAIR_01.md):** не отступать. Каждый load-bearing PR должен иметь ровно одну фразу с literal Lean proposition.

---

## Сводный таймлайн (зависимости)

```
Phase 0 (Sync + D1/D2 tail)
   │
   ▼
Phase 1 (параллельно):
   ├─ W-I1  (lint, можно запустить сразу)
   ├─ W-A0b (landing zone, параллельно с A1-мемо от дорогого агента)
   ├─ W-B1  ──┐
   ├─ W-B2  ──┴── (B2 желательно после B1, но может стартовать в генераторной части)
   ├─ W-C1
   ├─ W-D1
   └─ W-D2
   │
   ▼
Phase 2 (зависит от W-D1):
   ├─ W-D3
   └─ W-D4 (зависит от W-D1 + W-D3, желателен W-D2)
   │
   ▼
Phase 3 (ждёт дорогого агента):
   └─ интеграция A1-мемо в landing zone W-A0b
   │
   ▼
Phase 4 (reviewer cycle #2):
   └─ Truth Repair #2 + Worker Queue #2
```

---

## Запреты и защиты

1. **Не притворяться дорогим агентом.** A1-мемо пишется отдельно, я его не пишу и не «корректирую».
2. **Не делать `2L_M` физическим variational response** без отдельного derived theorem (явный запрет из брифа).
3. **Не импортировать continuum Einstein** как аксиому.
4. **Не фитить к K(9,11,13).** Сначала arbitrary finite graph, потом — specialization.
5. **Каждый load-bearing claim в PR имеет ровно одну фразу с literal exported Lean proposition.**
6. **Сохранять worker throughput.** Truth-repair не блокирует открытые ветки — материал от воркеров сохраняется как AMBER/FORMALISM, а не выбрасывается.
7. **Reviewer judgment незаменим.** W-I1 lint = warning-only, не hard fail.

---

## Контрольные точки (визуально)

| Метрика | Сейчас | Phase 0 → | Phase 1 → | Phase 2 → | Phase 4 → |
|---|---|---|---|---|---|
| Claims | 858 | 860 | 860+ (по числу закрытых RED) | +2 | (Truth Repair #2) |
| LEAN_PROVED | 624 | 626 | +N | +M | report |
| PROOF-TARGET | 62 | 62 | −N | −M | report |
| FORMALISM | 1 | 1 | 0 (если W-C1 закрыт) | 0 | report |
| AMBER (truth-repair лексикон) | 3 | 3 | ≤3 | ≤3 | new |

---

**Резюме одной строкой:** Phase 0 закрывает Wave 1; Phase 1 параллельно атакует все RED-утверждения из PR #29; Phase 2 достраивает зависимости; Phase 3 ждёт дорогого агента; Phase 4 запускает следующий reviewer cycle.
