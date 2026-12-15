"""Echo before E0 on the full e, auxiliary and pointer registers.

The two WORK loaders are logical unitaries. A hidden receipt is not
reversed. Spin is an untouched spectator in this finite example.
"""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "2026-12-14"))
from check_common_reader import X, close, mul, need, p, proj, tensor, unit, v


rng = np.random.default_rng(334)
j = tensor(v, v)
inp = tensor(j, v)
I = np.eye(len(j))
event = np.diag([0., 0., 1., 1.])
toggle = tensor(I-event, np.eye(2))+tensor(event, X)
sign = tensor(I-2*event, np.eye(2))


def noise(shape):
    return rng.normal(size=shape)+1j*rng.normal(size=shape)


def squared(x):
    return np.vdot(x, x).real


def basis(x):
    return np.column_stack([x, np.linalg.qr(x[:, None], mode="complete")[0][:, 1:]])


def preparation(Q, mismatch=False):
    target = np.concatenate([np.sqrt(1-Q)*unit(noise(2)), np.sqrt(Q)*unit(noise(2))])
    adjust = np.eye(4, dtype=complex)
    adjust[1:, 1:] = np.linalg.qr(noise((3, 3)))[0]
    forward = mul(basis(target), mul(adjust, basis(j).T))
    backward = forward
    if mismatch:
        # Change the backward completion without changing its prepared column.
        H = mul(basis(j), mul(adjust, basis(j).T))
        backward = mul(forward, H.conj().T)
    close(mul(backward.conj().T, mul(forward, j)), j, "common anchor")
    fwd = tensor(forward, np.eye(2))
    back = tensor(backward.conj().T, np.eye(2))
    gate = mul(back, mul(sign, mul(toggle, fwd)))
    inverse = mul(fwd.conj().T, mul(toggle, mul(sign, back.conj().T)))
    close(mul(inverse, gate), np.eye(8), "actual reverse before tail")
    Y = mul(gate, inp).reshape(4, 2)
    success = mul(event, mul(forward, j))
    close(squared(success), Q, "actual event")
    T = (mul(forward.conj().T, success)-Q*j)/np.sqrt(Q*(1-Q))
    out = mul(backward.conj().T, mul(forward, T))
    B = np.column_stack([j, out])
    close(mul(B.conj().T, B), np.eye(2), "orthonormal output plane")
    C = np.vstack([(1-Q)*v-Q*v[::-1], -np.sqrt(Q*(1-Q))*(v+v[::-1])])
    close(Y, mul(B, C), "signed pointer columns")
    close(np.sum(abs(Y[:, 1])**2), p*p+p**3*Q, "real reporter")
    x = (1-np.sqrt(1-4*p**6*Q*(1-Q)))/2
    close(np.linalg.eigvalsh(mul(Y.conj().T, Y)), [x, 1-x], "plane spectrum")
    return Y, inverse, B, x, T


def scalar_map(h):
    # Output order is WORK, hidden. No receipt can depend on the pointer.
    return np.einsum("ij,h->ihj", I, h)


def echo(W, scene):
    Y, inverse, B, x, _ = scene
    paid = np.einsum("ihj,jr->irh", W, Y)
    m = squared(paid)
    need(m > 0, "nonempty experiment")
    restored = mul(inverse, paid.reshape(8, -1))
    h = np.einsum("ir,irh->h", Y.conj(), paid)
    close(np.einsum("i,ih->h", inp, restored), h, "hidden receipt on successful echo")
    loss = squared(mul(np.eye(8)-proj(inp), restored))
    eta = loss/m
    close(squared(h)+loss, m, "both echo outcomes")
    defect = np.einsum("ihj,jk->ihk", W-scalar_map(h), B)
    close(squared(np.einsum("ihj,jr->irh", W-scalar_map(h), Y)), loss,
          "whole residual after subtracting the successful receipt")
    need(x*squared(defect) <= loss+1.e-13*m, "plane bound")
    anchor = np.einsum("i,ihj,j->h", j, W, j)
    need(x*squared(h-anchor) <= loss+1.e-13*m, "shared anchor")
    common = np.einsum("ihj,jk->ihk", W-scalar_map(anchor), B)
    need(x*squared(common) <= 2*loss+1.e-13*m, "same receipt on all planes")
    return m, eta, h, squared(defect)


def main():
    scenes = [preparation(Q) for Q in (.064, .13, .194)]
    overlap = abs(np.vdot(scenes[0][4], scenes[1][4]))
    need(.01 < overlap < .99, "distinct nonorthogonal planes")
    h = noise(3)
    perfect = scalar_map(h)
    # The two paths use the same receipt space and interfere before squaring.
    first = noise(perfect.shape)
    second = -.78*first+.1*noise(first.shape)
    W = first+second
    for scene in scenes:
        m, eta, actual, error = echo(perfect, scene)
        close([m, eta, error], [squared(h), 0., 0.], "exact echo")
        close(actual, h, "same hidden vector across planes")
        combined = echo(W, scene)[0]
        separate = echo(first, scene)[0]+echo(second, scene)[0]
        need(combined < .1*separate, "summing path masses destroys interference")

    scene = scenes[0]
    Y, inverse, B, x, _ = scene
    left = np.linalg.svd(Y, full_matrices=False)[0][:, 1]
    perpendicular = unit(mul(I-mul(B, B.conj().T), noise(4)))
    # Rank one, supported solely on the small Schmidt direction. A
    # transverse output makes h zero, saturating the sharp 1/x bound.
    singular = np.einsum("i,h,j->ihj", perpendicular, unit(h), left.conj())
    mass, reject, _, error = echo(singular, scene)
    close([mass, reject, error], [x, 1., 1.], "singular saturation")
    mass, reject, _, error = echo(perfect+.02*singular, scene)
    close(error, mass*reject/x, "tight even at low rejection")
    need(reject < .001 and error > 100*mass*reject, "cannot omit conditioning by x")

    # Recording r before reversal leaves two incoherent alternatives.
    wrong = 0.
    for flag in np.eye(2):
        result = mul(inverse, (Y*flag).ravel())
        wrong += squared(mul(np.eye(8)-proj(inp), result))
    q = squared(Y[:, 1])
    close(wrong, 2*q*(1-q), "premature dephasing")
    need(wrong > .45, "an exact echo is spoiled by the extra record")

    changed = preparation(.13, mismatch=True)
    _, _, actual_plane, _, old_axis = changed
    missing = I-mul(actual_plane, actual_plane.conj().T)
    witness = perfect+np.einsum("ij,h->ihj", missing, unit(h))
    close(echo(witness, changed)[1], 0., "unchanged anchor and exact echo")
    need(squared(mul(missing, old_axis)) > .01, "must transport the forward axis")
    print("Echo plane, hidden receipts, saturation, premature recording and transport OK. "
          "GR_closed=false")


if __name__ == "__main__":
    main()
