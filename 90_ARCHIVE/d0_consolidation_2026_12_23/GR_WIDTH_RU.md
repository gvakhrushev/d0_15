# Относительная ширина порогов и три исторические версии

> **Исследовательский черновик.** Научной приёмки нет. `GR_closed=false`.

[Два продолжения одной подготовки](https://github.com/gvakhrushev/d0_15/blob/dee0126f4647ff35dd70836e15be4f7debe4e2b6/90_ARCHIVE/d0_m1_necessity_2026_12_23/tower/GR_TOWER_RU.md#610-обязана-ли-расти-относительная-ширина-порогов) отвечают на вопрос, достаточно ли роста башни для выбора ширины. В №474 отношение `T/M² = √n` задано размерами. Если закон будущих ширин предстоит вывести, то одна и та же конечная запись допускает разные следующие выпуски. В примере со скалярными строками это меняет решение о допуске. Условия прежней семьи и доказательство №334 остаются в силе в своей области.

[Семь файлов изменения](https://github.com/gvakhrushev/d0_15/commit/dee0126f4647ff35dd70836e15be4f7debe4e2b6) продолжают [версию роста](https://github.com/gvakhrushev/d0_15/tree/78c5fe7c2d554d50500d93bbf952fa984260c363/90_ARCHIVE/d0_m1_necessity_2026_12_23/tower) и используют её зависимости. В [описании опыта](https://github.com/gvakhrushev/d0_15/blob/dee0126f4647ff35dd70836e15be4f7debe4e2b6/90_ARCHIVE/d0_m1_necessity_2026_12_23/README.md) и §6.10 указаны общая подготовка, момент расхождения и границы вывода. [Программа](https://github.com/gvakhrushev/d0_15/blob/dee0126f4647ff35dd70836e15be4f7debe4e2b6/90_ARCHIVE/d0_m1_necessity_2026_12_23/tower/check_tower.py) проверяет две пары продолжений с общим началом до выпуска 3 или 37. [Численный отчёт](https://github.com/gvakhrushev/d0_15/blob/dee0126f4647ff35dd70836e15be4f7debe4e2b6/90_ARCHIVE/d0_m1_necessity_2026_12_23/tower/width.json) содержит и контроль с данными решения. [Lean](https://github.com/gvakhrushev/d0_15/blob/dee0126f4647ff35dd70836e15be4f7debe4e2b6/90_ARCHIVE/d0_m1_necessity_2026_12_23/tower/Tower.lean) и [выдача об аксиомах](https://github.com/gvakhrushev/d0_15/blob/dee0126f4647ff35dd70836e15be4f7debe4e2b6/90_ARCHIVE/d0_m1_necessity_2026_12_23/tower/axioms.txt) относятся к явно сформулированным предпосылкам. [Общая проверка](https://github.com/gvakhrushev/d0_15/blob/dee0126f4647ff35dd70836e15be4f7debe4e2b6/90_ARCHIVE/d0_m1_necessity_2026_12_23/tower/replay_tower.py) сверяет выдачи с сохранёнными файлами.

## Воспроизведение

Команды предполагают полную копию Git с историей этой редакции `main`. Откройте историческую версию в свободном каталоге. В отдельном окружении Python 3.11 установите зависимости из [requirements.txt](https://github.com/gvakhrushev/d0_15/blob/dee0126f4647ff35dd70836e15be4f7debe4e2b6/90_ARCHIVE/d0_m1_necessity_2026_12_23/requirements.txt). Для проверки Lean нужен собранный Mathlib из `03_FORMALIZATION` с тем же файлом зависимостей.

```sh
git worktree add --detach ../d0-width dee0126f4647ff35dd70836e15be4f7debe4e2b6
cd ../d0-width
tower=90_ARCHIVE/d0_m1_necessity_2026_12_23/tower
python3 -B -W error "$tower/replay_tower.py" --python-only
python3 -B -W error "$tower/replay_tower.py" --lean-only
```

Если готовая копия проекта Lean лежит в другом месте, укажите её каталог через `--lake`. Проверка сверит версию Mathlib и соберёт цепочку D0 заново. Для сверки только двух пар достаточно выполнить из того же каталога

```sh
python3 -B -W error "$tower/check_tower.py" --only width > width-replay.json
cmp "$tower/width.json" width-replay.json
```

## Два других продолжения от 23 декабря

Эти версии используют собственные записи. Выполните каждую строку в соответствующей исторической рабочей копии из корня репозитория. Команды ниже проверяют вычисления Python.

| Материал | Ревизия для `git worktree add --detach` | Команда |
|---|---|---|
| [Один счёт и ранний допуск](https://github.com/gvakhrushev/d0_15/tree/5837f8543408bed2b58f859548bc4d7105cf67ad/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence) | `5837f8543408bed2b58f859548bc4d7105cf67ad` | `python3 -B -W error 90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/replay.py --checks-only` |
| [Общее начало и физическое вмешательство](https://github.com/gvakhrushev/d0_15/blob/193407690c566e9fcba25184adfe6191c32e4e0c/90_ARCHIVE/d0_m1_necessity_2026_12_23/realization/README.md) | `193407690c566e9fcba25184adfe6191c32e4e0c` | `python3 -B -W error 90_ARCHIVE/d0_m1_necessity_2026_12_23/realization/replay.py --python` |

Три версии сохранены как родительские коммиты. Содержимое текущих книг, активного доказательства и принятого приложения при включении этой страницы осталось прежним. [Общий указатель версий](README.md) сохраняет также более ранний снимок.
