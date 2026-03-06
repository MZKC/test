from sympy import KroneckerDelta

from .model import Bra, Ket


def rewrite_bra_ket(expr):
    return expr.replace(
        lambda e: getattr(e, "is_Mul", False)
        and len(e.args) == 2
        and isinstance(e.args[0], Bra)
        and isinstance(e.args[1], Ket),
        lambda e: KroneckerDelta(e.args[0].args[0], e.args[1].args[0]),
    )


def apply_rules(expr):
    return rewrite_bra_ket(expr)
