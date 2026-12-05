"""
``tests/theories/_xfail.py`` — the accumulated known-failing matrix cells.

The ``Theorem`` sweep (``tests/unit/theories/test_matrix.py``) explodes every
catalogued ``Theorem`` × config. Cells that fail are not chased here — they are
recorded below (keyed by ``(theorem_name, config_id)``) so the matrix xfails them
instead of blocking the suite.

Remove an entry when its root cause is fixed (the cell then flips to a real PASS,
and a still-listed-but-passing cell surfaces as an XPASS — the reminder to prune).
"""
from __future__ import annotations

# Empty. Proofs-on snake/ucp cells with a childless non-reflexive congruence on a
# nullary generator (Cap/unit) pass independent verify(): ``verify_proof`` accepts a
# childless congruence via the store-coupled ``check_congruence`` hook
# (``carrier_matcher.make_congruence_checker``, auto-supplied by ``Proof.verify`` through
# ``set_verify_backend``): it resolves the two ``cong_cells`` and accepts iff both are the
# same op with zero inputs and equal value (the vacuous ``f()≡f()``).
# A new failing cell goes here keyed by ``(theorem_name, config_id)``.
XFAIL_CELLS: set[tuple[str, str]] = set()

# ── Descent firing gaps ─────────────────────────────────────────────────────────
# The ``descent="opaquify"`` axis hides the doctrine's structural generators as opaque
# boxes so the structural laws must fire as explicit rules (via the terminating
# destructive ``forward_replay`` + the canonizer's absorbed cocommutativity,
# ``opaquify.absorbed_rules``) instead of being absorbed. These theorems are true and
# prove in their home doctrine (by absorption), but the firing engine cannot yet reduce
# them at the SYMMETRIC rung — a matcher/reduction gap, made visible here (xfail) rather
# than a silent SKIP. Keyed by theorem name (the descent cell is always
# ``…,opaquify,carrier``). Pruning an entry that starts passing surfaces an XPASS.
#
# The gap is the spider/Frobenius fusion machinery: fusion, the Frobenius law, the
# snake/eval triangles, the ZX interaction rules — laws whose oriented reduction the
# Noetherian engine can't sequence.
DESCENT_FIRING_GAPS: set[str] = {
    "compact_closed/snake_yank_mirror",
    "rigid/eval_triangle", "rigid/snake_yank_R",
    "pivotal/eval_triangle", "pivotal/pivot_inverse_lr",
    "frobenius/snake_L", "frobenius/frobenius_law", "frobenius/special_law",
    "frobenius/frobR", "frobenius/cup_coassoc",
    "frobenius/unit_L", "frobenius/unit_R", "frobenius/counit_L", "frobenius/counit_R",
    "zx/snake_L", "zx/frobenius_law", "zx/hadamard_involutive", "zx/hopf",
    "zx/spider_fusion_Z", "zx/spider_fusion_X", "zx/identity_removal",
    "zx/spider_cocomm_out", "zx/spider_cocomm_in", "zx/hadamard_involution",
    "hypergraph/frobenius_law", "ssfa/frobenius_law",
}

__all__ = ["XFAIL_CELLS", "DESCENT_FIRING_GAPS"]
