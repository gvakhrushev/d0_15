# Инвентаризация 26 файлов сертификатов

Снимок `5d632e3c613e9b7ef44aff1a2a3377ec36fe788e`, 26 ноября 2026. На этом снимке в `04_CERTIFICATES` было 526 Python-файлов, а имена приведённых ниже 26 файлов с расширением `.py` отсутствовали в `claims.csv` и десяти книгах. Таблица фиксирует первоначальную инвентаризацию; последующие проверки и привязки описаны после неё. Ссылки относительны каталогу `02_REGISTRY`.

| Файл | Классификация и подтверждение |
|---|---|
| `cert_runtime.py` | Общая библиотека вывода, [output_path](../04_CERTIFICATES/cert_runtime.py#L26), например [импорт](../04_CERTIFICATES/vp_archive_phason_dark_matter.py#L9). |
| `vp_internal_feedback_resolvent.py` | Исполняется [агрегатором feedback](../04_CERTIFICATES/vp_closed_vacuum_feedback_full_wave.py#L14). |
| `vp_feedback_partition_function.py` | Исполняется [агрегатором feedback](../04_CERTIFICATES/vp_closed_vacuum_feedback_full_wave.py#L15). |
| `vp_finite_feedback_equation_of_state.py` | Исполняется [агрегатором feedback](../04_CERTIFICATES/vp_closed_vacuum_feedback_full_wave.py#L16). |
| `vp_terminal_feedback_modes.py` | Исполняется [агрегатором feedback](../04_CERTIFICATES/vp_closed_vacuum_feedback_full_wave.py#L17). |
| `vp_pressure_capacity_balance.py` | Исполняется [агрегатором feedback](../04_CERTIFICATES/vp_closed_vacuum_feedback_full_wave.py#L18). |
| `vp_sde_feedback_reduction.py` | Исполняется [агрегатором feedback](../04_CERTIFICATES/vp_closed_vacuum_feedback_full_wave.py#L19). |
| `vp_quasi_generation_inflation.py` | Исполняется [агрегатором phenomenology](../04_CERTIFICATES/vp_quasicrystal_phenomenology_operator_origin.py#L16). |
| `vp_archive_phason_dark_matter.py` | Исполняется [агрегатором phenomenology](../04_CERTIFICATES/vp_quasicrystal_phenomenology_operator_origin.py#L17). |
| `vp_window_offset_chirality.py` | Исполняется [агрегатором phenomenology](../04_CERTIFICATES/vp_quasicrystal_phenomenology_operator_origin.py#L18). |
| `vp_phason_flip_inertia.py` | Исполняется [агрегатором phenomenology](../04_CERTIFICATES/vp_quasicrystal_phenomenology_operator_origin.py#L19). |
| `vp_window_fractional_charge.py` | Исполняется [агрегатором phenomenology](../04_CERTIFICATES/vp_quasicrystal_phenomenology_operator_origin.py#L20). |
| `vp_desi_bao_sde_real_data.py` | В текущей версии диагностика [импортирует расчёт](../04_CERTIFICATES/vp_desi_bao_sde_failure_diagnostics.py#L10) и [вызывает его с проверкой данных](../04_CERTIFICATES/vp_desi_bao_sde_failure_diagnostics.py#L23-L31). |
| `vp_finite_spin2_wave_operator.py` | Публичная совместимая обёртка над конкретной реализацией, используется макроинтерфейсом. [Обёртка](../04_CERTIFICATES/vp_finite_spin2_wave_operator.py) · [потребитель](../04_CERTIFICATES/vp_macro_einstein_interface.py#L67). |
| `vp_external_research_status_guard.py` | Исторический guard требует проверки на актуальных статусах. [Условия](../04_CERTIFICATES/vp_external_research_status_guard.py#L47) · [историческая диагностика FAIL](research/D0_NATIVE_TANGENT_SOURCE_PLAN_2026-10-09.md#L865). |
| `vp_toral_time_markov_conjugacy.py` | Исторический манифест `PROOF-TARGET`, указанный в Lean и frontier. Соответствующий claim теперь `NO-GO`. [Скрипт](../04_CERTIFICATES/vp_toral_time_markov_conjugacy.py#L2) · [Lean](../03_FORMALIZATION/D0/Geometry/LucasVoronoiMarkovPartition.lean#L9) · [frontier](frontier/continuation_frontier.csv#L40) · [claims](claims.csv#L345). Нужна согласованная редактура ссылок и статусов. |
| `vp_archive_car_dirac_square.py` | Внешних потребителей по имени не найдено. Скрипт указывает `ArchiveCARDirac`, связанный с несколькими строками, включая `PROOF-TARGET`. [Источник](../04_CERTIFICATES/vp_archive_car_dirac_square.py#L110) · [строка](claims.csv#L815). |
| `vp_archive_car_permutation_canonicity.py` | Внешних потребителей по имени не найдено. Скрипт указывает `ArchiveCARFockCarrier`, строка имеет `CORE-FORMALIZED`. [Источник](../04_CERTIFICATES/vp_archive_car_permutation_canonicity.py#L88) · [строка](claims.csv#L812). |
| `vp_archive_car_relations.py` | Внешних потребителей по имени не найдено. Скрипт указывает `ArchiveCARRelations`, строка имеет `CORE-FORMALIZED`. [Источник](../04_CERTIFICATES/vp_archive_car_relations.py#L122) · [строка](claims.csv#L813). |
| `vp_archive_hodge_zero_mode_pollution.py` | Внешних потребителей по имени не найдено. Скрипт указывает `ArchiveHodgeDiracZeroModePollutionNoGo`, строка имеет `NO-GO`. [Источник](../04_CERTIFICATES/vp_archive_hodge_zero_mode_pollution.py#L67) · [строка](claims.csv#L808). |
| `vp_archive_pseudoinverse_twist.py` | Внешних потребителей по имени не найдено. Скрипт указывает `ArchivePseudoinverseTwist`, связанный владелец имеет `PROOF-TARGET`. [Источник](../04_CERTIFICATES/vp_archive_pseudoinverse_twist.py#L104) · [строка](claims.csv#L823). |
| `vp_archive_cochain_refinement.py` | Внешних потребителей по имени не найдено. Проверяет конечное уточнение коцепей и отрицательные контроли. [Описание](../04_CERTIFICATES/vp_archive_cochain_refinement.py#L2). |
| `vp_archive_graded_rg_extrinsic_curvature.py` | Внешних потребителей по имени не найдено. Проверяет тождество формы и конечный закон следа. [Описание](../04_CERTIFICATES/vp_archive_graded_rg_extrinsic_curvature.py#L2). |
| `vp_archive_hodge_weight_owner.py` | Внешних потребителей по имени не найдено. Проверяет весовые матрицы и следы. [Описание](../04_CERTIFICATES/vp_archive_hodge_weight_owner.py#L2). |
| `vp_archive_tensor_seam_metric_measure.py` | Внешних потребителей по имени не найдено. Проверяет конечные плотности и компоненты метрики. [Описание](../04_CERTIFICATES/vp_archive_tensor_seam_metric_measure.py#L2). |
| `vp_archive_weighted_hodge_dirac.py` | Внешних потребителей по имени не найдено. Проверяет взвешенный оператор Ходжа и сохранение степеней. [Описание](../04_CERTIFICATES/vp_archive_weighted_hodge_dirac.py#L2). |

Для последних десяти файлов необходима сверка конкретных входов, утверждений, отрицательных контролей и области вычисления с предполагаемой записью реестра и её Lean-владельцем. Проведённая сверка приведена ниже. Совпадение названия или модуля недостаточно для привязки. Связь сертификата с `PROOF-TARGET` не меняет статус цели. Для обнаружения дубля нужен эквивалентный проверенный потребитель и проверка исторических ссылок и закреплённых входов.

Проведённая [сверка десяти архивных скриптов](ARCHIVE_CERTIFICATE_REVIEW.md)
документирует их реальные проверки, контроли и границы применимости на
указанном снимке. Для двух записей реестра исправлены ссылки на отсутствовавшие
имена деклараций и уточнён объём фактических Lean-утверждений.
[Аудит Lean-ссылок](LEAN_REFERENCE_AUDIT.md) содержит остальные кандидаты на
уточнение и фиксирует ограничения текстового поиска.

[Последующая классификация 19 оставшихся имён](CERTIFICATE_CONSUMER_AUDIT_2026_11_28.md)
разбирает потребителей, фактические проверки и ограничения исторических результатов.

Последующая проверка связала `vp_archive_car_relations.py` с существующим
утверждением `D0-ARCHIVE-CAR-RELATIONS-001`. В ней все 1 024 элемента
матриц Lean и Python совпали точно, а изменение знака обнаруживается
отрицательным контролем. [Проверяемое сравнение](research/sources/d0_archive_car_comparison_2026_11_27/check.py)
и [Lean-вычисление](research/sources/d0_archive_car_comparison_2026_11_27/Compare.lean)
фиксируют кодировку состояний и порядок ролей.

`vp_archive_tensor_seam_metric_measure.py` связан с утверждением
`D0-ARCHIVE-TENSOR-RG-METRIC-MEASURE-001` как конечный контроль для 81
точки и четырёх направлений. Его проверки переведены с отключаемых при
`python -O` операторов `assert` на явные проверки, включая отрицательный
контроль. Lean-владелец формулирует соотношение для произвольной точки
`Fin 4 → ℕ`, поэтому конечный перебор указан в реестре отдельно от него.

Для четырёх других исследованных архивных скриптов проверки больше не
отключаются при `python -O`. Сохранены проверяемые выражения и обычный
вывод; [отдельный тест](../tools/test_archive_certificate_optimization.py)
сравнивает оба режима и проверяет обнаружение искажений. Эти скрипты
остаются ограниченными контрольными примерами, описанными в обзоре.

В старой строке `continuation_frontier.csv` пояснено, что raw-сопряжение
закрыто как NO-GO в действующем реестре, а символический фактор и граничное
фактор-пространство остаются отдельными задачами. Поля статуса и владельца исторической строки
сохранены для совместимости с проверкой графа.

## Проверка ID и статусов

Для актуальной привязки используйте `python3 -B tools/book_claim_coverage.py --check`.
[Указатель](book_claim_coverage.csv) сопоставляет все зарегистрированные ID с буквальными
упоминаниями во всех десяти книгах, включая имена без трёхзначного окончания.
Пустое поле упоминаний само по себе ничего не говорит о наличии доказательства.
В [таблице прежних обозначений](aliases.csv) вторая ссылка на существующий ID
допускается только с явной канонической целью. Самостоятельному ID оставлена одна запись
в [реестре](claims.csv). У методических меток и старых сокращений без цели
нет собственного научного статуса.

Единственный `UNPROVED` — `D0-ALBERT-SM-SUBGROUP-REPRESENTATION-OWNER-001`, `PROOF-TARGET`, для точного построения вложения и действия, без зарегистрированной теоремы. [Строка](claims.csv#L827).

Шесть строк имеют `release_status=DEPRECATED`, ещё одна имеет `lean_status=DEPRECATED`, `release_status=EXTERNAL-BACKGROUND`. Три deprecated-записи названы в книгах с исторической квалификацией. [Седенионы](../01_BOOKS/BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#L496) · [solid/TC](../01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#L868) · [Gromov–Hausdorff](../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#L1773).
