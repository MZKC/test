# Minimal Quantum Symbolic Engine Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a minimal Python library that represents symbolic bras/kets and simplifies basic inner products using `sympy`.

**Architecture:** Use `sympy` as the symbolic core with noncommutative function objects (`Bra`, `Ket`, optional `Op`) in a small model module. Implement a tiny rewrite-rule module for v1 algebra identities and a deterministic fixed-point simplifier that repeatedly applies rules until convergence or iteration limit. Expose only a small public API (`bra`, `ket`, `op`, `simplify_expr`) to keep implementation cost low.

**Tech Stack:** Python 3.12+, `sympy`, `pytest`

---

**Execution Guidance:** Apply `@test-driven-development` and `@verification-before-completion` for each task. Keep scope strict (YAGNI): no parser, no circuit simulator, no measurement model in v1.

### Task 1: Project Skeleton + Public API Stubs

**Files:**
- Create: `pyproject.toml`
- Create: `src/quantum_symbolic/__init__.py`
- Create: `src/quantum_symbolic/model.py`
- Create: `src/quantum_symbolic/simplify.py`
- Create: `tests/test_public_api.py`

**Step 1: Write the failing test**

```python
# tests/test_public_api.py
from sympy import symbols

from quantum_symbolic import bra, ket, simplify_expr
from quantum_symbolic.model import Bra, Ket


def test_public_api_exports_and_builders():
    i = symbols("i")

    assert ket(i) == Ket(i)
    assert bra(i) == Bra(i)
    assert simplify_expr(ket(i)) == Ket(i)
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_public_api.py::test_public_api_exports_and_builders -v`  
Expected: FAIL with `ModuleNotFoundError: No module named 'quantum_symbolic'`

**Step 3: Write minimal implementation**

```toml
# pyproject.toml
[build-system]
requires = ["setuptools>=68", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "quantum-symbolic"
version = "0.1.0"
description = "Minimal symbolic quantum algebra engine"
requires-python = ">=3.12"
dependencies = ["sympy>=1.12"]

[project.optional-dependencies]
dev = ["pytest>=8.0"]

[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests"]
```

```python
# src/quantum_symbolic/model.py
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
```

```python
# src/quantum_symbolic/simplify.py
def simplify_expr(expr, max_iterations=8):
    return expr
```

```python
# src/quantum_symbolic/__init__.py
from .model import Bra, Ket, Op, bra, ket, op
from .simplify import simplify_expr

__all__ = ["Bra", "Ket", "Op", "bra", "ket", "op", "simplify_expr"]
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_public_api.py::test_public_api_exports_and_builders -v`  
Expected: PASS

**Step 5: Commit**

```bash
git add pyproject.toml src/quantum_symbolic/__init__.py src/quantum_symbolic/model.py src/quantum_symbolic/simplify.py tests/test_public_api.py
git commit -m "chore: bootstrap minimal quantum symbolic package"
```

### Task 2: Inner Product Rewrite Rule

**Files:**
- Create: `src/quantum_symbolic/rules.py`
- Modify: `src/quantum_symbolic/simplify.py`
- Create: `tests/test_inner_product.py`

**Step 1: Write the failing test**

```python
# tests/test_inner_product.py
from sympy import KroneckerDelta, symbols

from quantum_symbolic import bra, ket, simplify_expr


def test_bra_ket_rewrites_to_kronecker_delta():
    i, j = symbols("i j")
    expr = bra(i) * ket(j)
    assert simplify_expr(expr) == KroneckerDelta(i, j)
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_inner_product.py::test_bra_ket_rewrites_to_kronecker_delta -v`  
Expected: FAIL because expression remains `Bra(i)*Ket(j)`

**Step 3: Write minimal implementation**

```python
# src/quantum_symbolic/rules.py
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
```

```python
# src/quantum_symbolic/simplify.py
from .rules import apply_rules


def simplify_expr(expr, max_iterations=8):
    current = expr
    for _ in range(max_iterations):
        nxt = apply_rules(current)
        if nxt == current:
            break
        current = nxt
    return current
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_inner_product.py::test_bra_ket_rewrites_to_kronecker_delta -v`  
Expected: PASS

**Step 5: Commit**

```bash
git add src/quantum_symbolic/rules.py src/quantum_symbolic/simplify.py tests/test_inner_product.py
git commit -m "feat: rewrite bra-ket products to Kronecker deltas"
```

### Task 3: Scalar-Prefactor Handling in Products

**Files:**
- Modify: `src/quantum_symbolic/rules.py`
- Create: `tests/test_scalar_factor.py`

**Step 1: Write the failing test**

```python
# tests/test_scalar_factor.py
from sympy import KroneckerDelta, symbols

from quantum_symbolic import bra, ket, simplify_expr


def test_scalar_times_inner_product_simplifies():
    a, i, j = symbols("a i j")
    expr = a * bra(i) * ket(j)
    assert simplify_expr(expr) == a * KroneckerDelta(i, j)
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_scalar_factor.py::test_scalar_times_inner_product_simplifies -v`  
Expected: FAIL because current rule only matches exactly two factors

**Step 3: Write minimal implementation**

```python
# src/quantum_symbolic/rules.py (replace rewrite_bra_ket)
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
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_scalar_factor.py::test_scalar_times_inner_product_simplifies -v`  
Expected: PASS

**Step 5: Commit**

```bash
git add src/quantum_symbolic/rules.py tests/test_scalar_factor.py
git commit -m "feat: support scalar-prefactor bra-ket simplification"
```

### Task 4: Stabilize Simplifier Behavior

**Files:**
- Modify: `src/quantum_symbolic/simplify.py`
- Create: `tests/test_simplifier_behavior.py`

**Step 1: Write the failing test**

```python
# tests/test_simplifier_behavior.py
from sympy import KroneckerDelta, symbols

from quantum_symbolic import bra, ket, simplify_expr


def test_simplify_is_idempotent():
    i, j = symbols("i j")
    first = simplify_expr(bra(i) * ket(j))
    second = simplify_expr(first)
    assert second == first == KroneckerDelta(i, j)


def test_simplify_accepts_iteration_cap():
    i, j = symbols("i j")
    result = simplify_expr(bra(i) * ket(j), max_iterations=1)
    assert result == KroneckerDelta(i, j)
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_simplifier_behavior.py -v`  
Expected: FAIL if function ignores/incorrectly uses `max_iterations`

**Step 3: Write minimal implementation**

```python
# src/quantum_symbolic/simplify.py
from .rules import apply_rules


def simplify_expr(expr, max_iterations=8):
    if max_iterations < 1:
        raise ValueError("max_iterations must be >= 1")

    current = expr
    for _ in range(max_iterations):
        nxt = apply_rules(current)
        if nxt == current:
            return current
        current = nxt
    return current
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_simplifier_behavior.py -v`  
Expected: PASS

**Step 5: Commit**

```bash
git add src/quantum_symbolic/simplify.py tests/test_simplifier_behavior.py
git commit -m "refactor: make simplifier deterministic and bounded"
```

### Task 5: Documentation + Full Test Verification

**Files:**
- Create: `README.md`
- Modify: `tests/test_public_api.py`

**Step 1: Write the failing test**

```python
# tests/test_public_api.py (add)
from sympy import KroneckerDelta, symbols

from quantum_symbolic import bra, ket, simplify_expr


def test_readme_level_usage_example():
    i, j = symbols("i j")
    expr = bra(i) * ket(j)
    assert simplify_expr(expr) == KroneckerDelta(i, j)
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_public_api.py::test_readme_level_usage_example -v`  
Expected: FAIL until docs/API are aligned with actual behavior

**Step 3: Write minimal implementation**

```markdown
# README.md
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
```

**Step 4: Run test to verify it passes**

Run: `pytest -v`  
Expected: ALL PASS

**Step 5: Commit**

```bash
git add README.md tests/test_public_api.py
git commit -m "docs: add minimal usage guide and verify example behavior"
```

### Final Verification Checklist

1. Run: `pytest -v` and confirm all tests pass.
2. Run: `python -m pip check` and confirm dependency consistency.
3. Run: `git log --oneline -n 5` and confirm task-scoped commits exist.

