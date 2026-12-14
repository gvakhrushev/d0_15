# D0 → ОТО. Карта доказательства и поиск по репозиторию

**Главный вопрос** — как полная цена одной физической истории определяет уравнения геометрии и материи. Начните с [условия C](A4D_SCOPED_NATIVE_KAPPA_CONTRACT_2026_11_03.md#c-что-именно-склеиваем) и [текущего аргумента](D0_GR_PHYSICAL_DYNAMICS_RU.md#где-решается-физический-вывод-ото). [Указатель продолжений](sources/d0_gr_2026-11-18/FOLLOWUPS_RU.md) ведёт к доказательствам и проверкам. Материалы [#334 до 2c869d9d](https://github.com/gvakhrushev/d0_15/commit/2c869d9d59a3a75df93adbb025e3feb75ccd1162) включены как исследование. `GR_closed=false`.

## От M1 к действию

| Вопрос | Где проверить | Как использовать результат |
|---|---|---|
| Почему условие обязательно? | [Книга 00, метод от противного](../../01_BOOKS/BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#method-forcing-by-contradiction-not-enumeration) и [книга 01, §01.1.3](../../01_BOOKS/BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0113-the-binary-fork-proof-method-the-reusable-forcing-template) | Предположите отказ от условия. Покажите, какая проверка ломается или какой внешний выбор нужен **любой** замене и какой исход он меняет. [M1Forced](../../03_FORMALIZATION/D0/Foundation/M1Predicate.lean#L34-L38) требует отдельно доказать выполнимость и единственность для заданного предиката. |
| Какие различия хранить? | [§00.3e](../../01_BOOKS/BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#003e-popperian-bootstrap-falsifiability-forces-the-functional-tuple), [VerificationCore](../../03_FORMALIZATION/D0/Foundation/VerificationCore.lean#L38-L62), [IT1](D0_GR_LATE_QUESTION_RU.md#1-одна-линейка-для-двух-линий) | Сначала назовите допустимые будущие вопросы. Различие обязано пережить передачу, если от него зависит хотя бы один из требуемых ответов. |
| Что переносится между описаниями? | [Книга 02, §02.6](../../01_BOOKS/BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#026-condensed-admissibility-and-finite-response) и [TheoryTransfer](../../03_FORMALIZATION/D0/Foundation/TheoryTransfer.lean#L32-L47) | Для физического применения задайте соответствия состояний, действий, проверок и исходов. Докажите согласие шагов и чтений. [Пример с видимым и скрытым битом](../../03_FORMALIZATION/D0/Foundation/VerificationTransferApplication.lean#L81-L154) показывает границу такого переноса. |
| Что варьировать? | Книга 03, [цена истории](../../01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#L164-L176), [совместные уравнения](../../01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#038-finite-equations-of-motion), [тепло и возврат](../../01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0325-cvft-master-bootstrap-action) | Сопоставьте `Cost−Info` со всеми вкладами на том же исполнении. Учтите приготовление, часы, остановку, неудачи, прежнюю память и независимые изменения управления. |

## Где требуется физический вывод

1. **От решения к предпосылкам.** Возьмите [точную искривлённую семью с материей](D0_GR_PRIMARY_POSITIVE_CASE.md#the-strongest-constructive-result-available), затем [разбор полного остатка](D0_TRIZ_PHI_AGENT_HANDOFF_2026_10_20.md#start-with-these-actual-source-proofs-in-order). В [§7fu](A4D_NONVACUUM_SAME_REPRESENTATIVE_PAID_SOURCE_RESIDUAL_2026_10_20.md#L156244-L156266) отозван вывод о выполнении C из §7fs. Сохранён расчёт источника для заданного статистического действия.
2. **От проверки к уравнениям.** [IW34–42](D0_GR_RETAINED_INPUT_RU.md#10-достаточен-один-проверяемый-факт-даже-при-доступе-ко-всему-архиву) связывают сохранение закона ответа о порядке двух серий с ошибкой независимой сверки. [IW27–29](D0_GR_RETAINED_INPUT_RU.md#8-объём-вывода-и-применение-к-ото) дают переход к полевым уравнениям при указанных условиях на пробы, масштаб и предел. [Lean](sources/d0_gr_2026-11-18/followups/2026-12-14/RetainedInput.lean#L103-L135) проверяет отдельные оценки. [Численная проверка](sources/d0_gr_2026-11-18/followups/2026-12-14/check_retained_input.py) лежит рядом.
3. **Одна проверка по всем пробам.** [IX25–28](D0_GR_PAIRED_SETTINGS_RU.md#7-один-общий-выбор-на-всю-систему-уравнений) обходятся без требования сохранять дополнительный ответ X. [Lean](sources/d0_gr_2026-11-18/followups/2026-12-14/PairedSettings.lean) проверяет условие сходимости общей суммы и алгебру смешанной разности. [Конечный пример](sources/d0_gr_2026-11-18/followups/2026-12-14/check_paired_settings.py) проверяет оба порядка, нулевой отклик и передачу известного бита. Для применения IX надо получить из D0 способ начисления выигрыша и [действительную совместную оплату](D0_GR_PAIRED_SETTINGS_RU.md#8-как-проверить-оплату-до-встречи-двух-записей).
4. **Одна и та же подача.** [IY](D0_GR_RETURN_ON_CODE_RU.md) и [IZ29–39](D0_GR_FIXED_RECORD_RU.md#9-две-производные-без-вырожденных-настроек-на-одной-подаче-sam) связывают операторный отклик с полным полевым ковектором. Проверьте допуск двух вариаций и общую калибровку. Для полной массы продолжений используйте [JA24–27](D0_GR_COMPARISON_PRICE_RU.md#8-полная-цена-после-суммирования-по-всем-продолжениям).
5. **Проверка от противного.** [JA28–37](D0_GR_COMPARISON_PRICE_RU.md#10-сравнение-со-всеми-кодами-минимальной-ширины) связывают экономию при позднем выборе кода с IX27. В начале определите, когда требуется передача и какие ещё данные получает декодер. Затем сравните [обе реализации](sources/d0_gr_2026-11-18/followups/2026-12-14/check_comparison_price.py) на одном входе. Включите собственную работу преобразования. Отсутствие экономии на полной цене ещё требуется вывести из D0.
6. **Место подстановки.** Для применения IW выведите из исходной задачи, почему обе проверки обязательны после одной передачи. Обращение всей доступной работы для одного вопроса может стереть ответ на другой. Проверьте [допуск и реакции D](A4D_SCOPED_NATIVE_KAPPA_CONTRACT_2026_11_03.md#d-минимальный-допуск-и-все-реакции), связь полной цены с источником C и [перенос B](A4D_SCOPED_NATIVE_KAPPA_CONTRACT_2026_11_03.md#b-какой-источник-принимаем) с реальным коэффициентом, нормой ошибки и обратным восстановлением. [Полный маршрут](MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#source-composition-first-backward-search-and-forward-proof) сохраняет отдельные требования к динамике и пределу.

## Как найти предыдущее доказательство

Запускайте команды из корня. Для начала выберите один подходящий слой.

- **Утверждение из книги.** Найдите ID в [реестре](../claims.csv), проверьте [допущения](../assumptions.csv) и [владельца](../book_ownership_index.csv). Вспомогательные модули Lean и использующие их тексты перечислены в [formal_support.csv](../formal_support.csv).
- **Понятийные связи.** В [presupposition_edges.json](../presupposition_edges.json) поле `claim` указывает на зависимое утверждение, `presupposes` на его предпосылку. Просмотрите обе стороны и обоснование `evidence`. Эти связи не удостоверяют вызов теоремы в Lean. В [forcing_routes.json](../forcing_routes.json) проверьте общие предпосылки конкурирующих выводов.

```sh
python3 -B tools/research_find.py --graph D0-SCENE-001 --depth 2
python3 -B tools/research_find.py --graph D0-GAP-W-WITNESS-PLUS-ONE-001 --to D0-FOUND-001
python3 -B tools/research_find.py --graph D0-SCENE-001 --json
```

Первая команда обходит отдельно предпосылки и зависящие утверждения. Вторая ищет кратчайший путь в направлении от утверждения к предпосылке по всему графу. В этом примере он проходит через `D0-SCENE-001`. В JSON видны источники рёбер, запись реестра, сведения о книге и обе стороны ссылок на допущения. Отсутствие пути означает только, что он не описан в этом файле.

- **Импорты Lean.** Чтобы оценить последствия правки, укажите модуль, его путь или ID утверждения из `claims.csv`. Вывод разделяет файлы, которые импортирует модуль, и файлы, которые импортируют его. Вторая команда показывает путь от памяти архива до ядра проверки с номерами строк. Третья начинает с зарегистрированного утверждения.

```sh
python3 -B tools/research_find.py --imports D0.Foundation.VerificationCore --depth 2
python3 -B tools/research_find.py --imports D0.Foundation.ArchivePairCapacity --to D0.Foundation.VerificationCore
python3 -B tools/research_find.py --imports D0-M1-UNIVERSALITY-001 --json
```

Импорт показывает доступность модуля. Чтобы установить использование теоремы, проверьте её имя и применение в исходном тексте. Автоматически собранный [D0.All](../../03_FORMALIZATION/D0/All.lean) импортирует модули для сборки. Само включение в этот файл не доказывает связи утверждений.

- **Ссылки между формулами.** Укажите метку из текстов `D0_GR_*.md`. Первая команда показывает, на какие разделы ссылается найденный раздел и где ссылаются на него. Вторая находит кратчайший путь по упоминаниям от раздела JA36 к разделу IX27 через JA32. Строки исходных упоминаний и определений можно открыть сразу.

```sh
python3 -B tools/research_find.py --citations JA32 --depth 2 --limit 6
python3 -B tools/research_find.py --citations JA36 --to IX27
```

Единица поиска здесь — раздел с одной или несколькими нумерованными формулами. Направление стрелки идёт от упоминания к определению. В поиск попадают только однозначные метки, включая перечисленные диапазоном. Прежде чем считать связь доказанной, проверьте, для чего автор привёл формулу и какие условия перенёс. Для разделов без меток используйте обычный текстовый поиск.

- **Дерево доказательства ОТО.** [Карта сборки](../gr_assembly/SYNTHESIS.md) показывает, куда можно подставить результат. `why` раскрывает условия и потребителей, `attempts` даёт прошлые попытки. Например, для вычисления [наблюдаемой величины](A4D_NATIVE_FINITE_PROBE_COMPLETION.md#1-the-result-and-the-finite-experiment) и [отклика действия](A4D_NATIVE_BOOK03_OPERATOR_VARIATION_BOUNDARY.md#3-same-operator-state-different-field-source) нужны разные данные. Сопоставьте поля `statement` и `scope` двух найденных результатов. Для формулы или раздела в материалах #334 используйте поиск по локальным текстам.

```sh
python3 -B tools/gr_assembly.py puzzle gr-architectural-composition
python3 -B tools/gr_assembly.py why positive_gr
python3 -B tools/gr_assembly.py search endpoint-probe-law
python3 -B tools/gr_assembly.py attempts book03-pullback
python3 -B tools/research_find.py IX28
python3 -B tools/research_find.py '§7fu' --limit 5
```

- **Параллельный пилот.** [Directed и Open](sources/d0_two_agent_pilot_2026-11-13/README.md) могут уже содержать расчёт и независимую проверку. Для локального снимка добавьте `--revision HEAD`. Без него инструмент читает опубликованный `main`.

```sh
python3 -B 02_REGISTRY/research/sources/d0_two_agent_pilot_2026-11-13/pilot_status.py --find 'A90 калибровка'
```

Перед продолжением сравните входы предыдущего результата со своим исполнением. Какое конкретное условие родительского вывода теперь можно доказать и за счёт какого нового факта? Если входы совпадают, используйте прежний вывод. [Правила старта](../../00_WORK/README.md#start-or-resume-once), [выбор задачи](../gr_assembly/README.md#enter-with-one-relevant-query) и [инструкции пилота](sources/d0_two_agent_pilot_2026-11-13/AGENT_START_RU.md) указывают, кто уже ведёт работу.
