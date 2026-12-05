"""
``carrier_matcher._driver`` — the saturation loop.

The functor ``Carrier → Callable`` lives here. ``saturate_with_theory`` is the
ONE saturation entry: it builds (and caches on ``carrier.matcher_cache``) the
per-theory interpreted ``TheoryMatcher`` (``_ematch``), then runs the additive Kleene
loop — READ (match → bindings) + WRITE (derive RHS) + MERGE + REBUILD — to a fixpoint.

TODO: collapse into ``Carrier.saturate(theory_gid, ...)``, which already drives the same
loop through ``core._read.read``; this is the functor-side entry the tests call.
"""
from __future__ import annotations

import copy as _copy


def saturate_with_theory(
    carrier, theory_gid: int,
    *,
    max_rounds: int = 50,
    mask: int | None = None,
    immutable: bool = False,
    until=None,
) -> dict:
    """Run theory-anchored saturation. ONE interpreted ``TheoryMatcher`` per theory drives
    the inner READ loop; the Python outer loop drains merges via the carrier's UF + REBUILD
    until a fixpoint (no new merges this round) or ``max_rounds`` is exhausted.

    Args:
        carrier: a ``ehyp.core.Carrier``.
        theory_gid: the grade-3 ``theory_set`` cell gid from ``lower_theory``.
        max_rounds: fuel for the outer Kleene loop.
        mask: bit i set ⇒ fire rule i (SEMANTICS §12 scheduling / foresight-style
            strategies are bitmask reweighting, not re-derivation). None ⇒ all.
        immutable: when True, shallow-copy the carrier first (the original is
            untouched, SEMANTICS §14.1 PROGRAM-role); the new carrier is ``stats["carrier"]``.

    Returns: stats dict with ``rounds``, ``merges``, ``reached_fp`` (and
    ``carrier`` when ``immutable=True``).
    """
    from ehyp.core._rebuild import rebuild
    from ehyp.functors.carrier_matcher import compile_matcher

    if immutable:
        carrier = _copy.copy(carrier)

    if not carrier._enrichment.add:                      # destructive lens (add=OFF)
        # Destructive WRITE (SEMANTICS §6.3 destructive DPO, add=OFF): reduce to a Noetherian
        # normal form by single-match in-place rewrites (`rewrite_once`) + the
        # canonizer, as in alifib. Confluence is not checked.
        from ehyp.functors.proof_replay import saturate_destructive
        res = saturate_destructive(carrier, theory_gid, max_steps=max_rounds)
        stats: dict = {
            "rounds": res["steps"], "merges": res["steps"],
            "reached_fp": res["reached_normal_form"],
        }
        if immutable:
            stats["carrier"] = carrier
        return stats

    kernel = compile_matcher(carrier, theory_gid)

    total_merges = 0
    rounds = 0
    reached_fp = False
    for _ in range(max_rounds):
        rounds += 1
        # READ (interpreted match → bindings) + WRITE (derive RHS) + incremental merge:
        # ``run`` applies each merge as it derives it and returns the pairs it newly
        # merged — so we count the returned list, not a re-guarded ``uf.eq`` (which
        # would now always be true).
        round_merges = sum(1 for _ in kernel.run(carrier, mask=mask))

        if round_merges == 0:
            reached_fp = True
            break
        total_merges += round_merges
        rebuild(carrier._store)
        # Goal-directed short-circuit: a prover stops once the goal holds, so a
        # divergent (assoc/AC) theory terminates.
        if until is not None and until():
            reached_fp = True
            break

    stats: dict = {
        "rounds": rounds,
        "merges": total_merges,
        "reached_fp": reached_fp,
    }
    if immutable:
        stats["carrier"] = carrier
    return stats


__all__ = ["saturate_with_theory"]
