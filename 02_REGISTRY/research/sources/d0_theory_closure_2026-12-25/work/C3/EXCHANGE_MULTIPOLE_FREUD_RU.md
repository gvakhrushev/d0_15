# Точное выражение заряда через кольцо

[Итог расширения](EXCHANGE_MULTIPOLE_RU.md) · [Энергия с импульсом](EXCHANGE_OUTERCUT_CHARGE_RU.md) · [Шкалы](EXCHANGE_MULTIPOLE_SCALE_RU.md)

В (2916) оставлялась ошибка, квадратичная по первым производным. Для тока (2913) её можно убрать **точно**, включая вклад в произвольном продолжении. Это форма суперпотенциала Фрейда. Для сопоставления обозначений см. [формулы (22), (23) в обзоре de Haro](https://arxiv.org/pdf/2103.17160#page=17). Следующий вывод фиксирует знак и коэффициент прямо для $L$ из (2708).

## 1. Вариация

Для гладкой метрики $v$, $D=\sqrt{-\det v}$ положим
```math
 B^\mu=D(v^{ab}\Gamma^\mu_{ab}-v^{\mu a}\Gamma^b_{ab}),\qquad
 \Theta^\mu(k)=D(v^{ab}\delta\Gamma^\mu_{ab}
                                  -v^{\mu a}\delta\Gamma^b_{ab}) .
 \tag{2963}
```
Только в этом выводе $a,b$ пробегают все четыре значения, $k=\delta v$. Используем $D\,\mathrm{Scal}=L+\partial_\mu B^\mu$ из (2709). У вариации скалярной кривизны с плотностью объёмный член $-D G^{ab}k_{ab}$, граничный ток $\Theta^\mu(k)$, где $G$ тензор Эйнштейна. Тогда
```math
              P^\mu\cdot k=\Theta^\mu(k)-\delta B^\mu,\qquad
                  P^\mu=\partial L/\partial(\partial_\mu v).
 \tag{2964}
```
Действительно, в разности справа сокращаются все $\delta\Gamma$, поэтому она линейна по $k$ без производных. Равенство следует сравнением коэффициентов при независимых $\partial_\mu k$ в $\delta L$.

Теперь возьмём $X=e_\kappa$ с постоянными компонентами, $k=\mathcal L_Xv=\partial_\kappa v$, так что $\delta B^\mu=\partial_\kappa B^\mu$. При поднятии обоих индексов $k^{ab}=\nabla^a X^b+\nabla^b X^a$. Из выражения для $\delta\Gamma$
```math
 \begin{split}
   \Theta^\mu(k)/D&=\nabla_a k^{\mu a}-\nabla^\mu(\operatorname{tr}_v k)\\
     &=\nabla_a(\nabla^a X^\mu-\nabla^\mu X^a)+2R^\mu{}_\kappa .
 \end{split}
```
Во второй строке дважды использована перестановка производных со свёрткой $[\nabla_a,\nabla^\mu]X^a=R^\mu{}_b X^b$. Поэтому
```math
 \begin{split}
  -16\pi\mathfrak J^\mu_\kappa
       &=2D G^\mu{}_\kappa+\delta^\mu_\kappa L-P^\mu\cdot\partial_\kappa v\\
       &=\partial_\rho\big[
          D(\nabla^\mu X^\rho-\nabla^\rho X^\mu)
               +\delta^\rho_\kappa B^\mu-\delta^\mu_\kappa B^\rho\big].
 \end{split}\tag{2965}
```
Для антисимметричной матрицы после умножения на $D$ ковариантная дивергенция стала обычной.

## 2. Проверка индексов

Для $H^{\mu\rho\nu\sigma}=D^2(v^{\mu\nu}v^{\rho\sigma}-v^{\mu\sigma}v^{\rho\nu})$ из (2645) верно
```math
 {v_{\kappa\nu}\over D}\partial_\sigma H^{\mu\rho\nu\sigma}
     =D(v^{\mu a}\Gamma^\rho_{a\kappa}-v^{\rho a}\Gamma^\mu_{a\kappa})
               +\delta^\rho_\kappa B^\mu-\delta^\mu_\kappa B^\rho .
 \tag{2966}
```
В самом деле, $\partial_\sigma D=D\Gamma^a_{\sigma a}$, а у производной каждой обратной матрицы по одному отрицательному члену на индекс. На $\mu,\rho$ получаются два явно выписанных символа и следы $\delta^\rho_\kappa D v^{ab}\Gamma^\mu_{ab}-\delta^\mu_\kappa D v^{ab}\Gamma^\rho_{ab}$. На $\nu$ члены сокращаются по антисимметрии $H$ в двух последних индексах. Индекс $\sigma$ убирает половину производной $D^2$, оставшаяся половина даёт недостающие слагаемые в $B$.

С $U=\partial_\sigma H/(16\pi)$ сравнение (2965), (2966) даёт точную формулу
```math
 \boxed{\displaystyle
       \mathfrak J^\mu_\kappa=-\partial_\rho
                    \left({v_{\kappa\nu}\over D}U^{\mu\rho\nu}\right),
 \qquad Q_{i,\kappa}(z,t)=-\int\omega_z(q)n_a
                          {v_{\kappa\nu}\over D}U^{0a\nu}\,dy .}
 \tag{2967}
```
Во второй части $a$ снова пространственный. Здесь $U^{00\nu}=0$, $\chi_z'=-\omega_z$. Нормаль $n$ направлена от центра. Величина во второй формуле одинакова для любых гладких продолжений внутрь, так как на кольце они совпадают. Можно взять (2914) и при $C^{1,1}$ центрах по уже проверенному сглаживанию. Не требуется вакуум внутри продолжения. Для изменения заряда по (2915) требуется вакуум на самом кольце.

В частности, из (2967) линейная по производным оценка ошибки на сфере переносится на весь заряд в той же норме времени. Границы одного лишь пространственно-временного интеграла квадрата производных в (2916) для этого было бы недостаточно.
