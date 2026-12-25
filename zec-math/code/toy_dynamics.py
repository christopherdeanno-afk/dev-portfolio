"""Symbolic verification of the doubled ZEC oscillator toy model."""
from __future__ import annotations

import sympy as sp

q_p, p_p, q_m, p_m, mass, omega = sp.symbols(
    "q_plus p_plus q_minus p_minus m omega", nonzero=True
)

H_p = p_p**2 / (2 * mass) + sp.Rational(1, 2) * mass * omega**2 * q_p**2
H_m = p_m**2 / (2 * mass) + sp.Rational(1, 2) * mass * omega**2 * q_m**2
C = sp.expand(H_p - H_m)

# Hamilton equations on the ordinary product symplectic space.
dq_p_dlam = sp.diff(C, p_p)
dp_p_dlam = -sp.diff(C, q_p)
dq_m_dlam = sp.diff(C, p_m)
dp_m_dlam = -sp.diff(C, q_m)

# Since t_minus = -lambda, d/dt_minus = -d/dlambda.
dq_m_dtminus = sp.simplify(-dq_m_dlam)
dp_m_dtminus = sp.simplify(-dp_m_dlam)

# Swap the branches: Theta(C) should equal -C.
C_swapped = sp.expand(C.xreplace({q_p: q_m, p_p: p_m, q_m: q_p, p_m: p_p}))

print("Constraint C = H_plus - H_minus")
print("C =", C)
print()
print("lambda-flow:")
print("dq_plus/dlambda =", dq_p_dlam)
print("dp_plus/dlambda =", dp_p_dlam)
print("dq_minus/dlambda =", dq_m_dlam)
print("dp_minus/dlambda =", dp_m_dlam)
print()
print("minus-branch local time t_minus = -lambda:")
print("dq_minus/dt_minus =", dq_m_dtminus)
print("dp_minus/dt_minus =", dp_m_dtminus)
print()
print("Theta(C) + C simplifies to:", sp.simplify(C_swapped + C))

assert sp.simplify(dq_p_dlam - p_p / mass) == 0
assert sp.simplify(dp_p_dlam + mass * omega**2 * q_p) == 0
assert sp.simplify(dq_m_dtminus - p_m / mass) == 0
assert sp.simplify(dp_m_dtminus + mass * omega**2 * q_m) == 0
assert sp.simplify(C_swapped + C) == 0
print("All symbolic checks passed.")
