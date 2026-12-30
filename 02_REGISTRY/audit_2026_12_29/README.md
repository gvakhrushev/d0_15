# Аудит D0 от 29 декабря 2026 года в общей работе

[Заключение по книгам 00–09](AUDIT_RU.md) · [Метод и версии](method.md) · [Очередь](../../00_WORK/STATUS.md) · [Правила](../../00_WORK/README.md) · [Открытые PR](https://github.com/gvakhrushev/d0_15/pulls)

**Где взять работу.** Из корня отдельного чистого дерева на актуальной `origin/main` посмотри живую очередь.

```sh
python3 -B tools/task_queue.py --all-prs
```

- Для свободной строки `→ --claim` открой текущий бриф в `00_WORK/tasks/`, проверь область записи и выполни [цикл исполнителя](../../00_WORK/tasks/CTRL-D0-PARALLEL-PROGRAM.md#цикл-исполнителя). Используй отдельное имя `Agent` для каждого исполнителя.
- После [№636](https://github.com/gvakhrushev/d0_15/pull/636) живой список берёт задачи и брифы с одной версии `main`. В отставшей копии список доступен для чтения. Режим `--offline` показывает только локальные данные.
- Если указан PR, смотри его автора, шаг и препятствие. Ветка без PR тоже удерживает резерв. Метка `PLANNED` на основной ветке возможна у уже занятой работы. При несовпадении версии или владельца останови запуск.
- Для проверки готовой работы выбери ниже [применение](#применения-из-аудита). ID ведёт к исходному брифу, «Проверка» к расчётам и условиям. Повтор эксперимента и новая заявка имеют разный порядок запуска.

[Передача по темам](#передача-существующим-исполнителям) · [Границы Lean](#что-изменилось-в-ссылках-lean) · [Чтение отчётов](#что-читать-в-результате-программы) · [Исправления](#повторяемость-и-границы-исправлений) · [Команды повтора](#повторная-проверка)

## Применения из аудита

Интегратор `CTRL-D0-PARALLEL-PROGRAM` принимает результаты по исходным наблюдениям, проверке на неблагоприятном входе и конкретной подстановке в аргумент книги или паспорта. Каждая строка ниже указывает место применения. Две работы одного трека могут использовать одни данные. Их порядок сам по себе ничего не доказывает.

| Трек | Исполнение | Место применения и граница вывода |
|---|---|---|
| price | [`WRK-D0-JOINT-PRICE`](https://github.com/gvakhrushev/d0_15/blob/2334bff6b450380ad65adf70dd99ecd00923af61/00_WORK/tasks/WRK-D0-JOINT-PRICE.md) · [№583](https://github.com/gvakhrushev/d0_15/pull/583) | [Книга 03](foundation.md). [Проверка](../research/sources/d0_joint_price_calibration/README.md). При k ≥ 2 два тарифа совпадают на всех шагах до k бит. Для двух тактов с одной и той же задачей множества оптимальных историй не пересекаются. Физический тариф остаётся отдельным входом. |
| gwosc | [`WRK-D0-GWOSC-SENSITIVITY`](https://github.com/gvakhrushev/d0_15/blob/2334bff6b450380ad65adf70dd99ecd00923af61/00_WORK/tasks/WRK-D0-GWOSC-SENSITIVITY.md) · [№578](https://github.com/gvakhrushev/d0_15/pull/578) | [§07.48](data.md). [Проверка](../../05_EXPERIMENTS/GWOSC/sensitivity/README.md). На общих 315 событиях минимум замен способа оценки потерь для смены победителя в сравнении 1/φ с 0, 1/2, 5/8 и 2/3 равен 52, 5, 2 и 1 соответственно. Это чувствительность к способу расчёта. |
| spectra | [`WRK-D0-PDG-COVERAGE`](https://github.com/gvakhrushev/d0_15/blob/2334bff6b450380ad65adf70dd99ecd00923af61/00_WORK/tasks/WRK-D0-PDG-COVERAGE.md) · [№585](https://github.com/gvakhrushev/d0_15/pull/585) | [Паспорт PDG](data.md). [Проверка](../../05_EXPERIMENTS/PDG/coverage/README.md). При выборе ближайшего разложения после измерения полная сетка гарантирует ошибку менее 0,925% для любой массы от 0,5 до 200 000 МэВ в точной арифметике. Порог 5% на таком интервале ничего не различает. |
| spectra | [`WRK-D0-CORE13-JOINT-ERRORS`](https://github.com/gvakhrushev/d0_15/blob/2334bff6b450380ad65adf70dd99ecd00923af61/00_WORK/tasks/WRK-D0-CORE13-JOINT-ERRORS.md) · [№614](https://github.com/gvakhrushev/d0_15/pull/614) | [Core-13](data.md). [Проверка](../../05_EXPERIMENTS/PDG/core13_bounds/README.md). Каждый из 12 одиночных сдвигов во всём допуске сохраняет решение §04.T. Совместно b + 1 МэВ и d − 0,05 МэВ дают v ≈ 0,238 при нижнем пороге 0,5. Сумма квадратов нормированных сдвигов 26/49. Это ограничение паспорта геометрии. |
| matter | [`WRK-D0-LEPTON-SCALE`](https://github.com/gvakhrushev/d0_15/blob/2334bff6b450380ad65adf70dd99ecd00923af61/00_WORK/tasks/WRK-D0-LEPTON-SCALE.md) · [№588](https://github.com/gvakhrushev/d0_15/pull/588) | [§04.8](data.md). [Проверка](../research/sources/d0_lepton_scale/README.md). При единичных поправках общий масштаб несовместим с двумя наблюдаемыми отношениями. В архивном расчёте два разных множителя. Физическое обоснование поправок остаётся открытым. |
| matter | [`WRK-D0-CHARGE-LOCALIZATION`](https://github.com/gvakhrushev/d0_15/blob/2334bff6b450380ad65adf70dd99ecd00923af61/00_WORK/tasks/WRK-D0-CHARGE-LOCALIZATION.md) · [№622](https://github.com/gvakhrushev/d0_15/pull/622) | [Заряды](sectors.md). [Проверка](../research/sources/d0_charge_localization/README.md). При свободном выборе состояний после задания зарядов локализация равносильна X₅ = 0. Для шести рациональных зарядов при X₅ = 0, X₀ = 1/6 и трёх условиях отсутствия аномалий остаются два ряда. Их различает знак X₁. Физический способ прочесть этот знак ещё нужен. |
| passports | [`WRK-D0-PASSPORT-INPUTS`](https://github.com/gvakhrushev/d0_15/blob/2334bff6b450380ad65adf70dd99ecd00923af61/00_WORK/tasks/WRK-D0-PASSPORT-INPUTS.md) · [№594](https://github.com/gvakhrushev/d0_15/pull/594) | [17 строк в 11 программах](inputs/formal-passports.csv). [Проверка](../research/sources/d0_passport_inputs/README.md). В 73 опытах проверено фактическое чтение входов. Комментарии вместо объявлений не проходят импорт Lean. На двух указанных состояниях одной башни расстояние бесконечно при D1 = λ₀1. При D1 = c1 и c ≠ λ₀ оно равно φ^(3/2) / abs(λ₀ − c). |
| passports | [`WRK-D0-CERTIFICATE-OUTCOMES`](https://github.com/gvakhrushev/d0_15/blob/2334bff6b450380ad65adf70dd99ecd00923af61/00_WORK/tasks/WRK-D0-CERTIFICATE-OUTCOMES.md) · [№621](https://github.com/gvakhrushev/d0_15/pull/621) | [130 строк, 135 привязок](inputs/python-reviews.csv). [Проверка](../research/sources/d0_certificate_outcomes/README.md). В 121 запуске получен код 0. Среди них 118 PASS и три SKIP. Для 17 программ вид вывода распознаётся автоматически, для 104 доступна индивидуальная рецензия. Даже при PASS возможны отклонение модели и отсутствие сравнения. |
| cosmology | [`WRK-D0-BAO-VALIDATION`](https://github.com/gvakhrushev/d0_15/blob/2334bff6b450380ad65adf70dd99ecd00923af61/00_WORK/tasks/WRK-D0-BAO-VALIDATION.md) · [№584](https://github.com/gvakhrushev/d0_15/pull/584) | [DESI DR2](data.md). [Проверка](../../05_EXPERIMENTS/DESI/bao_validation/README.md). При повторной подгонке Ωₘ разность отложенных ошибок «два окна минус плоская модель» равна −7,111. Без блока z = 0,706 после новой подгонки она равна −0,468. Нужны независимые данные. |
| cosmology | [`WRK-D0-DRIFT-BOUND`](https://github.com/gvakhrushev/d0_15/blob/2334bff6b450380ad65adf70dd99ecd00923af61/00_WORK/tasks/WRK-D0-DRIFT-BOUND.md) · [№612](https://github.com/gvakhrushev/d0_15/pull/612) | [Дрейф](data.md). [Проверка](../../05_EXPERIMENTS/REDSHIFT_DRIFT/coupled_bound/README.md). Прямые наблюдения при p ≈ 0,00451 и пороге 0,001 не исключают постоянный неотрицательный дрейф. Для шести радиальных измерений DESI при Q₆ ≤ 25, общей шкале и связи FLRW нормированная разность частот в точках 0,934 и 2,33 строго больше 1/400. |
| constants | [`WRK-D0-CALIBRATION-REFERENCES`](https://github.com/gvakhrushev/d0_15/blob/2334bff6b450380ad65adf70dd99ecd00923af61/00_WORK/tasks/WRK-D0-CALIBRATION-REFERENCES.md) · [№586](https://github.com/gvakhrushev/d0_15/pull/586) | [G, α и PMNS](data.md). [Проверка](../../05_EXPERIMENTS/calibration_references/README.md). Сверены версии CODATA, NuFIT и общие входы JUNO. Совпадение с историческим интервалом α внутри найденной полосы гарантировано конструкцией. Обоснование формулы обсуждается в [№13](https://github.com/gvakhrushev/d0_15/issues/13). Два расчёта одной формулы воспроизвели 18 знаков после запятой в [§17 работы №624](https://github.com/gvakhrushev/d0_15/blob/e9f3cb0551365f4da7058d179881b970259f02aa/02_REGISTRY/research/sources/d0_dixmier_af_trace_killfirst_2026_11_28/RESULT_RU.md#L1189-L1208). При [сверке с CODATA 2022](https://github.com/gvakhrushev/d0_15/blob/e9f3cb0551365f4da7058d179881b970259f02aa/02_REGISTRY/research/sources/d0_dixmier_af_trace_killfirst_2026_11_28/RESULT_RU.md#L1247-L1255) разность составляет −1,24 стандартной неопределённости справочного числа, для CODATA 2018 она равна +3,19. Неопределённость модели неизвестна. Даже для [измерения с единичным током](https://github.com/gvakhrushev/d0_15/blob/e9f3cb0551365f4da7058d179881b970259f02aa/02_REGISTRY/research/sources/d0_dixmier_af_trace_killfirst_2026_11_28/RESULT_RU.md#L1747-L1759) нужен перенос к пределу Томсона. |
| born | [`WRK-D0-BORN-SPLITTER`](https://github.com/gvakhrushev/d0_15/blob/87917175fbd61dd132f8c3897316be63ed5391a0/00_WORK/tasks/WRK-D0-BORN-SPLITTER.md) · [№677](https://github.com/gvakhrushev/d0_15/pull/677) | [Квадратичность](foundation.md#нормировка-квадратичность-и-составная-система). [Подстановка](https://github.com/gvakhrushev/d0_15/blob/4cd75a78d7a9c80436a8db3d9fd2996838a51089/02_REGISTRY/research/sources/d0_born_splitter/VERIFICATION_RU.md). При шести повторяемых программах с управлением по записи и двух завершённых чтениях квадрат равносилен отсутствию связи через незатронутую метку и сохранению одного различия D0 с любой положительной точностью. Без такой связи из одного пустого входа [точное сравнение невозможно](https://github.com/gvakhrushev/d0_15/blob/4cd75a78d7a9c80436a8db3d9fd2996838a51089/02_REGISTRY/research/sources/d0_born_splitter/RecordCheck.lean#L196-L208). Каждое предъявление даёт одну независимую метку. |
| scale | [`WRK-D0-SCALE-INTERPOLATION`](https://github.com/gvakhrushev/d0_15/blob/87917175fbd61dd132f8c3897316be63ed5391a0/00_WORK/tasks/WRK-D0-SCALE-INTERPOLATION.md) · [№678](https://github.com/gvakhrushev/d0_15/pull/678) | [Шкала §06.25](../research/sources/d0_scale_interpolation/README.md). При Λ > 0 непрерывность, два отсчёта и закон композиции на всех вещественных шагах фиксируют Λφ⁻ˢ. Без композиции два гладких решения с тем же единичным шагом совпадают на всех целых стадиях и [различаются вдвое на четверти шага](https://github.com/gvakhrushev/d0_15/blob/5202426d22cda96a8882ab086eb65539042ae2c6/02_REGISTRY/research/sources/d0_scale_interpolation/Application.lean#L213-L245). |
| constants | [`WRK-D0-SI-READOUT`](https://github.com/gvakhrushev/d0_15/blob/87917175fbd61dd132f8c3897316be63ed5391a0/00_WORK/tasks/WRK-D0-SI-READOUT.md) · [№679](https://github.com/gvakhrushev/d0_15/pull/679) | [Свидетель аудита](inputs/InterfaceControl.lean). В [предложенной замене](https://github.com/gvakhrushev/d0_15/blob/2819a8bf7a25a041824e70d61b8855458182a49c/03_FORMALIZATION/D0/Bridge/InterpretationSpine.lean#L300-L367) проверяется, можно ли из одной записи восстановить H₀, G_N и Λ. Ядро, пакет интерпретации, коэффициенты и два слагаемых действия должны совпадать. Каждую координату калибровки проверяют отдельно. |
| operators | [`WRK-D0-EDGE-STIFFNESS`](https://github.com/gvakhrushev/d0_15/blob/87917175fbd61dd132f8c3897316be63ed5391a0/00_WORK/tasks/WRK-D0-EDGE-STIFFNESS.md) | [Разложение следа](inputs/TraceRepair.lean). Проверить энергию, нулевые направления и проекцию вариационного уравнения на симметричные матрицы без диагонали при P = BBᵀ. |

**Сохраняется ли прежний ответ?** В [проверке №677](https://github.com/gvakhrushev/d0_15/pull/677) сравниваются частоты. [Книга 00](https://github.com/gvakhrushev/d0_15/blob/4e90d060d067419e5139c9b1a24d644a41c5d843/01_BOOKS/BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#L537-L548) требует сохранить прежний ответ, если его можно запросить после замены записи. Задача `WRK-D0-BORN-RETENTION` в треке `born` проверяет, для скольких заранее указанных вопросов хватает одной новой метки на том же жребии. Сверяй [условия опыта с двумя читателями](https://github.com/gvakhrushev/d0_15/blob/a86bd2558f9fe198368013f1c1e1a382e1754ecd/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D8/M1/REPEAT_ORIGIN_RU.md#L693-L741) и [права повторного чтения](https://github.com/gvakhrushev/d0_15/blob/2da3ece5e1164d448043195a10648031fc9c2ae0/02_REGISTRY/research/sources/d0_event_memory_2026-12-29/EVENT_MEMORY_RU.md#L1655-L1675). Резерв и исполнителя проверяй через [общую очередь](../../00_WORK/STATUS.md).

### Где новые проверки меняют чтение книг

- В [§04.11](https://github.com/gvakhrushev/d0_15/blob/679a31ef63093a195793f6c9188510547dfa882c/01_BOOKS/BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#L682-L700) гравитационное условие на заряды принято с самого начала. В [выводе №622](https://github.com/gvakhrushev/d0_15/blob/0fd056473421e99ca1373d3dd392cb75b8ab4aa7/02_REGISTRY/research/sources/d0_charge_localization/README.md#L62-L75) для рациональных зарядов при нейтральном шестом поле оно следует из двух смешанных уравнений и кубического. Выбор порядка кварковых полей остаётся отдельным требованием.
- В [§04.T](https://github.com/gvakhrushev/d0_15/blob/679a31ef63093a195793f6c9188510547dfa882c/01_BOOKS/BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#L1012-L1012) две оценки используют один и тот же подогнанный радиус B. Пример [двух сдвигов](https://github.com/gvakhrushev/d0_15/blob/55d2a0b3f1911286c8c0b0b6ae7b0c7a6e8023eb/05_EXPERIMENTS/PDG/core13_bounds/README.md#L43-L54) проверяет устойчивость решения на допустимом множестве. Вероятность такого совместного отклонения без модели ошибок неизвестна.
- В [§08.48](https://github.com/gvakhrushev/d0_15/blob/679a31ef63093a195793f6c9188510547dfa882c/01_BOOKS/BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#L450-L454) на выигрыш формы сильно влияет точка 0,706. Для [§08.51.3](https://github.com/gvakhrushev/d0_15/blob/679a31ef63093a195793f6c9188510547dfa882c/01_BOOKS/BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#L723-L734) уже достаточна [проекция на два измерения](https://github.com/gvakhrushev/d0_15/blob/03c5d6e84f6f1b3d3d3306126c7bd2ff165a614c/05_EXPERIMENTS/REDSHIFT_DRIFT/coupled_bound/README.md#L239-L254) при 0,934 и 2,33. Ограничение суммы квадратов числом 25 сохраняет вывод о разности при удалении 0,706. При удалении 2,33 именно эта проверка становится невозможной. Данные двух сравнений пересекаются.

**Поправка к округлению.** В [таблице GWOSC](data.md#что-меняет-способ-оценки-полной-массы) для 315 событий при полной массе из каталога среднеквадратичная ошибка с округлением до шести знаков равна **0,004370** при k = 1/φ и **0,004409** при k = 5/8. В исходной таблице напечатаны 0,004371 и 0,004410. [Численные данные](inputs/gw_sensitivity.json) и порядок вариантов сохраняются.

**Граница результата для α.** В предложенной проверке поля, даже если [отождествить такт с единицей действия](https://github.com/gvakhrushev/d0_15/blob/0f9f6046d0b8aeb3c7b95c22e0469ff3875fa018/02_REGISTRY/research/sources/d0_dixmier_af_trace_killfirst_2026_11_28/FIELD_VERIFICATION_RU.md#L242-L262), одно обращение к полю через фазу на проекторе при одной попытке на квадрат и независимых ячейках даёт информацию Фишера не более единицы. Отсюда [верхняя граница №638](https://github.com/gvakhrushev/d0_15/blob/0f9f6046d0b8aeb3c7b95c22e0469ff3875fa018/02_REGISTRY/research/sources/d0_dixmier_af_trace_killfirst_2026_11_28/FIELD_VERIFICATION_RU.md#L403-L452) на α⁻¹ равна 4π/ln φ ≈ 26,114. Результат около 137 из №624 таким способом получить нельзя. Коррелированные ячейки, несколько обращений и другие вклады в действие требуют отдельного вывода.

В [предложении №645](https://github.com/gvakhrushev/d0_15/pull/645) сохранение качества сравнения [двух знаков потока](https://github.com/gvakhrushev/d0_15/blob/704b31160dbe5519c712560c02873012e6c1ed97/02_REGISTRY/research/sources/d0_dixmier_af_trace_killfirst_2026_11_28/SENSITIVITY_ACTION_RU.md#L102-L125) в выделенном секторе даёт ℐ = 2/φ³ на полной записи. При прямом переносе разности добавочных затрат в фазу [сопоставление в первом порядке](https://github.com/gvakhrushev/d0_15/blob/704b31160dbe5519c712560c02873012e6c1ed97/02_REGISTRY/research/sources/d0_dixmier_af_trace_killfirst_2026_11_28/SENSITIVITY_ACTION_RU.md#L375-L395) требует η = (ln φ)/2. При остальных условиях №638 получается α⁻¹ = 4π/φ³ ≈ 2,967. На конечных углах уже кубический член нарушает равенство. Если снять этот перенос, измерение фаз на [целых затратах](https://github.com/gvakhrushev/d0_15/blob/704b31160dbe5519c712560c02873012e6c1ed97/02_REGISTRY/research/sources/d0_dixmier_af_trace_killfirst_2026_11_28/SENSITIVITY_ACTION_RU.md#L452-L475) не различает η и η + 2π. Фазы половины такта были бы противоположны. Доступность такой операции остаётся открытой.

В продолжении №645 измеряют разность средних работ на ориентированном контуре. Ненулевой наклон g при согласованной ориентации фиксирует η = 1/g, если для источника и поля принять [общую единицу действия](https://github.com/gvakhrushev/d0_15/blob/13022175bfcccefad05401f0cbb38d57cb16581b/02_REGISTRY/research/sources/d0_dixmier_af_trace_killfirst_2026_11_28/SENSITIVITY_ACTION_RU.md#L711-L741). При [разнице в один такт](https://github.com/gvakhrushev/d0_15/blob/13022175bfcccefad05401f0cbb38d57cb16581b/02_REGISTRY/research/sources/d0_dixmier_af_trace_killfirst_2026_11_28/SENSITIVITY_ACTION_RU.md#L765-L798) между успешными выходами и без дополнительного регистра предельные границы для α⁻¹ равны 52,22802084 и 98,94218282 после округления. При [свободном выборе перестановок](https://github.com/gvakhrushev/d0_15/blob/13022175bfcccefad05401f0cbb38d57cb16581b/02_REGISTRY/research/sources/d0_dixmier_af_trace_killfirst_2026_11_28/SENSITIVITY_ACTION_RU.md#L866-L922) на каждой попытке и без заданной фазы такта достижимо любое вычислимое α⁻¹ ≥ 4π/ln φ. Для предсказания из M1 по-прежнему требуется обосновать выбор g и физический переход от работы к фазе.

## Передача существующим исполнителям

Привязки сверены при подготовке очереди на [6b2962940](https://github.com/gvakhrushev/d0_15/commit/6b29629407edc18f62cb533cd6c3d237c77cd5c9). Номер PR указывает на исполнение. Публикация ссылки не означает, что исполнитель уже рассмотрел замечание. Для проверки изменений сопоставь [исходный срез #516](https://github.com/gvakhrushev/d0_15/commit/1cc7a6992de75eafaacb1e1072604421b3f9aca2), [остальные версии](inputs/versions.csv) и свою базу.

| Потребитель | Вход к ближайшей проверке |
|---|---|
| `books`, [#532](https://github.com/gvakhrushev/d0_15/pull/532), `WRK-D0-MATERIALS-CLEANUP` | Сверить [основания 00–03](foundation.md), [выводы 04–09](sectors.md), [опыты и привязки](data.md), включая целочисленность в книге 09, контакты ядер, AMS, общие входы Z и ограниченность предсказаний. Проверить [указатели паспортов](inputs/experiment-pointers.csv), [сноски](inputs/footnotes.csv), [управляющие символы](inputs/control-chars.csv) и [внешние допущения](inputs/external.csv) на актуальном тексте. Для старых путей сохранить привязку к ревизии. В [разборе №662](https://github.com/gvakhrushev/d0_15/blob/9041916d137a254fbcc5c68c6bf741f6afa8df3c/02_REGISTRY/research/sources/d0_materials_cleanup/RESULT_RU.md#L138-L248) отмечены как восстановленные ссылки, так и пробелы. В [журнале чтения](https://github.com/gvakhrushev/d0_15/blob/ad00923afe806a722e920b9766aed854eb7e0eba/02_REGISTRY/research/sources/d0_books_maintenance/REVIEW_RU.md) зафиксирована проверка книг. Для §09.05 см. [прежний читатель](https://github.com/gvakhrushev/d0_15/blob/2334bff6b450380ad65adf70dd99ecd00923af61/04_CERTIFICATES/gw_protocols.py#L20-L49) и [проверку целостности](https://github.com/gvakhrushev/d0_15/blob/c5a7aa29532170e0b7947e0fd78ecf67e1a3acc4/04_CERTIFICATES/gw_protocols.py#L81-L110). Приёмка плана испытаний не устанавливает обнаружение сигнала. |
| `records`, [#534](https://github.com/gvakhrushev/d0_15/pull/534), `WRK-D0-CONDENSED-TORUS` | Применить [два разных слова с одним образом](inputs/TorusCollision.lean), [ответы](inputs/TwoAnswers.lean) и [границы для меток](inputs/label-thresholds.csv) при неизвестном прошлом. Сверить цену доступа к [моментам](inputs/moment_access.py). [Проверка на торе](https://github.com/gvakhrushev/d0_15/blob/cdd59ea56541cf42a20a8acdb24cbcbb92f0908f/02_REGISTRY/research/sources/d0_condensed_torus/PROOF_RU.md#L465-L490) использует 972 порога. Дополнительное измерение момента различает соседние веса при допуске строго меньше 6λ³, слова одного веса остаются неразличимы этим прибором. |
| `operators`, [#531](https://github.com/gvakhrushev/d0_15/pull/531), `WRK-D0-LIQUID-MEASURES`, `WRK-D0-COFRAME-INCREMENTS` | [Перенос на семейства](refactor.md), согласование мер и [контроль приращений](inputs/CoframeLimit.lean). Проверить область действия обратного оператора и норму предела. Для [мер нулевой массы](https://github.com/gvakhrushev/d0_15/blob/59418981d96e65678cf0c5d9bff334405c81dade/02_REGISTRY/research/sources/d0_liquid_measures/MEASURES_RU.md#L1-L17) множитель 2 относится к сумме степеней. Для корня степени p множитель 2^(1/p). |
| [#535](https://github.com/gvakhrushev/d0_15/pull/535) | Сверить стоимость повышения точности при сохранённой записи с [двумя ценами](foundation.md). Задача price касается совместных масок при совпадающих малых тарифах. [Сопоставление с №583](https://github.com/gvakhrushev/d0_15/blob/5fa54c646c287cd9d45905cdef2e8e9a767e87a4/02_REGISTRY/research/sources/d0_condensed_observations_2026-12-29/PRICE_OF_ORDER_RU.md#L362-L369) использует порог q + 4 = 8k. Отождествление четверти единицы цены с тактом требует отдельной калибровки. |
| `WRK-D0-PROOF-ARCHITECTURE-FORMALIZATION` | [Реестр и воспроизводимость](verification.md), [889 строк на исходной версии](inputs/claims.csv), [31 допущение](inputs/bridge-shapes.csv), [снятие посылок](inputs/premise-cuts.csv), [точные проверки вычислений](inputs/native-exact.csv), [открытые утверждения](inputs/open.csv). Проверять непустоту входов и использование гипотез в теле доказательства. Тип шкалы уже исправлен в [f0d82e8d2](https://github.com/gvakhrushev/d0_15/commit/f0d82e8d20ae482222431ee29d4611da088430e4). В [аффинном примере №540](https://github.com/gvakhrushev/d0_15/blob/07b1c2c96407bf8a826e9abf9913e10f6ae59421/03_FORMALIZATION/D0/GRClosure/TypedBridgeInterfaces.lean#L249-L271) равенство касается β. Совпадение шкалы с наблюдениями на каждой целой стадии проверяется [в №678](https://github.com/gvakhrushev/d0_15/blob/5202426d22cda96a8882ab086eb65539042ae2c6/02_REGISTRY/research/sources/d0_scale_interpolation/Application.lean#L70-L86). См. [первоначальный пример](https://github.com/gvakhrushev/d0_15/blob/2334bff6b450380ad65adf70dd99ecd00923af61/02_REGISTRY/audit_2026_12_29/inputs/SmoothWitness.lean). Для продолжения [сверь состав приёмки](#какие-модули-из-402-вошли-в-сборку). |
| Редакторы статьи, [#533](https://github.com/gvakhrushev/d0_15/pull/533), [#537](https://github.com/gvakhrushev/d0_15/pull/537), [#540](https://github.com/gvakhrushev/d0_15/pull/540), [#542](https://github.com/gvakhrushev/d0_15/pull/542) | [Tracks 1–21](refactor.md), [имена и типы](inputs/article-crosswalk.csv), [фиксированная строка](inputs/FixedRow.lean). Сверить нормы сетки, тепловой след, FLRW, член Λ, семь интерфейсов, повтор ответа в 74 пробах и вход оценки хвоста. В редакции от [2f55dad48](https://github.com/gvakhrushev/d0_15/blob/2f55dad4846135d22ab2281c0ff60b4fd3df52b3/00_CORE_PAPER/D0_CORE_PAPER.md) уже нет прежних 17 имён. Уточнены равенство представителей [на торе](https://github.com/gvakhrushev/d0_15/blob/2f55dad4846135d22ab2281c0ff60b4fd3df52b3/00_CORE_PAPER/D0_CORE_PAPER.md#L259-L266), класс метрик [в расчёте FLRW](https://github.com/gvakhrushev/d0_15/blob/2f55dad4846135d22ab2281c0ff60b4fd3df52b3/00_CORE_PAPER/D0_CORE_PAPER.md#L288-L298), входной ряд [для теплового следа](https://github.com/gvakhrushev/d0_15/blob/2f55dad4846135d22ab2281c0ff60b4fd3df52b3/00_CORE_PAPER/D0_CORE_PAPER.md#L338-L359) и [повтор одного ответа](https://github.com/gvakhrushev/d0_15/blob/2f55dad4846135d22ab2281c0ff60b4fd3df52b3/00_CORE_PAPER/D0_CORE_PAPER.md#L494-L501) для 74 индексов. Для [оценки по строке](https://github.com/gvakhrushev/d0_15/blob/2f55dad4846135d22ab2281c0ff60b4fd3df52b3/00_CORE_PAPER/D0_CORE_PAPER.md#L148-L161) остаётся получить границу из разрешённых наблюдений до выбора бюджета. При свободном бюджете даже заданные заранее строка и срез допускают подстановку самой ошибки. |
| Научный рецензент ОТО, [#334](https://github.com/gvakhrushev/d0_15/pull/334) | [Полный аргумент и две ручные сверки](gravity.md), [входы приложений](inputs/assembly-inputs.csv) и [решения](inputs/assembly-pins.csv). При `finish.stop = true` использовать принятую семью, оба знака, все 74 координаты, тот же коэффициент усиления и оба предела. Внешняя проверка физического прочтения отделена от условного Lean и внутренней приёмки 16/16. `GR_closed=false`. |

### Какое чтение разрешено

В [опыте №626](https://github.com/gvakhrushev/d0_15/blob/3f0293375a5bfad42935bdf573fd4100650e9230/02_REGISTRY/research/sources/d0_event_memory_2026-12-29/EVENT_MEMORY_RU.md#L452-L470) все шесть упорядоченных пар позиций дают одни и те же частоты (15, 9, 9, 6) из 39 на обеих подготовках. После H в первой позиции вероятность L на второй равна 9/24 в обоих случаях. Вероятность двух следующих H равна 9/24 в первом случае и 10/24 во втором. Для [сравнения будущих ответов](foundation.md) важно выяснить, можно ли читать третью позицию той же записи. Независимый перезапуск с прежним прибором этого ответа не даёт.

Если после записи проверяющий вправе выбрать любую из двух старых меток и безошибочно сверить её с образцом, одна запись должна различать все допустимые пары. См. [позднюю сверку в №629](https://github.com/gvakhrushev/d0_15/blob/501168bc674142c974cb4645b44cd23b922da127/02_REGISTRY/research/sources/d0_event_memory_2026-12-29/EVENT_MEMORY_RU.md#L434-L447) и [границу на дополнительную память](https://github.com/gvakhrushev/d0_15/blob/501168bc674142c974cb4645b44cd23b922da127/02_REGISTRY/research/sources/d0_event_memory_2026-12-29/EVENT_MEMORY_RU.md#L476-L494). Для n двоичных пар со всеми 4ⁿ входами и только двумя выходами 00 и 11 на пару требуется не менее 2ⁿ различимых вариантов остальных данных при фиксированном выходе в худшем случае. Запись (x, x) и бит x ⊕ y на пару достигают границы. Возможность такой сверки и ограничение внутренней памяти нужно обосновать при [выводе золотого отношения](foundation.md#почему-появляется-золотое-число).

### Условие для переноса метрики

Для [всех ограниченных семейств](https://github.com/gvakhrushev/d0_15/blob/0e9f21966c78bebdab0ab832af7c9ce9d8cf6c24/03_FORMALIZATION/D0/Condensed/CondensedLorentzianDescent.lean#L115-L141) сравнение в №600 равносильно непустоте пространства проб и нулевому оператору подъёма на каждой стадии. В варианте для [правых обратных](https://github.com/gvakhrushev/d0_15/blob/0e9f21966c78bebdab0ab832af7c9ce9d8cf6c24/03_FORMALIZATION/D0/Condensed/CondensedLorentzianDescent.lean#L143-L173) нужно предъявить сами операторы и доказать оценку для них.

В №602 разделены [два порядка предела](https://github.com/gvakhrushev/d0_15/blob/6cc5ad82a211b9660ab3ce17664932ed3af8f0d8/00_CORE_PAPER/D0_CORE_PAPER.md#L278-L294). При фиксированной координате общий отрыв определителя от нуля сохраняется при приближении. Если в одной записи двигаться по координатам, возмущения уходят к нулю, определитель стремится к определителю фона. Для [башни](refactor.md#условие-для-невырожденной-метрики) с приращениями требуется отдельный шаг. В `WRK-D0-COFRAME-INCREMENTS` нужно получить отрыв определителя для фона с **суммой** приращений из оценки самих приращений.

### Проверка переноса в книги и аргумент ОТО

В редакции [№532](https://github.com/gvakhrushev/d0_15/pull/532) можно проверить следующие изменения.

- В [§09.11](https://github.com/gvakhrushev/d0_15/blob/679a31ef63093a195793f6c9188510547dfa882c/01_BOOKS/BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#L233-L239) целым на сдвинутой решётке является 4n²f. При X = Y = δ = 1 получаем n²f = 5/4. Для чётного n точность хранения трёх квадратов сохраняется.
- [Контрольную хорду](https://github.com/gvakhrushev/d0_15/blob/679a31ef63093a195793f6c9188510547dfa882c/01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#L2453-L2460) можно сменить с 56 на 01 при одной и той же покомпонентной границе ошибки извлечённых Kᵢⱼ. Коэффициент усиления для восстановленных компонент уменьшается с 509/33 до 3701/484. Для ошибок самих часов нужна отдельная оценка.
- В [§07.48](https://github.com/gvakhrushev/d0_15/blob/679a31ef63093a195793f6c9188510547dfa882c/01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#L1760-L1769) смена только оценки полной массы на тех же 315 событиях меняет порядок 1/φ и 1/2. Повторная фильтрация даёт уже другую выборку.
- Пример в [§06.8S](https://github.com/gvakhrushev/d0_15/blob/679a31ef63093a195793f6c9188510547dfa882c/01_BOOKS/BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#L512-L520) даёт два разных движения даже при сохранении одной связи. Для сравнения метрик [в книге 03](https://github.com/gvakhrushev/d0_15/blob/679a31ef63093a195793f6c9188510547dfa882c/01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#L878-L886) различай начало с целого уровня и вычитание проекции на единицу. [Расчёт №594](../research/sources/d0_passport_inputs/README.md#контроль-на-одном-и-том-же-представлении) показывает, где этот выбор меняет расстояние.

Для [сборки ОТО](https://github.com/gvakhrushev/d0_15/blob/4b747cc534558da9ef1bedf8d1b7045304f75afa/02_REGISTRY/gr_assembly/applications.json) [проверка](inputs/check_assembly.py) воспроизвела 16 строк, 83 входа и 198 ссылок. В книгах 00, 01 и 03 изменён текст. Для 44 ссылок на эти три книги источником остаются указанные исторические версии. В редакции №532 также найдены все 15 разных цитат из сборки. Научному рецензенту нужно проверить [старый ответ](gravity.md#сохранение-старого-ответа), [два режима с общими расходами](gravity.md#при-каком-опыте-становится-видна-общая-цена) и [полную вариацию](gravity.md#прохождение-через-полную-вариацию) на одном исполнении.

### Какие модули из №402 вошли в сборку

У [№402](https://github.com/gvakhrushev/d0_15/pull/402) статус MERGED. В [архивном коммите](https://github.com/gvakhrushev/d0_15/commit/7ed8230095d06e965779ec0c5c59bbe2fddd746a) дерево полностью совпадает с первым родителем. Перед продолжением по [брифу](https://github.com/gvakhrushev/d0_15/blob/4b747cc534558da9ef1bedf8d1b7045304f75afa/00_WORK/tasks/WRK-D0-PROOF-ARCHITECTURE-FORMALIZATION.md) проверь, что уже принято из 140 добавленных в той ветке модулей Lean.

- Две отдельные приёмки охватили [81 модуль](https://github.com/gvakhrushev/d0_15/blob/4b747cc534558da9ef1bedf8d1b7045304f75afa/02_REGISTRY/research/sources/d0_proof_architecture_intake_2026_11_29/INPUTS.json) и [ещё 38](https://github.com/gvakhrushev/d0_15/blob/4b747cc534558da9ef1bedf8d1b7045304f75afa/02_REGISTRY/research/sources/d0_proof_architecture_compatible_intake_2026_12_05/manifest.json). Все 119 напрямую импортированы в [ProofArchitectureIntake](https://github.com/gvakhrushev/d0_15/blob/4b747cc534558da9ef1bedf8d1b7045304f75afa/03_FORMALIZATION/D0/Research/ProofArchitectureIntake.lean). У 117 файлов совпадают все байты, у двух удалены только пустые строки в конце.
- При второй приёмке пять модулей не собрались, сборку 14 зависимых пропустили. Ещё два собрались, но остались за пределами приёмки из-за различия версий сертификата, на который ведёт символическая ссылка.

[Изолированный повтор](../../90_ARCHIVE/d0_consolidation_2026_12_23/lean_402/README.md) собирает эти 21 модуль с их исходными зависимостями. В частности, в проверенной основной версии базис внешней алгебры упорядочен по `roleCode`, хотя комментарий называет `roleOrderIndex`. Знаки 12 из 32 разрешённых вставок расходятся до смены знаков базисных векторов. Повтор сохраняет границу прежней приёмки.

В [исходном отчёте](https://github.com/gvakhrushev/d0_15/blob/e9a3a87dd0ce46e74e4a41fcfad26e98e7e0fe39/02_REGISTRY/research/D0_PROOF_ARCHITECTURE_AND_FORMALIZATION.md#L1-L5) не зафиксирован полный состав утверждений C0. Из числа модулей нельзя получить процент формализации теории.

## Что изменилось в ссылках Lean

В [реестре](https://github.com/gvakhrushev/d0_15/blob/4b747cc534558da9ef1bedf8d1b7045304f75afa/02_REGISTRY/claims.csv) относительно исходного среза у одной из 889 строк изменились имя доказательства и примечание. В таблице из 31 допущения изменений нет. При этом для одного допущения поменялся сам исходник. Теперь [тип шкалы](https://github.com/gvakhrushev/d0_15/blob/4b747cc534558da9ef1bedf8d1b7045304f75afa/03_FORMALIZATION/D0/Bridge/Assumptions/SmoothInterpolation.lean#L5-L17) задан явно. Из [примера продолжения](inputs/SmoothWitness.lean) на исправленный тип [перенесена геометрическая кривая](https://github.com/gvakhrushev/d0_15/blob/5202426d22cda96a8882ab086eb65539042ae2c6/02_REGISTRY/research/sources/d0_scale_interpolation/Readback.lean#L11-L16). Старый аргумент `smooth_input_empty` в [проверке от 29 декабря](inputs/BridgeShapes.lean) относится к прежней версии.

Для 18 из 31 входов с [полями-высказываниями](inputs/bridge-shapes.csv) укажи в приложении конкретные данные и докажи требуемое свойство на них. Для [29 теорем](inputs/premise-cuts.csv) перед использованием сравни исходную и усиленную формулировки. В исходном опыте Lean принял исключение 35 условий. Тексты 25 модулей этих теорем сохранились. Лишнее условие одного доказательства может понадобиться при физическом применении. Проверь также, что [буквальная константа](inputs/constant-props.csv) не служит единственным обоснованием физического запрета.

В [исходной проверке](verification.md#три-пометки-lean_proved-без-прямой-ссылки-на-theorem) отмечены три строки. Теперь для [обычного коммутатора](https://github.com/gvakhrushev/d0_15/blob/0f5b9c150b6be9121415e71f5e9d3a16d76e7a06/02_REGISTRY/claims.csv#L100) указано [доказательство](https://github.com/gvakhrushev/d0_15/blob/0f5b9c150b6be9121415e71f5e9d3a16d76e7a06/03_FORMALIZATION/D0/Bridge/OperatorOriginIndex.lean#L25-L29) равенства [A,A] = 0. На [двух различных кватернионных направлениях](https://github.com/gvakhrushev/d0_15/blob/0f5b9c150b6be9121415e71f5e9d3a16d76e7a06/03_FORMALIZATION/D0/Geometry/QuaternionMixedCurvature.lean#L125-L147) квадрат нормы Фробениуса смешанного коммутатора равен 16. Из тождества для одного аргумента абелевость алгебры не следует.

В двух других строках результат извлекается из структуры. Например, [поле индекса](https://github.com/gvakhrushev/d0_15/blob/0f5b9c150b6be9121415e71f5e9d3a16d76e7a06/03_FORMALIZATION/D0/Bridge/FinalBridgeIndex.lean#L168-L180) даёт нормировку для заданного положительного отклика, а [свидетельства](https://github.com/gvakhrushev/d0_15/blob/0f5b9c150b6be9121415e71f5e9d3a16d76e7a06/03_FORMALIZATION/D0/Dynamics/ToralShiftEquivalence.lean#L157-L173) подобия и унимодулярности сохраняют ровно эти инварианты. Полного сопряжения из них не следует.

[Повторный обход](inputs/ClaimAudit.lean) на [проверенной версии](https://github.com/gvakhrushev/d0_15/blob/0f5b9c150b6be9121415e71f5e9d3a16d76e7a06/03_FORMALIZATION/D0/TheoremLedger/ClaimMap.lean#L325-L328) дал 2 970 ссылок, в том числе 2 910 разных имён. Среди них 2 853 теоремы, 55 определений и два индуктивных типа. У 2 909 общих имён напечатанные типы совпали. Зависимости тел доказательств нужно сверять отдельно. Например, в потребителе для φ-вакуума [числа ветвей](https://github.com/gvakhrushev/d0_15/blob/0f5b9c150b6be9121415e71f5e9d3a16d76e7a06/03_FORMALIZATION/D0/Condensed/CondensedPhiVacuum.lean#L35-L58) проверяются в ядре Lean.

## Что читать в результате программы

[Проверка по каждому утверждению](../research/sources/d0_certificate_outcomes/README.md) отличает исходный запуск от результата на изменённых входах. Для новой записи нужен отчёт с указанием версии кода. Один и тот же конец журнала возможен у двух версий.

- В опыте [№628](https://github.com/gvakhrushev/d0_15/pull/628) на [разрезе между 0 и 3](https://github.com/gvakhrushev/d0_15/blob/cee2b43a615702093b04778b8369fbd071be4bbb/04_CERTIFICATES/vp_finite_mincut_holographic_entropy.py#L65-L96) достигается минимальная ёмкость 0. Заданный разрез со стороны вершин 0 и 1 имеет ёмкость 4. Её четверть по определению равна 1. Ни один из этих расчётов не измеряет квантовую энтропию.
- В [№630](https://github.com/gvakhrushev/d0_15/pull/630) [проверка полей DSS](https://github.com/gvakhrushev/d0_15/blob/5005984ada2e80ff82f5fed859b7d4c43038b811/04_CERTIFICATES/vp_critical_collapse_dss_echo_lattice.py#L52-L80) сверяет идентификатор и описание публикации. Внешний блокнот пропущен. Пять постоянных сообщений старой программы GravityEH также не подтверждают вычисление отклика.
- В [№634](https://github.com/gvakhrushev/d0_15/pull/634) показано [ограничение QNM](https://github.com/gvakhrushev/d0_15/blob/52056b13ce4b5720232f2d330b256c9cb14518e6/04_CERTIFICATES/vp_qnm_delta0_overtone_ladder.py#L185-L202). Пустая таблица и повреждённая таблица различаются. Даже корректная пара входов оставляет открытым сравнение частот с базовой моделью.

## Повторяемость и границы исправлений

[Диагностика](diagnostics.md) и [таблица 464 запусков](inputs/research.csv) сохраняют исходные отказы. Шесть первоначальных отказов разобраны ниже. Отдельно для 13 программ хватило увеличения только внешнего времени.

Для сравнения, в запуске GitHub Actions `52591384058` на [№578](https://github.com/gvakhrushev/d0_15/pull/578) успешно прошли 269 из 464 программ исходного списка. Остальные 195 в эту выборку не входили. В 74 случаях использованы исторические входы. Например, [запись об источнике full128](https://github.com/gvakhrushev/d0_15/blob/38ef8e9e55defa7c3f682f1e35257395bf6a4c87/02_REGISTRY/research/sources/d0_pilot_historical_inputs_2026-11-29/MANIFEST.json#L1186-L1197) указывает прежнюю версию книги 03. Проверить состав входов позволяет [правило повтора](https://github.com/gvakhrushev/d0_15/blob/38ef8e9e55defa7c3f682f1e35257395bf6a4c87/tools/run_research_certs.py#L235-L248). Результат CI относится именно к этой выборке и этим версиям.

- Для трёх символьных отказов [№566](https://github.com/gvakhrushev/d0_15/pull/566) исправил вычисления и сохранил отрицательные примеры. Исходные проверки — [изолированные варианты](inputs/symbolic_variants.py) и [смешанные направления](inputs/mixed_modes.py). У обоих исходных векторов квадрат −13, равенство для λ проверяется в кольце многочленов, ось в двух секторах требует перестановки.
- У full128 [порядок накопления длинных сумм](inputs/full128_numerics.py) проверен отдельно на двух реализациях BLAS. Допуски сохранены. [Протокол и команды](https://github.com/gvakhrushev/d0_15/pull/604) относятся к диагностическому варианту.
- Для обеих программ E(2) [повтор](#границы-проверки-e2) с увеличенным внутренним временем проверяет полный журнал и четыре именованные матрицы. Исходные файлы и их прежние результаты сохранены. Эти проверки не доказывают существование нелинейной стационарной точки.
- Для `EXP-A4D-JOINT-RESPONSE-DECOUPLING-MICROSTRUCTURE` есть [контроль одной комбинации уравнений №232](inputs/warp_verify.py). В исходных единицах для конечных t ≠ 0 установлена нижняя граница относительной невязки 1/204, при 0 < |t| ≤ 1 она усиливается до 1/24. В нуле знаменатель равен нулю.
- В [серии B](inputs/series-b.csv) два расхождения из 48 остаются в [протоколе](https://github.com/gvakhrushev/d0_15/blob/5f20359afec990305d848693cc74dd96f26b2187/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/DRAFT_B_RU.md#L32-L39). Исправление [пуска без кэша](https://github.com/gvakhrushev/d0_15/blob/5f20359afec990305d848693cc74dd96f26b2187/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/scripts/lattice_spectrum.py#L82-L95) в [№552](https://github.com/gvakhrushev/d0_15/pull/552) сохранило эталоны. На macOS arm64 с NumPy 2.4.6 и Accelerate при повторе на этом срезе совпали метрика и все шесть сохранённых матриц 45×45. Проверки [№536](https://github.com/gvakhrushev/d0_15/pull/536), [№557](https://github.com/gvakhrushev/d0_15/pull/557), [№571](https://github.com/gvakhrushev/d0_15/pull/571), [№580](https://github.com/gvakhrushev/d0_15/pull/580) и сохранение истории [№546](https://github.com/gvakhrushev/d0_15/pull/546), [№548](https://github.com/gvakhrushev/d0_15/pull/548) имеют свой предмет.

## Повторная проверка

Из корня репозитория, Python 3.11 или новее, без загрузки внешних каталогов

```sh
cd 02_REGISTRY/audit_2026_12_29
shasum -a 256 -c SHA256SUMS
python3 -B inputs/jacobian_verify.py
python3 -B inputs/warp_verify.py
python3 -B inputs/gw_switch.py --verify
```

Последняя команда проверяет минимум замен по сохранённым границам. Контрольная сумма `gw-switch-bounds.csv` теперь закреплена и в самой программе. Замена границ у двух событий вместе с пересчётом хеша внутри `gw-switch.json` отклоняется даже при неизменных итогах и списках свидетелей. Для повторного вычисления границ нужны исходный файл v25 и перечень 315 разных событий.

В `gw-switch.json` и `warp-dual.json` ключи должны быть однозначными. Для целых чисел используй целочисленную запись JSON. Например, `true` вместо номера строки 1 отклоняется. В проверке №232 можно передать другой свидетель с теми же полиномиальными тождествами и требуемой границей нормы. Команда `python3 -B inputs/warp_verify.py путь/к/свидетелю.json` проверяет его по исходным коэффициентам.

Остальные программы в `inputs/` относятся к закреплённым в них ревизиям и входам, могут писать результаты рядом с собой или требовать внешних зависимостей. Копируй нужные программы и их входы во временную папку, запускай из отдельного дерева правильной версии. Для Lean используй окружение соответствующего проекта. Исходный каталог проверки оставляй неизменным.

Проверка якобиана требует все четыре матрицы. Все 50 программ в `inputs/`, использующих `assert`, останавливаются при `-O` и `-OO`. Это относится и к запуску с унаследованным `PYTHONOPTIMIZE=1` или `2`. В [предыдущей версии](https://github.com/gvakhrushev/d0_15/tree/0e61e80f3fdc9fd18af37b49bc1993c0aa6ae4a4/02_REGISTRY/audit_2026_12_29/inputs) у 28 программ такой защиты не было. Например, при отключённых проверках `python_reviews.py` мог воспроизвести 130 строк даже при полном отсутствии каталога `04_CERTIFICATES/`. В обычном режиме для той же проверки по-прежнему нужен 121 файл с исходными хешами. Для проверки отказов на временных копиях запусти из каталога аудита `python3 -B test_replay.py` с зависимостями из [корневого списка](../../requirements.txt).

В [первой публикации](https://github.com/gvakhrushev/d0_15/tree/06571e4068a61c5a9a53fd63dd07d11090b6a9c6/02_REGISTRY/audit_2026_12_29) сохранены исходные программы и их контрольные суммы. В [первой правке проверок](https://github.com/gvakhrushev/d0_15/pull/565) изменились суммы двух программ, `jacobian_verify.py` и `gw_switch.py`. [В версии перед повторной проверкой E(2)](https://github.com/gvakhrushev/d0_15/tree/2334bff6b450380ad65adf70dd99ecd00923af61/02_REGISTRY/audit_2026_12_29) сохранены все четыре прежние программы E(2). После [проверки E(2)](https://github.com/gvakhrushev/d0_15/pull/604) изменены суммы 28 программ с новой защитой от отключения проверок и двух программ, читающих свидетельства GWOSC и №232. Расчётные данные, исходные журналы и девять разделов сохранены.

В общем [процессе проверок](../../.github/workflows/guards.yml) `AuditInventory` сверяет девять разделов и 250 приложений с `SHA256SUMS` при каждом запуске. Локальный повтор из каталога аудита — `python3 -I -B test_replay.py AuditInventory`. Для всего набора на временных копиях — `python3 -I -B test_replay.py`. В CI `ReplayTests` добавляется при изменении входов, сумм, тестов, атрибутов архива, реестра утверждений, зависимостей или самого процесса, а также без доступной базы сравнения. Этот шаг работает без внешнего каталога событий и без запуска исторических сертификатов.

В Git включены девять разделов, исходные контроли, прикладные таблицы и короткие журналы. Ссылки на старые пространства имён переведены на ревизии. Для большинства текстов нормализованы окончания строк. В `gw-switch-bounds.csv` сохранены исходные байты, так как программа проверяет их хеш. `SHA256SUMS` относится к разделам и приложениям этой копии. Пометка «полный пакет» обозначает отдельные технические выгрузки или журналы из исходного отчёта `D0-audit-2026-12-29.zip` (SHA-256 `eaeaea278049f6c315fee6b85859160214cd7d00a43c12b8687c5cd1cea1b42d`). Внешние каталоги, интерактивная оболочка и полные потоки сборки в Git не включены. Локальная редакция `2da7dceaf` упоминается только для сопоставления версий. Научный статус проверяй по текущему реестру и решениям, а состояние работы по очереди и PR.

**Источник GWOSC.** Идентификаторы событий и названия выпусков в приложениях получены из [GWOSC Event Portal Snapshots, v25](https://doi.org/10.5281/zenodo.25386521), LIGO Scientific Collaboration, Virgo Collaboration и KAGRA Collaboration, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Отбор, предсказания, границы разностей квадратов ошибок и расчёты чувствительности выполнены в ходе аудита.

## Как повторить исходную проверку своего трека

Сначала прочитай бриф и проверь резерв. При переносе сравнивай действующий код с исторической версией. Для воспроизведения исторической проверки приготовь отдельное рабочее дерево. Сценарии могут создавать или заменять отчёты рядом с собой. Команды ниже запускают их на временных копиях.

В терминале из корня версии, содержащей этот аудит, с Python 3.11 и зависимостями из `requirements.txt`

```bash
A="$PWD/02_REGISTRY/audit_2026_12_29"
PY="$(command -v python3)"
"$PY" -B -c 'import sys; sys.exit(0 if __debug__ and sys.version_info >= (3,11) else 1)' || exit 1
(cd "$A" && shasum -a 256 -c SHA256SUMS) || exit 1
D0_TMP="$(mktemp -d)" || exit 1
cp -R "$A/inputs" "$D0_TMP/"
E="$D0_TMP/inputs"
BASE=1cc7a6992de75eafaacb1e1072604421b3f9aca2
git worktree add --detach "$D0_TMP/repo" "$BASE" && cd "$D0_TMP/repo" || exit 1
```

Ниже выбирай только относящуюся к задаче строку. Проверка порогов из готовой таблицы отделена от её пересчёта. Не применяй `-O` или `PYTHONOPTIMIZE` к историческим скриптам. Часть из них использует `assert` для проверки самих входов.

| Трек | Проверка на исходной версии | Что потребуется |
|---|---|---|
| price | `AnyCalibration.lean`, `PriceChoice.lean` | Первый контроль относится к словам, второй к интерфейсу исполнения |
| matter | `LeptonScale.lean`, `ChargeLocalization.lean` | Импорты модулей Matter на той же базе |
| spectra | `"$PY" -B "$E/pdg_control.py"` и `"$PY" -B "$E/pdg_density.py"`, затем при необходимости `PDGCover.lean` | Массы и протоколы уже в Git |
| spectra, Core-13 | `"$PY" -B "$E/core13.py" && "$PY" -B "$E/core13_interval.py" && "$PY" -B "$E/core13_rank_exact.py"` | Первая программа создаёт `core13.json` для третьей, интервальная часть использует python-flint |
| passports | `"$PY" -B "$E/formal_passports.py" && "$PY" -B "$E/python_reviews.py"` | У первой программы фиксированный HEAD. Сравни строки CSV с оригиналом по полям |
| constants | `"$PY" -B "$E/controls.py"` | Сравни результаты с `controls.json`, перед физическим выводом проверь редакции первоисточников |
| gwosc | `"$PY" -B "$E/gw_control.py"` по выпущенной таблице. Для повторного чтения каталога `"$PY" -B "$E/gw_sensitivity.py" && "$PY" -B "$E/gw_switch.py"` | Нужен GWTC-v25.json. Сверь `gw-switch-bounds.csv` и `gw-switch.json` с файлами в `$A/inputs` |
| cosmology | `"$PY" -B "$E/bao_control.py"` или `"$PY" -B "$E/drift_control.py"`, для границы также `DriftBound.lean` | Две таблицы DESI DR2. Архивы исходников работ о дрейфе уже в Git |

Для Lean нужен подготовленный проект этой же ревизии в `03_FORMALIZATION`, включая прямые импорты. После точечной сборки используй, например, `(cd 03_FORMALIZATION && lake env lean "$E/AnyCalibration.lean")`. Исторические файлы не входят в основную библиотеку.

Для внешних входов сверяй [размеры и SHA-256](inputs/external-inputs.csv). Если нет нужного кэша, запусти только соответствующий загрузчик в отдельном дереве. Обе команды требуют сети для получения отсутствующих данных.

```bash
"$PY" -B 04_CERTIFICATES/vp_ligo_merger_mass_defect_current_catalog.py --mode clean_BBH_run --fetch --check
"$PY" -B 04_CERTIFICATES/vp_phi_step_h_desi_dr2.py --fetch --check
```

### Проверка деклараций и зависимостей Lean

Для повторения раздела [о доказательствах](verification.md) используй корень временного дерева на `$BASE` и переменные выше. В свежем дереве заранее подготовь зависимости на версии из `03_FORMALIZATION/lean-toolchain`. Для получения кэша Mathlib выполни `(cd 03_FORMALIZATION && lake exe cache get)` до `final`. При отсутствии кэша нужна сеть. [Восстановление таблицы](replay_declarations.py) принимает журнал `ClaimAudit.lean`, сохраняет все 2 970 ссылок на 2 910 имён и проверяет SHA-256 исходного `declarations.csv` с учётом BOM и CRLF. Каждый запуск требует нового каталога вывода.

```bash
(
  set -eu
  test "$(git rev-parse HEAD)" = "$BASE"
  unset AUDIT_NAMES AUDIT_HEARTBEATS
  R="$(mktemp -d "$D0_TMP/formal.XXXXXX")"
  echo "$R"
  cp "$E/claims.csv" "$E/dependencies.csv" "$E/native_exact.py" "$R/"
  "$PY" -I -B tools/lean_task_build.py final
  audit_lean() {
    (cd 03_FORMALIZATION && LEAN_NUM_THREADS=1 lake env lean "$E/$1.lean") > "$R/$2"
  }
  audit_lean ClaimAudit claims-elab
  "$PY" -I -B "$A/replay_declarations.py" "$R/claims-elab" "$R/declarations.csv"
  audit_lean FlowAudit flow
  "$PY" -I -B "$E/flow.py" "$R/flow" "$R"
  audit_lean PermutationRepair permutation-repair
  cmp "$R/permutation-repair" "$A/inputs/logs/permutation-repair.txt"
  AUDIT_HEARTBEATS=2000000 audit_lean KernelAudit kernel-all
  pending="$(awk -F '\t' '$1=="AX" && $4!="KERNEL_OK" {print $2}' "$R/kernel-all")"
  test -n "$pending"
  AUDIT_NAMES="$pending" AUDIT_HEARTBEATS=16000000 audit_lean KernelAudit kernel-more
  "$PY" -I -B "$E/kernel.py" "$R" "$R" kernel-all kernel-more
  "$PY" -I -B "$R/native_exact.py" "$R/native-exact.csv"
  "$PY" -I -B - "$R" "$A/inputs" <<'PY'
import csv, pathlib, sys
def rows(directory, name):
    with (pathlib.Path(directory) / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))
for name in ("shared.csv", "modules.csv", "native-consumers.csv", "native-exact.csv"):
    if rows(sys.argv[1], name) != rows(sys.argv[2], name):
        raise SystemExit(f"Mismatch in {name}")
PY
)
```

В `flows.json` ожидаются 649 пар утверждений, из них 616 доходят до терма, тип которого является высказыванием. Для 21 пары есть пути с обоими видами окончаний, поэтому в `term-paths.csv` 670 строк данных. Путь по именам не доказывает необходимость предпосылки. В `kernel-stats.json` у 1 935 проверок результат `KERNEL_OK`, у одной есть отдельное доказательство и у 36 исчерпан лимит. `native_exact.py` читает `kernel.csv` рядом с собой и независимо пересчитывает эти 36 случаев. Их статус в Lean остаётся `TIME`. Последний шаг сравнивает четыре итоговые таблицы с архивом по всем полям. Время в `kernel.csv` зависит от запуска.

### Три диагностических повтора для CONTROL

Оба исходника E(2) закреплены в [историческом приёме #202](../research/sources/d0_active_exp_intake_2026_11_29/INPUTS.json). Входы full128 закреплены в [SOURCE_PINS.json](../research/sources/d0_primary_full128_information_source_2026-10-20/SOURCE_PINS.json). Оригинальные файлы и отрицательные результаты нужны для сравнения. Не обновляй их при повторении. Если проверяешь конкретную причину отказа, на том же исходном срезе и во временной папке используй соответствующую команду.

```bash
"$PY" -B "$E/full128_numerics.py"
"$PY" -B "$E/controlled_wall.py" > "$D0_TMP/controlled-wall" && "$PY" -B "$E/control_support.py" "$D0_TMP/controlled-wall"
"$PY" -B "$E/degree_jacobian.py" "$D0_TMP/degree.json" && "$PY" -B "$E/jacobian_verify.py" "$D0_TMP/degree.json"
```

Первая программа на тех же данных меняет накопление длинных сумм. Вторая пара команд меняет внутреннее время 240 → 900 с только на копии и проверяет рациональную систему по журналу. Третья пара использует 480 → 1200 с в памяти и проверяет все четыре матрицы. Для сохранённого журнала достаточно `"$PY" -B "$E/control_support.py" "$E/logs/controlled-wall.txt"`. Для экспорта матриц достаточно `"$PY" -B "$E/jacobian_verify.py"`. Успех диагностического варианта не исправляет результат первоначального запуска. Для трёх других отказов с точной арифметикой [проверка #566](https://github.com/gvakhrushev/d0_15/pull/566) сохраняет исходные контрпримеры и проверяет исправления.

### Границы проверки E(2)

Без аргумента `python3 -B inputs/control_support.py` из каталога аудита читает опубликованный `inputs/logs/controlled-wall.txt`. Для своего запуска передавай полный журнал вместе с заголовком и последней строкой. Длительность может измениться. Проверяются успешный выход, область линейного вывода, целые координаты и совпадение 51 записи до строки времени. Затем программа независимо решает системы над рациональными числами. Например, подмена первой координаты `K10` с `−8` на `−8,875` теперь отклоняется до приведения к целому.

Для выгрузки `degree_jacobian.json` проверяются ревизия, имя исходника, именованные координаты и содержимое всех четырёх матриц. Переносы строк и порядок ключей JSON свободны. Повторяющиеся ключи запрещены. Отдельно пересчитываются ранги и определители. Совпадение этих чисел само по себе могло скрыть изменение строки вне выбранного минора. Обе проверки и оба генератора останавливаются при отключённых `assert`. Существование нелинейной стационарной точки остаётся открытым.

### Два численных расхождения серии B

В [первом опыте](diagnostics.md#одна-метрика-и-четыре-правильных-частоты) одна метрика допускает [четыре частоты](inputs/frame-bounds.json) с разными ответами полной матрицы. Условие на внутренние строки само по себе не выбирает между 0,290 и 0,357. Во [втором опыте](inputs/axis-bounds.json) при направлении (0,6, −0,4, 0,5), q = 0,1 и C = 10⁶ для сохранённой матрицы найдена допустимая нормированная невязка меньше 1,22·10⁻¹⁰. Обе напечатанные величины 5,098·10⁻⁹ и 8,592·10⁻⁹ больше этой границы. Точный инфимум и предел при q → 0 остаются открытыми.

После подготовки временной копии выше проверь сохранённые входы с python-flint 0.9.0. Каждая программа пишет только в эту копию.

```bash
"$PY" -I -B "$E/frame_probe.py" && cmp "$E/frame-bounds.json" "$A/inputs/frame-bounds.json"
"$PY" -I -B "$E/axis_caps.py" && cmp "$E/axis-bounds.json" "$A/inputs/axis-bounds.json"
```

Для таблицы axis сравни поле `binary`. Округление коэффициентов в `dyadic` меняет вход. Для нового извлечения через `--extract` нужен каталог `scripts` [именно от №518](https://github.com/gvakhrushev/d0_15/tree/0bf1b7b1da50754cad909453a8c731abdd58648d/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/scripts) с подготовленной таблицей. Хеш загрузчика в новой версии уже другой.

### Завершение повтора

Проверь `git status --short`, сохрани собственные результаты вне временного дерева и вернись в исходный каталог. В рабочую ветку задачи переноси только применимый результат на её базе. Временное дерево после сверки можно снять командой `git worktree remove "$D0_TMP/repo"` из исходного репозитория.
