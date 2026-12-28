"""Local exact identities in FORM_LIMIT_RU.md. No continuum tests."""

from sympy import Matrix, Rational, diag, eye, symbols, zeros


def alt(v):
    x, y, z = v
    return Matrix(((0, z, -y), (-z, 0, x), (y, -x, 0)))


def axial(F):
    return Matrix((F[1, 2], F[2, 0], F[0, 1]))


def zero(M):
    assert M.expand() == zeros(*M.shape), M


def main():
    rho = Rational(5, 3)
    S = Matrix(((2, -1, 1), (1, 2, 0), (1, 1, 3))) / 2
    U, G = rho*S, rho**2
    Q = U.T*U
    volume = U.det()
    assert volume > 0 and Q.det() == volume**2
    a = volume*Q.inv()/G
    zero(a*U.T - U.cofactor_matrix().T/G)

    beta, dG, w, df = (Matrix(symbols(s + "0:3")) for s in "bdwf")
    E = diag(S, rho)
    E[3, :3] = rho*beta.T
    eta = diag(-1, -1, -1, 1)
    g = E.T*eta*E
    assert E.det()*G == volume
    inverse = diag(-G*Q.inv(), 1/G)
    inverse[:3, 3] = G*Q.inv()*beta
    inverse[3, :3] = inverse[:3, 3].T
    inverse[3, 3] -= G*(beta.T*Q.inv()*beta)[0]
    zero(g*inverse-eye(4))

    # d(G(dt+beta)) with curl beta = w.
    F = zeros(4)
    F[:3, :3] = G*alt(w) + dG*beta.T-beta*dG.T
    F[:3, 3], F[3, :3] = dG, -dG.T
    J = (E.det()*inverse*F*inverse.T).expand()
    zero(J[:3, :3]-G**2*volume*Q.inv()*alt(w)*Q.inv())
    zero(axial(J[:3, :3])-G**2*Q*w/volume)
    bad = E.det()*inverse[:3, :3]*F[:3, :3]*inverse[:3, :3].T
    assert (bad-J[:3, :3]).expand() != zeros(3)

    # Internal components of the three spatial covectors and old time.
    zero((E*inverse)[:, :3] - (-S.inv().T).col_join(zeros(1, 3)))
    dt_old = (-df).col_join(Matrix([1]))
    raised = (E*inverse*dt_old).expand()
    assert rho*raised[3] == 1
    zero(raised[:3, :]-S.inv().T*(df+beta))
    zero(E[:, 3]-rho*eye(4)[:, 3])

    # A rotation varying the spatial normal.
    R = Matrix(((3, -4, 0), (0, 0, -5), (4, 3, 0))) / 5
    assert R.det() == 1 and R.T*R == eye(3)
    omega = S*alt(w)*S.T/rho
    r = axial(omega)
    turned = axial(R*omega*R.T)
    zero(turned-R*r)
    zero(turned.T*turned-r.T*r)
    assert (turned-r).expand() != zeros(3, 1)
    print("cofactor, Killing flux, twist duality, clock and rotation OK")


if __name__ == "__main__":
    main()
