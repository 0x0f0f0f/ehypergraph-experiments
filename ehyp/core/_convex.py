"""
``ehyp.core._convex`` — Axis 2 (topological) soundness: the path-induced /
convex match filter (Hadzihasanovic `layerings.tex:1374`, Bonchi II Def. 22).

We are in the e-hypergraph / e-computad (alifib) case with coarity>1 everywhere:
a rewrite may only fire on a **convex** (path-induced) sub-hypergraph — one you can
contract to a single node without creating a cycle. Firing on a non-convex match is
unsound (it would rewrite across a feedback path that isn't part of the redex).

One predicate, parameterised by the abstract enrichment (its tier), never by a
doctrine name:

  * ``needs_convex_for_rule(enrichment, rule_walk)`` — the per-rule gate. The convex
    filter runs at RED/OUT (drop-monogamy: Frobenius/ZX; braided) for any rule, AND at
    AMBER (bare SMC) for any rule whose LHS is **not strongly connected** (Bonchi II
    Def. 37 / III Def. 5.6): a left-connected rule (left-linear + strongly-connected
    LHS) makes every match convex (Bonchi II Thm 38), so only then is the filter
    vacuous. The walk-level check covers strong connectivity, not left-linearity. The
    gate is conservative: at RED, under Frobenius, full DPOI is sound without convexity
    (Bonchi I), so filtering can only cost completeness there. SAFE (cartesian/planar)
    skips the filter. The older tier-only ``needs_convex_filter`` skipped
    non-left-connected AMBER rules, which is unsound.
  * ``lhs_strongly_connected(rule_walk)`` — Bonchi II Def. 37: every LHS boundary INPUT
    wire reaches every boundary OUTPUT wire by a directed data-flow path.
  * ``needs_convex_filter(enrichment)`` — the tier-only half (RED/OUT), kept for
    callers with no rule in hand; must not be used alone at AMBER.
  * ``is_convex(cells, store)`` — the runtime test: contract the matched cell set ``W``
    in the data-flow graph and check for a cycle (a path that LEAVES ``W`` and returns).
    ``O(V+E)`` over the reachable region.
"""
from __future__ import annotations

from typing import Any, Iterable


def needs_convex_filter(enrichment: Any) -> bool:
    """The tier-only half of the convex gate (polymorphic on the enrichment's tier, not
    its name): ``True`` at RED/OUT, where drop-monogamy lets a context path wrap the redex
    into a cycle. ``False`` at SAFE/AMBER — but that is the full answer only at SAFE: at
    AMBER a rule whose LHS is not strongly connected still needs the filter (Bonchi III
    Def. 5.6), so prefer :func:`needs_convex_for_rule`, which has the rule in hand. Kept
    for callers without a rule."""
    from ehyp.core.enrichment import Tier, derive_tier

    return derive_tier(enrichment) in (Tier.RED, Tier.OUT)


def lhs_strongly_connected(rule_walk: Any) -> bool:
    """Bonchi II Def. 37: the rule LHS is **strongly connected** iff every boundary
    INPUT wire has a directed data-flow path to every boundary OUTPUT wire. A
    strongly-connected LHS makes every match convex (Bonchi II Thm 38 / III Thm 5.3), so
    the convex filter is vacuous for it; a non-strongly-connected LHS may admit a
    non-convex ("hole-leaving") match and must be filtered.

    Built from the matcher's ``RuleWalk``: each LHS conjunct consumes ``var_names`` and
    produces ``out_names`` (one cell-hop edge consumed→produced); the boundary inputs are
    the wires consumed but never produced; the boundary outputs are ``lhs_root_names``.
    An empty / ground (no free input) / output-free LHS is vacuously strongly connected."""
    conjuncts = getattr(rule_walk, "lhs_conjuncts", ())
    if not conjuncts:
        return True
    produced: set[str] = set()
    consumed: set[str] = set()
    succ: dict[str, set[str]] = {}
    for c in conjuncts:
        produced.update(c.out_names)
        consumed.update(c.var_names)
        for iw in c.var_names:
            succ.setdefault(iw, set()).update(c.out_names)
    inputs = consumed - produced                      # free boundary inputs
    outputs = set(getattr(rule_walk, "lhs_root_names", ()))
    if not inputs or not outputs:
        return True                                   # nothing that could disconnect
    for x in inputs:                                  # every input reaches every output
        seen = {x}
        stack = [x]
        while stack:
            w = stack.pop()
            for nxt in succ.get(w, ()):
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        if not outputs <= seen:
            return False
    return True


def needs_convex_for_rule(enrichment: Any, rule_walk: Any) -> bool:
    """Per-rule convex-filter gate (conservative). ``True`` iff the runtime
    :func:`is_convex` check must run for matches of this rule: at RED/OUT (drop-monogamy,
    any rule), and at AMBER for a rule whose LHS is **not** strongly connected
    (Bonchi II Def. 37 — a non-convex match can then arise and is DPO-unsound in bare
    SMC, Bonchi II Thm 35). SAFE (cartesian/planar) skips the filter. Replaces the
    tier-only gate, which skipped non-left-connected AMBER rules."""
    from ehyp.core.enrichment import Tier, derive_tier

    tier = derive_tier(enrichment)
    if tier in (Tier.RED, Tier.OUT):
        return True
    if tier is Tier.AMBER:
        return not lhs_strongly_connected(rule_walk)
    return False                                      # SAFE: cartesian / planar


def _flow_consumers(store) -> dict[int, list[int]]:
    """``canon src-wire -> [cell gids consuming it]`` over live grade-1 cells — the
    forward data-flow adjacency (an e-node's inputs are the wires it consumes)."""
    uf = store.uf
    consumers: dict[int, list[int]] = {}
    for shape, k in store.scan(grade=1):         # live grade-1 cells (dead-skipping seam)
        g = int(shape.gid[k])
        for w in shape.src[k]:
            r = int(uf.canon(int(w))[0])
            consumers.setdefault(r, []).append(g)
    return consumers


def _cell_outputs(store) -> dict[int, list[int]]:
    """``cell gid -> [canon tgt-wires]`` over live grade-1 cells."""
    uf = store.uf
    outs: dict[int, list[int]] = {}
    for shape, k in store.scan(grade=1):         # live grade-1 cells (dead-skipping seam)
        outs[int(shape.gid[k])] = [int(uf.canon(int(w))[0]) for w in shape.tgt[k]]
    return outs


def is_convex(cells: Iterable[int], store) -> bool:
    """True iff the matched cell set ``W`` is CONVEX (path-induced) in the store's
    data-flow graph: contracting ``W`` to one node creates NO cycle. Equivalently, no
    data-flow path leaves ``W`` (through a cell not in ``W``) and returns to ``W``.

    Sound topological gate (`layerings.tex:1374` — contract ``W``, test for a cycle,
    ``O(V+E)``). An empty / singleton ``W`` is trivially convex."""
    W = {int(c) for c in cells}
    if len(W) <= 1:
        return True
    consumers = _flow_consumers(store)
    outs = _cell_outputs(store)

    # Seed the BFS with the NON-W cells that consume a W output (the first step out of
    # W). Any of them that feeds back into a W input is a W → … → W cycle ⇒ non-convex.
    frontier: list[int] = []
    for c in W:
        for w in outs.get(c, ()):
            for d in consumers.get(w, ()):
                if d not in W:
                    frontier.append(d)

    seen: set[int] = set()
    while frontier:
        d = frontier.pop()
        if d in seen:
            continue
        seen.add(d)
        for w in outs.get(d, ()):
            for e in consumers.get(w, ()):
                if e in W:
                    return False          # left W (via d ∉ W) and returned ⇒ cycle
                if e not in seen:
                    frontier.append(e)
    return True


__all__ = [
    "needs_convex_filter",
    "needs_convex_for_rule",
    "lhs_strongly_connected",
    "is_convex",
]
