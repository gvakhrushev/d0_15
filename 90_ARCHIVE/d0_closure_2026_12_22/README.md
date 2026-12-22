# От доступного ответа до уравнения энергии

Здесь сохранены две работы в редакции автора, обе версии для чтения и обе программы. В их ссылках зафиксирован [срез репозитория abedaddb](https://github.com/gvakhrushev/d0_15/tree/abedaddba8287407b903899ada0dd12417066381). Для текущего вывода см. [единый разбор на русском](../../02_REGISTRY/frontier/D0_RESEARCH_MONOGRAPH.md#отдельно-проверить-энергию), [доказательство в книгах](../../01_BOOKS/BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#0018-a-worked-test-of-the-gravity-claim) и [совместный расчёт](../../05_EXPERIMENTS/CausalIntervals/README.md).

| Работа | Текст | Печатная версия | Вычисления |
|---|---|---|---|
| Проверка вывода по порядку событий и ответам до срока | [D0_research_RU](D0_research_RU.md) | [PDF, 18 стр.](D0_research_RU.pdf) | [d0_research_checks.py](d0_research_checks.py) |
| Локальный масштаб, относительный ток и недостающее уравнение | [D0_closure_strategy_RU](D0_closure_strategy_RU.md) | [PDF, 24 стр.](D0_closure_strategy_RU.pdf) | [d0_closure_checks.py](d0_closure_checks.py) |

## Куда вошли результаты

| Вопрос в исходных работах | Дальнейший вывод |
|---|---|
| Первая работа, §§1–5. Кто получает ответ и когда? | [Книга 01](../../01_BOOKS/BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0125-who-can-distinguish-two-histories-in-time) отделяет возможность различения от одного выполненного запроса. [Книга 03](../../01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03274-which-old-address-would-fail-first) указывает два старых имени с одним ранним битом. |
| Первая работа, §§6–13. Как получить полевой тест из порядка? | [Книга 06](../../01_BOOKS/BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0641-which-clock-events-can-count-as-points) проверяет меру. [Книга 07](../../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0754-what-one-causal-interval-can-measure) использует середины троек и концы пар для новой проверки без значения полей в центре. |
| Вторая работа, §§1–12. Что пропускают смешанные проекции? | [Книга 03](../../01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03271-what-the-price-at-one-starting-point-measures) выводит локальные тождества. [Книга 07](../../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0753-which-equation-is-missing) оставляет одну константу. [Книга 08](../../01_BOOKS/BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0852-the-extra-expanding-solution) проверяет необходимость условий. |
| Вторая работа, §§13–17. Как пройти к дискретным данным? | [Книга 02](../../01_BOOKS/BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0242-which-difference-detects-a-missing-mode) проверяет невидимые моды. [Книга 03](../../01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03273-use-the-issued-centre-unchanged) сохраняет уже выданный центр при округлении. |
| Первая работа, §§14–15, вторая, §§18–20. Как опровергнуть интерпретацию? | [Книга 05](../../01_BOOKS/BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0530-four-ways-to-reject-a-gravity-interpretation) сопоставляет контрпримеры. [Книги 04](../../01_BOOKS/BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0425-distinguishing-a-matter-weight-from-a-volume-term) и [09](../../01_BOOKS/BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0910-a-scalar-wave-and-a-change-in-the-metric-source) отделяют ошибку относительного веса от общего изменения объёма. |

## Поправка к ссылкам в исходнике

В §§6, 9, 10 и 20 второй работы шесть ссылок на две части доказательства выходят за конец файла из [исходного среза](https://github.com/gvakhrushev/d0_15/blob/abedaddba8287407b903899ada0dd12417066381/02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md). В нём 1071 строка. Используйте следующие соответствия. В оригинальных файлах номера сохранены.

| Как указано в работе | Где читать доказательство | Текущая глава |
|---|---|---|
| Строки 1004–1130, (Ск43а–е) | [Утрата одного разряда в 51dcdf02](https://github.com/gvakhrushev/d0_15/blob/51dcdf02a56f81c82ad1f244007427b52c1c959d/02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#L1167-L1283) | [§7.7ж.1](../../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77ж1-сравнение-после-потери-одного-разряда) |
| Строки 1131–1310, начальные данные | [Один участок начального среза в 51dcdf02](https://github.com/gvakhrushev/d0_15/blob/51dcdf02a56f81c82ad1f244007427b52c1c959d/02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#L1284-L1501) | [§7.7ж.2](../../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77ж2-один-участок-начального-среза) |

## Как повторить исходные вычисления

Из этого каталога с установленными SymPy, NumPy и mpmath выполните

```sh
python3 -B d0_research_checks.py
python3 -B d0_closure_checks.py
python3 -B d0_closure_checks.py --digits 100
```

Вторая программа готовит входы с заданной десятичной точностью, затем считает целочисленные разности. При 70 и 100 знаках напечатанные таблицы совпали. Код для проверки в другой системе координат и при другом разрешении лежит отдельно. Ни одна программа не устанавливает физические права чтения на часах D0.

<details>
<summary>SHA-256 шести исходных файлов</summary>

```text
20fc2cf0b74a0a8ac49c59ede4ff4e80600aa6fc6d460710f42f70caece832ab  D0_closure_strategy_RU.md
753a9ea49edf6f6a5c1ebe070a09bdfe7cab12f6a05b4f6c2f8b51b0630e6607  D0_closure_strategy_RU.pdf
78a0a8df2290ec1294f59d716984b9956cce51b97da835aef4c703da6cb7617b  D0_research_RU.md
1d15e67ec434b22a04477f1a56d8d35b89011bc057cd03b395a501de7f33a57d  D0_research_RU.pdf
7477c0861a3191e0299eddd16caa0c08526c6282c602072759cc171fdfe96cf9  d0_closure_checks.py
9cce4544987dc3806a00e4404eb98a248d7c0fba2d8c9a60cf3dd4b29df5c172  d0_research_checks.py
```

</details>
