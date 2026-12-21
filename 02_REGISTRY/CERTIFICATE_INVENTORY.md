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
| Что покрывает Python, а что Lean? | [Сравнение CAR](research/sources/d0_archive_car_comparison_2026_11_27/check.py) и [Lean](research/sources/d0_archive_car_comparison_2026_11_27/Compare.lean) используют одну кодировку 16 состояний. В [задаче о метрике](../04_CERTIFICATES/vp_archive_tensor_seam_metric_measure.py) Python перебирает 81 точку, а утверждение Lean о компоненте относится к произвольной точке. |
| Как найти косвенный вызов? | [Обратная связь](../04_CERTIFICATES/vp_closed_vacuum_feedback_full_wave.py) и [квазикристалл](../04_CERTIFICATES/vp_quasicrystal_phenomenology_operator_origin.py) вызывают группы программ. Для конкретной функции нужно проследить вызов в коде. |
| Что делать со старым именем? | [Старая команда для тора](../04_CERTIFICATES/vp_toral_time_markov_conjugacy.py) выполняет проверку префикса и сравнение матриц. [Книга 01](../01_BOOKS/BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md) разделяет топологическое сопряжение и кодирование. |
| Что означает проверка статуса? | [Проверка границ вывода](../04_CERTIFICATES/vp_external_research_status_guard.py) сверяет статусы и имена теорем. Область самих утверждений проверяют по [типам в Lean](LEAN_REFERENCE_AUDIT.md) и доказательствам. |
| Где смотреть сравнение с наблюдениями? | [Книга 08, §08.48](../01_BOOKS/BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0848-desi-baryon-acoustic-oscillations) и [воспроизведение DR2](../05_EXPERIMENTS/DESI/desi_bao_sde_real_data_summary.md) используют вектор из 13 измерений и ковариацию. [Старый v11.33](../04_CERTIFICATES/vp_v1133_bao_sde_reproducible_passport.py) требует отдельный `BAO_DESI_DR2_DATA_MANIFEST.csv`. В этом дереве его нет. |

## Как читать протокол

[Общий запуск](../README.md#reproduce-a-result) выполняет каждый прямо
указанный файл один раз. Результаты и последние строки вывода попадают
в локальный `.build/cert_results.csv`. Для длинного расчёта Bartholdi
используется отдельная команда. [Программа запуска](../tools/run_registered_certs.py)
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

## История проверки

[Сверка десяти расчётов](ARCHIVE_CERTIFICATE_REVIEW.md) ·
[Разбор 19 файлов в ноябре](CERTIFICATE_CONSUMER_AUDIT_2026_11_28.md) ·
[Прежняя опись целиком](../90_ARCHIVE/d0_registry_2026_12_21/CERTIFICATE_INVENTORY.txt) ·
[Её исходная редакция с активными ссылками](https://github.com/gvakhrushev/d0_15/blob/be88bf4e895fbc15e12269d47662cc7f318efdf3/02_REGISTRY/CERTIFICATE_INVENTORY.md)
