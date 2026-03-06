from .rules import apply_rules


def simplify_expr(expr, max_iterations=8):
    if max_iterations < 1:
        raise ValueError("max_iterations must be >= 1")

    current = expr
    for _ in range(max_iterations):
        nxt = apply_rules(current)
        if nxt == current:
            break
        current = nxt
    return current
