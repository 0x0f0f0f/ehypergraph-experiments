"""Unit tests for the proof shard + explain (justified spanning forest).

These assert the BEHAVIOUR of the proof forest directly (no carrier): every
recorded merge is a justified edge; ``explain`` reconstructs the path (LCA via
path-reversal re-root) and expands congruence edges by recursing on the witness
cells' inputs; ``verify_proof`` replays the tree store-free.
"""
from __future__ import annotations

import pytest

from ehyp.core import (
    ProofForest,
    ProofOp,
    ProofStep,
    ProofTree,
    verify_proof,
)


class TestProofForest:
    def test_empty(self):
        f = ProofForest()
        assert len(f) == 0

    def test_add_step_unions_wires(self):
        f = ProofForest()
        f.add_step(ProofStep(op=ProofOp.APPLY, src=(0,), tgt=(1,), rule_gid=42))
        assert len(f) == 1
        assert f.steps[0].op is ProofOp.APPLY
        assert f.connected(0, 1)

    def test_record_helpers(self):
        f = ProofForest()
        f.record_apply(0, 1, label="r1", rule_gid=7)
        f.record_canonizer(1, 2, label="spider_id")
        assert f.connected(0, 2)
        assert f.steps[0].label == "r1"
        assert f.steps[1].op is ProofOp.DEFINITION


class TestExplain:
    def test_refl(self):
        f = ProofForest()
        proof = f.explain(0, 0)
        assert proof is not None
        assert proof.op is ProofOp.REFL

    def test_single_step_chain(self):
        f = ProofForest()
        f.record_apply(0, 1, label="r")
        proof = f.explain(0, 1)
        assert proof is not None
        assert proof.op is ProofOp.APPLY
        assert proof.src == (0,) and proof.tgt == (1,)
        assert proof.label == "r"

    def test_no_chain_returns_none(self):
        f = ProofForest()
        f.record_apply(0, 1)
        assert f.explain(0, 99) is None

    def test_multi_step_chain_is_trans(self):
        f = ProofForest()
        f.record_apply(0, 1, label="a")
        f.record_apply(1, 2, label="b")
        proof = f.explain(0, 2)
        assert proof is not None
        assert proof.op is ProofOp.TRANS
        assert proof.src == (0,) and proof.tgt == (2,)
        # endpoints chain end-to-end
        assert proof.children[0].src == (0,)
        assert proof.children[-1].tgt == (2,)
        assert verify_proof(proof) is True

    def test_explain_is_symmetric(self):
        f = ProofForest()
        f.record_apply(0, 1, label="a")
        f.record_apply(1, 2, label="b")
        fwd = f.explain(0, 2)
        bwd = f.explain(2, 0)
        assert fwd is not None and bwd is not None
        assert verify_proof(fwd) and verify_proof(bwd)
        assert bwd.src == (2,) and bwd.tgt == (0,)

    def test_congruence_recursion(self):
        """A CONGRUENCE edge expands by recursing on the witness cells' inputs.

        Cells g100 = op(x=10) -> out=30 and g101 = op(y=11) -> out=31, with
        10 ≡ 11 proved by a rule. The congruence 30 ≡ 31 must recurse to find
        the 10 ≡ 11 sub-proof."""
        f = ProofForest()
        f.record_apply(10, 11, label="x_eq_y")           # inputs equal
        f.record_congruence(30, 31, 100, 101)            # outputs congruent

        def cell(gid):
            return {100: ("op", (10,), (30,)),
                    101: ("op", (11,), (31,))}.get(gid)

        proof = f.explain(30, 31, cell=cell, canon=lambda w: w)
        assert proof is not None
        assert proof.op is ProofOp.CONGRUENCE
        assert proof.label == "op"
        assert len(proof.children) == 1
        child = proof.children[0]
        assert child.op is ProofOp.APPLY and child.label == "x_eq_y"
        assert verify_proof(proof) is True

    def test_cycle_guard_terminates(self):
        """A cyclic congruence (a cell that is its own ancestor) terminates."""
        f = ProofForest()
        f.record_apply(0, 1)
        f.record_congruence(0, 1, 200, 201)

        def cell(gid):
            # both cells take the very wires we are explaining as inputs → cycle
            return {200: ("op", (0,), (0,)),
                    201: ("op", (1,), (1,))}.get(gid)

        proof = f.explain(0, 1, cell=cell, canon=lambda w: w)
        assert proof is not None     # did not hang
        assert verify_proof(proof) is True


class TestVerifyProof:
    def test_refl_verifies(self):
        assert verify_proof(ProofTree(op=ProofOp.REFL, src=(0,), tgt=(0,))) is True

    def test_definition_verifies(self):
        assert verify_proof(ProofTree(op=ProofOp.DEFINITION, src=(0,), tgt=(1,))) is True

    def test_apply_verifies(self):
        assert verify_proof(ProofTree(op=ProofOp.APPLY, src=(0,), tgt=(1,))) is True

    def test_trans_endpoint_chaining(self):
        good = ProofTree(
            op=ProofOp.TRANS, src=(0,), tgt=(2,),
            children=[
                ProofTree(op=ProofOp.APPLY, src=(0,), tgt=(1,)),
                ProofTree(op=ProofOp.APPLY, src=(1,), tgt=(2,)),
            ],
        )
        assert verify_proof(good) is True

    def test_trans_broken_chain_fails(self):
        """A TRANS whose children do not connect end-to-end is rejected."""
        bad = ProofTree(
            op=ProofOp.TRANS, src=(0,), tgt=(2,),
            children=[
                ProofTree(op=ProofOp.APPLY, src=(0,), tgt=(1,)),
                ProofTree(op=ProofOp.APPLY, src=(5,), tgt=(2,)),   # gap 1 != 5
            ],
        )
        assert verify_proof(bad) is False

    def test_refl_endpoints_must_match(self):
        """A REFL claims ``x ≡ x`` — src ≠ tgt is NOT reflexivity and must be
        rejected. (Guards the ``explain`` gap / cycle-bridge leaves, which are
        ``REFL(x, y)`` with x ≠ y — an un-closed proof, not a valid certificate.)"""
        assert verify_proof(ProofTree(op=ProofOp.REFL, src=(1,), tgt=(2,))) is False
        # the two ways explain emits a mismatched REFL:
        assert verify_proof(
            ProofTree(op=ProofOp.REFL, src=(1,), tgt=(2,), label="gap")) is False
        assert verify_proof(
            ProofTree(op=ProofOp.REFL, src=(1,), tgt=(2,), label="cycle-bridge")) is False

    def test_childless_congruence_rejected(self):
        """A CONGRUENCE with NO children justifies nothing — ``all([]) == True`` let
        it prove any ``a ≡ b`` store-free. Non-reflexive childless congruence is now
        rejected; a genuine same-op/no-input (nullary) congruence needs the
        store-coupled resolver to verify, not blind trust."""
        assert verify_proof(
            ProofTree(op=ProofOp.CONGRUENCE, src=(5,), tgt=(9,), children=[])) is False
        # a reflexive degenerate congruence is fine
        assert verify_proof(
            ProofTree(op=ProofOp.CONGRUENCE, src=(5,), tgt=(5,), children=[])) is True

    def test_congruence_with_valid_children_verifies(self):
        cong = ProofTree(
            op=ProofOp.CONGRUENCE, src=(10,), tgt=(11,),
            children=[ProofTree(op=ProofOp.APPLY, src=(2,), tgt=(3,))],
        )
        assert verify_proof(cong) is True

    def test_zakhour_primitives_raise(self):
        """INJECTIVE/ABSURD/CASES are reserved proof primitives; verifying them is not implemented."""
        for op in (ProofOp.INJECTIVE, ProofOp.ABSURD, ProofOp.CASES):
            with pytest.raises(NotImplementedError):
                verify_proof(ProofTree(op=op, src=(0,), tgt=(1,)))

    def test_verify_proof_store_free(self):
        """[VERIFIED [suciu]] verify_proof never touches the carrier store."""
        proof = ProofTree(
            op=ProofOp.TRANS, src=(0,), tgt=(2,),
            children=[
                ProofTree(op=ProofOp.APPLY, src=(0,), tgt=(1,)),
                ProofTree(op=ProofOp.APPLY, src=(1,), tgt=(2,)),
            ],
        )
        assert verify_proof(proof) is True
