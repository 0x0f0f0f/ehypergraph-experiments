"""Unit tests — phase representation (no separate phase overlay).

A ZX spider — of ANY arity, phased or not — lowers to a store CELL (our carrier is the
Poincaré dual of a face poset: a spider is a CELL / hyperedge with wire legs, so ``X = Z
with σ=1 legs`` and colour-change stay representable per-leg). There is NO separate
``_phase_uf`` overlay any more (it was a redundant union-find that congruence never saw, so
two equal phase spiders failed to merge). The phase lives on the enriched representation the
congruence keys on, and two equal phase spiders now FD-MERGE. This file pins that
representation + the extraction round-trip."""
from __future__ import annotations

from fractions import Fraction as F

import discopy.quantum.zx as zx

from ehyp.core import ZX_EXPLICIT, Carrier
from ehyp.functors.carrier_diagram import extract_to_diagram
from ehyp.functors.diagram_carrier import lower


def _lower(d):
    c = Carrier(enrichment=ZX_EXPLICIT)
    dom = c._uf.fresh_batch(len(d.dom)) if len(d.dom) else []
    for i, w in enumerate(dom):
        c._store.type_wire(int(w), d.dom.inside[i])
    out = lower(c, d, in_frame=list(dom) if len(dom) else None)
    return c, list(dom), [int(w) for w in out]


def _n_cells(c):
    return sum(int(sh.K) for sh in c._store.view_cells_at(1))


def test_no_phase_overlay_exists():
    """There is no separate ``_phase_uf`` overlay — a phase doctrine has no separate
    phase UF (phase rides the one enriched representation congruence reads)."""
    c, _dom, _out = _lower(zx.Z(1, 1, 0.25))
    assert not hasattr(c, "_phase_uf")


def test_nonzero_11_spider_is_a_cell():
    """A phased (1,1) spider is a CELL (colour + incidence), not an overlay edge — collapsing
    it to a blind in→out UF edge would lose the per-leg σ and make ``X ≡ Z`` (cross-colour
    unsound). Colour-change ``H;Z(α);H = X(α)`` needs the per-leg representation."""
    c, _dom, _out = _lower(zx.Z(1, 1, 0.25))
    assert _n_cells(c) == 1


def test_phaseless_11_spider_stays_a_cell():
    """A phaseless (1,1) spider is a cell too (op-key colour doctrine); the fusion
    phaseless-S(1,1)=id pass makes it the identity at saturate."""
    c, _dom, _out = _lower(zx.Z(1, 1, 0.0))
    assert _n_cells(c) == 1


def test_multi_arity_spider_stays_a_cell():
    c, _dom, _out = _lower(zx.Z(2, 1, 0.25))
    assert _n_cells(c) == 1


def test_hadamard_between_two_phase_spiders_is_three_cells():
    """Z(¼);H;X(½): three cells (the two phase spiders + the H colour boundary), no overlay."""
    c, _dom, _out = _lower(zx.Z(1, 1, 0.25) >> zx.H >> zx.X(1, 1, 0.5))
    assert _n_cells(c) == 3 and not hasattr(c, "_phase_uf")


def test_two_equal_phase_spiders_congruence_merge():
    """Two structurally-identical phase spiders sharing an input
    FD-merge (equal), while DIFFERENT phases stay distinct (sound). The former overlay
    broke this — it was a union-find congruence never consulted."""
    c = Carrier(enrichment=ZX_EXPLICIT)
    env: dict = {}
    a = lower(c, zx.Z(1, 1, F(1, 8)), wire_env=env, share_by="occurrence")
    b = lower(c, zx.Z(1, 1, F(1, 8)), wire_env=env, share_by="occurrence")
    c.saturate(fuel=8)
    assert c.equiv(int(a[0]), int(b[0])) is True         # equal phases merge
    c2 = Carrier(enrichment=ZX_EXPLICIT)
    env2: dict = {}
    x = lower(c2, zx.Z(1, 1, F(1, 8)), wire_env=env2, share_by="occurrence")
    y = lower(c2, zx.Z(1, 1, F(1, 4)), wire_env=env2, share_by="occurrence")
    c2.saturate(fuel=8)
    assert c2.equiv(int(x[0]), int(y[0])) is not True     # distinct phases stay distinct (sound)


def test_extraction_roundtrip_reconstructs_the_spider():
    for d in (zx.Z(1, 1, 0.25), zx.X(1, 1, 0.5),
              zx.Z(1, 1, F(1, 8)) >> zx.Z(1, 1, F(1, 8))):
        c, dom, out = _lower(d)
        got = extract_to_diagram(c, dom, out)
        # colours + phases survive (the boxes are ZX Z/X of the right turns)
        got_boxes = [(type(b).__name__, b.phase) for b in got.boxes]
        exp_boxes = [(type(b).__name__, b.phase) for b in d.boxes if b.phase]
        assert got_boxes == exp_boxes, f"{d}: {got_boxes} != {exp_boxes}"
