from sympy import KroneckerDelta, Mul

from .model import Bra, Ket


def rewrite_bra_ket(expr):
    if not getattr(expr, "is_Mul", False):
        return expr

    factors = list(expr.args)
    for idx in range(len(factors) - 1):
        left, right = factors[idx], factors[idx + 1]
        if isinstance(left, Bra) and isinstance(right, Ket):
            replacement = KroneckerDelta(left.args[0], right.args[0])
            new_factors = factors[:idx] + [replacement] + factors[idx + 2 :]
            return Mul(*new_factors)
    return expr


def apply_rules(expr):
    return rewrite_bra_ket(expr)
