# quantum-symbolic

Minimal symbolic quantum algebra engine built on Sympy.

## Install

```bash
pip install -e ".[dev]"
```

## Example

```python
from sympy import symbols
from quantum_symbolic import bra, ket, simplify_expr

i, j = symbols("i j")
expr = bra(i) * ket(j)
print(simplify_expr(expr))  # KroneckerDelta(i, j)
```
