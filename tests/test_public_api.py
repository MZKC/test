from sympy import symbols

from quantum_symbolic import bra, ket, simplify_expr
from quantum_symbolic.model import Bra, Ket


def test_public_api_exports_and_builders():
    i = symbols("i")

    assert ket(i) == Ket(i)
    assert bra(i) == Bra(i)
    assert simplify_expr(ket(i)) == Ket(i)
