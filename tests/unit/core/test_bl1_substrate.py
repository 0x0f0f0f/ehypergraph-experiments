"""The enrichment plumbed to core's proof/rebuild boundary.

One polymorphic seam (``store._enrichment`` + ``wire_symmetry_for``) so leg-canon
witnesses and Descent operands are recorded at merge time — no doctrine
branch, no enum.
"""
from __future__ import annotations

from ehyp.core import FROBENIUS, MONOIDAL, Carrier
from ehyp.core._canonizer import Cyclic, Symmetric, wire_symmetry_for


def test_carrier_plumbs_enrichment_onto_the_store():
    c = Carrier(None, enrichment=FROBENIUS, proofs=True)
    assert c._store._enrichment is not None
    assert c._store._enrichment.name == "FROBENIUS"


def test_wire_symmetry_for_is_polymorphic_per_operator():
    c = Carrier(None, enrichment=FROBENIUS, proofs=True)
    store = c._store
    # a spider op id (Frobenius fuses "Spider") → Symmetric (S_n) legs; unknown op → Free.
    spider_ops = set()
    for cz in FROBENIUS.canonizers:
        if cz.wire_symmetry.reorders:
            spider_ops |= cz.ac_op_ids(store)
    if spider_ops:
        op = next(iter(spider_ops))
        assert isinstance(wire_symmetry_for(FROBENIUS, store, op), Symmetric)
    # a definitely-non-reordering op id → Free (the default)
    assert wire_symmetry_for(MONOIDAL, store, 999999).reorders is False


class TestLegPermReplay:
    def test_recorded_leg_perm_is_replayed_not_greedy(self):
        # A congruence step carrying a leg_perm witness pairs inputs by it.
        from ehyp.core.proof import ProofForest, ProofOp

        f = ProofForest()
        # two congruent cells g0=h(a,b), g1=h(b,a) (AC) whose OUTPUTS o0,o1 merge;
        # inputs pair crosswise: a~a, b~b i.e. leg_perm swaps (input0↔input1).
        f.record_apply(10, 11)           # a ~ a' (make them connected for the child proof)
        f.record_apply(20, 21)           # b ~ b'
        f.record_congruence(0, 1, 100, 101, leg_perm=(1, 0))
        cell = {
            100: ("h", (10, 20), (0,)),
            101: ("h", (21, 11), (1,)),   # inputs in SWAPPED order
        }
        proof = f.explain(0, 1, cell=lambda g: cell.get(g), canon=lambda w: w)
        assert proof is not None and proof.op is ProofOp.CONGRUENCE
        # leg_perm=(1,0) ⇒ rep.src[0]=10 pairs with other.src[1]=11 (both 'a'),
        # rep.src[1]=20 pairs with other.src[0]=21 (both 'b') — the crosswise witness.
        pairs = {(min(ch.src[0], ch.tgt[0]), max(ch.src[0], ch.tgt[0]))
                 for ch in proof.children}
        assert pairs == {(10, 11), (20, 21)}


def test_canonizer_step_captures_operands_when_it_fires():
    # A Frobenius theorem whose proof includes an absorbed (DEFINITION) step should
    # carry the pre-absorption operand cell gids (or be a pure congruence with none).
    import importlib

    from ehyp.core import flatten_steps
    from ehyp.core.proof import ProofOp
    from tests._harness import prove

    ax = importlib.import_module("ehyp.theories.frobenius").axioms
    # `special`: δ;μ = id, absorbed via spider_id — a DEFINITION step with operands.
    special = next((r for r in ax.rules if "special" in r.name), ax.rules[0])
    out = prove(special.lhs, special.rhs, ax, doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True and out.proof is not None
    assert out.proof.verify() is True
    defs = [s for s in flatten_steps(out.proof.certificate)
            if s.op is ProofOp.DEFINITION]
    # if an absorbed law fired, its operands were captured (the substrate works);
    # if the law proved by pure congruence, there is simply no DEFINITION step.
    assert all(len(s.operands) >= 1 for s in defs)
