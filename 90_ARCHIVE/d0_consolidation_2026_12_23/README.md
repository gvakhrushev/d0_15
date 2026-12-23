# Доказательство о втором выходе и исходные версии D0

**Что можно утверждать.** Если две занятые буквы только переставляются и при успешной выдаче первая верна, то вторая тоже верна. Для самостоятельной проверки по второму выходу при том же первом входе нужны две допустимые подготовки второй буквы. В §7.7с.6 они входят в исходную проверку целого исполнения. При выборочном отказе этого может не быть.

**Как проверить сам факт выдачи.** Пусть второй выход можно заменить противоположным при тех же остальных выходах и свидетельствах. Если это был бы отказ, то без второго выхода проверяющий принял бы отказ за выдачу. Если это тоже выдача, обе подготовки успешны и по второму выходу можно различить вторую букву. Отдельно требовать двух успехов уже не нужно, когда факт выдачи проверяется без второго выхода. [Доказательство](../d0_m1_necessity_2026_12_23/issuance/README.md#достаточно-одной-независимо-подтверждаемой-выдачи).

**Если вся память перемешана.** Уберём второй выход. Если остальное уже достоверно подтверждает выдачу всего прежнего слова за вычетом одной буквы, то при обоих допустимых заполнениях второго выхода эта буква обязана различаться. [Одной полной сверки](../d0_m1_necessity_2026_12_23/issuance/README.md#если-перемешана-вся-занятая-память) достаточно и для общего чтения на двух линиях. Если подтверждать нужно лишь часть старого слова, буква может попасть в другое занятое место.

**Как сравнить две выдачи.** Для одного и того же непостоянного вердикта о паре, который сохраняется при общей смене имён, достаточно сравнить первые буквы и вердикты. Если обе проверки дали «совпадают» или обе дали «различаются», вторые буквы одинаковы. Иначе они различны. Это [`compare_second`](../d0_m1_necessity_2026_12_23/issuance/D0IssuedComparison.lean). Обратного хода и эталонной пары здесь нет.

**Когда второй выход необходимо читать.** Уберите его из результата. Если два допустимых начала опыта совместимы со всеми оставшимися свидетельствами, но отвечать на них нужно по-разному, независимая линия без второго выхода не справится. Внешняя подсказка нарушила бы M1. Для двух букв [не нужно заранее выбирать смысл ответа](../d0_m1_necessity_2026_12_23/issuance/README.md#когда-не-нужно-заранее-выбирать-вопрос). Достаточно, чтобы ответ иногда менялся и сохранялся при общем переименовании букв при тех же свидетельствах. Если проверяют первый выход по прежнему образцу, одного этого выхода может хватить.

[Короткое доказательство](../d0_m1_necessity_2026_12_23/issuance/README.md) · [Lean](../d0_m1_necessity_2026_12_23/issuance/D0IssuedComparison.lean) · [Конечная проверка](../d0_m1_necessity_2026_12_23/issuance/check_issuance.py)

```sh
python3 -B -W error 90_ARCHIVE/d0_m1_necessity_2026_12_23/issuance/check_issuance.py
```

### Полный расчёт с исходными версиями

[Исследовательская редакция от 23 декабря](https://github.com/gvakhrushev/d0_15/tree/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_local_sources_2026_12_23) входит в историю основной ветки. Она сохраняет совместимые версии исходных данных, книг и расчётов. В актуальном дереве оставлены более новые книги, проверки, решения о приёмке и состояния задач. Слияние историй не присваивает результатам статус доказанной физической теории. Для одной принятой семьи A–D сохраняются 16/16, прирост 0 и общий флаг `GR_closed=false`.

| Что проверить | Сохранённая версия |
|---|---|
| Выдача, отказ, две оплаты и оба предела | [№482, §2в](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_m1_necessity_2026_12_23/TWO_QUESTIONS_RU.md#что-обязано-произойти-при-успешной-выдаче) |
| Повторная проверка старого ответа | [Отказ от передачи](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_local_sources_2026_12_23/papers/D0_refusal_RU.pdf) · [Сохранение записи](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_local_sources_2026_12_23/papers/D0_retention_RU.pdf) |
| Как читать результаты по порядку | [Общий вывод и его условия](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/RESULT_RU.md) |
| Что остаётся после выдачи | [Задержка на пять тактов](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/DELAY_RU.md) · [Старая запись](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/REGISTER_RU.md) · [Смысл ответа](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/ENDPOINT_RU.md) |
| Какие места можно занять | [Перемешивание всей памяти](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/MEMORY_RU.md) · [Один ранний знак](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/OLD_RU.md) · [Редкие сверки](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/RARE_RU.md) |
| Как связаны сверка и полная цена | [Конечное чтение](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/HISTORY_RU.md) · [Порог полной цены](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/ANSWER_RU.md) · [Коэффициент материи](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/PRICE_RU.md) |
| Когда из оплаченных проб следуют уравнения | [Частота совпадений](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/AGREEMENT_RU.md) · [Соседние показания](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/MEAN_RU.md) · [Слабый предел](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/CURRENT_RU.md) |
| Полная выдача и точность возврата при отказах | [Условия и границы вывода](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/CUTS_RU.md) |
| Общая калибровка при чтении двух списков | [Условия и границы вывода](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/CODES_RU.md) |
| Допуск наблюдателей и смена имён | [Растущая история, §6.7](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_m1_necessity_2026_12_23/tower/GR_TOWER_RU.md#67-что-вынуждают-две-независимые-линии) |
| Две линии и перестановка наблюдателей | [Схема и проверка для 2 044 пар](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_local_sources_2026_12_23/README.md#проверка-без-изменения-оригиналов) |
| Полевые измерения, часы и дополнительные опыты №478 | [Программы и входы](https://github.com/gvakhrushev/d0_15/tree/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/05_EXPERIMENTS/CausalIntervals) |
| Более ранний локальный вариант №334 | [Первый разрыв, его цена и возврат](https://github.com/gvakhrushev/d0_15/blob/24c12a0c63efd979202411acb7bc408ca060f2c0/02_REGISTRY/research/D0_GR_FIRST_BREAK_RU.md) |
| Предыдущие формулировки из сохранённых патчей | [Исходные тексты и способ сверки](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_local_sources_2026_12_23/README.md#редакции-из-патчей) |
| Проверка №474, электронное издание, прежние редакции и исходные тексты | [Указатель и команды](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_local_sources_2026_12_23/README.md) |

Для полной проверки указателя нужна история Git. Из корня репозитория можно открыть расчёт в отдельной новой папке. Первая команда ничего не записывает. Вторая создаёт рабочее дерево на [точной версии](SNAPSHOT) без переключения текущей ветки.

```sh
C=90_ARCHIVE/d0_consolidation_2026_12_23
python3 -B "$C/verify.py"
python3 -B "$C/verify.py" --worktree ../d0-replay
(cd ../d0-replay && python3 -B 90_ARCHIVE/d0_local_sources_2026_12_23/verify.py)
```

### Как восстановить один расчёт без исходного ZIP

Выберите имя из первого столбца [programs.tsv](programs.tsv). Например, в комплекте `M1-CAUSAL` проверяется доступ к старому ответу. Вторая команда запускает расчёт после установки [зависимостей](https://github.com/gvakhrushev/d0_15/blob/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_m1_necessity_2026_12_23/requirements.txt).

```sh
python3 -B 90_ARCHIVE/d0_consolidation_2026_12_23/verify.py --bundle M1-CAUSAL ../d0-causal
(cd ../d0-causal && python3 -B replay.py)
```

Восстановление создаёт новую папку вне текущей рабочей копии и помещает в неё только исходники Python и Lean. Для 50 комплектов сохранено 1 369 путей к 564 разным файлам. При сверке 49 исходных архивов совпали все 2 287 контрольных сумм. В архиве `M1-INDUCTION` списка сумм не было. Код сверялся с файлами напрямую. Для отдельных процедур аудита потребуются журналы или исходные данные из первоначальной поставки. Восстановление их не создаёт.

### Как повторить проверку №461 с нужными часами

В одном из промежуточных слияний [b990b0c6](https://github.com/gvakhrushev/d0_15/commit/b990b0c6d9f7e23524eded60b8d673b5f2d79f73) проверка останавливается на несовпадении версии часов №334. В [0aaf3f6d](https://github.com/gvakhrushev/d0_15/blob/0aaf3f6d447824104e19ce9ac1054f03abccf19c/90_ARCHIVE/d0_paid_existence_2026_12_21/check_selection.py#L286-L296) каталог расчёта побайтно тот же и часы совпадают с [0322296d](https://github.com/gvakhrushev/d0_15/commit/0322296df75c39b3622667044f9c62dcd2494076). На этой версии расчёт проходит без изменения контрольной суммы.

```sh
C=90_ARCHIVE/d0_consolidation_2026_12_23
python3 -B "$C/verify.py" --worktree ../d0-461 --commit 0aaf3f6d447824104e19ce9ac1054f03abccf19c
(cd ../d0-461 && python3 -B -W error 90_ARCHIVE/d0_paid_existence_2026_12_21/check_selection.py)
```

На macOS arm64 при предупреждении в `matmul` использована [сборка NumPy 2.0.2 с OpenBLAS](https://github.com/gvakhrushev/d0_15/blob/0aaf3f6d447824104e19ce9ac1054f03abccf19c/90_ARCHIVE/d0_paid_existence_2026_12_21/REPRODUCTION_RU.md#L261-L267) для этого запуска. В соседних опытах на тех же версиях библиотек проверяется также определитель. Каждый расчёт следует запускать в своём окружении.

### Как найти свою версию

* [heads.tsv](heads.tsv) фиксирует 56 имён на GitHub и 85 локальных имён в начале сверки. В строках `updated` учтены последующие изменения. В `tracking` попали сохранённые локально ссылки на прежние ветки. `detached` указывает на отдельные рабочие копии без ветки. Разные имена могут вести к одному коммиту.
* В столбце `source` метка `main` означает вхождение в базовую версию [bf6c70ee7](https://github.com/gvakhrushev/d0_15/commit/bf6c70ee79696d6ce29da66126431122ca9c2432), `2026-12-04` — в [предыдущий архив](../d0_branch_recovery_2026_12_04/README.md), `replay` — в объединённый расчёт, `revision` — в другую сохранённую редакцию. Чтобы открыть историческую версию, добавьте к команде с `--worktree` параметр `--commit` с полным идентификатором из таблицы.
* [sources.tsv](sources.tsv) перечисляет 783 исходных файла с точными идентификаторами содержимого. Файлы лежат в [архиве](https://github.com/gvakhrushev/d0_15/tree/8c7ea62bf2aa92ea1ef59b88a6085eaa53fce3f7/90_ARCHIVE/d0_local_sources_2026_12_23) относительно столбца `file`. В четырёх инструкциях `portable` личные пути заменены переменными окружения. Промежуточные версии и фрагменты служат для сравнения. Воспроизведение законченных программ описано в соответствующих разделах.
* Для старых заявок №202, №317 и №402 сохранены редакции и предыдущий архив. Для №334, №458, №461 и №469 доступны отдельные версии вывода. Состояния задач и независимые решения в основной ветке остаются прежними. Проверка исходного адреса пока использует ветку №334 на GitHub.
