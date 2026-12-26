"""К B42. Правило, которое само берёт сетку по буквам: в каждом месте шаги с наименьшей суммой длин. Отвергает ли оно складку?"""
from recode_check import *
if __name__ == '__main__':
    B = [np.eye(4, dtype=int)]+[mat([[1, s, 0], [0, 1, 0], [0, 0, 1]]) for s in (1, -1)]+[mat([[1, 0, 0], [s, 1, 0], [0, 0, 1]]) for s in (1, -1)]; ok = True
    for j in (6, 8):
        e, _, c = fold(j); own, short, ch, bad = [], [], set(), 0
        for d in itertools.product(range(-6, 7), repeat=2):
            z = [c[0]+d[0], c[1]+d[1], 0, 0]; l = [np.linalg.norm(e(np.array([z]))[0]@A, axis=0).sum() for A in B]; m = int(np.argmin(np.round(l, 9))); ch.add(m); own.append(max(rows(B[0], e, None, z, 2.**-j, 5)[1:3])); v = max(rows(B[m], e, None, z, 2.**-j, 5)[1:3]); short.append(v); bad += v > 1
        print(f'складка, шаг 2^-{j}, 169 мест у оси: прежние шаги, строки связи и y до {max(own):.0e}; самые короткие шаги (набор свой в каждом месте, разных {len(ch)}): до {max(short):.0e}, не прошли {bad} мест', flush=True); ok &= max(own) == 0
    print('прежняя сетка проходит:', bool(ok))
