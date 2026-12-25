"""Consistency tests for the finite-orbit ZEC algebra."""
from zec_algebra import OrbitModel


def test_nd_zero() -> None:
    model = OrbitModel(2, 2)
    v = model.vector([4, -7, 2, 9, 3, -8])
    zero = (0,) * model.dimension
    assert model.difference(model.norm(v)) == zero
    assert model.norm(model.difference(v)) == zero


def test_pair_orbit_no_h0_obstruction() -> None:
    model = OrbitModel(1, 0)
    for k in range(-5, 6):
        v = model.vector([k, k])
        assert model.is_invariant(v)
        assert model.is_norm_exact(v)
        assert model.norm(model.norm_preimage(v)) == v


def test_fixed_orbit_z2_obstruction() -> None:
    model = OrbitModel(0, 1)
    odd = model.vector([1])
    even = model.vector([2])
    assert model.is_invariant(odd)
    assert model.tate_h0_obstruction(odd) == (1,)
    assert not model.is_norm_exact(odd)
    assert model.tate_h0_obstruction(even) == (0,)
    assert model.is_norm_exact(even)
    assert model.norm(model.norm_preimage(even)) == even


def test_coker_coordinates() -> None:
    model = OrbitModel(1, 1)
    # (x,y,z) -> (x-y, z mod 2)
    assert model.ontic_quotient_class([7, 2, 5]) == ((5,), (1,))
    assert model.ontic_quotient_class([7, 2, 6]) == ((5,), (0,))


def test_mixed_exactness() -> None:
    model = OrbitModel(2, 2)
    exact = model.vector([3, 3, -4, -4, 8, -6])
    nonexact = model.vector([3, 3, -4, -4, 7, -6])
    assert model.is_norm_exact(exact)
    assert model.norm(model.norm_preimage(exact)) == exact
    assert model.is_invariant(nonexact)
    assert not model.is_norm_exact(nonexact)
    assert model.tate_h0_obstruction(nonexact) == (1, 0)


def test_pass02_tate_operator() -> None:
    from tate_pass02 import verify_nilpotent_tate_operator
    verify_nilpotent_tate_operator()


def test_pass02_halving() -> None:
    from tate_pass02 import verify_halving_kills_rational_residuals
    verify_halving_kills_rational_residuals()


def test_pass02_modular_mirror() -> None:
    from modular_mirror import verify
    result = verify()
    assert result["dimension"] == 9
    assert result["zero_modes"] == 3
    assert result["zero_mode_parity"] == 1


def test_pass03_classical_mirror() -> None:
    from pass03_classical_checks import run_all
    run_all()


def test_pass04_torsion_flux_obstruction() -> None:
    from pass04_torsion_flux import run_all
    run_all()


def run_all() -> None:
    tests = [
        test_nd_zero,
        test_pair_orbit_no_h0_obstruction,
        test_fixed_orbit_z2_obstruction,
        test_coker_coordinates,
        test_mixed_exactness,
        test_pass02_tate_operator,
        test_pass02_halving,
        test_pass02_modular_mirror,
        test_pass03_classical_mirror,
        test_pass04_torsion_flux_obstruction,
    ]
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print(f"{len(tests)} tests passed.")


if __name__ == "__main__":
    run_all()
