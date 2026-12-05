"""Colour-on-σ: a COLOURLESS spider op whose colour rides the
enriched-UF sign. X = the reference spider (Z) conjugated by an H (σ=1) edge on every leg; the
σ-aware store (2·root+σ hashcons key + raw σ-bearing leg storage) preserves the leg sign, so
σ-keyed fusion fuses only SAME-colour neighbours and separates cross-colour ones — WITHOUT the
colour ever appearing in the op key. This is "colour on the wire", lightweight on the UF.

Regression guard for the store-σ layers + the colourless lowering/fusion path.
"""
from __future__ import annotations

import discopy.quantum.zx as zx

from ehyp.core.carrier import Carrier
from ehyp.core.enrichment import ZX
from ehyp.functors.diagram_carrier import lower

# This is the shipping ``ZX`` doctrine — the fast universal core: a colourless ("spider",) op
# whose Z/X colour rides the enriched-UF sign (Z=σ0 reference, X=σ1), H the σ=1 edge (so
# colour-change is definitional). This suite is the regression guard for that universal core;
# it binds the very doctrine the library ships, not a parallel copy.
ZX_SIGMA = ZX


def _live_shapes(carrier):
    """The (n_in, n_out, op) of every LIVE grade-1 cell after saturation."""
    out = []
    for s in carrier._store.view_cells_at(1):
        for k in range(s.K):
            g = int(s.gid[k])
            if g not in carrier._store.dead_cells and g not in carrier._store.program_cells:
                out.append((s.n_in, s.n_out, carrier._store.symbols.lookup(s.op_id)))
    return out


def _saturate(diagram):
    c = Carrier(enrichment=ZX_SIGMA)
    dom = c._uf.fresh_batch(len(diagram.dom))
    lower(c, diagram, in_frame=list(dom))
    c.saturate()
    return c


def test_same_colour_spiders_fuse_under_colour_on_sign():
    """Z(2,1);Z(1,2) — both σ=0 — fuse to ONE colourless ``(2,2)`` merged spider cell: (A) egg-term
    fusion interns the rule RHS ``Z(2,1);Z(1,2) → Z(2,2)``, and colour is NEVER in the op
    key (it rides the leg σ)."""
    c = _saturate(zx.Z(2, 1) >> zx.Z(1, 2))
    shapes = _live_shapes(c)
    assert all(op == ("spider",) for _, _, op in shapes)   # colour is NOT in the op key
    # (A) egg-term fusion interns the merged (2,2) cell (marked in fused_cells for convergence).
    assert (2, 2, ("spider",)) in shapes


def test_cross_colour_spiders_do_not_fuse_under_colour_on_sign():
    """Z(2,1);X(1,2) — the shared wire crosses an H (σ boundary) — must NOT fuse: no (2,2) cell.
    Colour is separated purely by the UF sign, never by the op key (which is colourless)."""
    shapes = _live_shapes(_saturate(zx.Z(2, 1) >> zx.X(1, 2)))
    assert (2, 2, ("spider",)) not in shapes        # NO fused cell — colour boundary blocks it
    assert sorted((ni, no) for ni, no, _ in shapes) == [(1, 2), (2, 1)]


def test_prove_same_colour_fusion_under_colour_on_sign():
    """End-to-end via the prove harness (boundary_equiv, NOT extraction): the fusion law
    Z(2,1);Z(1,2) == Z(2,2) PROVES under colour-on-σ — colour on the UF sign carries a real
    ZX equational proof, not just a fusion count."""
    from tests._harness import prove
    out = prove(zx.Z(2, 1) >> zx.Z(1, 2), zx.Z(2, 2, 0.0), None,
                doctrine=ZX_SIGMA, fuel=8)
    assert out.verdict is True


def test_prove_cross_colour_does_not_fuse_under_colour_on_sign():
    """The dual soundness guard: Z(2,1);X(1,2) does NOT prove equal to a single Z(2,2) —
    the σ colour boundary keeps the two spiders distinct, so no spurious fusion proof."""
    from tests._harness import prove
    out = prove(zx.Z(2, 1) >> zx.X(1, 2), zx.Z(2, 2, 0.0), None,
                doctrine=ZX_SIGMA, fuel=8)
    assert out.verdict is not True


def test_interaction_rules_prove_soundly_under_colour_on_sign():
    """The cross-colour INTERACTION rules — bialgebra, Hopf, state-copy — fire and prove via
    the interpreted matcher under colour-on-σ. The rule-walk collapses the H-σ-edges to canon-root
    join vars (so the coarity>1 pattern matches), and the firing-time colour guard
    (colour_matches: redex cross-colour σ=1 edge count == pattern's) keeps it sound."""
    import ehyp.theories.zx as zxth
    from tests._harness import prove
    th = zxth.explicit_axioms
    for rule in (zxth.BIALGEBRA, zxth.HOPF, zxth.COPY):
        out = prove(rule.lhs, rule.rhs, th, doctrine=ZX_SIGMA, fuel=16)
        assert out.verdict is True, f"{rule.name} did not prove under colour-on-σ"


def test_monochrome_hopf_stays_unsound_under_colour_on_sign():
    """SHARP soundness: monochrome Hopf is NOT a law (Z(1,2);Z(2,1) fuses to Z(1,1), not a
    disconnected scalar). The colourless-op match is colour-BLIND, so without the colour guard
    Hopf would fire on this and prove it. The guard (cross-colour σ=1 edge count: Hopf pattern
    has 2, the monochrome image 0) blocks it — must NOT prove."""
    import discopy.quantum.zx as zx
    from tests._harness import prove
    out = prove(zx.Z(1, 2) >> zx.Z(2, 1), zx.Z(1, 0) >> zx.Z(0, 1),
                _explicit_axioms(), doctrine=ZX_SIGMA, fuel=16)
    assert out.verdict is not True


def _explicit_axioms():
    import ehyp.theories.zx as zxth
    return zxth.explicit_axioms


def test_colour_change_is_definitional_under_colour_on_sign():
    """COLOUR-CHANGE ``H;Z(α);H = X(α)`` proves under colour-on-σ with NO theory at all — it is
    ABSORBED (definitional), because X lowers to the reference spider conjugated by an H on every
    leg (the exact σ=1 edge an H box is), so H;Z;H and X produce the identical carrier state. This
    is the payoff of "colour on the UF sign": the ZX colour-change law needs no rule."""
    import discopy.quantum.zx as zx
    from tests._harness import prove
    assert prove(zx.H >> zx.Z(1, 1, 0.25) >> zx.H, zx.X(1, 1, 0.25), None,
                 doctrine=ZX_SIGMA, fuel=8).verdict is True
    assert prove(zx.H >> zx.X(1, 1, 0.5) >> zx.H, zx.Z(1, 1, 0.5), None,
                 doctrine=ZX_SIGMA, fuel=8).verdict is True
    # SOUND: a wrong phase must NOT prove.
    assert prove(zx.H >> zx.Z(1, 1, 0.25) >> zx.H, zx.X(1, 1, 0.5), None,
                 doctrine=ZX_SIGMA, fuel=8).verdict is not True


def test_phaseless_1_1_spider_is_a_literal_wire_not_a_cell():
    """DART-MODEL (1,1) fragment — "a 1-1 wire always has an implicit spider", made literal: a
    PHASELESS (1,1) spider lowers to a UF WIRE (its in≡out, colour on σ), NO cell — the sound slice
    of the vertex model. Guards: Z(1,1,0)/X(1,1,0) produce zero cells (they ARE wires),
    while a PHASED (1,1) keeps its phase (a cell/overlay) and an (n,m) spider keeps its incidence
    cell (multiplicity). So `wires ≡ spiders` holds literally exactly where it is sound."""
    from fractions import Fraction
    def n_cells(d):
        c = Carrier(enrichment=ZX_SIGMA)
        dom = c._uf.fresh_batch(len(d.dom))
        lower(c, d, in_frame=list(dom))
        return sum(int(s.K) for s in c._store.view_cells_at(1))
    assert n_cells(zx.Z(1, 1, 0)) == 0           # phaseless (1,1) Z IS a wire
    assert n_cells(zx.X(1, 1, 0)) == 0           # phaseless (1,1) X IS a σ=1 wire
    assert n_cells(zx.Z(1, 1, Fraction(1, 4))) >= 1   # phase preserved — not a bare wire
    assert n_cells(zx.Z(2, 1, 0)) == 1           # (n,m) keeps its incidence cell (multiplicity)


def test_fusion_interns_a_merged_cell_egg_term():
    """(A) EGG-TERM FUSION — spider FUSION interns ONE merged spider cell (the rule RHS
    ``Z(2,1);Z(1,2) → Z(2,2)``); the (σ,v)-aware hashcons congruence then closes it against any
    directly-built ``Z(2,2)``. "Wires and spiders are the same object" is realised as an e-node +
    congruence (no shadow vertex UF), SOUND: phase on the cell's ``_val``, multiplicity on the
    ordered legs (never a crude leg-union)."""
    c = _saturate(zx.Z(2, 1) >> zx.Z(1, 2))
    shapes = _live_shapes(c)
    assert (2, 2, ("spider",)) in shapes         # the merged (2,2) cell exists
    # marked derived (fused_cells) so the next fusion pass converges (no re-collect / double legs)
    assert any(int(s.gid[k]) in c._store.fused_cells
               for s in c._store.view_cells_at(1) for k in range(s.K))


def test_colour_rides_the_sign_not_the_op_key():
    """The op key is colourless for EVERY colour — Z and X both intern as ("spider",); the
    distinction lives entirely on the UF sign of their legs."""
    cz = _saturate(zx.Z(1, 2))
    cx = _saturate(zx.X(1, 2))
    z_ops = {op for _, _, op in _live_shapes(cz) if False} or {
        cz._store.symbols.lookup(s.op_id) for s in cz._store.view_cells_at(1)}
    x_ops = {cx._store.symbols.lookup(s.op_id) for s in cx._store.view_cells_at(1)}
    assert z_ops == {("spider",)} and x_ops == {("spider",)}
