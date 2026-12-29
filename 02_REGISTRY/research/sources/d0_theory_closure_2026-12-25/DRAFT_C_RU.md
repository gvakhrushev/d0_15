# Проверки переноса, волн и предела

> **Исследовательский черновик.** Научной приёмки нет. `GR_closed=false`.

Серия C содержит 1369 исходных файлов. Все они побайтно совпадают с
[опубликованным снимком](https://github.com/gvakhrushev/d0_15/tree/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25).
В каждом опыте остаются его собственные предпосылки, единицы и ограничения.
Включение файлов в `main` не меняет доказательство №334 и решения о его применимости.

[Основной обзор](README.md) объясняет подготовку и порядок проверки.
В таблице приведены исходные разборы вместе с контрпримерами и границами применимости.

| Серия | Предмет проверки |
| --- | --- |
| [C1](work/C1/RESULT_RU.md) | Независимая проверка двух пространственных координат |
| [C2](work/C2/RESULT_RU.md) | Короткие волны при трёх пространственных координатах |
| [C3](work/C3/RESULT_RU.md) | Пыль со сгущениями |
| [C4](work/C4/RESULT_RU.md) | Рост волны вдоль световой линии |
| [C5](work/C5/RESULT_RU.md) | Четыре координаты |
| [C6](work/C6/RESULT_RU.md) | Три пространственные координаты и две мерки |
| [C7](work/C7/RESULT_RU.md) | Проверка вывода с активным временем |
| [C8](work/C8/RESULT_RU.md) | Многомасштабная запись из пересекающихся волн |
| [C9](work/C9/RESULT_RU.md) | Независимая проверка теоремы в рамке записи |
| [C10](work/C10/RESULT_RU.md) | Время и две координаты. Препятствие для ограниченной рамки |
| [C11](work/C11/RESULT_RU.md) | Другие шаги, складка и выбор рамки между уровнями |
| [C12](work/C12/RESULT_RU.md) | Проверка вывода рамки и леммы о коротких волнах |

## Как повторить

Каждый разбор указывает свои команды. Например, из текущего каталога

```sh
(cd work/C3 && python3 -B check.py) | diff -u work/C3/check_output.txt -
(cd work/C8 && python3 -B check.py) | diff -u work/C8/check_output.txt -
```

Для проверки C5 и C6 нужны зафиксированные версии C2 в локальной истории Git.
Конечный расчёт проверяет только заявленный пример. Переход к общему времени
и предельной динамике требует указанных в соответствующей работе оценок.

## Исходные версии

* №493 [`3310592ee`](https://github.com/gvakhrushev/d0_15/commit/3310592ee9a5beb5177843ea7c196eaaabfc13d6)
* №494 [`bc3584a26`](https://github.com/gvakhrushev/d0_15/commit/bc3584a2679bd4623465823ac334329a4e38b969)
* №497 [`e9cc504e1`](https://github.com/gvakhrushev/d0_15/commit/e9cc504e104f3378d4c4b54fc6c1c9fc94476bc1)
* №498 [`e8d3c282b`](https://github.com/gvakhrushev/d0_15/commit/e8d3c282b2eb3f5141425686292b7ad9c5724b09)
* №499 [`d27967d30`](https://github.com/gvakhrushev/d0_15/commit/d27967d30fc92692a2c19c1779918ae5be20b024)
* №500 [`423b13e2b`](https://github.com/gvakhrushev/d0_15/commit/423b13e2baa76c49ce450f484a7a4def5a8a9456)
* №501 [`a8e8d7282`](https://github.com/gvakhrushev/d0_15/commit/a8e8d7282f62b088fc19b301874760cf2bbf7d52)
* №502 [`b00999641`](https://github.com/gvakhrushev/d0_15/commit/b009996418bd942fb4d9a719fb8e53e2a0d94033)
* №503 [`edbecfb90`](https://github.com/gvakhrushev/d0_15/commit/edbecfb90baeaff520bf30a0744e77a845d34df1)
* №504 [`d8159bc85`](https://github.com/gvakhrushev/d0_15/commit/d8159bc852f792d0fa4f3295d66bed82216997e3)
* №505 [`3fde3b4fa`](https://github.com/gvakhrushev/d0_15/commit/3fde3b4fa5fdbe8c818b40dfd8cf8c94d0e0146b)
* №506 [`823eb2567`](https://github.com/gvakhrushev/d0_15/commit/823eb25671ccf4bfbf8e5902900e0fd6559cb555)
