import pytest
from sympy import KroneckerDelta, symbols

from quantum_symbolic import bra, ket, simplify_expr


def test_simplify_is_idempotent():
    i, j = symbols("i j")
    first = simplify_expr(bra(i) * ket(j))
    second = simplify_expr(first)
    assert second == first == KroneckerDelta(i, j)


def test_simplify_rejects_non_positive_iteration_cap():
    i, j = symbols("i j")
    with pytest.raises(ValueError):
        simplify_expr(bra(i) * ket(j), max_iterations=0)
