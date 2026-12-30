# От книги D0 к проверке первоисточника

[Журнал прямого и обратного чтения книг](../d0_books_maintenance/REVIEW_RU.md#обратная-проверка)
принят отдельным срезом [№603](https://github.com/gvakhrushev/d0_15/pull/603).
Десять книг [№532](https://github.com/gvakhrushev/d0_15/pull/532) вошли через
[№647](https://github.com/gvakhrushev/d0_15/commit/c734cb5429e90e741fca84874a18b741f951868d).
При начале второго прохода дерево книг `11a81719eef270c81914790b253a8004b55934c6`
и журнал `dbaace320f30e70436c21fb62bc8c28225a05534` совпали с принятыми.

## По одной проверке из каждой книги

Выберите строку и команду с тем же номером. Все команды запущены из корня
на `3cf2f31ff29aa7aacd87f632274484ac2dfbccd7` с [зависимостями проекта](../../../../requirements.txt).
Здесь использованы Python 3.11.15, NumPy 2.4.6, SciPy 1.17.1 и SymPy 1.14.0.
Оставьте проверки `assert` включёнными. Успешный повтор может воспроизводить
отказ гипотезы, как в строках 07 и 08.

| Книга и вопрос | Участок программы | Что сверить и где кончается вывод |
|---|---|---|
| [00. Две схемы памяти](../../../../01_BOOKS/BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#003a-exact-verification-forces-orthogonal-registration-supports) | [Расчёт](../../../../04_CERTIFICATES/vp_verifiable_registration_metric_closure.py#L138-L147) | 30 при пропуске среднего архива, 31 при включении всех трёх по одной копии. Это размеры двух конструкций с разными условиями. |
| [01. Каталог детектора](../../../../01_BOOKS/BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0161c-which-implications-survive) | [Расчёт](../../../../04_CERTIFICATES/vp_detector_catalogue_freedom.py#L22-L45) | Для входа (0, 1) равенство внешних меток даёт 1001. Условия [факторизации](../../../../03_FORMALIZATION/D0/Synthesis/DetectorCatalogueFreedom.lean#L57-L86) допускают порядок, вычисляемый по самому входу. |
| [02. Пять собственных значений](../../../../01_BOOKS/BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02153-scene-matched-owners-and-spectral-obstructions) | [Расчёт](../../../../04_CERTIFICATES/vp_scene_laplacian_spectrum_forced.py#L73-L123) | Для ненормированного лапласиана графа с долями 9, 11, 13 получены 0¹, 20¹², 22¹⁰, 24⁸, 33². Размеры долей даны на входе. |
| [03. Скачок ранга](../../../../01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0325-cvft-master-bootstrap-action) | [Расчёт](../../../../04_CERTIFICATES/vp_master_bootstrap_and_volume_derivative.py#L148-L165) | При добавлении одной моды в примере $x< -\log(1-x)<x/(1-x)$, где $x=p^2/4$. Отклик на каждом конце отличается от конечного приращения. Для иного проектора нужен свой расчёт. |
| [04. Квадрат малой разности](../../../../01_BOOKS/BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#a-neutral-leakage-scale) | [Расчёт](../../../../04_CERTIFICATES/vp_neutrino_delta_alpha_norm_square.py#L36-L56) | В поле золотого сечения числитель равен $303106850293-187330335704\varphi$, знаменатель 225. Связь с измеряемой массой нейтрино остаётся отдельной гипотезой. |
| [05. Ранг один](../../../../01_BOOKS/BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0512a-destructive-no-go-stress-tests) | [Расчёт](../../../../04_CERTIFICATES/vp_no_go_stress_test_suite.py#L31-L45) | Обе координатные маски ранга один нарушают симметрию обмена. Проектор на прямую (1, 1) коммутирует с обменом и лежит вне этого класса. |
| [06. Квадрат оператора](../../../../01_BOOKS/BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#which-operator-has-sixteen-copies) | [Расчёт](../../../../04_CERTIFICATES/vp_archive_car_dirac_square.py#L66-L88) | Для сторон 2, 3 и 4 квадрат равен тензорному произведению лапласиана с единицей размерности 16. Изменение знака нарушает равенство. При стороне 2 ориентированный счёт удваивает простой. |
| [07. Первый возврат](../../../../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0757-a-worked-test-of-the-gravity-claim) | [Расчёт](../../../../05_EXPERIMENTS/CausalIntervals/check_price.py#L218-L237) | Сверены 4 440 односторонних плотностей. На ветви `extra` при $n=256$ у временной координаты с обеих сторон получается около −0,937501. Модуль превышает 9/128. Отказ относится к проверяемой оценке данной ветви. |
| [08. Дрейф и расширение](../../../../01_BOOKS/BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#08513-drift-and-expansion-together) | [Расчёт](../../../../04_CERTIFICATES/vp_redshift_drift_expansion_coupled.py#L95-L116) | На [шести радиальных измерениях](../../../../05_EXPERIMENTS/COUPLED_REDSHIFT_EXPANSION/D0_RDEC_01_PROTOCOL.md#frozen-inputs-and-statistic) подгонка одного масштаба для $1/(1+z)$ дала χ²=132,01316 при пяти степенях свободы. Отклонена связка с постоянным темпом. Независимый тёмный отклик не проверялся. |
| [09. Место в таблице](../../../../01_BOOKS/BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0906-replaying-the-score-table) | [Расчёт](../../../../04_CERTIFICATES/vp_ligo_discovery_negative_control.py#L31-L61) | По [шести событиям V10](../../../../05_EXPERIMENTS/GWOSC_LIGO/MERS_V10/mers_v10_population_alpha_sweep_raw.csv) у 151 точки среднее выше, чем при α=1. Ранг равен 152. Входом служат оценки из таблицы, повторной обработки сигнала здесь нет. |

```sh
python3 -B 04_CERTIFICATES/vp_verifiable_registration_metric_closure.py  # 00
python3 -B 04_CERTIFICATES/vp_detector_catalogue_freedom.py  # 01
python3 -B 04_CERTIFICATES/vp_scene_laplacian_spectrum_forced.py  # 02
python3 -B 04_CERTIFICATES/vp_master_bootstrap_and_volume_derivative.py  # 03
python3 -B 04_CERTIFICATES/vp_neutrino_delta_alpha_norm_square.py  # 04
python3 -B 04_CERTIFICATES/vp_no_go_stress_test_suite.py  # 05
python3 -B 04_CERTIFICATES/vp_archive_car_dirac_square.py  # 06
python3 -B 05_EXPERIMENTS/CausalIntervals/check_price.py  # 07
python3 -B 04_CERTIFICATES/vp_phi_step_h_desi_dr2.py --fetch --check  # данные для 08
python3 -B 04_CERTIFICATES/vp_redshift_drift_expansion_coupled.py  # 08
python3 -B 04_CERTIFICATES/vp_ligo_discovery_negative_control.py  # 09
```

**Подготовка к 08.** На пустом кеше без [шага загрузки](../../../CERTIFICATE_INVENTORY.md#как-читать-протокол)
программа остановилась с `missing pinned input`. Для повтора с пустым кешем
здесь применялся также `python3 -B 04_CERTIFICATES/vp_desi_bao_sde_real_data.py --fetch --check`.
[Загрузчик](../../../../04_CERTIFICATES/cert_runtime.py#L109-L138)
сверил оба файла. У [двух таблиц DESI](../../../../05_EXPERIMENTS/DESI/phi_step_h_desi_dr2_manifest.json)
пути и SHA-256 совпадают с [манифестом 08](../../../../05_EXPERIMENTS/COUPLED_REDSHIFT_EXPANSION/d0_rdec_01_manifest.json).
С заполненным кешем выполнена и команда из инструкции. Сравнение двух окон,
ступенчатая форма и закон с постоянным темпом имеют разные статистики.

**Полный перебор для 01.** Штатная программа проверяет примеры.
Второй наблюдатель может перебрать все таблицы на том же носителе.
Получены 16 таблиц из 65 536 и строка `1001`. Каждая независимая
от каталога таблица повторяет один блок из четырёх битов четыре раза.

```sh
python3 -B - <<'PY'
import sys
sys.path.insert(0, "04_CERTIFICATES")
from vp_detector_catalogue_freedom import CATALOGUES, is_catalogue_free, order_comparison
def test(mask):
    def answer(o, x, y):
        shift = 4 * CATALOGUES.index(o) + 2*x + y
        return (mask >> shift) & 1
    return is_catalogue_free(answer)
print(sum(map(test, range(1 << 16))))
print("".join(str(int(order_comparison(c, 0, 1))) for c in CATALOGUES))
PY
```

## Какие версии проверялись

[База второго прохода](https://github.com/gvakhrushev/d0_15/tree/06edfabc016923892e7c2985d202d6ec4dc2e62a)
содержит 15 769 файлов. Из них в области задания 1 186 документов и 570 638 строк при разбиении по LF
с учётом непустой последней строки. При первоначальной сверке было
570 770 фрагментов. Python `str.splitlines()` считает разделителями также
отдельные управляющие символы внутри формул. Для адресов GitHub нужен LF.

| Что взято из дерева Git | Файлов |
|---|---:|
| Верхний уровень [реестра](../../../) | 16 |
| Верхний уровень [исследований](../../) | 1 153 |
| Верхний уровень [экспериментов](../../../../05_EXPERIMENTS/) и вложенные README | 16 |
| [Руководство по формализации](../../../../03_FORMALIZATION/README.md) | 1 |

Список получен по именам из `git ls-tree -rz`. Разделитель NUL сохраняет
[имя на кириллице](../../закрытие_A4D_Y_теории.md). Строковый поиск по
экранированному выводу пропускает этот файл. Книги, входные страницы и журнал
проверяются дополнительно. Вложенные материалы используются по ссылкам.

Для выбора источника сопоставлены [контракт](../../../CLOSURE_CONTRACT.md),
[вопросы рецензента](../../../REVIEW_TESTS.md), [история](../../../RESEARCH_LEDGER.md),
[карта](../../D0_RESEARCH_MAP_RU.md) и [разбор замечаний](../../../audit_2026_12_29/README.md).
На исходной версии в [реестре](../../../claims.csv) 889 утверждений.
В [старых метках](../../../aliases.csv) 60 исторических названий и два явных
перехода на действующий ID. Сверены все 62 первых адреса в книгах.
У [31 предпосылки](../../../assumptions.csv) сохраняется статус `EXPLICIT`.
Все 242 пути [вспомогательных модулей](../../../formal_support.csv) отсчитываются
от `03_FORMALIZATION/`. Само наличие модуля не устанавливает применение теоремы.

## Что вошло в основную ветку

Для каждого слияния взята фактическая разность с первым родителем. Список
файлов интерфейса PR может обрываться. Для проверки подставьте полный SHA
слияния из ссылки и выполните `git diff --name-status "$merge^1" "$merge"`.

* [№514](https://github.com/gvakhrushev/d0_15/pull/514) уже перенёс редактуру
  и восстановление архива. При [слиянии №488](https://github.com/gvakhrushev/d0_15/commit/0daa85ba4a03645e8e76202ca1114accff74ab10)
  изменены 2 855 путей, все в `90_ARCHIVE/`. Исключение
  [№522](https://github.com/gvakhrushev/d0_15/pull/522) относится к указанному
  исходнику [№488](https://github.com/gvakhrushev/d0_15/commit/256d3d715bcd45230117f159df82b8ba2faa845f).
  Для других копий действует обычный порядок согласования.
* После [разделения приёмки в №517](https://github.com/gvakhrushev/d0_15/pull/517)
  из [№518](https://github.com/gvakhrushev/d0_15/pull/518) взяты в том числе
  [указатель результатов](../../README.md) и карта. Для [№519](https://github.com/gvakhrushev/d0_15/pull/519)
  и [№520](https://github.com/gvakhrushev/d0_15/pull/520) проверены итоговые
  версии серий C и Д. Перечень версий и исходных условий хранится в
  [индексе восстановления](../../../../90_ARCHIVE/d0_consolidation_2026_12_23/README.md).
  [№521](https://github.com/gvakhrushev/d0_15/pull/521) и
  [№523](https://github.com/gvakhrushev/d0_15/pull/523) сверены отдельно.
  Копировать их входы в справочник не требуется.
* В [срезе параллельной переработки](https://github.com/gvakhrushev/d0_15/tree/87a0259de250c3dfd9c0f79cb9693bbfb1651231)
  совпали путь и содержимое шести документов. Ещё 16 различались, 1 164
  прежних пути там отсутствовали. Последний коммит менял список
  вспомогательных модулей и общий импорт. Эти файлы ведёт владелец
  формализации. Для поиска пути по одной лишь этой ветке данных недостаточно.

## Совпадающие тексты

Среди 1 186 документов нет двух с одним blob. У 48 документов тот же
blob встречается вне списка. В 19 группах есть копия в `gr_assembly`,
в 29 остальных — входы в дереве исследований. Совпадение содержимого
не даёт права менять адрес воспроизведения. Все экземпляры сохранены.

## Как читать повреждённые ссылки в исходных работах

Слева закреплена строка исследования в исходном дереве. Если в строке
несколько ссылок, номер указывает на нужную слева направо. Используйте
переход в третьем столбце. Исходные исследования и их условия сохранены.
Для трёх отсутствующих файлов переход ведёт только к рукописи.

| Исходная строка | Ссылка по счёту | Куда перейти | Что изменилось |
|---|---:|---|---|
| [Давление и гессиан](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/A4D_BACKWARD_GR_BINARY_OFFNULL_SOURCE_TRANSFER_AND_LORENTZ_HESSIAN_2026_10_19.md#L6) | 4 | [Ограничение давления](../../../gr_assembly/sources/d0_book_triangle_odds_2026-10-19/owner.md#L61-L77) | Проверено совпадение с источником №380. |
| [Цена Book 03](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/A4D_BOOK03_FIRST_SOURCE_UNDERDETERMINATION_THEOREM_2026_10_21.md#L47) | 1 | [Связь с книгой](../../sources/d0_native_gr_completion_synthesis_2026-10-20/book_source/BOOK_SOURCE_BINDING.md) | Путь от файла исследования, с каталогом источников. |
| [Два первых источника](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/A4D_BOOK03_FIRST_SOURCE_UNDERDETERMINATION_THEOREM_2026_10_21.md#L248) | 1 | [Программа](../../sources/d0_book03_first_source_underdetermination_2026-10-21/check_book03_source_gap.py) | Раньше искали рядом с текстом. |
| [Вариация оператора](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/A4D_STRATEGIC_SYNTHESIS_FOUNDATIONS_TO_GR_2026_10_17.md#L2420) | 1 | [Исходный §7](https://github.com/gvakhrushev/d0_15/blob/d26199b73198e7e4e689e76174b51ad1df2797c0/02_REGISTRY/research/A4D_NATIVE_HISTORY_ACTION_BOUNDARY.md#7-book-03-feedback-component-complete-operator-variation) | В действующем файле главы 7 нет. |
| [Подготовленный срез](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/A4D_FIXED_CYCLIC_TESTS_PREPARED_BOOK_SOURCE_2026_10_22.md#L7) | 1 | [Теорема](../../A4D_MOVING_PREPARED_CUT_GOLDEN_BOOK_SOURCE_2026_10_22.md) | Результаты лежат на одном уровне. |
| [Минимум на сцене](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/A4D_LITERAL_SCENE_GLOBAL_MINIMUM_AND_SOURCE_ELIMINATION_2026_10_22.md#L12) | 1 | [Минимум](../../sources/d0_literal_scene_closure_2026-10-22/check_scene_minimum.py) | Вместо отсутствующего README даны программа, входы и результаты ниже. |
| [Подготовка записи](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/A4D_NATIVE_GOLDEN_HISTORY_PREPARATION.md#L10) | 1 | [§6.9](../../A4D_NATIVE_COMPOSED_FEEDBACK_DYNAMICS.md#69-owned-scene-histories-give-an-actual-nonpassive-return-law) | Проверены отображения на 718 историях. |
| [Компиляция программы](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/A4D_NATIVE_GOLDEN_PROGRAM_COMPILATION.md#L110) | 1 | [§6.9](../../A4D_NATIVE_COMPOSED_FEEDBACK_DYNAMICS.md#69-owned-scene-histories-give-an-actual-nonpassive-return-law) | Здесь используется то же обращение рёбер. |
| [Склейка двух слоёв](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/A4D_NATIVE_GOLDEN_PF_C2_TWO_CAR_SLAB_SCHUR_2026_10_22.md#L7) | 1 | [Исходная теорема](../../../gr_assembly/sources/d0_original_golden_moving_mean_j2_2026-10-19/theorem.md) | Лишний подъём на уровень вверх. |
| [Канонический архив](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/MEMO_A4D_JOINT_RESPONSE_DECOUPLING_MICROSTRUCTURE.md#L4997) | 1 | [§2](../../A4D_NATIVE_REALIZATION_CLOSURE.md#2-an-actual-canonical-archive-on-shell-obstruction-at-every-nontrivial-stage) | Полный заголовок вместо номера. |
| [Положительная регуляризация](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/A4D_NEXT_COMMON_MAP_CONSTRUCTION_GATE_2026_10_21.md#L1061) | 1 | [§6](../../A4D_NATIVE_GOLDEN_MINIMAL_QUERY_C2_OFFNULL_PALATINI_FISHER_CRITICAL4_2026_10_22.md#6-exact-finite-positive-bregman-regularization--the-stronger-non-asymptotic-synthesis) | В якоре два дефиса подряд. |
| [Карта построения](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/A4D_NEXT_COMMON_MAP_CONSTRUCTION_GATE_2026_10_21.md#L1154) | 1 | [§7](../../A4D_GOLDEN_SCALE_CONSTITUTIVE_NO_GO_AND_NATIVE_H2_APERTURE_2026_10_22.md#7-sharp-strengthened-theorem-no-constant-admixture-of-the-original-book-j-can-repair-native-golden-scale-homogeneity) | Нижний индекс в заголовке не входит в якорь. |
| [Невакуумный источник](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/A4D_NONVACUUM_SAME_REPRESENTATIVE_PAID_SOURCE_RESIDUAL_2026_10_20.md#L2670) | 1 | [§7](../../A4D_GOLDEN_SCALE_CONSTITUTIVE_NO_GO_AND_NATIVE_H2_APERTURE_2026_10_22.md#7-sharp-strengthened-theorem-no-constant-admixture-of-the-original-book-j-can-repair-native-golden-scale-homogeneity) | Тот же результат о постоянной примеси. |
| [Основной пример](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/D0_GR_PRIMARY_POSITIVE_CASE.md#L1191) | 1 | [§7](../../A4D_GOLDEN_SCALE_CONSTITUTIVE_NO_GO_AND_NATIVE_H2_APERTURE_2026_10_22.md#7-sharp-strengthened-theorem-no-constant-admixture-of-the-original-book-j-can-repair-native-golden-scale-homogeneity) | Тот же предел применимости. |
| [Опора указателя](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/A4D_ORIGINAL_FULL128_POINTER_SUPPORT_BOOK_COMPLETION_SELECTION_THEOREM_2026_10_22.md#L207) | 1 | [Вывод ранга](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/A4D_ORIGINAL_FULL128_POINTER_SUPPORT_BOOK_COMPLETION_SELECTION_THEOREM_2026_10_22.md#L44-L95) | Рукопись. Первоначальная программа недоступна. |
| [Квитанция об опоре](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/A4D_ORIGINAL_FULL128_POINTER_SUPPORT_BOOK_COMPLETION_SELECTION_THEOREM_2026_10_22.md#L207) | 2 | [Граница расчёта](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/A4D_ORIGINAL_FULL128_POINTER_SUPPORT_BOOK_COMPLETION_SELECTION_THEOREM_2026_10_22.md#L205-L209) | Рукопись. Локальная квитанция недоступна. |
| [Когерентные ветви](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/A4D_ORIGINAL_GOLDEN_FOUR_ARM_MIXED_COST_INFO_PALATINI_GATE_2026_10_20.md#L297) | 1 | [Построение амплитуды](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/A4D_ORIGINAL_GOLDEN_FOUR_ARM_MIXED_COST_INFO_PALATINI_GATE_2026_10_20.md#L220-L246) | Рукопись. Проверка когерентной версии недоступна. |
| [Этап вариации](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/CONTROL_A4D_NATIVE_VARIATIONAL_CHECKPOINT.md#L2061) | 1 | [§6.2](../../A4D_NATIVE_METRIC_COMPACTNESS_AND_LINK_RESONANCE.md#62-full-lorentz-orbit-obstruction-and-complete-affine-raw-intertwiners) | Адрес был рассчитан от корня. |
| [Допуск состояний](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/CONTROL_A4D_NATIVE_VARIATIONAL_CHECKPOINT.md#L2076) | 1 | [§6.3](../../A4D_NATIVE_METRIC_COMPACTNESS_AND_LINK_RESONANCE.md#63-exact-admission-boundary-without-a-flat-state-or-open-domain-premise) | Нужен соседний файл. |
| [План вывода](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/D0_CLOSURE_CRITICAL_PLAN_2026-10-07.md#L923) | 1 | [§6.2](../../A4D_NATIVE_METRIC_COMPACTNESS_AND_LINK_RESONANCE.md#62-full-lorentz-orbit-obstruction-and-complete-affine-raw-intertwiners) | Тот же адрес орбиты. |
| [План допуска](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/D0_CLOSURE_CRITICAL_PLAN_2026-10-07.md#L946) | 1 | [§6.3](../../A4D_NATIVE_METRIC_COMPACTNESS_AND_LINK_RESONANCE.md#63-exact-admission-boundary-without-a-flat-state-or-open-domain-premise) | Тот же адрес допуска. |
| [Скалярная лестница](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/D0_GR_ARCHIVE_TICK_RU.md#L26) | 3 | [Формулы в Lean](../../../../03_FORMALIZATION/D0/Evolution/PhiFractalTickDynamics.lean#L71-L83) | Полный сертификат на строках 71–83. |
| [Замена свидетеля](https://github.com/gvakhrushev/d0_15/blob/06edfabc016923892e7c2985d202d6ec4dc2e62a/02_REGISTRY/research/D0_GR_FOUR_REPORTS_RU.md#L94) | 1 | [§1](../../D0_GR_TWO_WITNESSES_RU.md#1-чего-требует-возможность-проверки) | Условие в §1, само доказательство в §2. |

У [первоначального файла №380](https://github.com/gvakhrushev/d0_15/blob/3ffff0fb76aa86132139c647c883baf240afe3a1/02_REGISTRY/research/A4D_BOOK_TRIANGLE_ODDS_960_COST_COMPATIBILITY_AND_CARTAN_HESSIAN_BOUNDARY_2026_10_19.md)
и сохранённого текста один blob `bb5731054b56ff26e7c94ad3572581f2850cfc4b`.
Все 97 строк главы 7 о вариации совпадают с [сохранённой главой](../../../gr_assembly/sources/d0_cost_info_boundary_2026-10-19/history_action_boundary.md#L374-L470).
Начиная со строки 472 в копии добавлена следующая глава.
[Теорема о замене второго свидетеля](../../D0_GR_TWO_WITNESSES_RU.md#2-теорема-о-замене-второго-свидетеля)
использует право на другую пару. Проверяемость двух результатов сама
по себе не даёт такого права.

### Повтор по восстановленным адресам

Из корня дерева с установленными NumPy, SciPy, mpmath и SymPy выполнены

```sh
d=02_REGISTRY/research/sources
python3 -B "$d/d0_book03_first_source_underdetermination_2026-10-21/check_book03_source_gap.py"
s="$d/d0_literal_scene_closure_2026-10-22"
python3 -B "$s/check_scene_descent.py"
python3 -B "$s/check_scene_minimum.py"
```

Первая команда проверила 25 условий, включая результат [вложенной проверки](../d0_variational_selection_synthesis_2026-10-21/aggregation_audit/check_native_entropy_tangent.py)
по 100 контролям на 128 исходах. Она берёт входы из [собственного каталога](../d0_variational_selection_synthesis_2026-10-21/inputs/)
и сверяет два blob до загрузки. Физический выбор источника остался открытым.

У [постановки о минимуме](https://github.com/gvakhrushev/d0_15/commit/48900e33326487a43d0d956e4905692be0fabbbc)
доступны [восстановление сцены](../d0_literal_scene_closure_2026-10-22/check_scene_descent.py),
[вывод для 718 историй](../d0_literal_scene_closure_2026-10-22/RESULT.json) и
[вывод для 359 переменных](../d0_literal_scene_closure_2026-10-22/MINIMUM_RESULT.json).
Запуск Python 3.11.15, NumPy 2.4.6, SciPy 1.17.1, mpmath 1.3.0 дал 897 и
182 проверки соответственно. Кроме чисел с плавающей точкой, все поля совпали. В первой
выдаче наибольшее отличие по модулю составило $9.31\cdot10^{-9}$ с округлением
вверх для `max_second_fd_error`, само значение $2.56\cdot10^{-8}$ при допуске
$10^{-6}$. Во второй выдаче отличия меньше $8.89\cdot10^{-16}$.

В [вычислении двух определителей](../d0_literal_scene_closure_2026-10-22/check_scene_descent.py#L93-L115)
NumPy сообщил о делении на ноль, переполнении и недопустимом значении в
`slogdet`. Причина предупреждений не установлена. Оба возвращённых знака
положительны. Для независимой сверки возьмите указанный там спектр
$1,-1/2\pm\sqrt{10}/40$ и 30 нулей. По изометрии дополнительные
направления в размерности 718 дают множители один. При $z=2^{-20}$
определитель равен

$$
(1-z)^{30}\left((1-119z/160)^2-z^2/160\right).
$$

Отклонение его логарифма от обеих выдач `slogdet` и от удвоенной суммы
логарифмов диагонали в разложении Холецкого меньше $4.90\cdot10^{-13}$.
Исходный допуск $10^{-12}$ соблюдён. Численный тест не устанавливает
применимость модели к физическому полю.

### Что не удалось восстановить

У первичных исследований [№334](https://github.com/gvakhrushev/d0_15/pull/334)
следующие четыре адреса из рукописей не найдены. Владельцу исследований и
CONTROL нужны исходная ревизия и точные файлы, если их предполагается
использовать для воспроизведения. В таблице это места 6, 15–17 по порядку.

* Для сцены не найден `d0_literal_scene_closure_2026-10-22/README.md`.
  Программы и результаты выше доступны отдельно.
* В [изменении про опору регистра](https://github.com/gvakhrushev/d0_15/commit/aa820325c479475393e2aa54427227956ee23388)
  упомянуты `d0_full128_pointer_support_selection_2026-10-22/check_original_full128_pointer_support.py`
  и `RESULT_LOCAL.json` в том же каталоге. Заявленные 52 локальные проверки
  не воспроизведены. [Другая программа](../d0_native_next_tick_three_mode_2026-10-22/check_original_next_tick_hodge.py#L120-L123)
  проверяет в том числе ранг 118272. Её вывод не заменяет исходную квитанцию.
* У [когерентной версии](https://github.com/gvakhrushev/d0_15/commit/20d976647fa52e247d15139d3f4f14351f175b70)
  не найден `d0_native_four_arm_curvature_2026-10-20/check_coherent_golden_four_arm.py`.
  [Более ранняя квитанция](../d0_native_four_arm_curvature_2026-10-20/AUTHOR_REPLAY.json)
  называет две другие программы и собственные отпечатки. Ею нельзя подтвердить
  дополнительный опыт.

Пути в этом списке отсчитываются от [каталога исходников](../). Для каждого
проверены `git log --all -- "$path"` от корня с полным путём, имена объектов
в `git rev-list --objects --all` и история GitHub по пути на main и
[последней версии №334](https://github.com/gvakhrushev/d0_15/commit/48cd60ffbfd11c680928a394749c80b2fd14a6d3).
Поиск ограничен доступными версиями. Судить по нему о неопубликованных
рабочих деревьях авторов нельзя.

## Повтор проверки ссылок

Из корня полного клона с Git и Python 3.10 или новее выполните

```sh
m=02_REGISTRY/research/sources/d0_materials_cleanup/check_materials.py
python3 -B "$m" --self-test
python3 -B "$m" --ref HEAD
python3 -B "$m" --ref HEAD --json
```

[Программа](check_materials.py) читает дерево коммита, в том числе этот
отчёт, десять книг, журнал, три общие инструкции и две страницы сборки.
Имена файлов различаются по регистру даже на нечувствительном к нему диске.
Ссылки на blob, дерево и коммит в том же репозитории проверяются строго
на названном SHA. При нехватке объектов проверка завершается ошибкой.
Загрузка по сети и выполнение команд из проверяемого текста не нужны.
Внешние URL и страницы PR или служб GitHub только подсчитываются.

`--preserve-from REV` сравнивает якоря документов задания с указанным
деревом, по умолчанию с исходной базой. Даже если на пропавший заголовок
больше никто не ссылается, проверка сообщает о потере. Для обычной проверки
исторической ссылки нужны неизменный blob рукописи, проверяемая ошибка в
исходной версии, точное место в таблице и доступный переход. Любая новая
поломка приводит к ошибке. Запуск с `--strict-history` сохраняет ненулевой
код также из-за старых адресов. У исходной базы без таблицы они видны
напрямую. Отсутствующие программы из рукописей не входят в рабочий маршрут.

Поддержаны относительные Markdown-ссылки и изображения, ссылки по метке,
адрес после переноса непосредственно за открывающей скобкой, вложенные
скобки в пути, HTML-ссылки, одноимённые заголовки и диапазоны строк.
Проверка не пытается полностью воспроизвести браузер. Вложенная HTML-разметка,
нестандартные многострочные конструкции, автоматически созданные сноски и
ссылки в формулах требуют отдельной сверки. Неизвестный тип фрагмента,
недоступная версия или неразобранный адрес с признаками пути выводятся
как ошибки. Восемь вхождений вида `G[g](x)` в четырёх рукописях сверены
со строками формул и перечислены как `NOTATION` в программе. Расширение
файла не требуется. В проверку входят также пути без расширения.

## Действующие указатели и команды

* В [указателе исследований](../../RESEARCH_INDEX.md) теперь разделены
  актуальные назначения и ноябрьские числа. Указанный там список из
  22 обязательств относится к ноябрю. [Сегодняшний маршрут](../../../RESEARCH_LEDGER.md#current-gravity-closure-map)
  имеет собственный состав и условия. Для №202, №317, №334 и №402
  проверено слияние 23 декабря. По двум SHA из указателя команда
  `git ls-tree` дала соответственно 1 532 файла и 7 761 файл. `git ls-files` из произвольного
  рабочего дерева не восстанавливает ни один из двух срезов по запросу.
  Прежний текст доступен [целиком](https://github.com/gvakhrushev/d0_15/blob/1be4675a064a68eea457f65b67e2f2c65b80f38b/02_REGISTRY/research/RESEARCH_INDEX.md).
* В [справочнике проверок](../../../CERTIFICATE_INVENTORY.md#когда-программа-ожидает-старую-редакцию-книги)
  есть пример изолированного запуска с двумя книгами. Фиксированное имя
  временного отчёта заменено новым каталогом на каждый запуск. Повторное
  использование занятого имени отклоняет [сама программа](../../../../tools/research_input_closure.py#L1465-L1495).
* [Шаблоны PDG/RG](../../../../05_EXPERIMENTS/PDG_RG_SCHEME_TEMPLATES/README.md)
  описывают выбор схемы. У [зарегистрированной проверки](../../../../04_CERTIFICATES/vp_pdg_strict_passport.py#L122-L175)
  другой вход. Обе команды из справки выполнены. Для 12 масс получена
  медиана `0.0009030952`. Программа проверяет разбиение на 262 и 55
  идентификаторов. Поиск формулы идёт уже после чтения массы.
* В [инструкции GWOSC](../../../../05_EXPERIMENTS/GWOSC/README.md)
  разделены выборка и проверка области формулы. При отсутствующей таблице
  на полном каталоге получены `SKIP` и код 0. На проверенном входе
  выборка из 315 прошла, полный каталог дал код 1 и три выхода за
  область среди 324 строк. [Проверка чувствительности](../../../../05_EXPERIMENTS/GWOSC/sensitivity/README.md)
  и её 13 тестов прошли.
* В [инструкции SPARC](../../../../05_EXPERIMENTS/SPARC/README.md) теперь
  различимы пример с двумя матрицами и воспроизведение отрицательного
  результата по галактикам. Без таблицы `--check` дал код 1 даже после
  успешного примера. С данными ни один из двух критериев не выполнен,
  что совпадает с опубликованным результатом.
* Для GWOSC и SPARC использованы уже имевшиеся таблицы после сверки
  SHA-256 с манифестами. Выводы с `--fetch --check` и `--check` при
  заполненном кеше совпали побайтно. Доступность серверов загрузки этим
  запуском не проверялась. [Декабрьская инвентаризация](../../../audit_2026_12_29/inputs/experiment-files.csv)
  хранит ссылки на свои версии текстов. Файлы наблюдений, их манифесты,
  протоколы, программы и исходные отчёты сохранены.

## Зависимости совпадающих текстов

В 48 группах оказалось 108 путей. Каждый совпал по пути и blob с
[первой](../../model_handoff_gr_2026-10-22/07_FULL_REPOSITORY_PATH_SHA_INDEX_1.tsv)
или [второй](../../model_handoff_gr_2026-10-22/07_FULL_REPOSITORY_PATH_SHA_INDEX_2.tsv)
частью индекса и с [самим деревом](https://github.com/gvakhrushev/d0_15/tree/7bfd569c151470d2a17e8a2b6d2707ec708d7803).
Сверено также первое появление каждой пары по первому родителю. Дата
интеграции может отличаться от даты авторского результата.

Для списка по каждому адресу выполните из корня полного клона

```sh
m=02_REGISTRY/research/sources/d0_materials_cleanup/check_materials.py
D=$(mktemp -d "${TMPDIR:-/tmp}/d0-copies.XXXXXXXX")
python3 -B "$m" --ref HEAD --copies > "$D/copies.json"
python3 -B tools/research_input_closure.py --ref HEAD --report "$D/inputs.json"
printf '%s\n' "$D"
```

В `copies` сгруппированы пути, SHA-256, Git blob, упоминания отпечатка
и `first_parent_version`. Для каждого пути приведены входящие ссылки с
номерами строк, буквальные вхождения полного пути и упоминания имени
в каталоге владельца. Эти три множества могут пересекаться. Владелец
математического текста сохраняет условия и отрицательные результаты.
Владелец копии отвечает за вход своей программы. Восстановить без
изменения рабочего дерева можно командой `git show "$first_parent_version:$path"`
и проверить `git rev-parse "$first_parent_version:$path"` по полю `blob`.
Для копии без истории первого родителя программа вернёт `null`.

Во втором файле сравните `selection.selected[].inputs[].path` с путями
из первого. На исходной базе из 464 исследовательских программ 38 имеют
распознанные входы из этого списка. Это 52 различных пути в 29 группах.
Для 266 программ сохранились неопределённые зависимости. По отсутствию
связи удалять нельзя. [Разбор выражений Python](../../../../tools/research_input_closure.py#L227-L342)
и [выбор запусков в CI](../../../../.github/workflows/guards.yml#L320-L345)
сохраняют такие случаи для последующей проверки. [Генератор Lean](../../../../tools/generate_lean_views.py#L60-L77)
строит импорты из полей реестра. [Проверка объявлений](../../../../03_FORMALIZATION/tools/CheckClaimReferences.lean)
использует собранные модули. Буквальное название документа в комментарии
Lean не заменяет зависимость импорта.

В исходной области 51 путь в 46 группах имел входящие относительные
ссылки с других страниц. Две оставшиеся группы показывают, зачем
нужно проверять построение имён.

1. В [проверке связи с Book 03](../d0_native_gr_completion_synthesis_2026-10-20/book_source/check_book_source_binding.py#L104-L116)
   путь начинается с `02_REGISTRY/`. Однако [обёртка](../../certificates/a4d_native_gr_completion_synthesis_check.py#L125-L135)
   передаёт `--root` внутри `inputs/`. Для `506618ec23b71903dd8ba378fe4014f675683dac`
   нужны и [авторский текст](../../A4D_NATIVE_FULL128_PORT_SCORE_SUFFICIENCY_AND_CODE_SOURCE_RECOVERY_2026_10_19.md),
   и [его копия](../d0_native_gr_completion_synthesis_2026-10-20/inputs/02_REGISTRY/research/A4D_NATIVE_FULL128_PORT_SCORE_SUFFICIENCY_AND_CODE_SOURCE_RECOVERY_2026_10_19.md).
   Вызов `verify_inputs()` обёртки прошёл.
2. [Список закреплённых входов](../d0_native_complete_cq_source_2026-10-22/SOURCE_PINS.json#L110-L117)
   указывает [копию](../d0_native_complete_cq_source_2026-10-22/published_inputs/A4D_BOOK03_STAGE_CLOCK_INTERNAL_CUT_NECESSITY_2026_10_22.md)
   и [происхождение](../../A4D_BOOK03_STAGE_CLOCK_INTERNAL_CUT_NECESSITY_2026_10_22.md)
   blob `7ed483d072d88efaca1b768a12ecf0704070ce66`. [Загрузчик](../../certificates/a4d_native_complete_source_reduction_check.py#L74-L91)
   читает именно `path` и требует совпадения всего набора. При прямой
   проверке входов получен ожидаемый отказ на новой книге 03. В
   изолированном запуске с книгами 03 и 06 из `2270d3eb` прошли все
   173 проверки, с сохранением их исходной области действия.

Ни для одной пары не обоснована замена двух адресов одним. Удаления
и перемещения самостоятельных файлов не предлагаются.
