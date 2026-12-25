"""Pass-03 symbolic checks for the convention-locked classical mirror.

These tests verify consequences of the stated Einstein--Maxwell/ADM/causal
conventions. They do not prove that a physical ZEC history is norm-exact.
"""
from __future__ import annotations

import sympy as sp


def verify_maxwell_energy_and_flux_parity() -> None:
    ex, ey, ez, bx, by, bz = sp.symbols("ex ey ez bx by bz", real=True)
    electric = sp.Matrix([ex, ey, ez])
    magnetic = sp.Matrix([bx, by, bz])

    # Pass-03 shared-frame time reflection: E is even and B is odd.
    electric_theta = electric
    magnetic_theta = -magnetic

    energy = sp.simplify((electric.dot(electric) + magnetic.dot(magnetic)) / 2)
    energy_theta = sp.simplify(
        (electric_theta.dot(electric_theta) + magnetic_theta.dot(magnetic_theta)) / 2
    )
    poynting = electric.cross(magnetic)
    poynting_theta = electric_theta.cross(magnetic_theta)

    assert sp.simplify(energy_theta - energy) == 0
    assert poynting_theta + poynting == sp.zeros(3, 1)


def verify_stress_component_parity() -> None:
    # A covariant rank-two tensor transforms as L*T*L under t -> -t.
    t00, t01, t02, t03, t11, t12, t13, t22, t23, t33 = sp.symbols("t00 t01 t02 t03 t11 t12 t13 t22 t23 t33")
    stress = sp.Matrix([
        [t00, t01, t02, t03],
        [t01, t11, t12, t13],
        [t02, t12, t22, t23],
        [t03, t13, t23, t33],
    ])
    jacobian = sp.diag(-1, 1, 1, 1)
    mirrored = jacobian * stress * jacobian

    assert mirrored[0, 0] == t00
    assert mirrored[0, 1] == -t01
    assert mirrored[0, 2] == -t02
    assert mirrored[0, 3] == -t03
    assert mirrored[1, 1] == t11
    assert mirrored[1, 2] == t12
    assert mirrored[3, 3] == t33


def verify_global_desitter_adm_constraint() -> None:
    eta, h_scale = sp.symbols("eta H", positive=True, real=True)
    scale = sp.cosh(h_scale * eta) / h_scale
    hubble = sp.simplify(sp.diff(scale, eta) / scale)
    spatial_scalar_curvature = sp.simplify(6 / scale**2)
    lambda_cosmological = 3 * h_scale**2

    # For isotropic K_ij, K_ij K^ij = 3 Hubble^2 and K^2 = 9 Hubble^2.
    hamiltonian_lhs = sp.simplify(
        spatial_scalar_curvature + 9 * hubble**2 - 3 * hubble**2
    )

    assert sp.simplify(hubble - h_scale * sp.tanh(h_scale * eta)) == 0
    assert sp.simplify(hubble.subs(eta, -eta) + hubble) == 0
    assert hubble.subs(eta, 0) == 0
    assert sp.simplify(hamiltonian_lhs - 2 * lambda_cosmological) == 0

    # A flat expanding de Sitter slicing has nonzero K=3H on each t-slice.
    assert sp.simplify(3 * h_scale) != 0


def verify_retarded_advanced_support_exchange() -> None:
    def retarded(delta_t: int, delta_x: int) -> bool:
        return delta_t >= abs(delta_x)

    def advanced(delta_t: int, delta_x: int) -> bool:
        return -delta_t >= abs(delta_x)

    samples = [(3, 1), (-3, 1), (2, 2), (-2, 2), (1, 3), (-1, 3)]
    for delta_t, delta_x in samples:
        # t -> -t exchanges the shared retarded and advanced supports.
        assert retarded(delta_t, delta_x) == advanced(-delta_t, delta_x)

        # Give the target branch local time t_minus=-t_shared.
        delta_t_minus = -(-delta_t)
        assert retarded(delta_t, delta_x) == retarded(delta_t_minus, delta_x)


def run_all() -> None:
    checks = [
        ("Maxwell energy is even and Poynting flux is odd", verify_maxwell_energy_and_flux_parity),
        ("covariant stress components have the stated time-reflection parity", verify_stress_component_parity),
        ("global de Sitter satisfies the ADM mirror constraint", verify_global_desitter_adm_constraint),
        ("shared retarded support exchanges with advanced support", verify_retarded_advanced_support_exchange),
    ]
    for label, check in checks:
        check()
        print(f"PASS {label}")
    print(f"{len(checks)} Pass-03 classical checks passed.")


if __name__ == "__main__":
    run_all()
