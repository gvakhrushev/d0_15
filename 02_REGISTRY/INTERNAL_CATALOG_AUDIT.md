# Аудит внутренних каталогов, заглушек и ссылок корпуса D0 (Этап I)

Документ фиксирует машинно проверенную карту корпуса перед поэтапным рефакторингом (Этапы II–VI). На Этапе I **не изменено ни одной строки** в `01_BOOKS/` и `03_FORMALIZATION/`.

**Правило аудита:**
1. **Универсальный логический ствол** (независимая повторяемая проверка минимум двумя проверяющими без тайного внешнего каталога) — неприкосновенен по сути; очищается только подача и терминология.
2. **Живой открытый физический фронтир** (`05_EXPERIMENTS/`, открытые мосты масс, космологии, $\alpha$, $G_N$, R5, континуальная PDE-инстанциация `GRFinish.realization`) — **не удаляется** и остаётся в статусе открытых исследовательских задач.
3. **Скрытые внешние каталоги, тавтологические селекторы и пустые заглушки (п. 1)** — прямо нарушают принцип независимой проверяемости и подлежат точечной очистке в Этапах II–IV с сохранением `validate_repo.py PASS warnings=0` и `lake build` (0 ошибок).

---

## 1. Карта 16 целевых Lean-модулей (импортёры, `claims.csv`, книги и безопасное действие)

Проверка `tools/validate_repo.py` требует, чтобы все модули из `claims.csv`, `formal_support.csv` и графа импортов `D0/` существовали и компилировались. Поэтому модули, на которые есть импорты из `FinalBridgeIndex.lean` и др., **нельзя удалять с диска вслепую** — их нужно выводить из `Theorem Owners`/`Proof Spine` в книгах и переводить в явный статус `INTERFACE-STUB` / `TARGET-FIT-ONLY` (или аккуратно отвязывать импорты отдельным проверенным шагом).

| Модуль (`03_FORMALIZATION/D0/...`) | Строк в `claims.csv` | В `formal_support.csv` | Lean-импортёры | Упоминания в книгах | Класс и безопасное действие |
|---|---:|---:|---|---|---|
| `Matter/Book04ConcreteSelectors.lean` | 0 | 1 | `FinalBridgeIndex`, `Book04CoefficientOrigin`, `Book04FullSupportSelectors`, `ChargedLeptonShellBridge` | `BOOK_02`(1), `BOOK_04`(4) | **П.1 (вшитый селектор)** — убрать из `Theorem Owners`/`Proof Spine` в `BOOK_02`, `BOOK_04`; заменить в тексте на честную открытую задачу (Этап III). |
| `Matter/Book04FullSupportSelectors.lean` | 0 | 1 | `FinalBridgeIndex`, `Book04CenteredSupportSelectors`, `ChargedLeptonMassTransfer` | `BOOK_02`(2), `BOOK_04`(4), `BOOK_05`(1) | **П.1 (вшитый селектор)** — убрать из `Theorem Owners`/`Proof Spine` в `BOOK_02`, `BOOK_04`, `BOOK_05` (Этап III). |
| `Matter/Book04CoefficientOrigin.lean` | 0 | 1 | `FinalBridgeIndex`, `ChargedLeptonMassTransfer` | `BOOK_02`(2), `BOOK_04`(2), `BOOK_05`(1) | **П.1 (вшитая таблица `r`)** — убрать из `Theorem Owners`/`Proof Spine`; явно указать, что коэффициенты внешне заданы (Этап III). |
| `Matter/CKMBasisOrigin.lean` | 0 | 1 | `FinalBridgeIndex`, `CKMExactTransfer` | `BOOK_02`(1), `BOOK_04`(3), `BOOK_05`(2) | **П.1 (вшитый селектор)** — убрать из `Theorem Owners`/`Proof Spine` в `BOOK_02`, `BOOK_04`, `BOOK_05` (Этап III). |
| `Bridge/SICalibrationClosure.lean` | 1 (`BRIDGE-CALIBRATION`) | 0 | `FinalBridgeIndex`, `InterpretationSpine` | `BOOK_03`(1), `BOOK_07`(2) | **П.1 (копирование SI)** — переименовать в тексте `BOOK_03`, `BOOK_07` в `External Unit Convention Map` (Этап III). |
| `Bridge/AdlerWeissBridge.lean` | 2 (`BRIDGE-ASSUMPTIONS-EXPLICIT`, `PASSPORT-CLOSED`) | 0 | нет | `BOOK_01`(1) | **П.1 (проброс пропозиций)** — перевести упоминание в `BOOK_01` §01.21.4 в честный `PROOF-TARGET` (Этап II). |
| `Gravity/MacroEinsteinInterface.lean` | 1 (`CORE_BRIDGE_SPLIT`) | 0 | `FinalBridgeIndex`, `TraceHeatCapacityGravity` | `BOOK_07`(2) | **П.1 (упаковка свидетелей)** — вывести из доказательных опор `BOOK_07` §07.18 в `INTERFACE-STUB` (Этап III). |
| `Geometry/FiniteSpin2Dynamics.lean` | 0 | 1 | `FinalBridgeIndex`, `FiniteSpin2DOF` | `BOOK_07`(2) | **П.1 (тривиальный интерфейс)** — вывести из доказательных опор `BOOK_07` §07.37 в `INTERFACE-STUB` (Этап III). |
| `Gravity/CriticalCollapseDSS.lean` | 0 | 1 | нет | `BOOK_07`(2) | **П.1 (`True`-поля)** — вывести из доказательных опор `BOOK_07` §07.49 в `INTERFACE-STUB` (Этап III). |
| `Complexity/HeatTraceLyapunov.lean` | 1 (`D0-PVSNP-LYAPUNOV-M1-001`) | 0 | нет | `BOOK_02`(2, L774) | **П.2 (миллениум P vs NP)** — убрать привязку к P vs NP в `BOOK_02` §02.10.3; оставить как конечную лемму Ляпунова или вынести в архив (Этап IV). |
| `Dynamics/LatticeHydroNoBlowup.lean` | 1 (`D0-HYDRO-NO-BLOWUP-KAPPA-001`) | 0 | нет | `BOOK_02`(2, L2015) | **П.2 (миллениум Навье–Стокс)** — вынести абзац из `BOOK_02` §02.27.1 в `90_ARCHIVE/millennium_legacy/` (Этап IV). |
| `Topology/HodgeAlgebraicRealization.lean` | 1 (`D0-HODGE-M1-REDUCTIO-001`) | 0 | нет | `BOOK_02`(1, L2047) | **П.2 (миллениум Ходж)** — вынести хвостовой абзац L2047 из `BOOK_02` §02.28 в `90_ARCHIVE/millennium_legacy/`, **не трогая** сам раздел `§02.28 Born/EPR assumption split` (Этап IV). |
| `Spectral/CriticalAxisM1.lean` | 1 (`D0-RIEMANN-AXIS-M1-001`) | 0 | нет | `BOOK_02`(2, L2086) | **П.2 (миллениум Риман)** — вынести вставку L2086 из `BOOK_02` §02.29 в `90_ARCHIVE/millennium_legacy/` (Этап IV). |
| `Synthesis/BSDRankNullityPassport.lean` | 1 (`D0-BSD-RANK-PASSPORT-001`) | 0 | нет | `BOOK_02`(2, L2149) | **П.2 (миллениум BSD)** — вынести вставку L2149 из `BOOK_02` §02.30 в `90_ARCHIVE/millennium_legacy/` (Этап IV). |
| `Geometry/ArchiveWeylDimensionVacuityNoGo.lean` | 1 (`NO-GO`) | 0 | нет | `BOOK_06`(1) | **Проверено**: ссылок из других книг нет; оставить только краткую запись в no-go журнале (Этап III). |
| `Condensed/SolidPhi.lean` | 3 (`DEPRECATED`, `CORE-FORMALIZED`, `PROOF-TARGET`) | 0 | нет | `BOOK_03`(1) | **Декоративный Condensed** — не импортирует `Mathlib.Condensed`; заменить/дополнить реальным слоем `LightCondensed` на базе предсобранного `Mathlib.Condensed.Light` (Этап V). |

---

## 2. Карта перекрёстных `#anchor`-ссылок для переносимых разделов

Проверка по всем `.md` файлам в `01_BOOKS/`, `02_REGISTRY/`, `00_CORE_PAPER/`:

1. `BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md:19` $\to$ `(#0018-a-worked-test-of-the-gravity-claim)` — единственная ссылка на §00.18. При переносе §00.18 в `BOOK_07` достаточно обновить эту строку на ссылку в `BOOK_07`.
2. `BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md:537` $\to$ `BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0228-bornepr-assumption-split` — **критическое уточнение**: §02.28 в `BOOK_02` посвящён `Born/EPR assumption split`, а не гипотезе Ходжа (упоминание `HodgeAlgebraicRealization` находится лишь на L2047). При очистке Этапа IV якорь `#0228-bornepr-assumption-split` остаётся на месте и не ломается.
3. На §00.10 (`Benchmark closure table`) и §00.16 (`Active entry contract`) внешних `#anchor`-ссылок не обнаружено — их перенос/переупорядочение безопасно для `book_markdown_audit`.

---

## 3. Карта археологических ссылок (`GOLDEN`, `CVFT.v5`, `BOOK-I-ARCHITECTURE`, `DOSSIER`)

Всего **354 вхождения** по 10 книгам: **332 в сносках (`[^bXX-N]:`)** и только **22 в основном тексте**.

| Книга | Строк | Всего ссылок | В сносках | В основном тексте |
|---|---:|---:|---:|---:|
| `BOOK_00` | 810 | 3 | 0 | 3 |
| `BOOK_01` | 3 045 | 66 | 63 | 3 |
| `BOOK_02` | 2 809 | 65 | 59 | 6 |
| `BOOK_03` | 1 951 | 48 | 44 | 4 |
| `BOOK_04` | 1 241 | 72 | 71 | 1 |
| `BOOK_05` | 510 | 19 | 18 | 1 |
| `BOOK_06` | 2 127 | 35 | 34 | 1 |
| `BOOK_07` | 2 466 | 43 | 40 | 3 |
| `BOOK_08` | 641 | 3 | 3 | 0 |
| `BOOK_09` | 197 | 0 | 0 | 0 |
| **Итого** | **15 797** | **354** | **332** | **22** |

На Этапе IV все 332 сноски будут перенесены в единый исторический указатель `02_REGISTRY/LEGACY_CROSSWALK.md`, а 22 текстовых вхождения заменены прямыми ссылками на теоремы и Lean-модули.

---

## 4. Карта маркеров п. 1 и межкнижного дублирования

- `J_scene`: `BOOK_01` (2), `BOOK_02` (3, L588, L1446, L1448) — убрать из активного вывода сцены (Этапы II–III).
- `710/113`: `BOOK_00` (1), `BOOK_01` (2), `BOOK_02` (2), `BOOK_07` (1) — единый источник в `BOOK_01` §01.22 (Этап IV).
- `38 m_e` / `\Lambda_{\rm act}`: `BOOK_00` (1), `BOOK_03` (§03.6), `BOOK_07` (1) — единый источник в `BOOK_03` §03.6 (Этап IV).
- `STIFFNESS-PROOF-CELL-MISSING`: свести в единую таблицу открытых задач в `BOOK_05` (Этап III).

---

## 5. Готовность локального Mathlib 4 к Этапу V (`LightCondensed`)

В локальном пресобранном Mathlib 4 (`03_FORMALIZATION/.lake/packages/mathlib/Mathlib/Condensed/Light/`) доступны все 16 модулей: `AB`, `Basic`, `CartesianClosed`, `EffectiveEpi`, `Epi`, `Explicit`, `Functors`, `Instances`, `InternallyProjective`, `Limits`, `Module`, `Monoidal`, `Sequence`, `Small`, `TopCatAdjunction`, `TopComparison`. Это позволяет на Этапе V реализовать `S_D0 = {A,B}^ℕ` как настоящий `LightProfinite` / `LightCondSet` и конструктивную башню колонно-конечных матриц ($M$-модулей) над $\mathbb{Z}[\varphi]$ без декоративных обёрток.

---

## 6. Статус выполнения плана (Этапы I–VI)

| Этап | Коммит | Статус | Ключевой результат |
|---|---|---|---|
| Этап I | `8f6281b6c` | ВЫПОЛНЕНО | Создана карта аудита `02_REGISTRY/INTERNAL_CATALOG_AUDIT.md`. |
| Этап II | `042db7dc1` | ВЫПОЛНЕНО | Чистый универсальный фасад в `BOOK_00 §00.0`, перенос `§00.10` → `BOOK_05 §05.31` и `§00.18` → `BOOK_07 §07.57`, де-декорирование `BOOK_01`. |
| Этап III | `ab4c08829` | ВЫПОЛНЕНО | 4 селекторных модуля и 3 интерфейса выведены из `Proof Spine`/`Theorem Owners`; $S_{\rm fb}$ отделён от штрафных блоков; `SICalibrationClosure` переименован в `External Unit Convention Map`; единый реестр `BOOK_05 §05.32`. |
| Этап IV | `79bc25149` | ВЫПОЛНЕНО | 5 миллениум-секций вынесены в `90_ARCHIVE/millennium_legacy/README.md`, 310 legacy-сносок вынесены в `02_REGISTRY/LEGACY_CROSSWALK.md`, устранён дубль $\Lambda_{\rm act}$. |
| Этап V | `9047d33aa` + доработка | ВЫПОЛНЕНО | Скомпилирован слой `Mathlib.Condensed.Light` (`LightVerificationSheaf.lean`, `ColumnFiniteSolidTower.lean`, `vp_track11_light_condensed_audit.py`), очищен докстринг `SolidPhi.lean`. |
| Этап VI | `9047d33aa`, `08ea7a1d5` | ВЫПОЛНЕНО | Синхронизированы `D0_CORE_PAPER.md`, `VOCABULARY.md`, `STATUS_BOARD.md`, `formal_support.csv`, `D0/All.lean`; `validate_repo.py PASS warnings=0`, 12/12 сертификатов PASS. |
| Track 11 (углубление) | `252234d18` | ВЫПОЛНЕНО | Скомпилирован `D0.Condensed.LightSolidLiquidBridge`: `LightCondMod.{0} ZPhi`, внутренняя проективность Клаузена–Шольце (`d0FreeZPhi_natUnionInfty_internallyProjective`), `Module (ColFinMat R) (ℕ →₀ R)`, архимедовы `PLiquidSeq p`. |
| Приоритеты 1–3 (Track 12 + ML + SFT + R5) | `808512d92` | ВЫПОЛНЕНО | Скомпилированы `D0.GRClosure.Curved4DRealization` (`vp_track12_curved_4d_realization.py`), `D0.Condensed.MittagLefflerCovariance` ($\lim^1=0$ для проективных башен ковариаций), `D0.Condensed.GoldenMarkovPartition` (`GoldenSFT`, $F_{n+2}$, `PLiquidSeq 1` кодирование) и `r5_hodge_car_shell_factorization` в `R5CliffordFockDichotomy`; **13/13** сертификатов PASS. |
| Track 13 (Inf-Sup + LightLiquidFunctor + Torus2 + R5 Δ) | текущий коммит | ВЫПОЛНЕНО | Скомпилированы `D0.GRClosure.CompactCoframeInfSup` (ряд Неймана, равномерная оценка inf-sup на компактных кофреймах и контроль вырождения), `D0.Condensed.LightLiquidFunctor` (функторный пучок над `LightProfinite.{0}` + естественная склейка $\lim^1=0$), `D0.Condensed.GoldenTorusCoding` (`TwoSidedGoldenSFT`, `Torus2`, `torusCatMap_torusCode`, граничный критерий Адлера–Вайса) и дискриминантная факторизация `golden_discriminant_and_ramification` / `r5_residual_selection_boundary`; создан `vp_track13_compact_infsup_and_condensed.py`; **14/14** сертификатов PASS. |

*Примечание по `formal_support.csv`:* 6 выведенных из `Proof Spine` модулей (`Book04ConcreteSelectors`, `Book04FullSupportSelectors`, `Book04CoefficientOrigin`, `CKMBasisOrigin`, `FiniteSpin2Dynamics`, `CriticalCollapseDSS`) сохраняют техническую роль `EXPLICIT_SUPPORT` в `formal_support.csv` исключительно для целостности импортов `FinalBridgeIndex.lean` и валидатора репозитория.

*Аудит 5 Lean-файлов с `:= True` (Block A):*
- `D0.Geometry.ArchiveCARFockCarrier`, `D0.Geometry.SpatialCrossRoleFluxCanonicity`, `D0.Synthesis.RepresentationAndCirculationCanonicity`: содержательные универсально-квантифицированные предикаты допустимости (`∀ σ`), участвующие в `ObservableCompletionCanonicity.constant_readout_m1_forced` (не заглушки).
- `D0.Geometry.ArchiveWeylDimensionVacuityNoGo`: намеренная теорема пустотности (vacuity no-go).
- `D0.Geometry.ArchiveVariationSpace` (`PhaseLocalSupport _M := True`): прозрачно задокументировано в `BOOK_07 §07.31`.

