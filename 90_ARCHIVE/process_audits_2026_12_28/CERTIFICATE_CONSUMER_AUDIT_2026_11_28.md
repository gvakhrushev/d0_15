# Аудит 19 сертификатов без прямого имени в книгах и claims.csv

Исходный снимок `e0b8c7a749b38fee67ddf01ff3d88b096d0804f2`, 28 ноября 2026. «Не назван по имени» не значит неиспользуемый: некоторые вызываются агрегаторами, другие являются отдельными контрольными примерами или историческими записями. ID, статусы, математические формулы, данные и доказательные файлы аудитом не менялись.


## Изменения, известные в ноябре

Последующие обновления отражены в [описи](CERTIFICATE_INVENTORY.md).
Для DESI используйте [полный расчёт DR2](../05_EXPERIMENTS/DESI/desi_bao_sde_real_data_summary.md).

DESI-раннер теперь возвращает `SKIP` без создания синтетического файла,
перезаписи manifest или физического вердикта. Диагностика FORM сохраняет
проверку замороженного полинома при `python -O`; наличие файла с проверенным
хешем само по себе не выдаётся за реализованный VALUE-анализ. Тесты
воспроизводят прежний опасный сценарий на временном manifest и проверяют
отсутствие изменений входов. Исторические данные и summary в `05_EXPERIMENTS`
сохранены; прежние отметки о физическом FAIL не являются подтверждённым
результатом наблюдения. Разделы ниже фиксируют первичное обнаружение дефекта.

В пяти feedback-зависимостях десять проверок переведены на явные условия,
которые действуют и при `python -O`. Изолированные тесты сравнивают обычный
вывод и отклоняют искажения. Это сохраняет работу существующих проверок, но
не превращает безусловно печатаемые токены в доказательства заявленных
физических результатов. Выходы и исторические снимки сохранены.

## Карта 19 файлов

| Группа | Скрипты | Фактический потребитель / роль |
|---|---|---|
| Обратная связь, 6 | `vp_internal_feedback_resolvent.py`, `vp_feedback_partition_function.py`, `vp_finite_feedback_equation_of_state.py`, `vp_terminal_feedback_modes.py`, `vp_pressure_capacity_balance.py`, `vp_sde_feedback_reduction.py` | Все 6 запускает `vp_closed_vacuum_feedback_full_wave.py`. Сам агрегатор указан в `D0-CVFT-001A` и `D0-CVFT-NOGO-001`. |
| Квазикристаллическая феноменология, 5 | `vp_quasi_generation_inflation.py`, `vp_archive_phason_dark_matter.py`, `vp_window_offset_chirality.py`, `vp_phason_flip_inertia.py`, `vp_window_fractional_charge.py` | Все 5 вызывает `vp_quasicrystal_phenomenology_operator_origin.py`, записанный в `D0-QUASICRYSTAL-PHENOMENOLOGY-OPERATOR-ORIGIN-001`. |
| Общий runtime, 1 | `cert_runtime.py` | Импортируемая библиотека, например phenomenology. Удалять нельзя. |
| Совместимость имени, 1 | `vp_finite_spin2_wave_operator.py` | Обёртка concrete-оператора, вызывается `vp_macro_einstein_interface.py` под `D0-GRAVITY-MACRO-EINSTEIN-INTERFACE-001`. |
| Демонстрационный раннер DESI, 1 | `vp_desi_bao_sde_real_data.py` | Упоминается в `vp_desi_bao_sde_failure_diagnostics.py`, зарегистрированном за `D0-PASSPORT-DESI-BAO-001`; это НЕ готовый физический VALUE-runner. |
| Исторические guards, 2 | `vp_external_research_status_guard.py`, `vp_toral_time_markov_conjugacy.py` | Старые утверждения/ожидания не совпадают с текущим реестром. Сохранение обязательно до проверки всех ссылок, контрактов и хешей. |
| Самостоятельные вычисления, 3 | `vp_archive_graded_rg_extrinsic_curvature.py`, `vp_archive_car_dirac_square.py`, `vp_archive_pseudoinverse_twist.py` | Их фактическая узкая область и кандидатные владельцы описаны `02_REGISTRY/ARCHIVE_CERTIFICATE_REVIEW.md`; не считать эти скрипты общими доказательствами. |

## Шесть feedback-зависимостей

`vp_closed_vacuum_feedback_full_wave.py:47–56` запускает 6 скриптов и проверяет только код завершения и наличие 17 заранее перечисленных токенов. Это проверка согласованности строк, а не независимая проверка содержания каждого токена.

1. `vp_internal_feedback_resolvent.py:22–45` рассчитывает усечённый ряд Неймана на произвольной 3×3 матрице и глубине 15, но `c` не сравнивается с обратной матрицей или ожидаемым значением; PASS и `FAIL_EXTERNAL_MIRROR_MODEL` печатаются безусловно.
2. `vp_feedback_partition_function.py:25–52` сравнивает один 2×2 численный ряд до 15 с −log(det), допуск 0.01, и сверяет сохранённый summary через `assert_json_artifact_matches`. `PASS_FEEDBACK_VARIATION_UNIVERSAL_SOURCE` и `FAIL_PHOTON_ACCELERATION_MODEL` не сопровождаются вычислением вариации или мутацией.
3. `vp_finite_feedback_equation_of_state.py:14–41` сверяет одно арифметическое тождество при β=2 и V=8; токен `FAIL_IDEAL_GAS_CORE_POSTULATE` выводится без вычисления другой модели.
4. `vp_terminal_feedback_modes.py:14–36` применяет `all` к вручную созданным bool-словарям; нет проверки оператора, собственных пространств Higgs/Meson/Baryon или мутации, хотя эти PASS/FAIL токены печатаются.
5. `vp_pressure_capacity_balance.py:14–41` проверяет только три результата if-ветвления для (3,2), (2,2), (1,2); Horizon/A4 токены не следуют из дополнительных проверок.
6. `vp_sde_feedback_reduction.py:20–69` проверяет полином только в 0 и 1 и применяет all к семи True; DESI/SPARC, невырожденность производной и отказ вариантов не проверяются, токены перечисляются явно.

Кроме `vp_internal_feedback_resolvent.py` и агрегатора, все эти файлы используют `assert`, отключаемые `-O`. Изолированная мутация в /tmp заменяла `return "expansion"` на `return "BROKEN"`: обычный режим выдал AssertionError, `python -O` вернул 0 и напечатал PASS_PRESSURE_CAPACITY_BALANCE_REGIMES и два дополнительных PASS. У feedback_partition есть дополнительная явная сверка tracked JSON, поэтому отключение его отдельного assert не обязательно означает успех при любой мутации. Сам агрегатор запускает детей через `[sys.executable, script]` без флага `-O`; режим оптимизации переходит к детям при `PYTHONOPTIMIZE` в среде.

Пять детей (кроме feedback_partition) и агрегатор записывают некоторые результаты непосредственно в tracked `05_EXPERIMENTS/VacuumFeedback`, `DESI`, `SPARC`. `feedback_partition` вместо записи сравнивает tracked `feedback_partition_function_summary.json` с результатом и записывает второй файл в `.build`. По прямому имени в исследовательских сертификатах и CONTROL соседние файлы не найдены; тест `tools/test_cert_artifact_freshness.py:57` потребляет tracked JSON feedback_partition. Отсутствие текстовых совпадений не исключает косвенную привязку или пин каталога.

Безопасный путь: сначала зафиксировать входные хеши, граф потребителей и вывод до изменения. Явные исполняемые проверки вместо assert не меняют формулы, но должны проходить позитивные и отрицательные мутационные тесты, в т.ч. `-O`. Токены, претендующие на более сильную область, нельзя считать подтверждением пока соответствующий независимый контроль не существует. При переводе выходов в `.build` сохранить tracked снимки как источники/ожидаемые результаты, проверить зависимости и целостность исторических checkpoint; не переписывать исследования или статусы под желаемый PASS.

## Пять phenomenology-зависимостей

Все пять вычисляют bool checks и выбирают PASS/FAIL через явный `if`, не через assert, поэтому управление результатом остаётся при `-O`. Однако примеры узкие: заранее заданные три имени и словарь перехода; вручную заданные линейные функции projection(active,archive)=active и metric=active+archive; два рациональных интервала, смещённый имеет нулевой радиус; один q=44, window=0..19, kick=7 и конечный подсчёт переходов; три заданных сектора и веса |selected|/3. Они не выводят сами по себе физические поколения, темную материю, киральную калибровочную динамику, массу инерции или происхождение дробного заряда. Результаты пишутся через `cert_runtime.output_path` в `.build`.

## DESI: воспроизведённая ложная физическая метка

`vp_desi_bao_sde_real_data.py:90–113` создаёт synthetic CSV и перезаписывает manifest, если путь отсутствует; `load_data` lines 135–148 молча подставляет sample при пустом или нечитаемом входе; `compute_metrics` lines 153–159 использует baseline, равный самим данным в масштабировании 0.01; `baseline_ready=True` задан константой и hash/covariance не валидируются корректно. В изолированной копии /tmp задано `official_data_status=READY`, `status=MISSING`, `sample_data=false`, несуществующий CSV. Скрипт создал искусственный sample, изменил status на PARTIAL, но выдал rc=0, `physical_result=FAIL_DESI_BAO_SDE_REAL_DATA`, `sample_data=False`, delta_chi2=463.0035. С реальными конечными значениями скрипта `chi2_lcdm_baseline=0`, `delta_chi2>=0`, поэтому его ветка PASS с порогом `< -5` недостижима; ложный физический FAIL воспроизведён.

`vp_desi_bao_sde_failure_diagnostics.py:68–70` при hash-совпадающем READY manifest направляет к этому скрипту как к физическому confrontation, хотя этот раннер не реализует валидную статистику. Нужен fail-closed на отсутствие настоящего проверенного анализа и сохранение исходного MISSING, без синтетических файлов в официальном cache и без переписывания tracked manifest. Физическое PASS/FAIL допускается только после отдельного воспроизводимого анализа настоящей таблицы, ковариации, базового сценария и метода; user-указанные статусы и формулы не менять.

## Историческая toral-запись

`vp_toral_time_markov_conjugacy.py:2–13,145–149` называет raw torus-to-SFT homeomorphism открытым PROOF-TARGET, тогда как `claims.csv:345` и `frontier/toral_markov_frontier.csv:12` уже NO-GO. `continuation_frontier.csv:40` — legacy-строка с явным пояснением. Программа смотрит текст prerequisite на наличие строки PASS, но не запускает его, а проверка совпадения одного конечного префикса и частот L≤10 не доказывает бесконечную эквивалентность. `williams_witness=None` — локальный литерал. Нельзя автоматическим изменением статуса этой исторической записи переписать provenance; сравнить все consumers и закреплённые контракты.

`vp_external_research_status_guard.py` на текущем реестре реально FAIL, исторический checkpoint фиксирует его байты SHA256 `611e96bada0a66b5ddb0b27d9664cabbaecc2f164ca8280b0d0495be438f6375` и FAIL. Его нельзя просто переписать на PASS: отдельный новый guard мог бы проверять действительные допущения и указанные владельцы, не заменяя историю. Подробнее `02_REGISTRY/CLAIM_SCOPE_AUDIT_2026_11_28.md`.
