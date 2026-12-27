# Д4. Что определяет массу шара

**В сферическом классе Д4 заданная подготовка однозначно определяет массу ADM.** Из сохранённого порядка и списка адресов без правила их чтения её значение не следует. Проверяем, где именно появляется выбор.

| Шаг | Что задано | Что следует |
|---|---|---|
| [Порядок, Д4, 16–22][order] | Регистр $Q_8$, две разные мнимые оси, сравнение на прежнем имени | $ii^{-1}jj^{-1}=1$, $iji^{-1}j^{-1}=-1$. При одинаковом мультимножестве команд сравнение различает $\tau=0,1$. |
| [Подготовка, 22–33][prep] | Регулярный центр, сферический слой с нулевой второй формой, $\ell_a=1$, площадной радиус $r$, $R=8$, $k\ge4$. Полный список двоичных адресов. Для мерки 0 нужен один успех, для 15 оба, далее оставляется половина списка. | Пусть $s=R/2^{k+1}$, $b=R-2s$, $d=R-s$, $t=(r-b)/s$. Доля $P(t)$ адресов с $\sum_{i,j\ge1} 2^{-i-j}b_{ij}>t$ в пределе [гладка][smooth]. Нормальные показания $y^0=\tau(P,P^2)/2$. Цена первой выдачи [применяется после подготовки][number]. |
| [Классический источник, B44, 13–21][field] | Сохраняются входы B44 и независимые вариации обеих мерок. [Ск40, 1048–1062][sk] даёт $\pi_a=y_a^0/4$ в нормальной рамке. | Два безмассовых скаляра, $\Box_g\Phi_a=0$, $8\pi T_{\mu\nu}=3\sum_a(\partial_\mu\Phi_a\partial_\nu\Phi_a-\tfrac12 g_{\mu\nu}g^{ij}\partial_i\Phi_a\partial_j\Phi_a)$. Здесь $T$ в единицах Д4. В [сводке](RESULT_RU.md) $T$ включает множитель $8\pi$. |
| [Масса ADM, Д4, 58–69][adm] | Данные выше и радиальное ограничение. Для обратной проверки фиксируются регулярное решение и компакт с воротником, затем уточняется сетка. | $m(0)=0$, $m'=\tfrac34r^2(\pi_0^2+\pi_{15}^2)$, $M_{\rm ADM}=m(d)$. При $\tau=0$ масса ноль. При $\tau=1$, $k=12$ получаем [около 3,99760628147 единицы длины][number]. Сохраняются оба знака 74 проб на таком компакте. |
| [Горизонт, 58–81][horiz] | Максимальное будущее гладких сферических данных с одним асимптотически плоским концом, без антизахваченных начальных сфер. Два скаляра записаны как одно комплексное поле с нулевыми зарядом и массой, поле Максвелла нулевое. Для $\tau=1$ Д4 строит захваченную сферу и применяет [теорему 1.1 Коммеми, III–VI][external]. | Для того же примера $3{,}994142770650817\le M_{\rm Бонди,кон}\le M_{\rm ADM}$. Это [оценка][bound]. Равенство масс не установлено. |
| [B19, 3–9][bh] и [B52, 14–20][no] | B19 рассматривает тела как решения. При прохождении всех мест B44 в открытой области после вычитания скаляров дополнительная пыль равна нулю. | [Д4 о пыли, 3–15][dust] меняет постановку. Счётная укладка, [масштаб $b_i^3$ и знак сжатия][scale], внутренние границы в захваченных областях. [Пылевой предел][limit] учитывает потоки и [квадратичную поправку][flux]. Единой сетки с прохождением всех мест здесь нет. |
| [Д4, девять чисел][pack] | Полный максимальный слой без внутренней границы. Фиксированы нулевой импульс, угловой момент, два линейных заряда и заряд вращения мерок. Размер свободен. | Д4 даёт семейство со сколь угодно малой положительной массой покоя. У [данных с целым числом оборотов][wind] также $J=mQ$ и масса убывает при расширении. Это другой опыт, чем фиксированный радиус шара. |
| [Спектр, B4-06e, 38–54][gauge] | Для поля $SU(2)$ добавлены непрерывный записанный сдвиг, знак цены возврата и вес историй. | [Оба конечных сравнения B4-06h, 3–25][ratio] не подтвердили общего отношения масс. Эту модель оставляем за пределами классической задачи. |

## Контроль выбора при том же масштабе

При $\tau=1$, $k=12$ заменим только «оба» на «хотя бы один» в тех же парах. Включение и исключение даёт долю $2P-P^2$. На середине перехода $y^0_{15}$ меняется с $1/8$ до $3/8$. Гладкость, границы $0\le\pi_a\le1/R$, ядро и вакуум снаружи сохраняются. Обе функции доли имеют производную по $P$ не больше 2, поэтому [оценка округления][smooth] сохраняется тоже.

$$
M_{\lor}-M_{\land}=\frac{3}{R^2}\int_b^d r^2 P^2(1-P)\,dr
\ \ge\ \frac{9b^2s}{256R^2}>0 .
$$

Действительно, $P(1/2)=1/2$ и $-2\le P'\le0$, поэтому при $3/8\le t\le5/8$ имеем $1/4\le P\le3/4$ и $P^2(1-P)\ge3/64$. Меняются подготовленные показания и внешняя метрика. При [фиксированном радиальном столбце $L$ на внешней сфере][same] масса уже равна $r(1-L^{-2})/2$.

[Проверка](check_mass.py) при $Q=16$ считает кратности адресов по диагоналям и интегрирует квадраты долей по разностям кубов радиусов. Минимум для «оба» и максимум для «хотя бы один» сохраняют одностороннюю ошибку адреса. Квадрат доли требует минимума двух независимых копий. Поэтому для каждого правила [погрешность интеграла][err] лежит в $[0,3s(Q+1)/2^{Q+1}]$. Получено $0{,}000139551\le M_{\lor}-M_{\land}\le0{,}000140312$. Здесь $Q$ ограничивает только вычисление интеграла.

~~~sh
python3 -B check_mass.py | diff -u mass_expected.txt -
~~~

[Критерий ОТО, §1][goal] требует независимого материального источника. Спектр частиц и перевод массы в килограммы остаются отдельными вопросами. Проверен переход от правила подготовки к массе. Глобальное развитие и слабый предел приведены по Д4. Статус исследования ИИ, GR_closed=false.

[external]: https://arxiv.org/pdf/1107.0949v2#page=5
[order]: https://github.com/gvakhrushev/d0_15/blob/423cf532f4de4354301506cb01b029d06b2f7096/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D4/ONE_ORDER_RU.md#L16-L22
[prep]: https://github.com/gvakhrushev/d0_15/blob/423cf532f4de4354301506cb01b029d06b2f7096/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D4/ONE_ORDER_RU.md#L22-L33
[smooth]: https://github.com/gvakhrushev/d0_15/blob/423cf532f4de4354301506cb01b029d06b2f7096/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D4/ONE_ORDER_RU.md#L35-L54
[number]: https://github.com/gvakhrushev/d0_15/blob/423cf532f4de4354301506cb01b029d06b2f7096/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D4/ONE_ORDER_RU.md#L3-L12
[field]: https://github.com/gvakhrushev/d0_15/blob/1b5b5dfc0032d43ff7114f2a28aa66ac1c7fe65d/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/B44/RESULT_RU.md#L13-L21
[sk]: https://github.com/gvakhrushev/d0_15/blob/1b5b5dfc0032d43ff7114f2a28aa66ac1c7fe65d/02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#L1048-L1062
[adm]: https://github.com/gvakhrushev/d0_15/blob/423cf532f4de4354301506cb01b029d06b2f7096/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D4/ONE_ORDER_RU.md#L58-L69
[horiz]: https://github.com/gvakhrushev/d0_15/blob/423cf532f4de4354301506cb01b029d06b2f7096/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D4/HORIZON_RU.md#L58-L81
[bound]: https://github.com/gvakhrushev/d0_15/blob/423cf532f4de4354301506cb01b029d06b2f7096/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D4/ONE_ORDER_RU.md#L71-L75
[bh]: https://github.com/gvakhrushev/d0_15/blob/1b5b5dfc0032d43ff7114f2a28aa66ac1c7fe65d/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/B19/RESULT_RU.md#L3-L9
[no]: https://github.com/gvakhrushev/d0_15/blob/1b5b5dfc0032d43ff7114f2a28aa66ac1c7fe65d/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/B52/RESULT_RU.md#L14-L20
[dust]: https://github.com/gvakhrushev/d0_15/blob/b2378d1277a96deb79b0da6b532da6111365c798/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D4/DUST_RU.md#L3-L15
[scale]: https://github.com/gvakhrushev/d0_15/blob/b2378d1277a96deb79b0da6b532da6111365c798/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D4/DUST_RU.md#L25-L40
[limit]: https://github.com/gvakhrushev/d0_15/blob/b2378d1277a96deb79b0da6b532da6111365c798/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D4/DUST_RU.md#L137-L145
[flux]: https://github.com/gvakhrushev/d0_15/blob/b2378d1277a96deb79b0da6b532da6111365c798/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D4/DUST_RU.md#L172-L188
[gauge]: https://github.com/gvakhrushev/d0_15/blob/1b5b5dfc0032d43ff7114f2a28aa66ac1c7fe65d/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/B4-06e/RESULT_RU.md#L38-L54
[ratio]: https://github.com/gvakhrushev/d0_15/blob/1b5b5dfc0032d43ff7114f2a28aa66ac1c7fe65d/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/B4-06h/RESULT_RU.md#L3-L25
[same]: https://github.com/gvakhrushev/d0_15/blob/423cf532f4de4354301506cb01b029d06b2f7096/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D4/ONE_ORDER_RU.md#L107-L113
[err]: https://github.com/gvakhrushev/d0_15/blob/423cf532f4de4354301506cb01b029d06b2f7096/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D4/ONE_ORDER_RU.md#L79-L95
[goal]: https://github.com/gvakhrushev/d0_15/blob/1b5b5dfc0032d43ff7114f2a28aa66ac1c7fe65d/02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#L5-L9

[pack]: https://github.com/gvakhrushev/d0_15/blob/2d7230a7d4275e15857e64ef24620bb0fca29256/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D4/PACKETS_RU.md#L1-L22
[wind]: https://github.com/gvakhrushev/d0_15/blob/2d7230a7d4275e15857e64ef24620bb0fca29256/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D4/WINDING_RU.md#L1-L13
