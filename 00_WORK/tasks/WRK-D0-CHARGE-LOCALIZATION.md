# WRK-D0-CHARGE-LOCALIZATION

```text
Repository: gvakhrushev/d0_15
Base: main
Branch: wrk/d0-charge-localization
Primary artifact: 02_REGISTRY/research/sources/d0_charge_localization/Application.lean
Execution: GitHub-first
Class: WORKER
Parent: CTRL-D0-PARALLEL-PROGRAM
```

## Why delegated

Свободный выбор шести векторов позволяет перенести ответ в сами входы. Для применения к гиперзаряду требуется проверка порядка выбора состояния, измерителя и проверяемого заряда.

## GitHub execution contract

Работай в треке `matter`. Прочитай `AGENTS.md`, `00_WORK/README.md`, [цикл исполнителя](CTRL-D0-PARALLEL-PROGRAM.md#цикл-исполнителя) и эту задачу. Сверь входы, правки и занятые пути в открытых PR. В отдельном чистом рабочем дереве на текущей `origin/main` задай уникальное имя сессии `SESSION`. Выполни вторую команду только при разрешённом старте.

```bash
python3 -B tools/task_dispatch.py WRK-D0-CHARGE-LOCALIZATION
python3 -B tools/task_queue.py --claim WRK-D0-CHARGE-LOCALIZATION --agent "$SESSION"
```

Команда резервирует ветку, выполняет `python3 -B tools/task_lifecycle.py start WRK-D0-CHARGE-LOCALIZATION` и открывает Draft PR. Перед работой сверь PR, Agent и SHA. При чужом резерве вернись в очередь.

## Применение и проверка

В реестре сверить `D0-HYPERCHARGE-BL-DIRECTION-BRIDGE-001`, `D0-MATTER-LOCALIZATION-OBSERVABLE-CANONICITY-001`. [Разбор аудита](../../02_REGISTRY/audit_2026_12_29/sectors.md) и его исходные контроли на срезе [1cc7a6992](https://github.com/gvakhrushev/d0_15/commit/1cc7a6992de75eafaacb1e1072604421b3f9aca2) дают исходную проверку. Для приложения используй текущие определения и укажи различия версий.

[`ChargeLocalization.lean`](../../02_REGISTRY/audit_2026_12_29/inputs/ChargeLocalization.lean).

Фаза — ядро и интерпретация материи. Потребитель — `ASSUMP-KERNEL-CHARGE-LOCALIZATION` и устранение направления B−L в `03_FORMALIZATION/D0/Matter/HyperchargeBLDirectionBridge.lean`. Сверить фактический тип `D0.Bridge.Assumptions.KernelChargeLocalization` на 33 вершинах и три зональные суммы.

1. Перенести `independent_localization_iff_neutral` и `on_chosen_plane` на действующий потребитель. Разделить утверждения «для каждого X можно выбрать состояние» и «один носитель и состояния зафиксированы до X». При свободных данных проверить обе импликации с X₅ = 0 даже при одном приборе p ↦ p₀ и линейной независимости шести векторов над ℚ.
2. Подставить один и тот же набор состояний и один прибор для двух различных кандидатов X. Зафиксировать требования M1 к подготовке и повторному чтению. Найти в исходном применении независимое построение этих данных либо показать по конкретным полям, где вводится ответ. Проверить на плоскости `combo a b` случаи b = 0 и b ≠ 0.
3. Передать Lean-проверку без новых аксиом, обе последовательности кванторов и оставшийся вход для физического выбора. Эквивалентность для свободных векторов сама по себе не снимает исходное допущение.

## Передача

Область записи — `02_REGISTRY/research/sources/d0_charge_localization/` и штатные изменения жизненного цикла. Не правь исходный аудит, книги, статусы утверждений или чужие проверки. В PR укажи входные SHA, точные команды, результат на исходном и неблагоприятном случае, оставшиеся предпосылки и место применения в родительском аргументе. Интегратор CONTROL сверяет перенос по контрольному примеру и независимому повтору.

После проверки на актуальной базе выполни `python3 -B tools/task_lifecycle.py retire WRK-D0-CHARGE-LOCALIZATION` в этом же PR. Сверь представления и проверки по матрице `00_WORK/README.md`. Передай Ready с `Lifecycle: REVIEW` на независимую приёмку. Завершение — слияние по внешнему решению.

## Chat handoff

Передай ссылку на PR, точное следствие для потребителя, команду проверки и одно оставшееся препятствие.
