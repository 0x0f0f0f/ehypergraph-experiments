"""
``ehyp.functors.carrier_matcher`` — the matcher functor.

# === MATCHER — INTERPRETED BOTTOM-UP E-MATCHER (``_ematch``) ===
# One matcher per theory, built at theory-insert time by a pure walk of the grade-3
# theory cell; cached in ``carrier.matcher_cache`` keyed by ``theory_gid``
# (ARCHITECTURE §4.3 — the unit is the theory composite, not the rule). Each rule's
# LHS is a conjunctive query of grade-1 pattern cells (``_walk`` → ``RuleWalk``); a
# match scans the SoA shards ("the term bank") to ground the variables and joins on the
# enriched-UF canon root, and the driver WRITE (``_write._instantiate`` /
# ``instantiate_cq``) derives each rule's RHS. A runtime ``int64`` mask selects which
# rules fire. See ``_ematch`` for the whole engine.
#
# The matcher is interpreted Python: per-conjunct value filtering, any depth/arity/
# coarity, repeated-var diagonals, colour-on-σ + phase enrichment. Each conjunct binds a
# real DATUM cell and the RHS is built from those wires.
#
# Categorical reading: the matcher is a functor Carrier → Callable. Rules at grade-2 are
# programs; ``build_matcher`` is the (interpreting) functor.
#
# Design references:
#   omelets-onions (Zucker)  — bottom-up e-matching; scan the term bank, join on canon
#   egglog free-join         — conjunctive-query / worst-case-optimal join
#   alifib (github.com/ahadziha/alifib) matching.rs — path-induced subgraph matching
#
# TODO: vectorise the per-conjunct candidate scan (``_ematch._conjunct_rows``, the hot
#   loop) with numba / ``canon_batch`` over the canon columns.
# CONVEX FILTER: the convex / path-induced topological filter (SEMANTICS §11) runs per
#   rule inside ``TheoryMatcher.run`` — gated by ``core._convex.needs_convex_for_rule``
#   (conservative), checked by ``core._convex.is_convex``.
"""
from ehyp.functors.carrier_matcher._driver import (
    saturate_with_theory,
)
from ehyp.functors.carrier_matcher._ematch import (
    TheoryMatcher, build_matcher,
)
from ehyp.functors.carrier_matcher._proof_check import (
    make_congruence_checker, make_ruleapp_checker, verify_hooks_for,
)
from ehyp.functors.carrier_matcher._walk import (
    RuleConjunct, RuleWalk, ShardSig, TheoryWalk, walk_theory_cell,
)


def compile_matcher(carrier, theory_gid: int) -> TheoryMatcher:
    """Build the interpreted matcher for a grade-3 theory cell and populate
    ``carrier.matcher_cache``.

    Idempotent: if a matcher is already cached for ``theory_gid``, returns it
    (SEMANTICS §14.1 PROGRAM invariant — theory cells are immutable across DATUM rounds).

    Categorically: ``compile_matcher`` is the natural transformation
    ``Carrier × TheoryGid → TheoryMatcher`` — here the "compiler" is a pure walk
    (``build_matcher``) into an interpreted kernel, no codegen.
    """
    cache = carrier.matcher_cache._cache
    if theory_gid in cache:
        carrier._theory_gid = theory_gid     # (re)arm — idempotent
        return cache[theory_gid]
    kernel = build_matcher(carrier, theory_gid)
    cache[theory_gid] = kernel
    # ARM the carrier: ``Carrier.saturate`` now fires this theory's rules each round
    # through ``matcher_cache[theory_gid].run`` (the interpreted matcher).
    carrier._theory_gid = theory_gid
    return kernel


__all__ = [
    # structural walk (the homoiconic theory → pattern read)
    "RuleConjunct", "RuleWalk", "TheoryWalk", "ShardSig", "walk_theory_cell",
    # the interpreted matcher + driver
    "TheoryMatcher", "build_matcher",
    "compile_matcher", "saturate_with_theory", "make_ruleapp_checker",
    "make_congruence_checker", "verify_hooks_for",
]
