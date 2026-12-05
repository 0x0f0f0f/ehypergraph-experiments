"""Named ZX-calculus theorems. Sources: `[coecke-kissinger]` (ZX),
`[vandewetering-2020-zx-calculus]` (ZX survey), `[backens-2014]`. Spider
fusion is the headline law; the negatives guard phase/colour/Hadamard soundness.
Constructed from ``discopy.quantum.zx``. Transcribed from `tests/theories/zx.py`.
"""
from __future__ import annotations

import discopy.quantum.zx as zx

from ehyp.core import ZX
from ehyp.theories.zx import axioms
from tests._theorem import Theorem
from tests.theories._catalog import SWEEP_FUEL

W = zx.PRO(1)


def _t(name, lhs, rhs, ref, holds=True):
    return Theorem(exprs=[lhs, rhs], theory=axioms, home=ZX, holds=holds,
                   name=f"zx/{name}", ref=ref, fuel=SWEEP_FUEL)


_VDW = "[vandewetering-2020-zx-calculus]; [coecke-kissinger]"

NAMED = [
    _t("spider_fusion_Z", zx.Z(2, 1, 0.25) >> zx.Z(1, 2, 0.5), zx.Z(2, 2, 0.75),
       _VDW + " (Z spider fusion, phases add)"),
    _t("spider_fusion_X", zx.X(2, 1, 0.5) >> zx.X(1, 2, 0.25), zx.X(2, 2, 0.75),
       _VDW + " (X spider fusion)"),
    _t("identity_removal", zx.Z(1, 1, 0.0), zx.Id(W), _VDW + " (Z(1,1,0)=id)"),
    _t("spider_cocomm_out", zx.Z(1, 2, 0.0) >> zx.Swap(W, W), zx.Z(1, 2, 0.0),
       _VDW + " (cocommutative)"),
    _t("spider_cocomm_in", zx.Swap(W, W) >> zx.Z(2, 1, 0.0), zx.Z(2, 1, 0.0),
       _VDW + " (commutative)"),
    _t("hadamard_involution", zx.H >> zx.H, zx.Id(W), _VDW + " (H²=id)"),
    # negatives — MUST NOT prove.
    _t("colours_do_not_fuse", zx.Z(2, 1, 0.0) >> zx.X(1, 2, 0.0), zx.Z(2, 2, 0.0),
       _VDW + " (different colours don't fuse)", holds=False),
    _t("phase_mismatch", zx.Z(2, 1, 0.25) >> zx.Z(1, 2, 0.5), zx.Z(2, 2, 0.99),
       _VDW + " (phases must add correctly)", holds=False),
    _t("phased_spider_not_id", zx.Z(1, 1, 0.5), zx.Id(W),
       _VDW + " (Z(1,1,α≠0)≠id)", holds=False),
    _t("hadamard_not_id", zx.H, zx.Id(W), _VDW + " (H≠id)", holds=False),
    # boundary_equiv probes: stress the ``va & vb`` spider-web signature
    # intersection — two boundary wires must NOT be equated just because their producing
    # cells share (op, input-multiset, coarity, σ). Each is a TRUE inequality the
    # cocommutative-boundary reader must keep distinct; a verdict=True here is a
    # boundary_equiv false-positive (soundness red).
    _t("copy_not_state_pair", zx.Z(1, 2, 0.0), zx.Z(1, 0, 0.0) @ zx.Z(0, 2, 0.0),
       _VDW + " (copy ≠ discard⊗fresh-pair — same coarity, different input multiset)",
       holds=False),
    _t("merge_not_two_wires", zx.Z(2, 2, 0.0), zx.Z(1, 1, 0.0) @ zx.Z(1, 1, 0.0),
       _VDW + " (a 2→2 spider connects all legs ≠ two independent wires)", holds=False),
    _t("distinct_phases_not_equal", zx.Z(1, 2, 0.25), zx.Z(1, 2, 0.5),
       _VDW + " (same shape, different phase — legs must not collapse)", holds=False),
]
