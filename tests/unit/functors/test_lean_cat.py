"""``LeanCat`` AST family algebraic laws."""
from __future__ import annotations

import pytest

from ehyp.functors.carrier_as_proof_lean import (
    LeanCalc, LeanCalcStep, LeanFile, LeanTactic, LeanTerm,
    LeanType,
)


# ─── LeanType monoidal ──────────────────────────────────────────────────────


def test_lean_type_unit_and_atom():
    assert LeanType.unit().kind == "unit"
    a = LeanType.atom("A")
    assert a.kind == "atom" and a.name == "A"


def test_lean_type_tensor_is_constructor():
    a, b, c = LeanType.atom("A"), LeanType.atom("B"), LeanType.atom("C")
    # Right-nested associativity is the constructor's default; structural
    # equality reflects that.
    left = (a @ b) @ c
    right = a @ (b @ c)
    assert left != right   # not strictly associative at the constructor level
    assert left.kind == right.kind == "tensor"


# ─── LeanTerm category ──────────────────────────────────────────────────────


def test_lean_term_compose_typecheck():
    A, B, C = LeanType.atom("A"), LeanType.atom("B"), LeanType.atom("C")
    f = LeanTerm(kind="box", name="f", dom=A, cod=B)
    g = LeanTerm(kind="box", name="g", dom=B, cod=C)
    h = f >> g
    assert h.dom == A and h.cod == C


def test_lean_term_flat_compose_dom_cod_mismatch_raises():
    """``flat_compose`` is the strict variant; ``>>`` is weakened to admit
    discopy's associativity-modulo layer joins (Lean kernel does the real check)."""
    A, B, C = LeanType.atom("A"), LeanType.atom("B"), LeanType.atom("C")
    f = LeanTerm(kind="box", name="f", dom=A, cod=B)
    bad = LeanTerm(kind="box", name="h", dom=C, cod=A)
    with pytest.raises(TypeError, match="flat_compose"):
        f.flat_compose(bad)


def test_lean_term_tensor_preserves_dom_cod_product():
    A, B, C, D = (LeanType.atom(x) for x in "ABCD")
    f = LeanTerm(kind="box", name="f", dom=A, cod=B)
    g = LeanTerm(kind="box", name="g", dom=C, cod=D)
    t = f @ g
    assert t.dom == A @ C and t.cod == B @ D


# ─── LeanCalc ───────────────────────────────────────────────────────────────


def test_lean_calc_then_appends_step():
    A = LeanType.atom("A")
    head = LeanTerm(kind="id", dom=A, cod=A)
    step = LeanCalcStep(target=head, justification=(LeanTactic("rfl"),))
    c = LeanCalc(head=head).then(step)
    assert c.steps == (step,)


# ─── LeanFile monoidal ─────────────────────────────────────────────────────


def test_lean_file_concat_dedups_imports():
    f1 = LeanFile(imports=("Mathlib.X", "Mathlib.Y"))
    f2 = LeanFile(imports=("Mathlib.Y", "Mathlib.Z"))
    out = f1 + f2
    assert out.imports == ("Mathlib.X", "Mathlib.Y", "Mathlib.Z")


def test_lean_file_concat_associative():
    f1 = LeanFile(imports=("A",))
    f2 = LeanFile(imports=("B",))
    f3 = LeanFile(imports=("C",))
    assert (f1 + f2) + f3 == f1 + (f2 + f3)


def test_lean_file_empty_is_left_right_identity():
    f = LeanFile(imports=("A",))
    e = LeanFile()
    assert e + f == f
    assert f + e == f
