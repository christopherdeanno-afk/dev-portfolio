"""Finite-dimensional Tomita-style modular mirror toy checks.

This script uses a faithful bipartite Schmidt state with distinct rational
Schmidt weights. It verifies:
  * Delta = rho_A tensor rho_B^{-1}
  * K = -log Delta has the difference form K_A - K_B
  * swap-conjugation exchanges K -> -K (all matrices are real here, so the
    antiunitary conjugation part is invisible numerically)
  * the purification vector lies in ker K
  * nonzero modular eigenvalues pair as +/- values

This is a toy representation of standard modular identities, not evidence that
a commutant is physically another universe.
"""
from __future__ import annotations

import sympy as sp


def kron_basis_index(i: int, j: int, n: int) -> int:
    return i * n + j


def swap_matrix(n: int) -> sp.Matrix:
    p = sp.zeros(n * n)
    for i in range(n):
        for j in range(n):
            p[kron_basis_index(j, i, n), kron_basis_index(i, j, n)] = 1
    return p


def build_model() -> dict[str, sp.Matrix]:
    probs = [sp.Rational(1, 2), sp.Rational(1, 3), sp.Rational(1, 6)]
    n = len(probs)
    rho = sp.diag(*probs)
    rho_inv = sp.diag(*[1 / p for p in probs])
    delta = sp.kronecker_product(rho, rho_inv)

    k_branch = sp.diag(*[-sp.log(p) for p in probs])
    ident = sp.eye(n)
    k_relative = sp.kronecker_product(k_branch, ident) - sp.kronecker_product(ident, k_branch)
    k_from_delta = sp.diag(*[-sp.log(delta[i, i]) for i in range(n * n)])

    swap = swap_matrix(n)

    omega = sp.zeros(n * n, 1)
    for i, p in enumerate(probs):
        omega[kron_basis_index(i, i, n), 0] = sp.sqrt(p)

    return {
        "rho": rho,
        "delta": delta,
        "K": k_relative,
        "K_from_delta": k_from_delta,
        "swap": swap,
        "omega": omega,
    }


def verify() -> dict[str, object]:
    m = build_model()
    K = m["K"]
    Kd = m["K_from_delta"]
    P = m["swap"]
    omega = m["omega"]

    assert sp.simplify(K - Kd) == sp.zeros(*K.shape)
    assert sp.simplify(P * K * P + K) == sp.zeros(*K.shape)
    assert sp.simplify(K * omega) == sp.zeros(K.rows, 1)

    eigenvalues = [sp.simplify(K[i, i]) for i in range(K.rows)]
    zero_count = sum(1 for x in eigenvalues if sp.simplify(x) == 0)

    # Verify exact +/- pairing as a multiset using string-normalized SymPy expressions.
    def key(expr: sp.Expr) -> str:
        return sp.srepr(sp.expand_log(sp.simplify(expr), force=True))

    counts: dict[str, int] = {}
    for ev in eigenvalues:
        counts[key(ev)] = counts.get(key(ev), 0) + 1
    for ev in eigenvalues:
        assert counts.get(key(-ev), 0) == counts.get(key(ev), 0)

    return {
        "dimension": K.rows,
        "zero_modes": zero_count,
        "zero_mode_parity": zero_count % 2,
        "eigenvalues": eigenvalues,
    }


if __name__ == "__main__":
    result = verify()
    print("Finite modular mirror toy")
    print("Hilbert dimension:", result["dimension"])
    print("Zero modular modes:", result["zero_modes"])
    print("Zero-mode parity:", result["zero_mode_parity"])
    print("K = -log(Delta) = K_U - K_partner: PASS")
    print("P K P = -K (swap part of J): PASS")
    print("K |Omega> = 0: PASS")
    print("+/- modular spectral pairing: PASS")
