"""Unit tests for verbs as arrows in the lazy Metalanguage category.

There is no ``Deferred`` wrapper. Verbs are ``discopy.monoidal.Box`` subclasses;
a verb chain is a ``discopy.Diagram`` composed with ``>>`` (lazy, drawable,
inert); ``Metalanguage.eval`` is the lone crossing to eager evaluation.
"""
from __future__ import annotations

import discopy.symmetric as sym

from ehyp.core import SYMMETRIC
from ehyp.rewrite import bind
from ehyp.rewrite._verbs import (
    BoolT,
    CarrierT,
    Explain,
    ProofT,
    Saturate,
    VerbBox,
)
from ehyp.theories.symmetric import axioms as _sym_axioms


class TestVerbBoxes:
    def test_verbs_are_discopy_boxes_with_typed_dom_cod(self):
        R = bind(sym)
        sat = R.saturate(_sym_axioms, sym.Id(sym.Ty("A")), sym.Id(sym.Ty("A")))
        assert isinstance(sat, Saturate) and isinstance(sat, VerbBox)
        assert sat.dom == sym.Ty() and sat.cod == CarrierT
        assert R.explain().dom == CarrierT and R.explain().cod == ProofT
        assert R.verify().dom == ProofT and R.verify().cod == BoolT

    def test_chain_is_a_lazy_diagram_that_typechecks(self):
        """The cods chain (Ty()→CarrierT→ProofT→BoolT) so ``>>`` composes; the
        result is a discopy.Diagram and NOTHING is evaluated."""
        R = bind(sym)
        A, B = sym.Ty("A"), sym.Ty("B")
        chain = (R.saturate(_sym_axioms, sym.Swap(A, B) >> sym.Swap(B, A), sym.Id(A @ B))
                 >> R.explain() >> R.verify())
        assert [type(b).__name__ for b in chain.boxes] == ["Saturate", "Explain", "Verify"]
        assert chain.dom == sym.Ty() and chain.cod == BoolT

    def test_chain_is_drawable(self, tmp_path):
        R = bind(sym)
        A = sym.Ty("A")
        chain = R.saturate(_sym_axioms, sym.Id(A), sym.Id(A)) >> Explain()
        chain.draw(path=str(tmp_path / "chain.png"))   # no exception = pass


class TestEval:
    """``Metalanguage.eval`` — the lone LAZY→EAGER crossing."""

    def test_eval_proves_swap_involution(self):
        R = bind(sym)
        A, B = sym.Ty("A"), sym.Ty("B")
        chain = (R.saturate(_sym_axioms, sym.Swap(A, B) >> sym.Swap(B, A),
                            sym.Id(A @ B), enrichment=SYMMETRIC)
                 >> R.explain() >> R.verify())
        carrier, proof, verdict = R.eval(chain)
        assert proof is not None        # swap absorbed ⇒ a (refl) proof exists
        assert verdict is True          # verified

    def test_eval_extract_returns_discopy_diagram(self):
        R = bind(sym)
        A, B = sym.Ty("A"), sym.Ty("B")
        chain = (R.saturate(_sym_axioms, sym.Swap(A, B) >> sym.Swap(B, A),
                            sym.Id(A @ B), enrichment=SYMMETRIC)
                 >> R.explain() >> R.extract())
        *_, diagram = R.eval(chain)
        assert hasattr(diagram, "dom") and hasattr(diagram, "cod")
