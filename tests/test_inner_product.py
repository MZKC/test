from sympy import KroneckerDelta, symbols

from quantum_symbolic import bra, ket, simplify_expr


def test_bra_ket_rewrites_to_kronecker_delta():
    i, j = symbols("i j")
    expr = bra(i) * ket(j)
    assert simplify_expr(expr) == KroneckerDelta(i, j)
