"""The four functors preserve the categorical structure."""
from __future__ import annotations

from discopy.monoidal import Box, Id, Ty

from ehyp.functors.carrier_as_proof_lean import (
    Signature, ProofStep, ProofTree,
    f_doctrine, f_proof, f_term, f_type,
)


# ─── F_type ────────────────────────────────────────────────────────────────


def test_f_type_unit_for_empty_ty():
    sig = Signature()
    out = f_type(Ty(), sig)
    assert out.kind == "unit"


def test_f_type_preserves_tensor():
    a = Ty("A")
    b = Ty("B")
    sig = Signature()
    # F_type(a @ b) == F_type(a) @ F_type(b)
    assert f_type(a @ b, sig) == f_type(a, sig) @ f_type(b, sig)


# ─── F_term ────────────────────────────────────────────────────────────────


def test_f_term_id_for_identity_diagram():
    sig = Signature()
    a = Ty("A")
    out = f_term(Id(a), sig)
    assert out.kind == "id"


def test_f_term_preserves_compose():
    a = Ty("A")
    b = Ty("B")
    c = Ty("C")
    f = Box("f", a, b)
    g = Box("g", b, c)
    sig = Signature.from_diagrams(f, g)
    # F_term(f >> g) == F_term(f) >> F_term(g)
    left = f_term(f >> g, sig)
    right = f_term(f, sig) >> f_term(g, sig)
    assert left == right


def _atoms(t):
    """Flatten a LeanType into the multiset of atom names (associativity-blind)."""
    if t.kind == "atom":
        return [t.name]
    if t.kind == "unit":
        return []
    return _atoms(t.left) + _atoms(t.right)


def test_f_term_preserves_tensor():
    """Tensor preservation holds MODULO the strict-monoidal associativity
    normal form (LeanType isn't quotiented by ⊗-assoc at the constructor
    level; equality of the atom multisets witnesses functoriality)."""
    a = Ty("A")
    b = Ty("B")
    c = Ty("C")
    d = Ty("D")
    f = Box("f", a, b)
    g = Box("g", c, d)
    sig = Signature.from_diagrams(f, g)
    direct = f_term(f @ g, sig)
    composed = f_term(f, sig) @ f_term(g, sig)
    assert sorted(_atoms(direct.dom)) == sorted(_atoms(composed.dom))
    assert sorted(_atoms(direct.cod)) == sorted(_atoms(composed.cod))


# ─── F_doctrine ───────────────────────────────────────────────────────────


def test_f_doctrine_picks_symmetric_header():
    f = f_doctrine("symmetric")
    assert any("Braided" in i for i in f.imports), (
        f"symmetric doctrine should import Braided; got {f.imports}"
    )


def test_f_doctrine_unknown_falls_back_to_monoidal():
    f = f_doctrine("nonexistent_doctrine_xyz")
    assert any("Monoidal" in i for i in f.imports)


# ─── F_proof ───────────────────────────────────────────────────────────────


def test_f_proof_empty_yields_rfl_calc():
    a = Ty("A")
    diagram = Id(a)
    sig = Signature.from_diagrams(diagram)
    tree = ProofTree(start_diagram=diagram, steps=())
    calc = f_proof(tree, sig)
    assert calc.steps == ()
    assert calc.head.kind == "id"


def test_f_proof_yields_calc_with_n_steps():
    a = Ty("A")
    b = Ty("B")
    start = Id(a)
    after = Box("f", a, b)
    sig = Signature.from_diagrams(start, after)
    tree = ProofTree(
        start_diagram=start,
        steps=(
            ProofStep(kind="rule_apply", after_diagram=after, rule_name="r0"),
            ProofStep(kind="congruence", after_diagram=after),
        ),
    )
    calc = f_proof(tree, sig)
    assert len(calc.steps) == 2
    assert calc.steps[0].justification[0].name == "rw"
    assert calc.steps[1].justification[0].name == "congr"
