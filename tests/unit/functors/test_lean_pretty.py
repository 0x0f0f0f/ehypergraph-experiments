"""``to_source`` produces well-formed Lean text."""
from __future__ import annotations


import pytest
from discopy.monoidal import Box, Ty

from ehyp.functors.carrier_as_proof_lean import (
    LeanFile, check, emit, lean_available, to_source,
)


def test_to_source_emits_valid_lean_imports():
    f = LeanFile(imports=("Mathlib.CategoryTheory.Monoidal.Category",))
    out = to_source(f)
    assert out.startswith("import Mathlib.CategoryTheory.Monoidal.Category")


def test_to_source_includes_theorem_keyword():
    a = Ty("A")
    b = Ty("B")
    f = Box("f", a, b)
    file_node = emit("comm_thm", doctrine="monoidal", lhs=f, rhs=f)
    src = to_source(file_node)
    assert "theorem comm_thm" in src


def test_emit_includes_doctrine_header():
    a = Ty("A")
    f = Box("f", a, a)
    file_node = emit("trivial", doctrine="symmetric", lhs=f, rhs=f)
    src = to_source(file_node)
    assert "Braided" in src   # symmetric doctrine header


def test_check_offline_returns_none():
    """Without ``EHYP_LEAN_LIVE=1`` the check is a no-op."""
    src = "theorem t : Unit := PUnit.unit"
    if not lean_available():
        assert check(src) is None
    else:
        pytest.skip("EHYP_LEAN_LIVE is set; offline branch not testable here")
