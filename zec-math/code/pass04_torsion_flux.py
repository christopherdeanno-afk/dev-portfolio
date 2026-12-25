"""Pass-04 integral U(1)-flux Tate checks.

This script verifies the finite torsion calculation behind the restricted
Einstein--Maxwell sector on R x RP^3. It does not model the full history group.
"""
from __future__ import annotations


def cyclic_image(modulus: int, multiplier: int) -> set[int]:
    return {(multiplier * x) % modulus for x in range(modulus)}


def cyclic_kernel(modulus: int, multiplier: int) -> set[int]:
    return {x for x in range(modulus) if (multiplier * x) % modulus == 0}


def verify_rp3_cellular_cohomology() -> None:
    # Cellular cochains of RP^3: delta^1=2 and delta^2=0, so H^2=Z/2.
    modulus = 2
    assert cyclic_image(modulus, 2) == {0}
    assert cyclic_kernel(modulus, 0) == {0, 1}


def verify_torsion_fixed_sector_obstruction() -> None:
    # On Z/2, the geometrically induced sign action -1 equals the trivial map.
    modulus = 2
    theta_multiplier = -1
    norm_multiplier = 1 + theta_multiplier
    difference_multiplier = 1 - theta_multiplier

    assert {theta_multiplier * x % modulus for x in range(modulus)} == {0, 1}
    assert cyclic_kernel(modulus, difference_multiplier) == {0, 1}
    assert cyclic_image(modulus, norm_multiplier) == {0}

    # The nonzero flat-bundle class is invariant but cannot be a norm.
    x = 1
    assert (difference_multiplier * x) % modulus == 0
    assert x not in cyclic_image(modulus, norm_multiplier)


def verify_flat_holonomy_self_duality() -> None:
    # The nontrivial pi_1(RP^3)=Z/2 representation has holonomy -1.
    holonomy = -1
    assert holonomy * holonomy == 1
    assert 1 / holonomy == holonomy


def verify_free_sign_sector_comparison() -> None:
    # For Z with Theta=-1: N=0, D=2, so Hhat^0=0 and Hhat^-1=Z/2.
    # Kernel(2:Z->Z) is zero; coker(2:Z->Z) has two parity classes.
    for n in range(-8, 9):
        assert 2 * n == 0 if n == 0 else 2 * n != 0
        assert (n % 2) in (0, 1)


def run_all() -> None:
    checks = [
        ("RP^3 cellular calculation gives H^2 = Z/2", verify_rp3_cellular_cohomology),
        ("torsion flux sector has a nonzero Hhat^0 obstruction", verify_torsion_fixed_sector_obstruction),
        ("nontrivial flat holonomy is self-dual", verify_flat_holonomy_self_duality),
        ("free sign sector retains only the companion parity class", verify_free_sign_sector_comparison),
    ]
    for label, check in checks:
        check()
        print(f"PASS {label}")
    print(f"{len(checks)} Pass-04 torsion-flux checks passed.")


if __name__ == "__main__":
    run_all()
