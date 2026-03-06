from sympy import Function, sympify


class Ket(Function):
    nargs = 1
    is_commutative = False


class Bra(Function):
    nargs = 1
    is_commutative = False


class Op(Function):
    nargs = 1
    is_commutative = False


def ket(label):
    return Ket(sympify(label))


def bra(label):
    return Bra(sympify(label))


def op(label):
    return Op(sympify(label))
