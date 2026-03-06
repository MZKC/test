from pathlib import Path


def test_readme_contains_minimal_usage_example():
    readme = Path("README.md")
    text = readme.read_text(encoding="utf-8")

    assert "from quantum_symbolic import bra, ket, simplify_expr" in text
    assert "KroneckerDelta(i, j)" in text
