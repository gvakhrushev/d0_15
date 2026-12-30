# Доказательство о втором выходе и исходные версии D0

## Обновление 29 декабря. Ветки B, C, Д и Core Paper

**[Открыть собранные материалы](https://github.com/gvakhrushev/d0_15/tree/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work)** · [Core Paper по Track 13](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/00_CORE_PAPER/D0_CORE_PAPER.md) · [Все 36 исходных веток](published-20261229.tsv)

Срез на 00:09 UTC сохраняет опубликованные версии. В [отдельном дереве на основе main](https://github.com/gvakhrushev/d0_15/tree/6c8caaa5de0971156fbecc835ee727df3e4c8838/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25) объединены №489, №491–513 и B44-front. В [полном снимке](https://github.com/gvakhrushev/d0_15/tree/c960eb28be4f761e6c70a8186432046906b8c3ba) рядом лежит редакция книг, Lean и программ из `8735c9224`, включая №488. Черновики содержат исправления, снятые доводы и условные результаты. Сборка A–D, решения о приёмке и `GR_closed=false` в основной ветке сохраняются.

| Что сопоставить | Где читать |
|---|---|
| Условия сводной теоремы и проверка её входов | [B44](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/B44/RESULT_RU.md), [B44-front](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/B44-front/RESULT_RU.md), [Д3](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D3/RESULT_RU.md) |
| Цена и точность оплаты | [B1](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/B1/RESULT_RU.md), [B2](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/B2/RESULT_RU.md) |
| Какие доводы автор снял после контрпримеров | [Исправления B4-09](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/B4-09/ASTRA_CHECK_RU.md), [C1](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C1/RESULT_RU.md), [C2](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C2/RESULT_RU.md), [C4](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C4/RESULT_RU.md) |
| Пыль, волны и предел с веществом | [C3](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C3/RESULT_RU.md), [C5](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C5/RESULT_RU.md), [C6](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C6/RESULT_RU.md), [C7](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C7/RESULT_RU.md), [C8](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C8/RESULT_RU.md) |
| Общая рамка и выбор шагов | [C9](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C9/RESULT_RU.md), [C10](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C10/RESULT_RU.md), [C11](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C11/RESULT_RU.md), [C12](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C12/RESULT_RU.md) |
| Показания, поляризации и проверка от M1 | [Д4](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D4/RESULT_RU.md), [Д8](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D8/RESULT_RU.md), [перенос](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D8/transport/RESULT_RU.md), [границы M1](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D8/M1/M1_LEDGER_RU.md), [Д9](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D9/RESULT_RU.md) |
| Что остаётся условием для полного отклика | [Д10–Д23](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D10-D23/RESULT_RU.md), [таблица входов Д23](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D10-D23/CLOSURE_RU.md) |

Три продолжения от 23 декабря используют свои исходные данные. Для каждого сохранена отдельная версия — [один счёт](https://github.com/gvakhrushev/d0_15/blob/5837f8543408bed2b58f859548bc4d7105cf67ad/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/ONE_SCORE_RU.md), [физический возврат](https://github.com/gvakhrushev/d0_15/blob/193407690c566e9fcba25184adfe6191c32e4e0c/90_ARCHIVE/d0_m1_necessity_2026_12_23/realization/README.md) и [рост башни](https://github.com/gvakhrushev/d0_15/blob/78c5fe7c2d554d50500d93bbf952fa984260c363/90_ARCHIVE/d0_m1_necessity_2026_12_23/tower/GR_TOWER_RU.md). Это второй, третий и четвёртый родители снимка соответственно.

### Восстановление и проверка

В полной копии Git из корня репозитория выполните

```sh
git fetch origin tag d0-research-snapshot-20261229
python3 -B 90_ARCHIVE/d0_consolidation_2026_12_23/check_published.py
git worktree add --detach ../d0-20261229 c960eb28be4f761e6c70a8186432046906b8c3ba
```

[Проверка](check_published.py) сверяет тег, достижимость 36 версий и точное совпадение 3 320 файлов и двух ссылочных страниц с изменениями их авторов. Старые копии родительских файлов в дочерних ветках не заменяют более поздних исправлений. Для расчётов используйте [инструкцию к scripts](https://github.com/gvakhrushev/d0_15/blob/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/scripts/README.md) и команды в соответствующей папке `work`. У отдельных опытов свои версии программ. Общая проверка дерева подтверждает сохранность исходников.

### Что вошло в main

У серий [B](../../02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/DRAFT_B_RU.md), [C](../../02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/DRAFT_C_RU.md)
и [Д](../../02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/DRAFT_D_RU.md) общий [исходный срез](https://github.com/gvakhrushev/d0_15/tree/dc996bc86f0804555eb5ef40e64e5fd8d06bd2ab/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25).
В нём сохранены 3 320 исходных файлов из 25 веток, включая 24 заявки
и B44-front. Версии из дочерних веток сверены с общими предками.
397 унаследованных копий на 67 путях сохранились в истории своих веток.
На этих путях в общей рабочей копии остались более поздние исправления авторов.

В [следующем срезе](https://github.com/gvakhrushev/d0_15/tree/857b01f8ff9cdc3db5512a7cad1aae84c2f14fb7/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25)
отдельно проверены пять изменений.

| Изменение | Что повторить или проверить |
|---|---|
| [№536](https://github.com/gvakhrushev/d0_15/pull/536) | [B4-09](../../02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/B4-09/README.md) восстанавливает импорты в `levels.py` и отбрасывает неопределённое значение в `one_coord.py`. |
| [№546](https://github.com/gvakhrushev/d0_15/pull/546) | [Проверка C3, Д8 и Д10–Д23](../../02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/DRAFT_ADDITIONS_RU.md) сохраняет восемь исходных строк и сверяет четыре дополнительные отдельно. [Десять исходных файлов](https://github.com/gvakhrushev/d0_15/commit/94056c663987667e6bc08470e7d3e8ff08b44c6f) доступны до правок. |
| [№548](https://github.com/gvakhrushev/d0_15/pull/548) | [Проверка ширины](GR_WIDTH_RU.md) связывает три исторические версии. [Семь исходных файлов](https://github.com/gvakhrushev/d0_15/commit/dee0126f4647ff35dd70836e15be4f7debe4e2b6) открываются в их собственной версии вместе с её зависимостями. |
| [№552](https://github.com/gvakhrushev/d0_15/pull/552) | [Запуск без кэша](../../02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/scripts/README.md) устраняет повторный запуск процессов и отклоняет переполнение при сравнении чисел. |
| [№557](https://github.com/gvakhrushev/d0_15/pull/557) | В [B42](../../02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/B42/RESULT_RU.md) пять раздельных запусков воспроизвели таблицу. При совместном запуске выборка меняется и порог нарушается. Для этой же волны команда `--axis-case` возвращает код 1. |

Для проверки обоих срезов в полной копии после получения тега выполните

```sh
python3 -B 90_ARCHIVE/d0_consolidation_2026_12_23/check_published.py \
  --integrated dc996bc86f0804555eb5ef40e64e5fd8d06bd2ab \
  --followups 857b01f8ff9cdc3db5512a7cad1aae84c2f14fb7
```

Команда сверяет историю, содержимое и режимы файлов. Численные результаты
проверяются отдельно. При повторе на macOS arm64 с NumPy 2.4.6 исходные
критерии `scripts/run.py --all` прошли 46 из 48 расчётов. Для
[`frame_rows` и `axis`](../../02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/DRAFT_B_RU.md#воспроизводимость)
остались расхождения. [Проверки для двух случаев](replay_limits/README.md) сохраняют эталоны и допуски. Включение материалов
сохраняет статус исследовательских черновиков без научной приёмки,
решения по №334 и `GR_closed=false`.

Для восстановления 2 852 копий из [№488](https://github.com/gvakhrushev/d0_15/pull/488)
нужен отдельный тег [`d0-recovery-20261224`](https://github.com/gvakhrushev/d0_15/tree/d0-recovery-20261224).
[Инструкция](../d0_branch_recovery_2026_12_04/README.md) описывает
восстановление по манифестам.

Пять проверок относятся к указанной версии. Более поздние изменения
можно сверить отдельно по [поправкам к 17 ссылкам](https://github.com/gvakhrushev/d0_15/pull/563)
и [девяти проверкам Д18 и Д19](https://github.com/gvakhrushev/d0_15/pull/571).
У двух дополнительных текстов о свободных полях и расстояниях до вершин
нет отдельного исполняемого теста.

### Исходники треков 14–26

Начало истории до [трека 13](https://github.com/gvakhrushev/d0_15/commit/8735c92246de652f12faee85e550648a1053fb81)
общее у двух архивов. Первый тег сохраняет совместный срез 36 веток.
[Второй тег](https://github.com/gvakhrushev/d0_15/tree/d0-research-snapshot-20261229-r2)
закрепляет только авторскую линию до [трека 26](https://github.com/gvakhrushev/d0_15/commit/5581188e0b6a8133e7b5b728079142bb8ca92dff).
Для получения этих исходников из корня репозитория выполните

```sh
git fetch origin tag d0-research-snapshot-20261229-r2
git rev-parse 'd0-research-snapshot-20261229-r2^{commit}'
```

Ожидаемый коммит `5581188e0b6a8133e7b5b728079142bb8ca92dff`.
Архив показывает исходные формулировки до проверки и исправлений.
Для воспроизведения перенесённых результатов используйте
[описание модулей в main](../../03_FORMALIZATION/D0/GRClosure/README.md).

## Исходный срез 23 декабря

**Что можно утверждать.** Если две занятые буквы только переставляются и при успешной выдаче первая верна, то вторая тоже верна. Для самостоятельной проверки по второму выходу при том же первом входе нужны две допустимые подготовки второй буквы. В §7.7с.6 они входят в исходную проверку целого исполнения. При выборочном отказе этого может не быть.

**Как проверить сам факт выдачи.** Пусть второй выход можно заменить противоположным при тех же остальных выходах и свидетельствах. Если это был бы отказ, то без второго выхода проверяющий принял бы отказ за выдачу. Если это тоже выдача, обе подготовки успешны и по второму выходу можно различить вторую букву. Отдельно требовать двух успехов уже не нужно, когда факт выдачи проверяется без второго выхода. [Доказательство](../d0_m1_necessity_2026_12_23/issuance/README.md#достаточно-одной-независимо-подтверждаемой-выдачи).

**Если вся память перемешана.** Уберём второй выход. Если остальное уже достоверно подтверждает выдачу всего прежнего слова за вычетом одной буквы, то при обоих допустимых заполнениях второго выхода эта буква обязана различаться. [Одной полной сверки](../d0_m1_necessity_2026_12_23/issuance/README.md#если-перемешана-вся-занятая-память) достаточно и для общего чтения на двух линиях. Если подтверждать нужно лишь часть старого слова, буква может попасть в другое занятое место.

**Как сравнить две выдачи.** Для одного и того же непостоянного вердикта о паре, который сохраняется при общей смене имён, достаточно сравнить первые буквы и вердикты. Если первые буквы совпадают, вторые совпадут ровно при равных вердиктах. Если первые буквы различны, вторые совпадут ровно при разных вердиктах. Это [`compare_second`](../d0_m1_necessity_2026_12_23/issuance/D0IssuedComparison.lean). Обратного хода и эталонной пары здесь нет.

**Когда второй выход необходимо читать.** Уберите его из результата. Если два допустимых начала опыта совместимы со всеми оставшимися свидетельствами, но отвечать на них нужно по-разному, независимая линия без второго выхода не справится. Внешняя подсказка нарушила бы M1. Для двух букв [не нужно заранее выбирать смысл ответа](../d0_m1_necessity_2026_12_23/issuance/README.md#когда-не-нужно-заранее-выбирать-вопрос). Достаточно, чтобы ответ иногда менялся и сохранялся при общем переименовании букв при тех же свидетельствах. Если проверяют первый выход по прежнему образцу, одного этого выхода может хватить.

[Короткое доказательство](../d0_m1_necessity_2026_12_23/issuance/README.md) · [Lean](../d0_m1_necessity_2026_12_23/issuance/D0IssuedComparison.lean) · [Конечная проверка](../d0_m1_necessity_2026_12_23/issuance/check_issuance.py)

```sh
python3 -B -W error 90_ARCHIVE/d0_m1_necessity_2026_12_23/issuance/check_issuance.py
```

### Полный расчёт с исходными версиями

[Исследовательская редакция от 23 декабря](https://github.com/gvakhrushev/d0_15/tree/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_local_sources_2026_12_23) входит в историю основной ветки. Она сохраняет совместимые версии исходных данных, книг и расчётов. В актуальном дереве оставлены более новые книги, проверки, решения о приёмке и состояния задач. Слияние историй не присваивает результатам статус доказанной физической теории. Для одной принятой семьи A–D сохраняются 16/16, прирост 0 и общий флаг `GR_closed=false`.

| Что проверить | Сохранённая версия |
|---|---|
| Выдача, отказ, две оплаты и оба предела | [№482, §2в](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/TWO_QUESTIONS_RU.md#что-обязано-произойти-при-успешной-выдаче) |
| Повторная проверка старого ответа | [Отказ от передачи](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_local_sources_2026_12_23/papers/D0_refusal_RU.pdf) · [Сохранение записи](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_local_sources_2026_12_23/papers/D0_retention_RU.pdf) |
| Как читать результаты по порядку | [Общий вывод и его условия](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/RESULT_RU.md) |
| Что остаётся после выдачи | [Задержка на пять тактов](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/DELAY_RU.md) · [Старая запись](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/REGISTER_RU.md) · [Смысл ответа](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/ENDPOINT_RU.md) |
| Какие места можно занять | [Перемешивание всей памяти](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/MEMORY_RU.md) · [Один ранний знак](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/OLD_RU.md) · [Редкие сверки](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/RARE_RU.md) |
| Когда сохраняется старое различие | [Полный выход](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/CUTS_RU.md) · [Почему опасно запретить все отказы](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/ZERO_RU.md) |
| Как связаны сверка и полная цена | [Конечное чтение](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/HISTORY_RU.md) · [Порог полной цены](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/ANSWER_RU.md) · [Коэффициент материи](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/PRICE_RU.md) |
| Как проверить калибровку цены | [Два списка](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/CODES_RU.md) · [Одно точное показание за такт](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/MOMENT_RU.md) |
| Когда из оплаченных проб следуют уравнения | [Частота совпадений](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/AGREEMENT_RU.md) · [Соседние показания](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/MEAN_RU.md) · [Слабый предел](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/CURRENT_RU.md) |
| Как связаны оплата и выдача | [Два завершённых опыта](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/JOIN_RU.md) · [Одна полная выдача](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/FLOW_RU.md) |
| Как выбрать старое сравнение | [Разные адреса](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/COLUMNS_RU.md) · [Без выбора лучшего адреса](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/PIVOTAL_RU.md) |
| Что должен различить один держатель | [Первая выдача](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/FIRST_PORT_RU.md) · [Граница раннего подтверждения](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/tower/GR_TOWER_RU.md#68-может-ли-быть-обязательным-одно-раннее-подтверждение) |
| Как проверить строку B после двух оплаченных оборотов | [Условия и границы вывода](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/FINAL_ROW_RU.md) |
| Что можно спросить после точного ответа о начале | [Две частоты одного опыта](https://github.com/gvakhrushev/d0_15/blob/4c084f7ead7b8272a39009a9694a67aa1f3ca204/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/ONE_QUESTION_RU.md) |
| Что успел зарегистрировать второй держатель | [Запись до выбора последнего чтения](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/EARLIER_RU.md) · [Относительный знак двух исполнителей](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/LOCAL_SIGN_RU.md) |
| Когда изменение работы совместимо с возвратом | [Прямое управление и сравнение команд](https://github.com/gvakhrushev/d0_15/blob/ffba67539eae475c7be4bd8390909ddcd41ee9be/90_ARCHIVE/d0_m1_necessity_2026_12_23/realization/README.md) |
| Допуск наблюдателей и смена имён | [Растущая история, §6.7](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/tower/GR_TOWER_RU.md#67-что-вынуждают-две-независимые-линии) · [Сводка по M1](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/README.md) |
| Две линии и перестановка наблюдателей | [Схема и проверка для 2 044 пар](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_local_sources_2026_12_23/README.md#проверка-без-изменения-оригиналов) |
| Полевые измерения, часы и дополнительные опыты №478 | [Программы и входы](https://github.com/gvakhrushev/d0_15/tree/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/05_EXPERIMENTS/CausalIntervals) |
| Более ранний локальный вариант №334 | [Первый разрыв, его цена и возврат](https://github.com/gvakhrushev/d0_15/blob/24c12a0c63efd979202411acb7bc408ca060f2c0/02_REGISTRY/research/D0_GR_FIRST_BREAK_RU.md) |
| Предыдущие формулировки из сохранённых патчей | [Исходные тексты и способ сверки](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_local_sources_2026_12_23/README.md#редакции-из-патчей) |
| Проверка №474, электронное издание, прежние редакции и исходные тексты | [Указатель и команды](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_local_sources_2026_12_23/README.md) |

Для полной проверки указателя нужна история Git. Из корня репозитория можно открыть расчёт в отдельной новой папке. Первая команда сверяет указатели и находит каждый из 85 исходных файлов в обеих указанных версиях. Вторая создаёт рабочее дерево на [точной версии](SNAPSHOT) без переключения текущей ветки. Третья сверяет в том числе все 165 текстов и программ внутри двух архивов по Git и SHA-256, без записи на диск.

```sh
C=90_ARCHIVE/d0_consolidation_2026_12_23
python3 -B "$C/verify.py"
python3 -B "$C/verify.py" --worktree ../d0-replay
(cd ../d0-replay && python3 -B 90_ARCHIVE/d0_local_sources_2026_12_23/verify.py)
```

### Два вопроса на одной выдаче

В [проверке двух частот](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/ONE_QUESTION_RU.md#2-цена-сохранения-двух-частот) после точного ответа о начале нужно воспроизвести частоты $0,r$ расхождения команд. Наименьшая возможная максимальная ошибка равна $p^2r$. Поэтому точная проверка на той же выдаче требует $r=0$. Если держатель каждый раз выбирает лишь один вопрос, обе отдельные проверки могут пройти при $r>0$. Само право продолжать проверку после первого ответа остаётся условием.

У [опыта с физическим возвратом](https://github.com/gvakhrushev/d0_15/blob/ffba67539eae475c7be4bd8390909ddcd41ee9be/90_ARCHIVE/d0_m1_necessity_2026_12_23/realization/README.md#10-воспроизведение-и-границы-проверки) своя версия часов и модуля `VerificationCore`. В 16 настройках проверены все $2^{18}$ заполнений. В опыте с изменённым порядком прямое управление даёт 4 096 ошибок старой буквы, сравнение команд даёт ноль. При снятии второго изменения ошибки возвращаются. Используйте исходные версии каждого опыта в отдельных каталогах.

~~~sh
C=90_ARCHIVE/d0_consolidation_2026_12_23
python3 -B "$C/verify.py" --worktree ../d0-two-rates --commit 4c084f7ead7b8272a39009a9694a67aa1f3ca204
(cd ../d0-two-rates && python3 -B -W error 90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/check_access.py)
python3 -B "$C/verify.py" --worktree ../d0-physical --commit ffba67539eae475c7be4bd8390909ddcd41ee9be
(cd ../d0-physical && python3 -B tools/lean_task_build.py narrow D0.Foundation.VerificationCore && python3 -B -W error 90_ARCHIVE/d0_m1_necessity_2026_12_23/realization/replay.py)
~~~

Для [опыта с записью до выбора чтения](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/EARLIER_RU.md#2-один-старый-выход) важно, у кого остаётся доступное различие. При передаче каждого имени на свою ось и одном калиброванном выходе, точно восстанавливающем исходную подготовку, у другой линии не может остаться различающих состояний. Отдельные испытания каждой команды совместимы с отсутствием такой записи.

Для [двух исполнителей](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/LOCAL_SIGN_RU.md#2-что-видит-прежний-приёмник) проверка одной команды не всегда определяет относительный знак. В этой модели прежний ответ может зависеть от знака при одинаковой оплате. В [проверке](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/check_access.py) оба опыта выполняются вместе. Три умножения из [исходной версии](https://github.com/gvakhrushev/d0_15/tree/587593b78cbf442b11e45905d4879cadc9719643/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence) вызывали предупреждения на macOS. В общей редакции столбцы сформированы непосредственно, а скалярные произведения вычислены суммированием. Пороги точности сохранены.

~~~sh
(cd ../d0-replay && python3 -B -W error 90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/check_access.py)
~~~

### Как восстановить один расчёт без исходного ZIP

Выберите имя из первого столбца [programs.tsv](programs.tsv). Например, в комплекте `M1-CAUSAL` проверяется доступ к старому ответу. Вторая команда запускает расчёт после установки [зависимостей](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_m1_necessity_2026_12_23/requirements.txt).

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
* [sources.tsv](sources.tsv) содержит 827 записей с точными идентификаторами содержимого. Файлы лежат в [архиве](https://github.com/gvakhrushev/d0_15/tree/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_local_sources_2026_12_23) относительно столбца `file`. В четырёх инструкциях `portable` личные пути заменены переменными окружения. Промежуточные версии и фрагменты служат для сравнения. Воспроизведение законченных программ описано в соответствующих разделах.
* Для старых заявок №202, №317 и №402 сохранены редакции и предыдущий архив. Для №334, №458, №461 и №469 доступны отдельные версии вывода. Состояния задач и независимые решения в основной ветке остаются прежними. Проверка исходного адреса пока использует ветку №334 на GitHub.
* [Проверки 85 версий](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_local_sources_2026_12_23/versions/checks.tsv) содержат программу, вход и обе редакции для повтора. Для №461 сохранено несовпадение часов.
* У [черновиков из локальной базы Git](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_local_sources_2026_12_23/README.md#расчёты-сохранившиеся-отдельно-от-коммитов) известны точные байты. Первоначальный коммит не установлен. У них свой признак `recovered`. Ещё 130 текстовых редакций собраны в один архив. [Указатель](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_local_sources_2026_12_23/versions/prose.tsv) даёт название, контрольные суммы и номера строк для сопоставления.
* [Контроль обратной связи](../d0_december_recovery_2026_12_14/README.md#причины-по-которым-результаты-не-приняты) при повторе снова дал 13 значений `NaN` и не воспроизвёл прототип при единичном операторе (`g0`, `G=I`). Положительное сообщение самой программы не является основанием для приёмки.
* [Указатель прежних заявок](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_local_sources_2026_12_23/versions/pulls.tsv) охватывает 109 слияний с изменившейся историей и 47 закрытых заявок. Для последних сохранены [35 отдельных текстов и программ](https://github.com/gvakhrushev/d0_15/blob/905b2604adfc0cdc5ec2594bb8e97e37f03020c1/90_ARCHIVE/d0_local_sources_2026_12_23/README.md#заявки-с-удалёнными-ветками). Отдельно отмечены ошибка доказательства в №44, повреждённая программа №182 и неполная таблица импортов №211. Действующие версии проверены в основной ветке.

### Как сверить историю рефакторинга по трек 31 включительно

[Коммит 8608f166b](https://github.com/gvakhrushev/d0_15/commit/8608f166be10871ceb37ea9412c2b76c467708be)
присоединяет 49 исходных коммитов. Его первый родитель — [проверенная
редакция основной ветки](https://github.com/gvakhrushev/d0_15/tree/99ed74ce2a377c5652a3d945944bedfc2283c6df).
Второй — [исходники автора](https://github.com/gvakhrushev/d0_15/tree/87a0259de250c3dfd9c0f79cb9693bbfb1651231),
сохранённые также в [пятом срезе](https://github.com/gvakhrushev/d0_15/tree/d0-research-snapshot-20261229-r5).
У слияния и первого родителя один идентификатор дерева. Поэтому для
повтора расчётов бери проверенную редакцию из основной ветки.
Исходные заявления и исправления можно сопоставить по
[разбору результатов](../../02_REGISTRY/audit_2026_12_29/refactor.md).

В полном клоне из корня репозитория выполни

```sh
python3 -B 90_ARCHIVE/d0_consolidation_2026_12_23/check_refactor.py --paths
```

[Проверка](check_refactor.py) читает объекты Git, включая исходную таблицу
запуска. Аргумент `--ref` задаёт версию, в истории которой должно быть
слияние. Сравнение файлов всегда относится к двум указанным родителям.
Относительно [общего предка](https://github.com/gvakhrushev/d0_15/commit/256d3d715bcd45230117f159df82b8ba2faa845f)
в исходной ветке отсутствовали 9 959 путей. В проверенной редакции они
сохранены, в том числе 20 файлов с более поздними правками.

| Состояние пути при слиянии | Добавлено в исходной ветке | Изменено в ней |
|---|---:|---:|
| `revised` — на том же пути другая редакция | 94 | 21 |
| `identical` — совпадают режим и объект Git | 0 | 2 |
| `base` — сохранена версия общего предка | 0 | 16 |
| `cited` — [исходный каталог](https://github.com/gvakhrushev/d0_15/blob/3b162c2f9b1b9a0f0543385dbc21a6a36104d020/02_REGISTRY/INTERNAL_CATALOG_AUDIT.md) доступен по ссылке из статьи | 1 | 0 |

Для 16 путей сохранены ссылки на исследования, команды поиска и проверки
навигации, очереди и представлений реестра. В исправленных редакциях см.
[область первых примеров](https://github.com/gvakhrushev/d0_15/pull/526),
[типизацию шкалы](https://github.com/gvakhrushev/d0_15/pull/540),
[точную арифметику расстояний](https://github.com/gvakhrushev/d0_15/pull/618),
[регистрацию модулей](https://github.com/gvakhrushev/d0_15/pull/648) и
[условия применения вариации](https://github.com/gvakhrushev/d0_15/pull/650).
Сверены все 244 тройки «модуль, путь, роль» из таблицы поддержки,
882 прямых импорта и порядок 32 программ. Совпадение имён
не доказывает равносильности утверждений. Научный статус черновиков
и принятые ранее условия не меняются.
