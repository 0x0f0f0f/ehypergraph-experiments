"""
``ehyp.core._rebuild`` — Hopcroft signature refinement worklist.

# === REBUILD = IDEMPOTENT MONAD UNIT — bottom-up Hopcroft refinement ===
# Algorithm (SEMANTICS §10.1): per-grade FIFO worklists, signature bucketing,
# seminaive seed (= differential dataflow). Composed-sign merge edge (not a constant +1).
# Propagation up all grades via the use-list / gid references.
#
# REBUILD reads equality through the enriched UF (``UF.canon``).
#
# Cobordism reading: quotient by trivial-boundary cobordisms.
# Algebraically: unit of the idempotent monad T = smallest canonical store ⊒ G.
# Differential reading (conjecture): ΔICO_R factors through Δ-augmented
# stores (matches [zhang-2023-egglog]).
#
# Cite: SEMANTICS.md §10.1 (loop), §10.4 (REBUILD typed as an idempotent operator);
#       [suciu §Method/Rebuild]; [zhang-2023-egglog].
"""
from __future__ import annotations

from collections import defaultdict, deque

import numpy as np

from ehyp.core._store import SoAStore
from ehyp.core._uf import UnionFind


class WorkList:
    """[DEF] Per-grade FIFO worklist. Stores cell gids to re-check."""

    def __init__(self) -> None:
        self._per_grade: dict[int, deque] = defaultdict(deque)

    def seed(self, grade: int, gids) -> None:
        for g in gids:
            self._per_grade[grade].append(int(g))

    def pop_grade(self, grade: int) -> list[int]:
        """Drain all entries for ``grade`` as a single batch."""
        items = list(self._per_grade[grade])
        self._per_grade[grade].clear()
        return items

    def is_empty(self) -> bool:
        return all(len(q) == 0 for q in self._per_grade.values())

    def grades_with_work(self) -> list[int]:
        return sorted(g for g, q in self._per_grade.items() if len(q) > 0)


def _signature_grade_ge2(shape, k: int) -> tuple:
    """The structural congruence signature of a grade ≥ 2 cell: ``(op_id, n_out,
    src-gids)``. Grade ≥ 2 src are gids (rules/theories), so there is no UF canon —
    structural identity only. Grade-1 cells use the batched ``_signature_grade1``
    instead (this path is never reached with grade 1).

    ``n_out`` is in the key for the same reason as the grade-1 signature: a
    variadic-output op (a spider reusing one symbol for ``S(2,1)``/``S(2,2)``) can
    share ``(op, src)`` yet be a different function; without ``n_out`` the positional
    ``tgt`` zip-merge truncates.
    """
    return (shape.op_id, shape.n_out, tuple(int(s) for s in shape.src[k]))


def _canon_shard_src(uf: UnionFind, shape) -> np.ndarray:
    """Canonicalise every src wire of a grade-1 shard in one batched numba call
    (``K × n_in`` wires via ``uf.canon_batch``), returning a ``(K, n_in, 3)`` array
    whose last axis is ``(root, σ, v)`` — the full canon the signature keys on (σ
    matters: ``eq`` is root+sign, so ``f(x)`` and ``f(H·x)`` must not bucket
    together). The signature pass then crosses the Python↔numba wall once per shard
    instead of once per wire — the hottest loop in the engine. Valid for a whole
    bucketing pass: all signatures are computed before any FD-merge in that pass, so
    the canon snapshot does not go stale mid-pass."""
    src = np.ascontiguousarray(shape.src[:shape.K], dtype=np.int64)   # (K, n_in)
    if src.size == 0:
        return np.empty((shape.K, 0, 3), dtype=np.int64)
    roots, sigmas, vals = uf.canon_batch(src.reshape(-1))
    out = np.empty((src.shape[0], src.shape[1], 3), dtype=np.int64)
    out[:, :, 0] = roots.reshape(src.shape)
    out[:, :, 1] = sigmas.reshape(src.shape)
    out[:, :, 2] = vals.reshape(src.shape)      # v = value/phase (enrichment, SEMANTICS §3.2)
    return out


def _signature_grade1(op_id, n_out, canon_src_row, ac_op_ids, hashcons, gid,
                      val: int = 0) -> tuple:
    """The grade-1 signature from an already-canonicalised src row (`_canon_shard_src`,
    a ``(n_in, 3)`` array of ``(root, σ, v)`` triples): sorted src for AC ops, gid fold
    when hashcons is off, no per-wire ``uf.canon``.

    Each src wire is keyed by its full ``(root, σ, v)`` (σ and the value/phase v both
    matter, see ``_canon_shard_src``). ``val`` is the cell's analysis value (the
    ``_val`` value-id). It is part of the congruence key so distinct-value cells (``Z(¼)``
    vs ``Z(½)``, same boundary) are different e-classes; val=0 (⊥) is a constant for plain
    cells."""
    pairs = [(int(r), int(s), int(v)) for r, s, v in canon_src_row]
    if op_id in ac_op_ids:
        pairs.sort()
    canon_src = tuple(pairs)
    if not hashcons:
        return (op_id, n_out, canon_src, int(gid), int(val))
    return (op_id, n_out, canon_src, int(val))


def _leg_witness(store, uf, rshape, rk, oshape, ok) -> tuple:
    """The input-pairing witness ``rep ~ other`` under the op's WireSymmetry.
    ``()`` for a non-reordering op (positional pairing). Otherwise
    ``leg_perm[i] = j`` means ``rep``'s input ``i`` pairs with ``other``'s input ``j`` —
    computed by canonicalising both input rows on their canon keys, then aligning the
    two canon orders. Polymorphic over the abstract enrichment (Sₙ sort / Zₙ rotation /
    Bₙ braid word — same call), no doctrine branch."""
    from ehyp.core._canonizer import wire_symmetry_for

    enrichment = getattr(store, "_enrichment", None)
    wsym = wire_symmetry_for(enrichment, store, int(rshape.op_id))
    if not wsym.reorders:
        return ()
    src_r = [int(w) for w in rshape.src[rk]]
    src_o = [int(w) for w in oshape.src[ok]]
    if not src_r or len(src_r) != len(src_o):
        return ()
    keys_r = [int(uf.canon(w)[0]) for w in src_r]
    keys_o = [int(uf.canon(w)[0]) for w in src_o]
    _, rperm = wsym.canonicalize(keys_r)     # canon order of rep's inputs
    _, operm = wsym.canonicalize(keys_o)     # canon order of other's inputs
    lp = [0] * len(rperm)
    for t in range(len(rperm)):
        lp[rperm[t]] = operm[t]              # t-th canon element pairs across the cells
    return tuple(lp)


def _build_indices(store: SoAStore):
    """Build the two indices REBUILD needs, once per call (cells do not change
    during a pure-congruence rebuild — only wires merge):

      * ``gid_index : gid -> (shape, k)`` — O(1) cell lookup.
      * ``uses : raw_src_wire -> [grade-1 gids]`` — the e-graph **use-list**
        (egg's e-class ``parents``). Keyed by raw wire id so it stays valid as
        canon ids change under merges. This is how a grade-1 wire merge finds
        the downstream cells to re-bucket.

    Returns ``(gid_index, uses)``. Cost O(N + nnz).
    """
    gid_index: dict[int, tuple] = {}
    uses: dict[int, list[int]] = defaultdict(list)
    for shape, k in store.scan():                # the one live-cell seam (dead-skipping)
        g = int(shape.gid[k])
        gid_index[g] = (shape, k)
        if shape.grade == 1:
            for w in shape.src[k]:
                uses[int(w)].append(g)
    return gid_index, uses


# NOTE: the canonizers (`fuse_spiders`, `_operator_op_ids`) live in
# ``ehyp.core._canonizer`` (the Omelets-&-Onions absorption ladder) — this
# module is only congruence closure.


def rebuild(store: SoAStore, *, max_rounds: int = 1000) -> int:
    """Closure operator T to fixpoint (SEMANTICS.md §10.2, §10.4).

    Returns the number of rounds executed (≤ max_rounds).

    Algorithm: per-grade FIFO worklists seeded with all cells; bucket by
    signature; merge bucket-mates via UF.assert_eq; propagate up grades via
    parents_of; iterate until no bucket has ≥ 2 entries at any grade.
    """
    wl = WorkList()
    for shape in store.iter_shards():            # metadata seed (all shards, incl. dead gids)
        wl.seed(shape.grade, [int(g) for g in shape.gid])
    return rebuild_incremental(store, wl, max_rounds=max_rounds)


def rebuild_incremental(
    store: SoAStore, wl: WorkList, *, max_rounds: int = 1000,
) -> int:
    """Seminaive incremental rebuild, congruence closure to fixpoint
    ([zhang-2023-egglog]).

    WRITE seeds ``wl`` with newly-affected cells (the Δ); this drains it and
    cascades merges. The cascade propagates along **wires** (the e-graph
    use-list / egg ``parents``), not cell-gids: when a grade-1 merge unifies
    two cells' ``tgt`` wires, the cells that must re-bucket are exactly those
    whose ``src`` contains a merged wire.
    """
    uf = store.uf
    ac_op_ids = getattr(store, "ac_op_ids", frozenset())
    hashcons = getattr(store, "hashcons", True)
    forest = getattr(store, "_proof_forest", None)   # PROOF: record congruence edges
    gid_index, uses = _build_indices(store)
    rounds = 0
    while not wl.is_empty() and rounds < max_rounds:
        rounds += 1
        merged_wires: list[int] = []        # raw tgt wires unified this round (grade-1)
        merged_gids_this_round: set[int] = set()   # grade ≥ 2 structural aliases

        for grade in wl.grades_with_work():
            gids = wl.pop_grade(grade)
            if not gids:
                continue

            # Bucket by signature (op_id, n_out, canon(src)) — the FD key (sorted src
            # for AC ops; see _signature_grade1). Grade-1 src wires are canonicalised in one
            # batched numba call per shard (``canon_cache``), not per wire;
            # grade≥2 src are gids (structural identity, no canon).
            buckets: dict[tuple, list[int]] = defaultdict(list)
            canon_cache: dict[int, np.ndarray] = {}
            for gid in gids:
                entry = gid_index.get(gid)
                if entry is None:
                    continue
                shape, k = entry
                if grade == 1:
                    cc = canon_cache.get(id(shape))
                    if cc is None:
                        cc = _canon_shard_src(uf, shape)
                        canon_cache[id(shape)] = cc
                    sig = _signature_grade1(shape.op_id, shape.n_out, cc[k],
                                            ac_op_ids, hashcons, shape.gid[k],
                                            int(shape.val[k]))
                else:
                    sig = _signature_grade_ge2(shape, k)
                buckets[sig].append(gid)

            for sig, bucket in buckets.items():
                if len(bucket) < 2:
                    continue
                rep = bucket[0]
                rshape, rk = gid_index[rep]
                # The cell to keep matchable after dedup: the first DATUM in the
                # bucket (a PROGRAM cell is never matchable, so it cannot be the live
                # representative). Only meaningful at grade 1.
                live_rep = next((g for g in bucket if g not in store.program_cells),
                                rep)
                for other in bucket[1:]:
                    if other == rep:
                        continue
                    oshape, ok = gid_index[other]
                    if grade == 1:
                        # Functional dependency: equal (op, canon(src)) ⇒ equal
                        # output. Unify the tgt wires (guarded so already-equal
                        # wires don't re-merge — this is what guarantees
                        # termination: each recorded merge strictly shrinks the
                        # number of distinct canon classes).
                        # Leg witness: the input pairing rep~other, produced once by
                        # the op's WireSymmetry (Sₙ/Zₙ/Bₙ — polymorphic, no doctrine
                        # branch), so ``explain`` replays it instead of greedy
                        # re-pairing. ``()`` ⇒ positional (Free / non-reordering op).
                        leg_perm = _leg_witness(store, uf, rshape, rk, oshape, ok)
                        did_merge = False
                        for w_r, w_o in zip(rshape.tgt[rk], oshape.tgt[ok]):
                            w_r, w_o = int(w_r), int(w_o)
                            if uf.canon(w_r)[0] != uf.canon(w_o)[0]:
                                uf.assert_eq(w_r, w_o)
                                if forest is not None:
                                    # PROOF: the two cells are congruent (equal op +
                                    # pairwise-equal inputs ⇒ equal outputs); record the
                                    # witnesses so ``explain`` recurses on their inputs.
                                    forest.record_congruence(w_r, w_o, rep, other,
                                                             leg_perm=leg_perm)
                                merged_wires.append(w_r)
                                merged_wires.append(w_o)
                                did_merge = True
                        if did_merge:
                            merged_gids_this_round.add(other)
                        # E-node dedup: ``other`` has the same signature as ``rep``
                        # (same bucket) ⇒ it is a congruence-duplicate. Mark every
                        # DATUM duplicate dead so the matcher stops re-scanning /
                        # re-firing it. Keep one live datum: never kill the live rep,
                        # and never kill a PROGRAM (rule) cell.
                        if (other not in store.program_cells
                                and other != live_rep):
                            store.mark_dead(other)
                    else:
                        # Higher-grade structural identity: record the alias;
                        # propagate to gid-parents below. NOTE (asymmetry, by design):
                        # unlike grade-1 this does not add ``other`` to ``dead_cells``,
                        # so two congruent grade≥2 cells both stay live. Grade≥2 is the
                        # PROGRAM layer (rules / theory composites), which is immutable
                        # and never re-matched as datum, so the "one live rep per
                        # signature" invariant (an e-node-dedup / matcher concern) does
                        # not apply here. If grade≥2 ever carries live DATUM, this branch
                        # must dedup like grade-1.
                        merged_gids_this_round.add(other)

        made_progress = False

        # Grade-1 propagation: re-seed cells whose src touches a merged wire
        # (the use-list cascade — egg's parents re-canonicalisation).
        if merged_wires:
            seed1: set[int] = set()
            for w in merged_wires:
                seed1.update(uses.get(w, ()))
            if seed1:
                wl.seed(1, seed1)
            made_progress = True

        # Grade ≥ 2 propagation: re-seed cells referencing a merged gid.
        if merged_gids_this_round:
            for g, (shape, k) in gid_index.items():
                if shape.grade < 2:
                    continue
                row = list(shape.src[k]) + list(shape.tgt[k])
                if any(int(x) in merged_gids_this_round for x in row):
                    wl.seed(shape.grade, [g])
            made_progress = True

        if not made_progress:
            break

    # NOTE: ``max_rounds`` is a backstop. Reaching it with work pending means the store
    # is not yet fully closed, but goal-directed proving short-circuits on the goal and
    # a caller doing full saturation reads ``reached_fp`` — so this is not silently
    # wrong. (An earlier raise-on-exhaustion here broke working goal-directed proofs.)
    return rounds


__all__ = ["WorkList", "rebuild", "rebuild_incremental"]
