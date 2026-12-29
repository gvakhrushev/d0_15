# GR_closed=false · Что проверено в D0

**16/16** в [сборке](gr_assembly/VIEW.md) относятся к одной семье оплаченных историй. В ней есть точные конечные решения для искривлённого вакуума и восстановление вычислимых регулярных решений с двумя скалярными полями в κ-топологии. [Lean](gr_assembly/GRFinish.lean) проверяет условную композицию. Внутренняя проверка выполнена в рамках репозитория; внешнего научного заключения пока нет.

## Граница вывода ОТО

- **B** требует полного источника с действительным усилением и контролем ошибки после подъёма. **D** требует допуска до выбора поля и учёта независимых реакций. [Контракт 3 ноября](research/A4D_SCOPED_NATIVE_KAPPA_CONTRACT_2026_11_03.md) фиксирует прежний пробел. [Итоговое решение, пп. 1, 5, 7–8 и 12](gr_assembly/reviews/one-history-gr-composition.md) принимает оба условия только для указанной семьи.
- **constitutive** принято [по двум возвратам](gr_assembly/reviews/old-signal-and-paid-returns.md) после состояния, описанного в [§7.8](research/D0_GR_CLOSURE_CONTRACT_RU.md#78-воспроизведение). Выбор этих вопросов для любого прибора из M1 остаётся за пределами континуальной инстанциации `D0.GRFinish.realization` (ядерный возвратный критерий формализован в `D0.GRClosure.M1InvolutiveReturn`).
- **RAW-216** открыт в континуальном контракте отдельно; точная 1D/4D-дихотомия шаблона ($r \ge 4$, $O(h^8)$, квантование $q > 6$) доказана и скомпилирована в `D0.GRClosure.RAW216StencilThreshold`. [Как оспорить каждое решение и проверить цели книги 04](REVIEW_TESTS.md).
- Все 11 модулей ядра `D0.GRClosure.*` (6 модулей трека 9 + `GlobalSynthesis`, `RealizationPrototype`, `R5CliffordFockDichotomy`, `Curved4DRealization`, `CompactCoframeInfSup`) и 7 модулей конденсированного слоя `D0.Condensed.*` (`LightVerificationSheaf`, `ColumnFiniteSolidTower`, `LightSolidLiquidBridge`, `MittagLefflerCovariance`, `GoldenMarkovPartition`, `LightLiquidFunctor`, `GoldenTorusCoding`) скомпилированы `lake build` (Lean 4.30.0, 0 `sorry`); переход к `GR_closed=true` требует полной континуальной PDE-инстанциации `D0.GRFinish.realization`. Сводная публикационная статья по проверенному ядру: [D0_CORE_PAPER.md](../00_CORE_PAPER/D0_CORE_PAPER.md).

## Теоретические треки 1–13 (аналитическая программа ядра)

Единый запуск всех 14 сертификатов ядра и аудитов: `python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py`.

- **Транспорт и M1 (Фаза 5, трек 1)**: инвариантный транспорт `Family` (`vp_core_gr_family_transport.py`); базово-слоевое измельчение M1, точная метрика Конна в $\mathbb{Q}(\varphi)$ и динамическое $c_{\mathrm{D0}} = 1$ закрывают R3 (`vp_track1_m1_base_fiber_refinement.py`).
- **Глобальное замыкание GR+YM и действие (треки 2–3)**: $Q_8 \to \mathfrak{su}(2)$ с бесследовостью при $D=4$, тождеством Бьянки ЭЯМ, квазиинволютивным подъёмом и Чеха-0 склейкой (`vp_track2_gr_ym_global_closure.py`); эндогенная унификация действия (`vp_track3_endogenous_action_unification.py`).
- **Корневой фронтир R1–R5 (треки 4, 7B, 10)**: R1, R2, R4 закрыты через $Q_8$-структуру (`vp_track4_root_frontier_q8_resolution.py`); для R5 доказано универсальное base-$e$ no-go (трансцендентность $\ln\varphi$) и точное замыкание в собственной шкале $\log_{\varphi^3}$ на $\Lambda^*(V_{11})$ с весом $6/5$ при честной стоп-границе недоопределённости отбора $(V_{11}, 6/5)$ (`vp_track7b_r5_clifford_fock_dichotomy.py`, `vp_track10_r5_selection_boundary.py`, `D0.GRClosure.R5CliffordFockDichotomy`).
- **Нелинейный подъём и RAW-216 в 1D/4D (треки 5–7A)**: правый обратный $A'_h R'_h = I_{42}$ и теорема Канторовича на FRW и Бринкманне (`vp_track5_nonlinear_curved_mesh_lift.py`); точный порог центрального шаблона $r_{\min} = 4$ ($O(h^8)$, квантование $q > 6$ для струй и $q > 8$ для полей, $T > n^9$) в 1D (`vp_track6_raw216_superconvergent_lift.py`) и на 4D-кофрейме Бринкманна с лоренцевым кручением (`vp_track7a_4d_raw216_coframe_lift.py`).
- **Аксиоматическая гигиена (Этап 2)**: все 31 запись `assumptions.csv` стратифицированы на классы M (8), A (7) и P (16) в [ASSUMPTIONS_STRATIFICATION.md](ASSUMPTIONS_STRATIFICATION.md) с машинным аудитом (`vp_assumptions_stratification_audit.py`).

## Покрытие

[Реестр](claims.csv) содержит 889 утверждений. 670 имеют статус LEAN_PROVED, 130 — PYTHON_CERTIFIED, 25 — LEAN_PROVED_WITH_BRIDGE_ASSUMPTIONS. В разных разрезах встречаются одни и те же строки.

29 используют дополнительные гипотезы, [реестр допущений](assumptions.csv) содержит 31 запись. Эмпирических паспортов — 16, отрицательных результатов — 139. У 302 строк нет буквального ID в книгах. [Указатель](book_claim_coverage.csv) ведёт к разделам и модулям.

## Пять сравнений с фиксированными данными

*Эмпирический слой (`05_EXPERIMENTS/`, `BOOK_04`, `BOOK_08`, `BOOK_09`) заморожен до закрытия теоретического ядра и безусловного вывода ОТО.* Отклонение равно расчёту за вычетом ориентира. Последний столбец использует только опубликованную ошибку ориентира в сторону расчёта. Совместная значимость и неопределённость модели не оценены.

| Величина и данные | Расчёт | Ориентир | Отклонение | В единицах ошибки |
|---|---:|---:|---:|---:|
| [G, CODATA 2022](../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#077-a-depth-proposal-and-its-newton-comparison), 10⁻¹¹ СИ | 6.67003131 | 6.67430(15) | −0.00426869 | −28.46 |
| [sin² θ₁₂, JUNO](../05_EXPERIMENTS/passport_pmns.md) | 0.305469 | 0.3036 | +0.001869 | +0.29 |
| [sin² θ₁₃, NuFIT 6.1 IC24](../04_CERTIFICATES/vp_pmns_delta0_nufit.py) | 0.0225425 | 0.02248 | +0.0000625 | +0.11 |
| [sin² θ₂₃, тот же набор](../05_EXPERIMENTS/passport_pmns.md) | 0.559017 | 0.470 | +0.089017 | вне 1σ, внутри 3σ |
| [sin θ_C, фиксированный тест](../04_CERTIFICATES/vp_class5_aliasing_cabibbo.py) | 0.223607 | 0.22501 | −0.001403 | ошибка не задана |

G использует электронную калибровку и выбранную глубину. Планковская длина повторяет ту же информацию. Для θ₂₃ нельзя продолжать локальную ошибку через границу октантов.

## Итоги рефакторинга, Track 11 (`LightCondensed`), Track 12 (`Curved4DRealization`) и Track 13

- Проведён аудит и поэтапная чистка корпуса ([INTERNAL_CATALOG_AUDIT.md](INTERNAL_CATALOG_AUDIT.md), [LEGACY_CROSSWALK.md](LEGACY_CROSSWALK.md), [90_ARCHIVE/millennium_legacy/README.md](../90_ARCHIVE/millennium_legacy/README.md)): универсальный логический фасад вынесен в `BOOK_00 §00.0`, целевые селекторные заглушки и пустые интерфейсы исключены из `Proof Spine` / `Theorem Owners`, 310 археологических сносок перенесены в единый указатель.
- Добавлен и скомпилирован (0 ошибок, 0 предупреждений, 0 `sorry`) слой Track 11 на базе `Mathlib.Condensed.Light`: `D0.Condensed.LightVerificationSheaf`, `D0.Condensed.ColumnFiniteSolidTower`, `D0.Condensed.LightSolidLiquidBridge`, `D0.Condensed.MittagLefflerCovariance` и `D0.Condensed.GoldenMarkovPartition` (сертификат `04_CERTIFICATES/vp_track11_light_condensed_audit.py`).
- Добавлен и скомпилирован (0 ошибок, 0 предупреждений, 0 `sorry`) Track 12: `D0.GRClosure.Curved4DRealization` (42-компонентное искривлённое поле, сдвиговый проектор/подъём Бринкманна с $\|R'\|\le\sqrt 2$, дискретная лемма inf-sup и безусловная `curved4D_realization`; сертификат `04_CERTIFICATES/vp_track12_curved_4d_realization.py`) и факторизация первой оболочки Ходжа–CAR `r5_hodge_car_shell_factorization` в `D0.GRClosure.R5CliffordFockDichotomy`.
- Добавлен и скомпилирован (0 ошибок, 0 предупреждений, 0 `sorry`) Track 13: `D0.GRClosure.CompactCoframeInfSup` (аналитическое возмущение Неймана, равномерная оценка inf-sup на компактных искривлённых кофреймах и отрицательный контроль вырождения `brinkmann4D_degenerate_lift_blowup`), `D0.Condensed.LightLiquidFunctor` (функторный пучок `lightLiquidPresheaf : LightProfinite.{0}ᵒᵖ ⥤ Type 0`, `EffectiveEpi`-спуск и естественная Миттаг-Леффлеровская склейка $\lim^1=0$), `D0.Condensed.GoldenTorusCoding` (двусторонний `TwoSidedGoldenSFT`, явный тор `Torus2 = (ℝ × ℝ) / ℤ²`, точное сплетение `torusCatMap_torusCode` и граничный критерий Адлера–Вайса) и дискриминантная факторизация R5 (`Δ(ℤ[φ]) = 5`, `2^11 = 16·128`) в `R5CliffordFockDichotomy` (сертификат `04_CERTIFICATES/vp_track13_compact_infsup_and_condensed.py`; **14/14** сертификатов PASS).
