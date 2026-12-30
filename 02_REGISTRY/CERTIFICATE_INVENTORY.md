# Как найти проверку результата

Список собирается по полю `python_cert` в [реестре утверждений](claims.csv).
Из корня репозитория можно получить его целиком или открыть одну запись
вместе с формулировкой, местом в книге и объявлениями Lean.

```sh
python3 -B tools/run_registered_certs.py --list
python3 -B tools/research_find.py --claim vp_archive_car_relations.py
python3 -B tools/research_find.py --claim D0-ARCHIVE-CAR-RELATIONS-001
```

Команда `--list` печатает CSV в стандартный вывод, не запуская программы.
Для каждого файла из [04_CERTIFICATES](../04_CERTIFICATES) она показывает
отдельную строку на каждую прямую связь с ID. `release_status` относится
к утверждению. Для файла без прямой связи последние два поля пусты.
Так видны и общие библиотеки, и отдельные проверки из книг.

## Что именно воспроизводится

| Вопрос | Проверяемый пример |
|---|---|
| Что покрывает Python, а что Lean? | [Сравнение CAR](research/sources/d0_archive_car_comparison_2026_11_27/check.py) и [Lean](research/sources/d0_archive_car_comparison_2026_11_27/Compare.lean) используют одну кодировку 16 состояний. В [задаче о метрике](../04_CERTIFICATES/vp_archive_tensor_seam_metric_measure.py) Python считает кратности на решётках со стороной 2, 3 и 4. Lean вычисляет поперечную разность на любом уровне. |
| Как найти косвенный вызов? | [Обратная связь](../04_CERTIFICATES/vp_closed_vacuum_feedback_full_wave.py) и [квазикристалл](../04_CERTIFICATES/vp_quasicrystal_phenomenology_operator_origin.py) вызывают группы программ. Для конкретной функции нужно проследить вызов в коде. |
| Что делать со старым именем? | [Старая команда для тора](../04_CERTIFICATES/vp_toral_time_markov_conjugacy.py) выполняет проверку префикса и сравнение матриц. [Книга 01](../01_BOOKS/BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md) разделяет топологическое сопряжение и кодирование. |
| Что означает проверка статуса? | [Проверка границ вывода](../04_CERTIFICATES/vp_external_research_status_guard.py) сверяет статусы и имена теорем. Область самих утверждений проверяют по [типам в Lean](LEAN_REFERENCE_AUDIT.md) и доказательствам. |
| Где смотреть сравнение с наблюдениями? | [Книга 08, §08.48](../01_BOOKS/BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0848-desi-baryon-acoustic-oscillations) и [воспроизведение DR2](../05_EXPERIMENTS/DESI/desi_bao_sde_real_data_summary.md) используют вектор из 13 измерений и ковариацию. [Старый v11.33](../04_CERTIFICATES/vp_v1133_bao_sde_reproducible_passport.py) требует отдельный `BAO_DESI_DR2_DATA_MANIFEST.csv`. В этом дереве его нет. |

## Как читать протокол

[Общий запуск](../README.md#reproduce-a-result) выполняет каждый прямо
указанный файл один раз. Результаты и последние строки вывода попадают
в локальный `.build/cert_results.csv`. [Проверка тождества Бартольди](../04_CERTIFICATES/vp_scene_bartholdi_typed.py)
входит в этот запуск. Она сверяет полные определители и коэффициенты на
типах рёбер. [Общая формула](../03_FORMALIZATION/D0/Integration/V15/Feshbach.lean)
доказана в Lean для произвольного веса возврата.

В чистой копии перед полным прогоном загрузите две [таблицы DESI DR2](../05_EXPERIMENTS/DESI/phi_step_h_desi_dr2_manifest.json). Они обязательны для [совместной проверки дрейфа и расширения](../05_EXPERIMENTS/COUPLED_REDSHIFT_EXPANSION/d0_rdec_01_manifest.json). Первая команда проверяет обе суммы SHA-256 и воспроизводит сохранённый результат. При повторном запуске она читает проверенные файлы из локального кэша. Эти же команды выполняет CI.

```sh
python3 -B 04_CERTIFICATES/vp_phi_step_h_desi_dr2.py --fetch --check
python3 -B tools/run_registered_certs.py --workers 6 --timeout 90
```

[Программа запуска](../tools/run_registered_certs.py)
различает следующие исходы.

- `PASS` означает нормальное завершение без сообщения о пропуске. Внутри
  может проверяться контрпример, ограничение формулировки или часть задачи.
- `SKIP` означает пропуск хотя бы одного этапа. Проверьте входные данные
  и вывод. Результат предыдущего этапа сохраняет свою область действия.
- `OPEN` требует кода 2, явного сообщения `RESULT: HONEST-OPEN rc=2`
  и статуса `PROOF-TARGET` у всех связанных утверждений.
- `FAIL` и `TIMEOUT` требуют разбора причины. Пропуск в начале вывода
  не скрывает последующий сбой.

Для применения результата в выводе ОТО нужно дополнительно установить
совпадение физических данных и условий [аргумента на одном исполнении](research/D0_GR_CLOSURE_CONTRACT_RU.md#7-одно-исполнение-от-первого-различия-до-уравнений).

## Какие проверки затрагивает правка

Из корня репозитория укажите коммит и базу сравнения. Для отчёта нужен новый путь.

```sh
D=$(mktemp -d "${TMPDIR:-/tmp}/d0-inputs.XXXXXXXX")
python3 -B tools/research_input_closure.py --ref HEAD --base origin/main --report "$D/paths.json"
printf '%s\n' "$D/paths.json"
python3 -B tools/gr_assembly.py impact --base origin/main
```

В новом каталоге остаётся список зависимых расчётов. При неясной зависимости расчёт
остаётся в списке. `match` означает совпадение с текущей версией,
`historical-match` относится к закреплённой копии. В этом случае
`read_revision`, `read_path` и `read_sha256` указывают её происхождение,
а `actual_sha256` и `maintained_status` описывают текущий файл.
У `unpinned` нет установленной контрольной суммы. `provenance_ok=true`
показывает, что для найденных путей и сумм проверка не выявила расхождений.
Команда `impact` выводит список применений, требующих пересмотра.
Сами расчёты при этом не запускаются.

## Сверка с исходной версией

Для воспроизведения исследовательских расчётов нужны коммиты и их история.
Из корня репозитория на рабочей ветке можно проверить изменения относительно
`origin/main`. Для другой базы укажите её хеш. Ключ `--all` вместо `--base origin/main`
выбирает все исследовательские проверки.

```sh
python3 -B tools/run_research_certs.py --ref HEAD --base origin/main --workers 2
```

Команда берёт файлы из указанного коммита во временный каталог. Несохранённые
в Git правки в расчёт не попадают. Отчёты могут закреплять SHA-256 исходного текста
или его Git-объект. Для [явно перечисленных проверок](../tools/receipt_inputs.py)
воспроизводится версия такого входа из [истории](https://github.com/gvakhrushev/d0_15/tree/be88bf4e895fbc15e12269d47662cc7f318efdf3).
Программа сверяет с этой версией код проверки, отчёт и закреплённую сумму.
В журнале `historical-receipt-inputs.json` остаются обе суммы и путь к отчёту.
При расхождении проверка останавливается.

Например, проверка хвоста Джонса читает закреплённые входы сразу двух
отчётов об активации и переносе записи. Успех воспроизведения относится к указанной паре
версий. Применимость к текущим определениям проверяется отдельно
[сборкой Lean](../03_FORMALIZATION/README.md#check-a-research-proof).

### Когда программа ожидает старую редакцию книги

[Проверка трёх результатов](research/certificates/a4d_native_complete_source_reduction_check.py#L74-L91)
сначала сверяет все входы. При её прямом запуске с новыми книгами
возникает `Frozen SHA256 changed` уже для книги 03. Для этой программы
[связаны сразу две книги](research/sources/d0_pilot_historical_inputs_2026-11-29/MANIFEST.json#L321-L340)
в редакции [2270d3eb](https://github.com/gvakhrushev/d0_15/commit/2270d3eb238e0c078c7696548ee3968106adf272).
Сохраните книги и контрольные суммы в рабочем дереве. В отдельной копии
[исполнитель](../tools/run_research_certs.py#L200-L248) сам подключает
[прежние входы](../tools/pilot_historical_inputs.py).

Для проверки именно этого случая выполните из корня чистой копии с Python
3.11, NumPy и SciPy. Нужны Git и место для одного временного рабочего дерева.

```sh
python3 -B - <<'PY'
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, "tools")
from run_research_certs import run_certificate

root = Path.cwd()
sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
name = "02_REGISTRY/research/certificates/a4d_native_complete_source_reduction_check.py"
logs = Path(tempfile.mkdtemp(prefix="d0-pilot-"))
out = run_certificate(root, sha, name, logs)
print(out["status"], out["logs"])
if out["status"] != "PASS":
    raise SystemExit(1)
PY
```

В указанном каталоге проверьте `historical-pilot-inputs.json`. У книг 03
и 06 есть версия источника, её отпечаток и отпечаток действующего файла.
В `stdout.log` ожидаются 100, 23 и 50 проверок. Это воспроизведение
расчёта в прежних условиях. Физический выбор цены остаётся открытым.
Точечный пример не заменяет проверку всех зависимых расчётов перед
приёмкой их изменений.

## История проверки

[Сверка десяти расчётов](ARCHIVE_CERTIFICATE_REVIEW.md) ·
[Разбор 19 файлов в ноябре](CERTIFICATE_CONSUMER_AUDIT_2026_11_28.md) ·
[Прежняя опись целиком](../90_ARCHIVE/d0_registry_2026_12_21/CERTIFICATE_INVENTORY.txt) ·
[Её исходная редакция с активными ссылками](https://github.com/gvakhrushev/d0_15/blob/be88bf4e895fbc15e12269d47662cc7f318efdf3/02_REGISTRY/CERTIFICATE_INVENTORY.md)
