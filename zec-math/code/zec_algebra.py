"""Finite free-orbit toy model for the Zero-Excitation Cosmology algebra.

A basis is split into:
  paired orbits:  e_i+ <-> e_i-
  fixed orbits:   f_j -> f_j

For A free abelian on this basis and Theta the orbit involution:
  coker(1+Theta) ~= Z^p (+) (Z/2)^f
  Hhat^0(C2,A)   ~= (Z/2)^f

This is a toy algebraic model, not a physical cosmology.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Tuple

Vector = Tuple[int, ...]


@dataclass(frozen=True)
class OrbitModel:
    paired_orbits: int
    fixed_orbits: int

    def __post_init__(self) -> None:
        if self.paired_orbits < 0 or self.fixed_orbits < 0:
            raise ValueError("orbit counts must be nonnegative")

    @property
    def dimension(self) -> int:
        return 2 * self.paired_orbits + self.fixed_orbits

    def vector(self, values: Iterable[int]) -> Vector:
        v = tuple(int(x) for x in values)
        if len(v) != self.dimension:
            raise ValueError(f"expected {self.dimension} entries, got {len(v)}")
        return v

    def theta(self, v: Iterable[int]) -> Vector:
        v = self.vector(v)
        out = list(v)
        for i in range(self.paired_orbits):
            j = 2 * i
            out[j], out[j + 1] = v[j + 1], v[j]
        # Fixed coordinates are unchanged.
        return tuple(out)

    @staticmethod
    def add(a: Vector, b: Vector) -> Vector:
        if len(a) != len(b):
            raise ValueError("dimension mismatch")
        return tuple(x + y for x, y in zip(a, b))

    @staticmethod
    def sub(a: Vector, b: Vector) -> Vector:
        if len(a) != len(b):
            raise ValueError("dimension mismatch")
        return tuple(x - y for x, y in zip(a, b))

    def norm(self, v: Iterable[int]) -> Vector:
        """N(v) = v + Theta(v)."""
        v = self.vector(v)
        return self.add(v, self.theta(v))

    def difference(self, v: Iterable[int]) -> Vector:
        """D(v) = v - Theta(v)."""
        v = self.vector(v)
        return self.sub(v, self.theta(v))

    def is_invariant(self, v: Iterable[int]) -> bool:
        return all(x == 0 for x in self.difference(v))

    def is_anti_invariant(self, v: Iterable[int]) -> bool:
        return all(x == 0 for x in self.norm(v))

    def ontic_quotient_class(self, v: Iterable[int]) -> tuple[tuple[int, ...], tuple[int, ...]]:
        """Coordinates in coker(N) ~= Z^p (+) (Z/2)^f.

        On each paired orbit, relation e+ + e- = 0 leaves x-y.
        On each fixed orbit, relation 2f = 0 leaves parity.
        """
        v = self.vector(v)
        free = []
        for i in range(self.paired_orbits):
            j = 2 * i
            free.append(v[j] - v[j + 1])
        start = 2 * self.paired_orbits
        torsion = [v[start + j] % 2 for j in range(self.fixed_orbits)]
        return tuple(free), tuple(torsion)

    def tate_h0_obstruction(self, v: Iterable[int]) -> tuple[int, ...]:
        """Return the Hhat^0 obstruction bits for an invariant vector.

        In this free permutation model the obstruction is exactly the parity
        of fixed-orbit coordinates. Two-element orbit components are always norms.
        """
        v = self.vector(v)
        if not self.is_invariant(v):
            raise ValueError("Hhat^0 obstruction is defined here for invariant totals")
        start = 2 * self.paired_orbits
        return tuple(v[start + j] % 2 for j in range(self.fixed_orbits))

    def is_norm_exact(self, v: Iterable[int]) -> bool:
        v = self.vector(v)
        if not self.is_invariant(v):
            return False
        return not any(self.tate_h0_obstruction(v))

    def norm_preimage(self, v: Iterable[int]) -> Vector:
        """Construct u with N(u)=v when v is norm-exact."""
        v = self.vector(v)
        if not self.is_norm_exact(v):
            raise ValueError("vector is not norm-exact")
        u = [0] * self.dimension
        for i in range(self.paired_orbits):
            j = 2 * i
            # Invariance guarantees v[j] == v[j+1].
            u[j] = v[j]
            u[j + 1] = 0
        start = 2 * self.paired_orbits
        for j in range(self.fixed_orbits):
            u[start + j] = v[start + j] // 2
        result = tuple(u)
        assert self.norm(result) == v
        return result

    def structure_summary(self) -> str:
        return (
            f"coker(1+Theta) ~= Z^{self.paired_orbits} + "
            f"(Z/2)^{self.fixed_orbits}; "
            f"Hhat^0(C2,A) ~= (Z/2)^{self.fixed_orbits}"
        )


if __name__ == "__main__":
    model = OrbitModel(paired_orbits=2, fixed_orbits=1)
    print(model.structure_summary())

    exact_total = model.vector([3, 3, -5, -5, 4])
    residual_total = model.vector([3, 3, -5, -5, 3])

    print("exact total:", exact_total)
    print("  invariant:", model.is_invariant(exact_total))
    print("  Hhat^0 obstruction:", model.tate_h0_obstruction(exact_total))
    print("  norm-exact:", model.is_norm_exact(exact_total))
    print("  preimage:", model.norm_preimage(exact_total))

    print("residual total:", residual_total)
    print("  invariant:", model.is_invariant(residual_total))
    print("  Hhat^0 obstruction:", model.tate_h0_obstruction(residual_total))
    print("  norm-exact:", model.is_norm_exact(residual_total))
