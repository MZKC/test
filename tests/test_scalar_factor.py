from sympy import KroneckerDelta, symbols

from quantum_symbolic import bra, ket, simplify_expr


def test_scalar_times_inner_product_simplifies():
    a, i, j = symbols("a i j")
    expr = a * bra(i) * ket(j)
    assert simplify_expr(expr) == a * KroneckerDelta(i, j)
