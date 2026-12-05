"""Unit tests for the doctrine → default ``Enrichment`` resolver (the
lowering functor chooses the enrichment from the doctrine). See
ehyp/functors/_enrichment_for.py."""
from __future__ import annotations

import discopy.compact as cc
import discopy.frobenius as fr
import discopy.markov as mk
import discopy.monoidal as mon
import discopy.quantum.zx as zx
import discopy.rigid as rg
import discopy.symmetric as sym

from ehyp.core import (
    COMPACT_CLOSED,
    FROBENIUS,
    MARKOV,
    MONOIDAL,
    RIGID,
    SYMMETRIC,
    ZX,
)
from ehyp.functors import enrichment_for


class TestEnrichmentForByModuleName:
    def test_known_doctrines(self):
        assert enrichment_for("discopy.monoidal") is MONOIDAL
        assert enrichment_for("discopy.symmetric") is SYMMETRIC
        assert enrichment_for("discopy.markov") is MARKOV
        assert enrichment_for("discopy.compact") is COMPACT_CLOSED
        assert enrichment_for("discopy.rigid") is RIGID
        assert enrichment_for("discopy.frobenius") is FROBENIUS

    def test_zx_beats_quantum_prefix(self):
        # The longest module-prefix match wins: discopy.quantum.zx → ZX.
        assert enrichment_for("discopy.quantum.zx") is ZX

    def test_unknown_defaults_to_monoidal(self):
        # An unknown doctrine falls back to MONOIDAL (absorbs nothing — never
        # unsound, only weaker).
        assert enrichment_for("discopy.nonexistent") is MONOIDAL
        assert enrichment_for("totally.unrelated") is MONOIDAL


class TestEnrichmentForByDiscopyObject:
    """The resolver reads a box/diagram's owning discopy module."""

    def test_from_boxes(self):
        assert enrichment_for(mon.Box("f", mon.Ty("A"), mon.Ty("B"))) is MONOIDAL
        assert enrichment_for(sym.Swap(sym.Ty("A"), sym.Ty("B"))) is SYMMETRIC
        assert enrichment_for(mk.Copy(mk.Ty("A"))) is MARKOV
        assert enrichment_for(fr.Spider(2, 1, fr.Ty("X"))) is FROBENIUS
        assert enrichment_for(zx.Z(2, 1, 0.25)) is ZX

    def test_from_cup_cap(self):
        A = cc.Ty("A")
        assert enrichment_for(cc.Cup(A, A.r)) is COMPACT_CLOSED
        assert enrichment_for(rg.Cap(rg.Ty("A").r, rg.Ty("A"))) is RIGID


class TestProveDerivesEnrichment:
    """Omit ``doctrine=`` and the harness derives the enrichment from the
    diagram's discopy doctrine."""

    def test_frobenius_fusion_without_explicit_doctrine(self):
        from ehyp.theories.frobenius import axioms
        from tests._harness import prove
        X = fr.Ty("X")
        m, d = fr.Spider(2, 1, X), fr.Spider(1, 2, X)
        # No doctrine= → enrichment_for(lhs) resolves FROBENIUS ⇒ fusion proves.
        out = prove(m >> d, fr.Spider(2, 2, X), axioms, fuel=16)
        assert out.verdict is True

    def test_symmetric_swap_without_explicit_doctrine(self):
        from ehyp.theories.symmetric import axioms
        from tests._harness import prove
        A, B = sym.Ty("A"), sym.Ty("B")
        out = prove(sym.Swap(A, B) >> sym.Swap(B, A), sym.Id(A @ B), axioms,
                    fuel=16)
        assert out.verdict is True
