# Линейные операции над семействами D0

Фаза — интерпретация и перенос теорий. [Задание на исходной базе](https://github.com/gvakhrushev/d0_15/blob/4f12d7d340234f388c719a9c7b42dd9ba3c51bdf/00_WORK/tasks/WRK-D0-CONDENSED-OPERATORS.md) · [PR #531](https://github.com/gvakhrushev/d0_15/pull/531).

## Что проверяет второй наблюдатель

На $0<p\le 1$ фиксируем сечения $L_p(T)$ из [#516](https://github.com/gvakhrushev/d0_15/commit/1cc7a6992de75eafaacb1e1072604421b3f9aca2) и матрицу $A$ в ориентации «выход $i$, вход $j$». На каждой пробе $T$ координаты непрерывны, а одна конечная граница $B$ действует для всех точек и длин. Никакой равномерной малости хвостов мы из этого не выводим. Ручной аргумент — [формула (10) из #521](https://github.com/gvakhrushev/d0_15/blob/af24c8a9917462307881183eb26f681b6f5a425d/02_REGISTRY/research/sources/d0_condensed_observations_2026-12-29/OBSERVATIONS_RU.md#4-какие-линейные-операции-выдерживают-переход-к-семействам).

Разрешены замена пробы, сложение и умножение на действительное число. Для продолжения требуем сохранения этих операций и заданного ответа на каждом $e_j$ в точке. Например, тождественное действие удовлетворяет требованиям. Недостающий переход в #516 — действие на уже склеенном сечении с контролем выходной суммы. Одной конечности поддержки каждого столбца для этого мало.

### Две проверки на одной пробе

В [SectionProbe.lean](../../../../03_FORMALIZATION/D0/Condensed/SectionProbe.lean) пространство имён `SectionOperator` находится внутри `D0.Condensed`. У `IsExtension` нет полей с оценкой, формулой ряда или непрерывностью самого оператора. `IsExtension.toNatTrans` даёт эндоморфизм исходного `lightLiquidPresheaf`.

1. Подготовим `escaping` на $K=\mathbb N\cup\{\infty\}$. Значения $e_j$ и $0$ в бесконечности образуют допустимое сечение с границей $1$. По включениям точек любое продолжение обязано дать столбцы $A_{\cdot j}$ и нуль. Одна граница образа контролирует все конечные суммы столбцов, а каждая его координата непрерывна в бесконечности. Это `IsExtension.necessary`.
2. Для произвольного вектора подготовим `cuts` на $K$ со значениями его начальных отрезков и самим вектором в бесконечности. По `IsExtension.cut_eval` все конечные ответы вынуждены линейностью. По `IsExtension.tendsto` они сходятся к ответу в выбранной точке. Единственность предела и замена пробы дают `IsExtension.unique` для самих семейств функций.

Так проверяется любая реализация с объявленными законами. Другое кодирование, дающее те же значения во всех точках, задаёт то же сечение. Аргумент не выбирает саму матрицу из M1 и не устанавливает доступ к операции в физическом опыте.

## Критерий и устойчивость в Lean

[SectionCriterion.lean](../../../../03_FORMALIZATION/D0/Condensed/SectionCriterion.lean) содержит `D0.Condensed.sectionOperator_existsUnique_iff`. У произвольной вещественной матрицы есть единственное естественное линейное продолжение на эти семейства в точности при условиях

$$
\exists C\ge0\quad\forall j,m\quad\sum_{i<m}|A_{ij}|^p\le C,
\qquad \forall i\quad A_{ij}\longrightarrow 0\quad(j\to\infty).
$$

* `Bound.absolute` даёт сходимость суммы модулей и границу $B^{1/p}$. `row_hasSum` доказывает суммируемость, `row_error` даёт погрешность не выше $dB^{1/p}$, если $|A_{ij}|\le d$ для $j\ge n$. Из `row_uniform` следует непрерывность каждой выходной координаты на пробе.
* `finite_bound` сначала меняет местами две **конечные** суммы. `limit_bound` переходит к пределу при фиксированной длине выхода. `Admissible.isExtension` даёт линейность и естественность построенного оператора, `IsExtension.hasSum` вынуждает формулу ряда у любого продолжения.
* `IsExtension.stability` переносит границу $B$ на сумму $p$-степеней разностей в границу $CB$ для разностей ответов. По `IsExtension.bound_iff` допустимые множители $C\ge 0$ совпадают с допустимыми границами столбцов. В этой нормировке при $p<1$ множитель стоит у суммы степеней.
* У `collect` все столбцы равны $e_0$. Значение в нулевой координате на пробе `escaping` скачком меняется с единицы на нуль. У `growing` ответы $(j+1)e_j$ не имеют единой границы уже при длинах $j+1$. `collect_no_extension`, `growing_bad_cut` и `growing_no_extension` доказывают независимость условий на матрицах с конечными столбцами для каждого $0<p\le 1$.

[Конечный тест удаления условий](cases.csv) сравнивает эти два отказа с допустимым тождественным действием. Метки заданы по поведению на пробах. Общие кванторы проверяет Lean.

```sh
python3 -B tools/check_criteria.py 02_REGISTRY/research/sources/d0_condensed_operators/cases.csv
python3 -B tools/lean_task_build.py narrow D0.Condensed.SectionCriterion
```

## Действие на золотых блоках

В [SectionGolden.lean](../../../../03_FORMALIZATION/D0/Condensed/SectionGolden.lean) `ZPhi.real` переводит два целых коэффициента исходной матрицы в $a+b\varphi$. Она использует `SolidPhi.ZPhi.toReal_add` и `toReal_mul` через `ZPhi.asPair`. Инъективность `ZPhi.real_injective` следует из иррациональности $\varphi$. Формула `IsExtension.applyFinsupp` сравнивает ответы на произвольном конечном векторе над $\mathbb Z[\varphi]$ с действием исходного `ColFinMat`, включая коэффициенты вне $\mathbb Z$.

Один аргумент `block_rows`, `block_columns` и `IsExtension.block_read` работает для любого повторяющегося блока $2\times 2$. Применяя его к `goldenShiftSolidOp` и `goldenShiftSolidOpInv`, получаем `golden_existsUnique`. На паре $2k,2k+1$ действуют исходные `catMap` и `catMapInv`, то есть $(x,y)\mapsto(y,x+y)$ и $(x,y)\mapsto(y-x,x)$. Это равенства `IsExtension.golden_pair` и `IsExtension.inverse_pair` на произвольном сечении. Отсюда `golden_compositions` ссылается на обе двумерные тождественные композиции из #516.

Для обоих направлений `golden_bounds` даёт $2B$. Уже при длине два столбец с номером 1 у прямого действия и с номером 0 у обратного имеет две координаты с модулем 1. По `golden_sharp` и `IsExtension.bound_iff` меньший множитель недопустим.

## Какая запись нужна после склейки

Главный модуль [SectionOperator.lean](../../../../03_FORMALIZATION/D0/Condensed/SectionOperator.lean) экспортирует `forward` и `backward`. `golden_finite` связывает их с двумя исходными операциями на конечных векторах, `golden_inverse` — на всех сечениях.

Пусть $x_n:T\to\mathbb R^n$ непрерывны, согласованы при усечении и **дана** граница $B\ge0$ суммы $p$-степеней для всех $n,t$. Берём в точности `lightLiquid_functorial_gluing` из #516. По `glue_eval` и `glue_bound` получаем все его срезы и ту же границу. `golden_gluing` даёт для обоих операторов $G$ оценку $2B$ и

$$
P_{2n}G(\operatorname{glue}x)(t)=G_n(x_{2n}(t)).
$$

Равенство проверяется по каждой паре $k<n$. В правой части `stagePair` читает две координаты непосредственно из $x_{2n}(t)$. Так снята предпосылка существования согласованного оператора с контролем суммы на выходе. Существование входной границы из совместимости не следует. Например, конечные записи из одних единиц совместимы, их суммы равны длинам.

Замена параметра $S\to T$ оставляет доступными все координаты. `IsExtension.glue_natural` даёт равенство после такой замены для любой матрицы с продолжением. Усечение до $N$ скрывает координаты с номерами $\ge N$. По `golden_cut_iff` точный выход той же длины определяется входом **тогда и только тогда**, когда $N$ чётно, для каждой из двух карт. При $N=2k+1$ два входа $0,e_N$ совпадают до $N$, а ответы на позиции $2k$ равны $0$ и $1$ соответственно (`odd_cut_witness`). Случай $k=0$ проверяет $P_1$. Разрешение читать более длинный вход было бы дополнительным условием опыта.

## Бесконечные строки из #529

В [SectionChannels.lean](../../../../03_FORMALIZATION/D0/Condensed/SectionChannels.lean) `routed_existsUnique_iff` применяет (10) к $A_{ij}=u_j[i=s(j)]$, где $s(j)<m$ для всех $j$. Для таких матриц условие сокращается до $u_j\to 0$. В одну сторону достаточно сложить $m$ строк, в обратную — ограничить каждую через $|u_j|$, а единую границу столбцов получить из ограниченности сходящейся последовательности. `routed_columns` отождествляет допустимые $C\ge0$ с верхними границами $|u_j|^p$. Ограничение числа выходов важно для необходимости затухания весов. При $s(j)=j$, $u_j=1$ получится тождественная матрица.

Для [двух каналов из раздела 4, #529](https://github.com/gvakhrushev/d0_15/blob/74c605fec9d0ebffca05904f8e9b30746cb3c6ec/02_REGISTRY/research/sources/d0_condensed_observations_2026-12-29/FIXED_READOUT_RU.md#4-почему-два-линейных-выхода-сильнее-одного) `parity_channels` подставляет $s(j)=j\bmod 2$ и $u_j=8/(j+1)$, с нулями на выходах $i\ge2$. Теперь (10) даёт единственное естественное действие на всех сечениях с точным множителем $8^p$. При $p=1$ ответ в точке есть ряд из #529 по `IsExtension.hasSum`, погрешность после первых $N$ входов не выше $8B/(N+1)$ по `row_error`. Последняя подстановка ручная. Для $j\ge N$ знаменатель $j+1$ не меньше $N+1$.

Повтор конечных контролей в исходной ревизии с доступным объектом Git

```sh
DIR=02_REGISTRY/research/sources/d0_condensed_observations_2026-12-29
PYTHONPATH="$DIR" python3 -B -W error -c 'from check_observations import check_operators; check_operators()'
git show "74c605fec9d0ebffca05904f8e9b30746cb3c6ec:$DIR/check_readout.py" | python3 -B -W error -
python3 -B -W error 04_CERTIFICATES/vp_track11_light_condensed_audit.py
```

Проверка #529 включает столкновение при $h=32$ с другим допуском. Само существование оператора не даёт декодера. Совместное применение к архиву, точность чтения и сравнение профилей остаются у CONTROL.

## Внешние сопоставления

В [лекциях П. Шольце по совместной работе с Д. Клаузеном, предложение 2.3](https://people.mpim-bonn.mpg.de/scholze/Condensed.pdf#page=11) используются пучки с конечными совместно сюръективными покрытиями. Здесь используются профинитные пробы со счётной базой (`LightProfinite.{0}`) и исходный предпучок сечений. Тест сходящейся последовательностью законен уже на этом сайте. Для единственности мы явно выводим предел из допустимого семейства усечений. Общая теорема о полном вложении топологических пространств не нужна.

В [определении 5.1 solid](https://www.math.uni-bonn.de/people/scholze/Condensed.pdf#page=32) продолжаются карты с профинитной базы через завершённый свободный объект над $\mathbb Z$. В [Analytic Geometry, определение 6.3 и теорема 6.5](https://people.mpim-bonn.mpg.de/scholze/Analytic.pdf#page=33) фигурируют ограниченные стадии вещественных мер и продолжение по Дираку для показателей $0<q<p$. У (10) другие входы и выходы. Реализовано линейное действие на вещественных сечениях с заменой пробы. Из этого отдельно не выводятся солидность, универсальное свойство $p$-liquid или выбор физического прибора.

## Воспроизведение

При сверке с [#523](https://github.com/gvakhrushev/d0_15/commit/932f42a52515eaab348b990d83f80f5854812a12) исходные `LightLiquidFunctor`, `LightSolidLiquidBridge` и `ColumnFiniteSolidTower` из #516 и раздел об операторах #521 совпадают с закреплёнными входами. Изменения в башне метрик не использованы как предпосылки.

Из корня дерева с Lean 4.30.0

```sh
python3 -B tools/lean_task_build.py narrow D0.Condensed.SectionOperator
python3 -B tools/generate_lean_views.py --check
python3 -B tools/validate_repo.py
python3 -B tools/lean_task_build.py final
```

Единственная собственная строка в `formal_support.csv` подключает главный модуль через `D0.All`. После сборки для проверки аксиом

```sh
cd 03_FORMALIZATION
lake env lean --stdin <<'LEAN'
import D0.Condensed.SectionOperator
#print axioms D0.Condensed.sectionOperator_existsUnique_iff
#print axioms D0.Condensed.SectionOperator.golden_gluing
#print axioms D0.Condensed.SectionOperator.golden_cut_iff
LEAN
```

Вывод Lean

```text
'D0.Condensed.sectionOperator_existsUnique_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.SectionOperator.golden_gluing' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.SectionOperator.golden_cut_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
```

Те же зависимости проверены для `IsExtension.stability`, обоих отказов, `golden_finite`, `golden_sharp`, `golden_inverse` и `IsExtension.glue_natural`. Область результата — математический перенос. Вывод цены, закон продолжения, подстановка в ОТО и изменение научных статусов за её пределами.
