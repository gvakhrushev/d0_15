# WRK-D0-EDGE-STIFFNESS

```text
Repository: gvakhrushev/d0_15
Base: main
Branch: wrk/d0-edge-stiffness
Primary artifact: 03_FORMALIZATION/D0/Geometry/EdgeStiffnessOrigin.lean
Execution: GitHub-first
Class: WORKER
Parent: CTRL-D0-PARALLEL-PROGRAM
```

## Why delegated

В §08.32 сопоставлены тесты сырого и спроецированного отклика на матрицах. Зарегистрированная лемма принимает равенство следов как посылку. В аудите есть независимое доказательство. Его применение к уравнению на полном пространстве допустимых вариаций требует проверки в Lean.

## GitHub execution contract

Трек `operators`, интегратор `CTRL-D0-PARALLEL-PROGRAM`. Прочитай `AGENTS.md`, [порядок работы](../README.md), [цикл исполнителя](CTRL-D0-PARALLEL-PROGRAM.md#цикл-исполнителя) и [метод M1](../../02_REGISTRY/research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#necessity-from-m1-and-independent-verification). Сопоставь указанные версии с текущей `main`. Проверь существующие PR, занятые пути и порядок интеграции отчёта Lean. Из отдельного чистого дерева на актуальной `origin/main` выполни первую команду. При разрешённом старте выбери уникальное имя сессии `SESSION` и выполни вторую.

```sh
python3 -B tools/task_dispatch.py WRK-D0-EDGE-STIFFNESS
python3 -B tools/task_queue.py --claim WRK-D0-EDGE-STIFFNESS --agent "$SESSION"
```

Вторая команда уже вызывает `python3 -B tools/task_lifecycle.py start WRK-D0-EDGE-STIFFNESS`. Проверь собственный резерв, Draft PR, имя Agent и SHA. Содержательная работа начинается после публикации Draft. При чужом резерве вернись к общей очереди.

## Применение в §08.32

Фаза — интерпретация и перенос. Потребители — `D0-OPERATOR-EDGE-STIFFNESS-ORIGIN-001` и `D0-NO-GO-EDGE-STIFFNESS-SCALAR-LEAKAGE-001`. Носитель — квадратные вещественные матрицы на одном конечном множестве. Вариации и нагрузка симметричны с нулевой диагональю. Спаривание — след произведения с транспонированным первым множителем. Норма — Фробениуса.

Сверь [исходную лемму](https://github.com/gvakhrushev/d0_15/blob/31d6f95dd278798eb9cc3d1c1d65552bb3e847c1/03_FORMALIZATION/D0/Geometry/EdgeStiffnessOrigin.lean#L47-L76), [доказательство из аудита](../../02_REGISTRY/audit_2026_12_29/inputs/TraceRepair.lean), [разложение следа](../../03_FORMALIZATION/D0/Matter/TraceDecompositionSigns.lean) и [уравнение по вариациям](../../03_FORMALIZATION/D0/Geometry/EdgeMetricEquation.lean). Новый вход в [редакции §08.32](https://github.com/gvakhrushev/d0_15/blob/f46c60b850d77f5c29b2050d2c516053e7ad1cab/01_BOOKS/BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#L311-L319) — двухточечная проверка утечки с `P = BBᵀ`. У прежней матрицы перестановки есть отрицательное собственное значение. Прежний пример сохраняет свой смысл.

1. Для проекции `S = symmOffDiagPart` используй существующее доказательство самосопряжённости и критерия `∀ M, tr(H S(M)) = tr(H M)`. Проведи прямое следствие в `symmOffDiag_projection_trace_transparent` из одной симметрии с нулевой диагональю. Вход `h_transparent` удалить из этого пути. Для необходимости сохрани квантор по всем M. Одна проба с M = 0 недостаточна.
2. Для `P = capacityCore B` и `E = edgeStiffness P` примени тождество из аудита `tr(H E(H)) = ‖HB‖²`, его знак и критерий нуля. Сохрани исходное утверждение о квадрате нормы выхода отдельно. Проверь, где для симметрии самого выхода достаточно определения S. Не меняй носитель или нормировку на полпути.
3. Подставь E в `symmOffDiag_stationarity_implies_edge_equation_eq`. Покажи, что проверка сырого `(HP + PH)/2` на всех разрешённых вариациях эквивалентна уравнению `E(H) = T`. При данном решении H₀ для той же T установи точный критерий другого решения `H B = H₀ B`. Проверь обе стороны. Для вывода единственности H потребовалась бы инъективность на пространстве вариаций. Существование решения при произвольной T не предполагается.
4. Второй наблюдатель задаёт матрицу обмена H на двух индексах и проверяет B с первым столбцом из единиц и вторым из нулей. Проверь диагональ сырого произведения и результат проекции на этой же паре. Отдельно покажи, что единичный B и диагональная вариация ломают равенство энергий без условия на H. При снятии условия на P различай достаточность факторизации и необходимость. Для матриц порядка два сравни P = −I и P = diag(−1, 2) на всём разрешённом пространстве вариаций.

Область записи — [модуль оператора](../../03_FORMALIZATION/D0/Geometry/EdgeStiffnessOrigin.lean), автоматически обновляемая инвентаризация Lean и штатные файлы жизненного цикла. Переиспользуй доказанные части в этом модуле, не импортируй архив или `D0.All` внутрь библиотеки. Проверь существующие вызовы в `D0.Bridge.OperatorOriginIndex` и `D0.Bridge.FinalBridgeIndex`. Укажи миграцию сигнатуры и проверь сохранение прежнего следствия. Книги, библиотечные индексы, реестр и исходные свидетельства оставь их владельцам. Сообщи редактору §08.32 новые ссылки. Этот конечный результат не задаёт время, закон движения или физическую калибровку.

## Проверки и передача

Убрать входное равенство следов из применения к оператору рёбер, провести его через слабое уравнение и определить, какую часть решения фиксирует одна и та же нагрузка.

При работе проверь изменённые модули и прямых потребителей. В PR укажи точные входы, применение, контрпримеры, оставшиеся предпосылки и аксиомы новых доказательств. Согласуй версию `02_REGISTRY/LEAN_DEPTH_CLASSIFICATION.md` с интегратором. Сохрани строки других авторов и пересоздай отчёт из общей версии. На окончательных входах выполни [проверки](../README.md#validation-budget) и одну итоговую сборку после успешной узкой.

```sh
for target in D0.Geometry.EdgeStiffnessOrigin D0.Bridge.OperatorOriginIndex D0.Bridge.FinalBridgeIndex
do
    python3 -B tools/lean_task_build.py narrow "$target" || exit 1
done
python3 -B 04_CERTIFICATES/vp_lean_depth_audit.py --write-report
python3 -B tools/lean_task_build.py final
python3 -B tools/gr_assembly.py finish --lean --base origin/main
python3 -B tools/gr_assembly.py progress --base origin/main
```

Когда критерий выполнен, в этом PR запусти `python3 -B tools/task_lifecycle.py retire WRK-D0-EDGE-STIFFNESS`. Проверь представления, опубликуй изменения и передай Ready с `Lifecycle: REVIEW`. Решение о слиянии остаётся внешним. До него не считай задачу завершённой.

## Chat handoff

Передай ссылку на PR, точный результат для §08.32, проверку потребителя и одно оставшееся условие.
