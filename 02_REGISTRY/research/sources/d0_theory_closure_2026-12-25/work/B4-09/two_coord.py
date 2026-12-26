"""Проверка NAMES_TWO_COORD_RU.md. Режимы: names | distance | all.

names: корепер на торе двух координат записан в плохих именах x=имя места,
z=x+xi(x), и по самому кореперу ищутся новые имена X. Производные по X
считаются на старой сетке по правилу цепочки, без интерполяции.
distance: длина до первой сопряжённой точки у метрики (1+cos(Ny)/N)^2(dx^2+dy^2).
"""
import sys
import numpy as np

N = 512
k = np.fft.fftfreq(N, 1.0 / N)
KX, KY = np.meshgrid(k, k, indexing="ij")
KX[N // 2, :] = 0; KY[:, N // 2] = 0
K2 = KX**2 + KY**2
K2i = np.where(K2 > 0, 1.0 / np.where(K2 > 0, K2, 1), 0)
t = 2 * np.pi * np.arange(N) / N
x, y = np.meshgrid(t, t, indexing="ij")


def grad(f):
    F = np.fft.fft2(f)
    return np.array([np.fft.ifft2(1j * KX * F).real, np.fft.ifft2(1j * KY * F).real])


def jac(f):                       # f[a] -> d_i f^a, индексы (a,i)
    return np.array([grad(f[0]), grad(f[1])])


def inv(M):
    d = M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0]
    return np.array([[M[1, 1], -M[0, 1]], [-M[1, 0], M[0, 0]]]) / d, d


def mul(A, B):
    return np.einsum("ab...,bc...->ac...", A, B)


def good_frame(z1, z2):           # гладкий корепер с ненулевой d theta
    a = 0.05
    return np.array([[1 + a * np.sin(z2), a * np.cos(z1 + z2)],
                     [a * np.sin(2 * z2), 1 + a * np.cos(z1)]])


def data(theta, xi):
    """Коэффициенты M корепера в именах X=x+xi, их энергия и |d theta|^2."""
    DX = jac(xi); DX[0, 0] += 1; DX[1, 1] += 1
    Di, det = inv(DX)
    M = mul(theta, Di)
    dM = np.array([[mul(grad(M[a, b])[None], Di)[0] for b in range(2)] for a in range(2)])
    e = np.mean((dM**2).sum((0, 1, 2)) * det)
    F = dM[:, 1, 0] - dM[:, 0, 1]
    f = np.mean((F**2).sum(0) * det)
    I = np.eye(2)[:, :, None, None]
    return M, dM, e, f, np.abs(M - I).max(), det.min()


def names():
    ok = True; new = []; old = []
    print("J | энергия старых имён | новых | |d theta|^2 до/после | max|u| до/после | min det")
    for J in range(1, 7):
        xi = np.zeros((2, N, N))
        for j in range(1, J + 1):  # производные порядка 2^{-0.3 j}, общий модуль
            q = 2**j
            xi[0] += 0.05 * 2 ** (-0.3 * j) * np.sin(q * x + (q // 2) * y) / q
            xi[1] += 0.05 * 2 ** (-0.3 * j) * np.cos(q * y - (q // 2) * x) / q
        Dz = jac(xi); Dz[0, 0] += 1; Dz[1, 1] += 1
        theta = mul(good_frame(x + xi[0], y + xi[1]), Dz)
        X = np.zeros((2, N, N))
        _, _, e0, f0, s0, _ = data(theta, X)
        for _ in range(60):
            M, dM, e, f, s, dt = data(theta, X)
            div = dM[:, 0, 0] + dM[:, 1, 1]
            if np.abs(div).max() < 1e-9:
                break
            X = X + np.array([np.fft.ifft2(-K2i * np.fft.fft2(div[a])).real for a in range(2)])
        print(f"{J} | {e0:.5f} | {e:.5f} | {f0:.6f} {f:.6f} | {s0:.4f} {s:.4f} | {dt:.3f}")
        old.append(e0); new.append(e)
        ok &= bool(np.isfinite([e0, e, f0, f, s, dt]).all()) and abs(f0 / f - 1) < 0.05 and dt > 0.5
    ok &= max(new) / min(new) < 1.02 and old[-1] / old[0] > 5
    print("старые имена растут, новые нет, |d theta|^2 меняется меньше чем на 5%:", ok)
    return ok


def distance():
    """Луч y=0: f''=-K f, где K=-Delta log(lam)/lam^2 на y=0, lam=1+cos(Ny)/N."""
    ok = True
    print("N | кривизна на луче | длина до сопряжённой точки | sqrt(N)*длина/pi")
    for n in (10, 100, 1000, 10000):
        lam = 1 + 1 / n
        K = n / lam**3            # -(log lam)''/lam^2 при y=0: lam''=-n, lam'=0
        l = lambda s: np.log(1 + np.cos(s) / n)   # проверка разностью, s=Ny
        num = -(l(1e-3) - 2 * l(0.0) + l(-1e-3)) / 1e-6 * n * n / lam**2
        L = np.pi / np.sqrt(K)
        ok &= abs(num / K - 1) < 1e-4
        print(f"{n} | {K:.4f} | {L:.5f} | {np.sqrt(n) * L / np.pi:.4f}")
    print("формула кривизны подтверждена разностью:", ok)
    return ok


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else "all"
    r = True
    if m in ("names", "all"): r &= names()
    if m in ("distance", "all"): r &= distance()
    sys.exit(0 if r else 1)
