# Декабрьские материалы по PF, C³ и обратной связи

В [манифесте](manifest.json) перечислены 15 файлов из [ветки на a5ae5c3a](https://github.com/gvakhrushev/d0_15/commit/a5ae5c3a0b591585084e006c7d20ab9cd04440c3) и две локальные версии второго шага при той же вершине. Их сравнили с [main на 8185c171](https://github.com/gvakhrushev/d0_15/commit/8185c171dbf6130d2b47601918ef1dcb3806e11e). Отдельный `check_family_kappa.py` совпал с [check_interval42.py](../../02_REGISTRY/research/sources/d0_full42_interval_banach_2026-10-22/check_interval42.py) вплоть до байта. Для него сохранена ссылка в `identical`.

Это материалы для восстановления истории. Они не входят в действующие проверки. **GR_closed=false.**

## Причины, по которым результаты не приняты

- В [проверке семейства PF](snapshots/02_REGISTRY/research/sources/d0_full42_interval_banach_2026-10-22/check_family_t.py.txt#L95-L105) смещён центр вычисления, но для границы Коши остался старый центр. В [отчёте](snapshots/02_REGISTRY/research/sources/d0_full42_interval_banach_2026-10-22/check_family_t.py.txt#L189-L212) интервал PF задан как [1, 1]. В исходной статической CQ отсутствует [добавка за неравную длину слов 0 и 10](../../02_REGISTRY/research/sources/d0_original_unpadded42_2026-10-22/certified_unpadded.py#L24-L32). Из трёх проб нельзя заключить, что найдены три новых решения с этой оплатой.
- [Расчёт C³](snapshots/02_REGISTRY/research/sources/d0_full42_interval_banach_2026-10-22/check_uniform_c3_collar.py.txt#L49-L77) не устанавливает физическое отождествление с действием из книги 03. [Оценка Коши](../../02_REGISTRY/research/A4D_EXACT_FULL42_OPEN_PF_COLLAR_BRANCH_AND_CONTINUOUS_BOOK_RESIDUAL_2026_10_22.md#L25-L35) действует на половинном радиусе. Для шага сетки нужны оба слагаемых [формулы (8)](../../02_REGISTRY/research/A4D_FULL42_GOLDEN_CODE_GRID_C2_SOURCE_IDENTIFIABILITY_GATE_2026_10_22.md#L92-L100).
- В [прототипе с обратной связью](snapshots/02_REGISTRY/research/sources/d0_gate_s5_feedback_measurement_2026-12-07/check_gate_s5_feedback_measurement.py.txt#L89-L119) контроль умножается на ноль, а оператор U меняется с направлением. В [локальном втором шаге](snapshots/02_REGISTRY/research/sources/d0_gate_s5_feedback_measurement_2026-12-07/check_gate_s5_step2_moving_adjoint.py.txt#L115-L117) при нулевой моде возникает деление на ноль. Программа [безусловно присваивает PASS](snapshots/02_REGISTRY/research/sources/d0_gate_s5_feedback_measurement_2026-12-07/check_gate_s5_step2_moving_adjoint.py.txt#L176-L184), хотя [вывод](snapshots/02_REGISTRY/research/sources/d0_gate_s5_feedback_measurement_2026-12-07/RESULT_gate_s5_step2_moving_adjoint.json.txt) содержит `NaN` и отрицательный результат проверки `control_g0_reproduces_prototype`.

## Проверка и восстановление

Имена `stored` отсчитываются от этой папки. Для программ, черновиков и нестандартного JSON добавлено расширение `.txt`. Содержимое сохранено без изменений. Из этой папки можно проверить копии без запуска архивных программ.

```sh
python3 -B - <<'PY'
import hashlib, json
from pathlib import Path
for row in json.loads(Path("manifest.json").read_text())["files"]:
    data = Path(row["stored"]).read_bytes()
    if len(data) != row["bytes"] or hashlib.sha256(data).hexdigest() != row["sha256"]:
        raise SystemExit(row["stored"])
PY
```

Для восстановления используйте отдельную пустую папку. В ней создайте пути из `original`, скопируйте туда данные из `stored` с правами из `mode`. Для относительных импортов нужны зависимости из исходного дерева. Два файла `local_at_branch_head` отсутствуют в исходном коммите.
