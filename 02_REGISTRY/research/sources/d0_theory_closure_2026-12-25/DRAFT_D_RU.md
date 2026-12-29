# Проверки измерений и источника

> **Исследовательский черновик.** Научной приёмки нет. `GR_closed=false`.

Серия Д содержит 961 исходных файлов. Все они побайтно совпадают с
[опубликованным снимком](https://github.com/gvakhrushev/d0_15/tree/c960eb28be4f761e6c70a8186432046906b8c3ba/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25).
В каждом опыте остаются его собственные предпосылки, единицы и ограничения.
Включение файлов в `main` не меняет доказательство №334 и решения о его применимости.

[Основной обзор](README.md) задаёт исходный вопрос. В этой серии важно
различать допустимые воздействия, сохраняемые ответы, полную производную цены
и её перенос на общую семью.

* [Д3](work/D3/RESULT_RU.md) сопоставляет ответы со строками теоремы. [Проба слияния](work/D3/INTEGRATION_RU.md) относится к прежним головам веток.
* [Д4](work/D4/RESULT_RU.md) изучает предел со временем и точность сравнений.
* [Д8](work/D8/RESULT_RU.md) проверяет четыре показания. Рядом находятся [перенос поляризаций](work/D8/transport/RESULT_RU.md) и [ограничение на вывод из двух проходов](work/D8/M1/M1_LEDGER_RU.md).
* [Д9](work/D9/RESULT_RU.md) исследует происхождение местных границ.
* [Д10–Д23](work/D10-D23/RESULT_RU.md) проверяют, при каких условиях доступные ответы определяют полный отклик.

## Как повторить

Из этого каталога в полной копии репозитория

```sh
python3 -B work/D8/run.py | diff -u work/D8/OUTPUT.txt -
python3 -B work/D8/transport/replay.py | diff -u work/D8/transport/OUTPUT.txt -
python3 -B work/D9/run.py | diff -u work/D9/OUTPUT.txt -
python3 -B work/D10-D23/replay.py
```

В проверках с `git show` требуются исходные коммиты. Сравнивайте каждый
расчёт с его собственным выводом, включая отрицательные контроли.

## Исходные версии

* №507 [`a8c8f1c89`](https://github.com/gvakhrushev/d0_15/commit/a8c8f1c8919c4c789d75951cf5ec6b5aa01c1e83)
* №508 [`ab7e5052e`](https://github.com/gvakhrushev/d0_15/commit/ab7e5052ef161f774d9d4a2e9ef42b5c0290ed6a)
* №509 [`5c54bcfab`](https://github.com/gvakhrushev/d0_15/commit/5c54bcfab4dbe76381c8cc1a968d8cc527326a24)
* №510 [`4ebf90d84`](https://github.com/gvakhrushev/d0_15/commit/4ebf90d8457fdd2c4d6dbf5e37f4df66ffac41ee)
* №511 [`6a294df57`](https://github.com/gvakhrushev/d0_15/commit/6a294df57ed183d95357215e25e2e16e9e41c256)
* №512 [`3b22c3796`](https://github.com/gvakhrushev/d0_15/commit/3b22c3796339322e82768360888ac410ab1faa9a)
* №513 [`4593f2543`](https://github.com/gvakhrushev/d0_15/commit/4593f254351d19d0f3bde068f600f009cc6d794d)
