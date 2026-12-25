"""Rank-one C2 Tate toy calculations.

For A=Z, the only Z-linear involutions are Theta=+1 and Theta=-1.
This script prints the resulting Hhat^0 and Hhat^-1 structures.
"""


def describe(theta_sign: int) -> str:
    if theta_sign not in (-1, 1):
        raise ValueError("theta_sign must be +1 or -1")
    if theta_sign == 1:
        return (
            "Theta=+1: N=2, D=0, Hhat^0 = Z/2Z, Hhat^-1 = 0"
        )
    return (
        "Theta=-1: N=0, D=2, Hhat^0 = 0, Hhat^-1 = Z/2Z"
    )


if __name__ == "__main__":
    print(describe(+1))
    print(describe(-1))
