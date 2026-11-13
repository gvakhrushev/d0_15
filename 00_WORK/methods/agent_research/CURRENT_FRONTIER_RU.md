# Текущий фронтир D0 для автономной команды

Дата документального аудита: **13 ноября 2026**. Это карта опубликованных утверждений и их потребителей, а не повторная научная проверка доказательств. Lean-сборки, вычислительные сертификаты и независимая физическая приёмка в этом аудите не выполнялись. `GR_closed=false`.

## 1. Зафиксированные входы

Живые remote refs проверены через `git ls-remote`:

| Роль | Commit | Дата последнего commit |
|---|---|---|
| `main` | `8b94198c8dfbdf5983ad0b350b058fb30bb68a54` | 23 октября 2026 |
| Научный #334: `exp/a4d-joint-response-continuation-2026-10-16` | `dc411daf01f697ec85dd22f28bfe124171796645` | 6 ноября 2026 |
| Архитектура/#402: `wrk/d0-proof-architecture-formalization` | `e9a3a87dd0ce46e74e4a41fcfad26e98e7e0fe39` | 6 ноября 2026 |

Результаты веток #334/#402 не считаются принятыми в `main` по факту публикации. Пилот закрепляет конкретные срезы и сохраняет научного владельца каждого входа. Перед исполнением проверить drift refs и пересечения с действующими работами.

Исходный локальный checkout имел несогласованное `core.worktree` и массовые удаления в `git status`; чтение выполнялось через объекты его `.git`. Baseline пакета изолирован. Исправление исходного checkout не входило в работу.

## 2. Сохраняемая цель

Общая архитектура уже шире ОТО: D0 задаёт операционное ядро проверяемости — различения, сохраняемые записи, независимое сравнение и будущие наблюдаемые различия. Над ним строятся верные интерпретации физических теорий. ОТО — первая полная физическая специализация. См. [архитектурную цель][architecture].

Положительный GR-результат требует одной непустой допустимой семьи **полных оплаченных историй**, чьи полная цена и все независимые уравнения дают Einstein + объявленную материю и обратное восстановление каждого решения заявленного класса. Уравнение Эйнштейна нельзя включить в допуск исполнения. См. [контракт A–D][contract].

## 3. Поправка 6 ноября: физическая C остаётся открытой

В [§7fu][fu] владелец #334 **отозвал прежнее заявление о закрытии физического пункта C**. Сохранена математическая композиция выбранного operator-statistical источника: положительный gain, полный контроль источника до/после right lift, soundness и recovery для каждого вычислимого effectively C3-regular Einstein–two-CAR решения в заявленной регулярной карте.

Выбранная graph partition ещё не отождествлена с исходной историей, физически оценённой через Cost−Info. Не доказан и достаточный полный нормированный остаток между их источниками. Это обязательство внутри действующего контракта; оно не требует единственного микроскопического тарифа или вывода всех Book-законов из голого verification kernel.

Последний [§7fz][fz] даёт испытания на том же оплаченном дереве: короткие квитанции RI1–RI4, полный квантовый регистр и тот же Hodge clock, контроль общего нормализатора и ориентированного источника. Физическая оценка истории, общие начальные платежи и допуск расширенной first-repeat задачи/среза остаются открытыми.

## 4. Семь конкретных приложений и обязательств

### F1. Физический Cost−Info → источник действительного исполнения

Применить исходную оценку к фактическому H.1 word, включая `CX(event,r)` и последующий `E_k` writer. Требуется реальный Cost/Info этого графа либо доказанная эквивалентность полного источника. Существующий [CD13][cd13] принимает:

```text
R_phys = D S_phys − [c_B D B + c_P D P_code],
c_B,c_P ≥ 0,
actual common right lift,
||rightlift|| · ||R_phys|| / Gamma → 0.
```

Коэффициенты имеют действительное физическое происхождение; если они меняются, сохраняются `B Dc_B + P_code Dc_P`. Равенство числа primitive stages не устанавливает полный тариф или source neutrality остальных строк.

### F2. Полный квантовый Info → статистика описания

[§7fv][fv] даёт полный code/CQ transport с retained quantum bank, но не доказывает, что vertex Info равен Shannon-энтропии меток либо длине описания. Нужен фактический decoder/cost intertwiner FV7 или приложение полного current transport. Квантовые условные состояния нельзя заменить одной энтропией классического распределения.

### F3. Work/clock/termination и абсолютное начало

Нормированные вероятности не определяют абсолютный нормализатор и его производную. RI-контрасты восстанавливают word/pair charges при своих гипотезах, но сохраняют общий initial/terminal anchor. Вычислить его на реальном исполнении либо доказать source neutrality. Оплата encode/disclosure/decode и новых стадий clock сохраняется. Источники: [§7fw][fw], [RI1–RI3][ri].

### F4. Допуск first-repeat задачи и среза

Исходный H.1 admission сохраняет свою область. First-repeat вводит собственные controller, cut, stopping rule и оплаченные сравнения. Их допустимость не следует из исполнимости алгоритма. Book00 определяет agreement effect на зарегистрированных supports, но сам по себе не выбирает H.1 записи, обязательную остановку или all-pairs scan. См. [AD1 и admission boundary][ad1].

### F5. Все независимые уравнения на одной карте

[LC9][lc9] связывает настоящий forward marked bank с исходным геометрическим источником и даёт общий right lift. Backward, reference, clock и inner occurrence координаты сохраняют независимые строки и constraint reactions. Forward preparation нельзя объявить nuisance-переменной и минимизацией удалить физическое поле. Новый физический transport обязан сохранить эту структуру; см. также [§7fu][fu].

### F6. Общий бюджет ошибок после gain и right lift

Каждый остаток оценивается в исходной dual norm, делится на настоящий gain и переносится действительным right lift. Количество сравнений, глубина, точность, clock и refinement выбираются совместно. Нулевая independence statistic и нулевая первая производная в центре не доказывают независимость source variations; нужны действительные альтернативы или факторизация семьи. Источники: [контракт B][contract], [AD1][ad1].

### F7. Типизированное применение существующих теорем

#402 формализует применения с видимыми недостающими предпосылками. `TheoryTransfer.Interpretation.verifiedRun_image`, `transfer_theorem`, `transfer_from_premises` уже дают общий транспорт; `no_coverage_of_extra_distinction` запрещает стирать дополнительные native future tests. `ProspectiveExecution.optimal` остаётся явной предпосылкой. Повторное доказательство Bellman не выводит физическую оптимальность. Источники: [TheoryTransfer][transfer], [ProspectiveExecution][prospective].

## 5. Первый пилот: интегратор и три помощника

**Интегратор** закрепляет одну версию H.1 и отдельно альтернативный first-repeat carrier. Общий интерфейс: `history → physical price → full covector → gain/right-lift → consumer`. Он сверяет типы и использует пригодные результаты по мере поступления. Автор результата не является единственным проверяющим его научное принятие.

| Помощник | Владелец и вход | Ограниченный выход и решающая проверка |
|---|---|---|
| 1. Physical valuation application | #334; CD10–CD13, §7fu, Book03 | Явный физический operand для одного `CX(event,r) → E_k` и все его source rows либо точное доказательство недостающего входа. Минимальный тест: CD12/CD13 на frozen word, без нового Info/тарифа. |
| 2. Independent accounting challenge | #334; §7fw–§7fz и тот же frozen word | Независимый ledger initial/comparator/clock/terminal charges; RI1–RI4, AD1 и hostile controls для скрытого anchor, потерянной quantum memory и source rows. Проверяет выход 1; отдельно фиксирует дополнительные first-repeat premises. |
| 3. Typed composition adapter | #402; frozen conditional theorem и действительные API | Проверяемая сигнатура с полной physical price-binding предпосылкой, actual gain/right lift и нормами; отрицательные проверки неверного carrier/source/future map и переноса цели в premise. |

Это bounded subtasks существующих владельцев. Таблица не запускает исследования, не создаёт новую scientific registry и не меняет lifecycle. Исходники и write paths каждого helper разделяются. Изменение общей сигнатуры проходит через интегратора.

## 6. Что уже исключено и не должно повторяться

- Новая метрика или finite curvature coefficient без снятия названной предпосылки F1–F7.
- Подмена полного источника scalar mean, marginal entropy или Fisher только первых производных.
- `same final U ⇒ same fully paid history`; равный endpoint не сохраняет автоматически clock/work.
- Перенос sharp entropy cone на исходный noisy H.1 без доказанного transport.
- Подавление текущей цены порядка числа повторений одним увеличением повторений.
- Признание minimum/root выбранного математического функционала физическим выбором Cost−Info.
- Превращение scoped no-go в общий запрет D0→GR или в положительное завершение цели.

## 7. Открытая исследовательская формулировка

> На зафиксированных исходных операциях D0 установить, какие непустые законы продолжения и классы физического отклика следуют из сохраняемых различений, независимого сравнения и полной оценки реальных историй. Для каждого результата дать точные предпосылки, допустимые вариации, сохраняемые наблюдения и границу уникальности; затем сопоставить полученный класс с существующим Einstein–matter интерфейсом.

Эта цель согласуется с [архитектурным ядром][architecture] и допускает иной источник, эквивалентность класса или содержательный counterexample. Её успех оценивается отдельно от исходной GR-цели; сопоставление с A–D остаётся самостоятельной проверкой. Нельзя предписывать Einstein как скрытый критерий admissibility открытой ветви.

## Источники на неизменяемых срезах

[architecture]: https://github.com/gvakhrushev/d0_15/blob/dc411daf01f697ec85dd22f28bfe124171796645/02_REGISTRY/research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#L379-L461
[contract]: https://github.com/gvakhrushev/d0_15/blob/dc411daf01f697ec85dd22f28bfe124171796645/02_REGISTRY/research/A4D_SCOPED_NATIVE_KAPPA_CONTRACT_2026_11_03.md#L9-L77
[fu]: https://github.com/gvakhrushev/d0_15/blob/dc411daf01f697ec85dd22f28bfe124171796645/02_REGISTRY/research/A4D_NONVACUUM_SAME_REPRESENTATIVE_PAID_SOURCE_RESIDUAL_2026_10_20.md#L156244-L156381
[fz]: https://github.com/gvakhrushev/d0_15/blob/dc411daf01f697ec85dd22f28bfe124171796645/02_REGISTRY/research/A4D_NONVACUUM_SAME_REPRESENTATIVE_PAID_SOURCE_RESIDUAL_2026_10_20.md#L159914-L160720
[cd13]: https://github.com/gvakhrushev/d0_15/blob/dc411daf01f697ec85dd22f28bfe124171796645/02_REGISTRY/research/A4D_NONVACUUM_SAME_REPRESENTATIVE_PAID_SOURCE_RESIDUAL_2026_10_20.md#L151830-L151914
[fv]: https://github.com/gvakhrushev/d0_15/blob/dc411daf01f697ec85dd22f28bfe124171796645/02_REGISTRY/research/A4D_NONVACUUM_SAME_REPRESENTATIVE_PAID_SOURCE_RESIDUAL_2026_10_20.md#L156383-L157208
[fw]: https://github.com/gvakhrushev/d0_15/blob/dc411daf01f697ec85dd22f28bfe124171796645/02_REGISTRY/research/A4D_NONVACUUM_SAME_REPRESENTATIVE_PAID_SOURCE_RESIDUAL_2026_10_20.md#L157209-L157767
[ri]: https://github.com/gvakhrushev/d0_15/blob/dc411daf01f697ec85dd22f28bfe124171796645/02_REGISTRY/research/A4D_NONVACUUM_SAME_REPRESENTATIVE_PAID_SOURCE_RESIDUAL_2026_10_20.md#L159914-L160060
[ad1]: https://github.com/gvakhrushev/d0_15/blob/dc411daf01f697ec85dd22f28bfe124171796645/02_REGISTRY/research/A4D_NONVACUUM_SAME_REPRESENTATIVE_PAID_SOURCE_RESIDUAL_2026_10_20.md#L160645-L160718
[lc9]: https://github.com/gvakhrushev/d0_15/blob/dc411daf01f697ec85dd22f28bfe124171796645/02_REGISTRY/research/A4D_NONVACUUM_SAME_REPRESENTATIVE_PAID_SOURCE_RESIDUAL_2026_10_20.md#L151310-L151365
[transfer]: https://github.com/gvakhrushev/d0_15/blob/e9a3a87dd0ce46e74e4a41fcfad26e98e7e0fe39/03_FORMALIZATION/D0/Foundation/TheoryTransfer.lean#L264-L416
[prospective]: https://github.com/gvakhrushev/d0_15/blob/dc411daf01f697ec85dd22f28bfe124171796645/03_FORMALIZATION/D0/Foundation/ProspectiveExecution.lean#L145-L279
