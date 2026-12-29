# Проверки исходных условий и полной цены

> **Исследовательский черновик.** Научной приёмки нет. `GR_closed=false`.

Серия B содержит 990 исходных файлов. Все они побайтно совпадают с
[опубликованным снимком](https://github.com/gvakhrushev/d0_15/tree/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25).
В каждом опыте остаются его собственные предпосылки, единицы и ограничения.
Включение файлов в `main` не меняет доказательство №334 и решения о его применимости.

Начните с [обзора](README.md) и [результатов](RESULTS_RU.md). Для каждого
последующего вывода сверяйте исправления в файлах соответствующей задачи.
Серии C и Д имеют отдельные указатели `DRAFT_C_RU.md` и `DRAFT_D_RU.md`.

* [B1](work/B1/RESULT_RU.md) и [B2](work/B2/RESULT_RU.md) разбирают восстановление цены из весов и квитанций.
* [B4-08](work/B4-08/RESULT_RU.md) проверяет условия первых пяти теорем. [B4-09](work/B4-09/RESULT_RU.md) рассматривает прибор с несколькими именами.
* [B44-front](work/B44-front/RESULT_RU.md) различает восстановление из доступных ответов и необходимость самих показаний.

## Воспроизводимость

Из этого каталога в полной копии репозитория с Python 3.11 и зависимостями из `requirements.txt`

```sh
python3 -B scripts/run.py --all
python3 -B scripts/run.py frame_rows axis
python3 -B work/B44-front/replay.py
```

[Полный повтор 29 декабря](https://github.com/gvakhrushev/d0_15/pull/515)
на macOS arm64 с NumPy 2.4.6 и SciPy 1.17.1 воспроизвёл 46 из 48 расчётов.
Для второй метрики в `frame_rows` поиск выбрал другую частоту и дал 0.290
вместо 0.357. В `axis` одна из невязок составила 5.098e-09 вместо 8.592e-09.
В обеих программах обнаружены расхождения и с OpenBLAS. Команда `--all`
в этом окружении возвращает 1. Эталоны и исходные допуски сохранены.
До выяснения причин эти два результата нельзя считать воспроизведёнными
на всех проверенных платформах.

## Исходные версии

* №489 [`5b602a669`](https://github.com/gvakhrushev/d0_15/commit/5b602a669262f468fa12f60de64f8d3cf63651cf)
* №491 [`1b5b5dfc0`](https://github.com/gvakhrushev/d0_15/commit/1b5b5dfc0032d43ff7114f2a28aa66ac1c7fe65d)
* №492 [`1ab92a46e`](https://github.com/gvakhrushev/d0_15/commit/1ab92a46e90b9e526e70c9db8646d3fcce2da214)
* №495 [`10ed0f348`](https://github.com/gvakhrushev/d0_15/commit/10ed0f348db911e4cce3ac319c643bcc1371d9be)
* №496 [`1c28a1065`](https://github.com/gvakhrushev/d0_15/commit/1c28a106512a599fcb6c4b86f04287956154ac55)
* B44-front [`476edfe45`](https://github.com/gvakhrushev/d0_15/commit/476edfe45e96ea46ea8e11557c1af24213656a1b)
