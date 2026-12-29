# Радиальный множитель для всех дыр одновременно

[Суммы (3059)–(3063)](EXCHANGE_VIRIAL_WEIGHT_RU.md) · [Обычная энергия](EXCHANGE_VIRIAL_ENERGY_RU.md)

## 1. Требуемая цена

Остаёмся на участке (3049). Ставим
```math
 \begin{split}
    Z(t)&=\int_0^t\int_\Omega k|\partial u|^2\,dy\,ds,\qquad
    B(t)=\sum_i\int_0^t\int_{S_i}|\partial u|^2\,dS\,ds,\\
                       Z(t)&\le C_M\big(\epsilon+t+\epsilon B(t)\big).
 \end{split}\tag{3064}
```
Докажем вторую строку. Используем полную главную матрицу
```math
   P^{00}=1,\qquad P^{0j}=-b^j,\qquad P^{jk}=-a^{jk},\qquad
        \mathscr P u=P^{\mu\nu}\partial_{\mu\nu}u .
```
Здесь греческие индексы от 0 до 3, латинские пространственные. В окрестности $i$ положим $x=y-p_i$, $r=|x|$. Заморозим только пространство, взяв $a_i(t),b_i(t)$ в $p_i+\rho e_1$, $P_i$ из них. По (3054), (3057) при $\rho\le r< 2b_*$
```math
 |\dot P_i|+|\partial_t P|\le C_M,\quad
 |\nabla P|\le C_M(1+k),\quad
              |P-P_i|\le C_M(h+\epsilon).
 \tag{3065}
```
Для последнего достаточно пути по сфере $\rho$, затем по радиусу, $\int_\rho^{2b_*}(1+\ell/r^2)\,dr\le C(h+\epsilon)$.

Введём
```math
 \begin{split}
 R&=(x^T a_i^{-1}x)^{1/2},\qquad c_i=a_i^{-1} b_i,\qquad
              \beta_i=1+b_i\cdot c_i,\\
 f(R)&=\epsilon(1-\lambda_0\rho/R),\qquad
          F=f(R)x/R,\quad q=f(R)/R,\quad Y=(c_i\cdot F,F).
 \end{split}\tag{3066}
```
Фиксированное $\lambda_0>0$ выбираем так, что $\lambda_0\rho/R\le1/4$ на всём $r\ge\rho$ по компакту (3049). Умножаем $q,Y$ на одну гладкую радиальную срезку по $r/b_*$, равную единице до 1 и нулю от 2. Носители попарно не пересекаются. Для $V=V_i=u-\bar u_i$ из (3059) множитель и ток
```math
 \begin{split}
   H&=Y^\lambda u_\lambda+q V,\qquad
   U_P=P^{\mu\nu}u_\mu\cdot u_\nu,\qquad u_\mu=\partial_\mu u,\\
   J^\mu&=P^{\mu\nu}u_\nu\cdot H
               -\tfrac12 Y^\mu U_P-\tfrac12 P^{\mu j}q_j |V|^2 ,
                    \qquad q_j=\partial_j q .
 \end{split}\tag{3067}
```
В последней сумме у $q_j$ **только пространственные индексы**. Для $q$ не нужна вторая производная по времени.

## 2. Тождество и знак

По правилу произведения
```math
 \begin{split}
 \mathcal D\cdot H={}&\partial_\mu J^\mu
  -P^{\mu\nu}u_\nu\cdot u_\lambda\,\partial_\mu Y^\lambda
        +(\tfrac12\partial_\mu Y^\mu-q)U_P
        +\tfrac12\partial_\mu(P^{\mu j}q_j)|V|^2+\mathcal R,\\
 \mathcal R={}&-(\partial_\mu P^{\mu\nu})u_\nu\cdot H
       +\tfrac12 Y^\mu(\partial_\mu P^{\nu\lambda})u_\nu\cdot u_\lambda
       -P^{0\nu}u_\nu\cdot(q_t V-q\dot{\bar u}_i)
       -P^{0j}q_j V\cdot\dot{\bar u}_i .
 \end{split}\tag{3068}
```
Действительно, в $\partial_\mu J^\mu$ слагаемые с $Y$ и гессианом $u$ сокращаются по симметрии. При дифференцировании $|V|^2$ пространственные члены убирают $P^{j\nu}u_\nu\cdot V q_j$, а от $\partial_t V$ остаётся последнее слагаемое с $\dot{\bar u}_i$ после переноса.

В трёх членах первой строки после дивергенции оставим $P_i$, только пространственные производные $Y,q_j$, без производных $P$. Обозначим через $D=a_i^{1/2}(\nabla u+c_i u_t)$ тройку векторов, через $D_R$ её проекцию на $a_i^{-1/2}x/R$, через $D_\perp$ ортогональную часть. Тогда при $\rho<r<b_*$ получаем
```math
 \begin{split}
    &\tfrac12 f'(R)\big(\beta_i|u_t|^2+|D_R|^2\big)
      +\left(f(R)/R-\tfrac12 f'(R)\right)|D_\perp|^2
                    +{\lambda_0\ell\over R^4}|V|^2\\
       &\hspace{22mm}\ge c\, k\big(|\partial u|^2+|V|^2/r^2\big).
 \end{split}\tag{3069}
```
В самом деле, $U_{P_i}=\beta_i |u_t|^2-|D|^2$, в пространственной переменной $a_i^{-1/2}x$ поле $F$ имеет радиальное собственное значение производной $f'$ и поперечные $f/R$. Временная компонента $Y$ даёт ту же замену $\nabla u\mapsto\nabla u+c_i u_t$ во втором множителе квадратичной формы. Остаток от дивергенции равен $f'/2$. Наконец $-\Delta_{a_i}q/2=\lambda_0\ell/R^4$ при $\Delta_{a_i}=a_i^{jk}\partial_{jk}$, поскольку $\Delta R^{-2}=2R^{-4}$ в трёх евклидовых переменных. При $r\asymp b_*$ срезка даёт границу по модулю $C_M(\epsilon/h)(|\partial u|^2+|V|^2/r^2)$, где $\epsilon/h=h^2/\rho\le1$.

## 3. Ошибки в объёме

Пишем $D_*^2=|\partial u|^2+|V|^2/r^2$ только в окрестностях узлов. Везде $|\nabla^j(Y,q r)|\le C_M\epsilon r^{-j}$ при $0\le j\le2$ и аналогично после одной производной по времени по (3065). Тогда сумма модулей отброшенных в (3069) слагаемых и $\mathcal R$ ограничена через
```math
 C_M\left[
   \left(\epsilon(1+k)+{\epsilon(h+\epsilon)\over r}\right)D_*^2
        +\epsilon\,{|\dot{\bar u}_i|\over r}\,D_*\right].
 \tag{3070}
```
Для разности матриц используем первый порядок $Y$ и второй порядок $q$, для производной самой матрицы в $\partial(P q_j)$ достаточно $C_M(1+k)\epsilon/r^2$. Член с $q_t$ стоит $C_M\epsilon D_*^2$. При суммировании последней части (3070) по узлам на одном срезе цена не больше
```math
   C_M\epsilon\left(\sum_i h|\dot{\bar u}_i|^2\right)^{1/2}
                \left(\sum_i\int_{r_i<2b_*}D_*^2\right)^{1/2}
        \le C_M\epsilon/h ,
```
так как $\int_{r<2b_*} r^{-2}\le C h$ и действует (3059). Далее $\epsilon(h+\epsilon)/\rho\le C$ по $\rho\ge h^2$. В итоге затраты на срезе не выше $C_M$ и $C_M\epsilon$ на положительный интеграл из (3069). Последнее поглощаем при малом $h$ после фиксации $M$.

Из $|H|\le C_M\epsilon D_*$ и [оценки (3063)](EXCHANGE_VIRIAL_WEIGHT_RU.md) для любого $\eta_1>0$
```math
  \sum_i\int|\mathcal D\cdot H|\le C_{M,\eta_1}
                +\eta_1\sum_i\int_{r_i<b_*} k D_*^2 .
 \tag{3071}
```
Здесь единицу из $A=1+k$ оплачиваем (3050), (3059), на пространственном переходе $k$ ограничен. Берём $\eta_1$ малым по (3069).

## 4. Концы и сферы

В интеграле $\partial_\mu J^\mu$ по времени крайние значения стоят $C_M\epsilon$ по (3059), (3050), включая член $P^{0j}q_j$. На внутренней границе нормаль внешней области равна $-n_i$. В потоке
```math
       - (n_i)_j J^j
         \ge c\,\epsilon |V|^2/\rho^2
                    - C_M\epsilon\big(|\partial u|^2+
                                     |\partial u|\,|V|/\rho\big)
         \ge -C_M'\epsilon|\partial u|^2 .
 \tag{3072}
```
Действительно, доля от последнего члена (3067) равна $-\tfrac12 n_i\cdot a\nabla q\,|V|^2$. При $a=a_i$ имеем $n_i\cdot a_i\nabla q=(r/R)q'(R)$, $q'(R)\le-\epsilon/(2R^2)$. Замена на $a$ сохраняет строгий знак по (3065). Смешанный член убираем квадратом. Таким образом, в расходе нет интеграла $|u-\bar u_i|^2$ по внутренней сфере. Это позволяет оставить в (3046) измерения на одних сферах.

Интегрируя (3068), переносим дивергенцию вправо с минусом и применяем (3069)–(3072). На остатке $r_i\ge b_*$ для всех $i$ достаточно (3050). Получена (3064). Доказательство не использует разделение волн по порядку их прихода.
