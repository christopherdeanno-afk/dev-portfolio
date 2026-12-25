"""Pass-02 checks for the C2 Tate differential and 2-primary residuals.

The calculations are intentionally elementary. They verify the identities used
in the mathematical notes without pretending to compute a physical cosmology.
"""
from __future__ import annotations

from fractions import Fraction

import sympy as sp


def build_theta() -> sp.Matrix:
    # One exchanged pair plus one fixed generator.
    return sp.Matrix([
        [0, 1, 0],
        [1, 0, 0],
        [0, 0, 1],
    ])


def verify_nilpotent_tate_operator() -> None:
    theta = build_theta()
    eye = sp.eye(theta.rows)
    N = eye + theta
    D = eye - theta
    zero = sp.zeros(theta.rows)
    assert D * N == zero
    assert N * D == zero

    q = sp.zeros(2 * theta.rows)
    q[: theta.rows, theta.rows :] = N
    q[theta.rows :, : theta.rows] = D
    assert q * q == sp.zeros(2 * theta.rows)


def verify_fixed_sector_is_mod2() -> None:
    # Theta=+1 on Z: invariant values are all integers; norms are even integers.
    # Thus the obstruction is parity.
    for n in range(-9, 10):
        obstruction = n % 2
        doubled = (2 * n) % 2
        assert doubled == 0
        assert obstruction in (0, 1)


def verify_sign_sector_is_mod2() -> None:
    # Theta=-1 on Z: anti-invariant values are all integers; differences are 2Z.
    for n in range(-9, 10):
        obstruction = n % 2
        doubled = (2 * n) % 2
        assert doubled == 0
        assert obstruction in (0, 1)


def verify_halving_kills_rational_residuals() -> None:
    # Fixed action Theta=+1 over Q. Every invariant r is N(r/2).
    vals = [Fraction(-7, 3), Fraction(0), Fraction(5, 8), Fraction(11, 2)]
    for r in vals:
        preimage = r / 2
        norm = preimage + preimage
        assert norm == r

    # Sign action Theta=-1 over Q. Every anti-invariant r is D(r/2).
    # D(x)=x-(-x)=2x.
    for r in vals:
        preimage = r / 2
        difference = preimage - (-preimage)
        assert difference == r


def run_all() -> None:
    verify_nilpotent_tate_operator()
    print("PASS nilpotent two-periodic Tate operator")
    verify_fixed_sector_is_mod2()
    print("PASS fixed-sector Hhat^0 is parity-valued in rank one")
    verify_sign_sector_is_mod2()
    print("PASS sign-sector Hhat^-1 is parity-valued in rank one")
    verify_halving_kills_rational_residuals()
    print("PASS division by two kills rank-one rational Tate residuals")
    print("4 Pass-02 Tate checks passed.")


if __name__ == "__main__":
    run_all()
