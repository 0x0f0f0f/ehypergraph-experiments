"""
``ehyp.core._store`` — the one columnar carrier: SoA shards.

# === CARRIER STORE — SoA shards, authoritative ===
# SoA shards keyed by (grade, n_in, n_out, op_id) are the one authoritative store.
#
# === SIGN CANONICALITY (SEMANTICS.md §3.2, §3.4) ===
# Cells are sign-distinct at intern: f(x) and f(-x) are different rows. The grade-1
# hashcons key folds each leg's σ into the key (see ``intern``); REBUILD merges
# sign-related cells via assert_eq when the theory's (sym^σ) rule fires.
# Not implemented: an AC signature that ignores per-slot sign.
#
# Cite: SEMANTICS.md §3.2 (columnar store), §3.3 (oriented thinness), §10.4 (intern);
#       [hk-book] ogposets.tex:865 (oriented thinness);
#       [wang-2023-free-join] (rectangular shard rows).

Roles (SEMANTICS.md §14.1): PROGRAM = shard rows at grade ≥ 2 (rules, theories) the
interpreted matcher reads; DATUM = grade 0/1 rows (wires, boxes); PROOF = grade-ℓ+1
step rows — same form, distinguished by grade.
"""
from __future__ import annotations

from typing import Iterator

import numpy as np

from ehyp.core._hashcons import BatchHashcons
from ehyp.core._symbols import GidAllocator, SymbolTable
from ehyp.core._uf import IntUF, UnionFind


# [DEF] Shard key shape.
ShardKey = tuple[int, int, int, int]   # (grade, n_in, n_out, op_id)


class Shape:
    """[DEF] Per-shard SoA data block (the authoritative store).

    All rows in a shard share the SAME ``(grade, n_in, n_out, op_id)`` —
    `[wang-2023-free-join]` rectangular tables.
    """

    __slots__ = (
        "_grade", "_n_in", "_n_out", "_op_id",
        "_gid", "_src", "_tgt", "_sign", "_val", "_K", "_cap",
    )

    def __init__(
        self, grade: int, n_in: int, n_out: int, op_id: int,
        initial_capacity: int = 16,
    ) -> None:
        self._grade = grade
        self._n_in = n_in
        self._n_out = n_out
        self._op_id = op_id
        self._gid = np.empty(initial_capacity, dtype=np.int64)
        self._src = np.empty((initial_capacity, n_in), dtype=np.int64)
        self._tgt = np.empty((initial_capacity, n_out), dtype=np.int64)
        self._sign = np.zeros(initial_capacity, dtype=np.int64)
        self._val = np.zeros(initial_capacity, dtype=np.int64)
        self._K = 0
        self._cap = initial_capacity

    @property
    def grade(self) -> int:
        return self._grade

    @property
    def n_in(self) -> int:
        return self._n_in

    @property
    def n_out(self) -> int:
        return self._n_out

    @property
    def op_id(self) -> int:
        return self._op_id

    @property
    def K(self) -> int:
        return self._K

    @property
    def src(self) -> np.ndarray:
        """Read-only view of the src column."""
        return self._src[: self._K].view()

    @property
    def tgt(self) -> np.ndarray:
        """Read-only view of the tgt column."""
        return self._tgt[: self._K].view()

    @property
    def gid(self) -> np.ndarray:
        """Read-only view of the gid column."""
        return self._gid[: self._K].view()

    @property
    def sign(self) -> np.ndarray:
        return self._sign[: self._K].view()

    @property
    def val(self) -> np.ndarray:
        return self._val[: self._K].view()

    def _grow(self, n_new: int) -> None:
        new_cap = max(self._cap * 2, self._K + n_new)

        def _expand(arr, new_shape):
            new_arr = np.empty(new_shape, dtype=arr.dtype)
            new_arr[: arr.shape[0]] = arr
            return new_arr

        self._gid = _expand(self._gid, new_cap)
        self._src = _expand(self._src, (new_cap, self._n_in))
        self._tgt = _expand(self._tgt, (new_cap, self._n_out))
        self._sign = _expand(self._sign, new_cap)
        self._val = _expand(self._val, new_cap)
        # Zero-init new sign/val slots.
        self._sign[self._cap:] = 0
        self._val[self._cap:] = 0
        self._cap = new_cap

    def append_rows(
        self, gids: np.ndarray, src_block: np.ndarray, tgt_block: np.ndarray,
        sign_block: np.ndarray | None = None,
        val_block: np.ndarray | None = None,
    ) -> None:
        """Append ``n`` rows. Grows arena if needed."""
        n = gids.shape[0]
        if self._K + n > self._cap:
            self._grow(n)
        start = self._K
        end = start + n
        self._gid[start:end] = gids
        self._src[start:end] = src_block
        self._tgt[start:end] = tgt_block
        if sign_block is not None:
            self._sign[start:end] = sign_block
        if val_block is not None:
            self._val[start:end] = val_block
        self._K = end


class SoAStore:
    """[DEF] The one columnar carrier per SEMANTICS.md §3.2.

    SoA shards over one global gid space (authoritative).

    Owns the SymbolTable, GidAllocator, and the wire UF. Carrier wraps
    SoAStore and adds the public API + verbs.
    """

    def __init__(self, *, uf: UnionFind | None = None) -> None:
        self._symbols = SymbolTable()
        # Analysis-value table. A per-cell value (the ``_val``
        # column) is an interned hashable — a rational ``Fraction`` phase reduced mod 2
        # for ZX, but the mechanism is value-agnostic (chyp's edge ``value: Any`` /
        # egglog's primitive-valued constructor argument). id 0 is reserved for "no
        # value" (``None``): interning ``None`` first pins it there, so a plain cell
        # (val=0) carries no analysis datum. Combined by a rewrite/canonizer (fusion
        # sums mod 2), not an egg-style analysis-merge — sum-mod-2 is a group, not a
        # join-semilattice (egg `Analysis::merge` requires idempotence; ours is not).
        self._values = SymbolTable()
        self._values.intern(None)                # id 0 ≡ ⊥ (no value)
        self._gid_alloc = GidAllocator()
        self._uf = uf if uf is not None else IntUF()
        self._shards: dict[ShardKey, Shape] = {}
        self._shard_hashcons: dict[ShardKey, BatchHashcons] = {}
        # Canonical-identification policy: op_ids whose src is a multiset, i.e.
        # commutative ops absorbed by REBUILD's signature (sorted src). Sound
        # only for genuinely-commutative ops — the carrier sets this from the
        # theory's commutativity axioms under the enrichment's absorb policy
        # (SEMANTICS §3.4 semantic e-id / multiset canonizer).
        self.ac_op_ids: frozenset[int] = frozenset()
        # PROGRAM vs DATUM (SEMANTICS §14.1): the grade-1 cells lowered from
        # a rule's LHS/RHS pattern are PROGRAM — the matcher must not fire on them
        # (a rule matching its own pattern is a spurious self-match). Their gids live
        # here; the matcher scan (functors/carrier_matcher) excludes them so it
        # fires only on DATUM (goal) cells — the in-store counterpart of the oracle's
        # scratch-carrier "rule never matches itself". Populated by ``lower_theory``.
        self.program_cells: set[int] = set()

        # ── Two distinct exclusion concepts (do not conflate — see is_live) ──────
        #
        # (A) Canonizer re-derivation guards (`fused_cells`, `pi_commuted_cells`).
        #     A canonizer that interns a derived cell records that cell here so it
        #     does not consume its own output as an input on the next pass (a
        #     re-derivation loop). These cells are otherwise fully live — visible to the
        #     matcher, to congruence, and to extraction. Each guard is private to the
        #     one canonizer that fills it (a fusion-derived spider is still a valid
        #     π-commute input, and vice-versa), so the two sets are not merged.
        #
        # (B) Scan liveness (`dead_cells`, queried via `is_live`). A dead cell is a
        #     congruence-duplicate e-node; it is invisible to every scan/extraction.
        #
        # These are orthogonal: a fusion-derived spider is in (A) but live for (B).
        # (A) cannot be folded into (B): marking a fusion original dead would delete the
        # LHS structure `prove` needs, and not guarding re-fusion double-counts the
        # external legs. Disabling the `fused_cells` guard fails
        # `test_spider_fusion_across_fired_gap_proves` while `dead_cells` is untouched,
        # so e-node dedup does not make `fused_cells` redundant. `is_live` is the single
        # definition of (B) only.

        # (A) Spider cells interned by ``fuse_spiders`` (the fusion-derived canonical
        # spiders, not the originally-lowered ones). Excluded as fusion inputs on a
        # re-fusion pass so a component that contains both a previously-fused spider
        # and its constituents does not double-count the external legs.
        # They stay live e-nodes for congruence. Populated by fuse_spiders.
        self.fused_cells: set[int] = set()

        # (A) Bare state/effect cells interned by ``pi_commute`` (the negated companion
        # of a π-commuted pair). Excluded as bare-cell inputs on a re-scan so the same
        # π-cell is not commuted a second time using its own just-produced companion
        # (a spurious "round trip" — the same re-derivation-guard rationale as
        # `fused_cells`, but private to pi_commute). Populated by pi_commute.
        self.pi_commuted_cells: set[int] = set()

        # (B) E-node dedup (egg-style canonical hashcons). When REBUILD's FD-collapse
        # finds two grade-1 cells with the same signature ``(op, n_out, canon src)``
        # it merges their outputs and marks the redundant one dead here. Every scan
        # asks ``is_live`` (the matcher scan, the WRITE ``_find_cell``,
        # producer scans, extraction) so the append-only store does not let
        # congruence-duplicate e-nodes accumulate and re-fire — assoc/AC saturation
        # then converges instead of doubling the cell count per round.
        # A dead cell stays physically in the SoA shard (we never compact); it is just
        # invisible to matching. One live representative per signature is guaranteed.
        self.dead_cells: set[int] = set()

        # Wire types (grade-0 object labels). Every wire carries an object (the
        # discopy ``Ob`` it transports — ``X``, ``qubit``, …); the store keeps it so
        # extraction reconstructs a faithfully-typed diagram and the discopy
        # round-trip law holds. Stored as opaque tokens (``object``) — ``core`` never
        # imports discopy (the DAG); the functor passes the ``Ob`` in and reads it
        # back out. ``op_dom``/``op_cod`` cache each op's boundary objects so the
        # WRITE (`_instantiate`) can type the wires of a derived cell whose op was
        # already seen at lowering — types propagate through saturation, not just the
        # initial diagram.
        self.wire_obj: dict[int, object] = {}
        self.op_dom: dict[int, tuple] = {}
        self.op_cod: dict[int, tuple] = {}

        # PROOF role (SEMANTICS §14.1): the carrier binds its ``ProofForest`` here when proofs
        # are on, so the hot loops (REBUILD's congruence FD-merge, the canonizer's
        # absorbed-law wire merges, the matcher's rule firings) can record a justified
        # edge per merge without importing the carrier or the functor. ``None`` ⇒
        # proofs off (a plain UF; no provenance kept).
        self._proof_forest = None

    @property
    def symbols(self) -> SymbolTable:
        return self._symbols

    @property
    def values(self) -> SymbolTable:
        """The analysis-value interner (`Fraction` phase ↔ int64 value-id)."""
        return self._values

    def intern_value(self, value) -> int:
        """Intern an analysis value (any hashable — a `Fraction` phase mod 2) and
        return its value-id. ``None`` ⇒ 0 (⊥, no value)."""
        if value is None:
            return 0
        return self._values.intern(value)

    def value_of(self, vid: int):
        """Recover the analysis value from a value-id (``None`` for 0/⊥)."""
        return self._values.lookup(int(vid)) if vid else None

    # ── concept (B) scan-liveness interface — one read + one write over
    # ``dead_cells`` so the "which set means what" invariant is an interface, not just a
    # comment. (The per-canonizer re-derivation guards ``fused_cells``/``pi_commuted_cells``
    # are concept (A), each privately owned by the one engine that fills it — see __init__.)
    def is_live(self, gid: int) -> bool:
        """Is cell ``gid`` visible to a scan / extraction? (concept (B), scan
        liveness — the single definition.) False iff it is a congruence-DUPLICATE
        e-node in ``dead_cells``. NOT about the concept-(A) re-derivation guards
        (``fused_cells`` / ``pi_commuted_cells``) — those cells stay live. Hot Python
        scan loops hoist ``dead = self.dead_cells`` and inline ``gid not in dead`` to
        avoid a per-cell call; this is the canonical form for cold paths (extraction)."""
        return gid not in self.dead_cells

    def mark_dead(self, gid: int) -> None:
        """Mark cell ``gid`` a congruence-DUPLICATE e-node (concept (B)): invisible to
        every subsequent scan/extraction but kept physically in its shard (the store is
        append-only, never compacted). The one WRITE for scan liveness — pairs with
        ``is_live``; REBUILD's FD-collapse is its only caller."""
        self.dead_cells.add(int(gid))

    def live_cells_at(self, grade: int) -> Iterator[int]:
        """Iterate the LIVE (``is_live``) gids at ``grade`` — the cold-path scan surface
        (extraction, introspection) that already filters concept-(B) dead cells, so a
        caller never re-implements the ``gid not in dead_cells`` guard."""
        dead = self.dead_cells
        for shape in self._shards.values():
            if shape.grade != grade:
                continue
            for k in range(shape.K):
                g = int(shape.gid[k])
                if g not in dead:
                    yield g

    @property
    def gid_alloc(self) -> GidAllocator:
        return self._gid_alloc

    @property
    def uf(self) -> UnionFind:
        return self._uf

    def _get_or_make_shard(
        self, grade: int, n_in: int, n_out: int, op_id: int,
    ) -> tuple[Shape, BatchHashcons]:
        key = (grade, n_in, n_out, op_id)
        if key not in self._shards:
            self._shards[key] = Shape(grade, n_in, n_out, op_id)
            # Hashcons key = (n_in src wire-ids canonicalised) + (n_out tgt wire-ids),
            # plus — for grade-1 cells — the ANALYSIS VALUE (`_val`) as a trailing slot
            # so ``Z(¼)`` and ``Z(½)`` (same boundary, different phase value) do NOT
            # hashcons-collapse to one cell. val=0 (⊥) for a plain cell makes it a
            # constant column ⇒ byte-identical to the pre-value behaviour.
            # The (grade, op_id) part is implicit in the shard key.
            vw = 1 if grade == 1 else 0
            self._shard_hashcons[key] = BatchHashcons(n_slots=n_in + n_out + vw)
        return self._shards[key], self._shard_hashcons[key]

    def type_wire(self, wire: int, obj) -> None:
        """Label ``wire`` with its grade-0 object (idempotent — first label wins,
        since a merged class is type-homogeneous)."""
        if obj is not None:
            self.wire_obj.setdefault(int(wire), obj)

    def wire_type(self, wire: int):
        """The object labelling ``wire`` (or its e-class), or ``None`` if untyped.
        A wire and its UF root share a type, so we try the raw id then the root."""
        obj = self.wire_obj.get(int(wire))
        if obj is not None:
            return obj
        try:
            root = int(self._uf.canon(int(wire))[0])
        except (IndexError, ValueError):
            return None
        return self.wire_obj.get(root)

    def _type_boundary(self, op_id, src, tgt, dom_obj, cod_obj) -> None:
        """Record a grade-1 cell's boundary objects: cache the op's dom/cod (so the
        WRITE can type DERIVED cells of the same op) and label this cell's src/tgt
        wires. A variadic op (spider — one op_id across arities) caches its FIRST
        seen boundary; later arities reuse the homogeneous object via the ``[-1]``
        fall-through, which is exactly right for a single-operator spider."""
        if cod_obj is not None:
            self.op_cod.setdefault(op_id, tuple(cod_obj))
        if dom_obj is not None:
            self.op_dom.setdefault(op_id, tuple(dom_obj))
        cod = cod_obj if cod_obj is not None else self.op_cod.get(op_id)
        if cod:
            for i, w in enumerate(tgt):
                self.type_wire(int(w), cod[i] if i < len(cod) else cod[-1])
        dom = dom_obj if dom_obj is not None else self.op_dom.get(op_id)
        if dom:
            for i, w in enumerate(src):
                self.type_wire(int(w), dom[i] if i < len(dom) else dom[-1])

    def intern(
        self, grade: int, op_sym, src: list[int] | np.ndarray,
        tgt: list[int] | np.ndarray,
        *, sign: int = 0, val: int = 0, value=None,
        dom_obj=None, cod_obj=None,
    ) -> int:
        """Intern a single cell.

        Args:
            grade: cell grade.
            op_sym: any hashable; interned into SymbolTable.
            src: src wire-ids (will be UF-canonicalised) for grade-1 cells;
                 lower-grade-cell gids for grade ≥ 2 cells.
            tgt: same shape as src for tgt.
            sign, val: edge labels for the cell (``sign`` = structural orientation;
                       ``val`` = the analysis value-id — an interned analysis datum).
            value: a hashable ANALYSIS VALUE (a `Fraction` phase mod 2); interned into
                   the value table and stored in ``_val``. Takes precedence over an
                   explicit ``val`` id when given. ``None`` ⇒ no value (⊥, id 0).

        Returns the cell's tagged gid.

        Hashcons-by-key happens here (per-shard). The key is the
        canonicalised src/tgt + grade + op. Doctrine-aware identification
        (Cartesian / AC / spider) is REBUILD's job, not here.
        """
        op_id = self._symbols.intern(op_sym)
        if value is not None:
            val = self.intern_value(value)         # analysis datum → value-id
        n_in = len(src)
        n_out = len(tgt)
        # Label the boundary wires with their objects (and cache the op's dom/cod so
        # WRITE-derived cells of the same op inherit types). Done on EVERY intern
        # (incl. a hashcons hit) because the caller's wires are used downstream
        # regardless. Grade-1 only — higher grades reference gids, not wires.
        if grade == 1:
            self._type_boundary(op_id, src, tgt, dom_obj, cod_obj)
        # Canonicalise src/tgt via UF (eager canon-on-intern).
        # For grade-0 cells: src/tgt are wires → UF.canon. For grade ≥ 1: src/tgt
        # are gids → no UF canon (just byte equality).
        src_a = np.asarray(src, dtype=np.int64)
        tgt_a = np.asarray(tgt, dtype=np.int64)
        # Sign fold: the hashcons key encodes each grade-1 leg's full enriched canon
        # ``(root, σ)`` as one int64 ``2·root + σ`` — same key width, but σ-aware
        # (aligned with the congruence ``_signature``). A leg reached through an H (σ=1)
        # edge keys distinctly from a plain (σ=0) leg on the same root, so ``f(x)`` and
        # ``f(H·x)`` (and, for a colourless spider, X vs Z) do not collapse. The stored
        # src/tgt keep the raw σ-bearing wires (below) so fusion/congruence — which
        # re-canon — recover σ; σ=0 for every leg with no H before it ⇒ byte-identical for
        # op-colour doctrines.
        if grade == 1 and n_in > 0:
            roots, sig, _ = self._uf.canon_batch(src_a)
            src_canon = roots
            src_key = roots * 2 + sig
        else:
            src_canon = src_a
            src_key = src_a
        if grade == 1 and n_out > 0:
            roots, sig, _ = self._uf.canon_batch(tgt_a)
            tgt_canon = roots
            tgt_key = roots * 2 + sig
        else:
            tgt_canon = tgt_a
            tgt_key = tgt_a

        shape, hc = self._get_or_make_shard(grade, n_in, n_out, op_id)
        # Hashcons lookup. Grade-1 keys carry the analysis value (`_val`) as a trailing
        # slot so distinct-value cells (``Z(¼)`` vs ``Z(½)``) do not collapse; val=0 is
        # a constant column for plain cells (byte-identical to pre-value).
        if grade == 1:
            key = np.concatenate(
                [src_key, tgt_key, np.array([val], dtype=np.int64)]
            ).reshape(1, -1)
        else:
            key = np.concatenate([src_canon, tgt_canon]).reshape(1, -1)
        existing_gid = hc.get(key[0])
        if existing_gid is not None:
            # Already interned at this shard. Find the gid.
            return existing_gid
        # Allocate tagged gid + append.
        tagged_gid = self._gid_alloc.fresh(grade)
        # Insert into hashcons using the tagged gid (not hc's internal counter).
        hc.intern_batch(key, gid_start=tagged_gid)
        # Store the raw σ-bearing leg wires (grade-1) — not the
        # σ-erased roots — so consumers that re-canon (congruence `_signature`, fusion,
        # extraction) recover each leg's ``(root, σ)`` and can separate colours. Dedup is
        # already handled by the σ-aware KEY above, so storing raw is safe. Grade≥2 legs
        # are gids (src_canon == src_a) ⇒ unchanged.
        shape.append_rows(
            np.array([tagged_gid], dtype=np.int64),
            src_a.reshape(1, -1) if grade == 1 else src_canon.reshape(1, -1),
            tgt_a.reshape(1, -1) if grade == 1 else tgt_canon.reshape(1, -1),
            np.array([sign], dtype=np.int64),
            np.array([val], dtype=np.int64),
        )
        return tagged_gid

    def view_shard(self, key: ShardKey) -> Shape | None:
        return self._shards.get(key)

    def view_cells_at(self, grade: int) -> Iterator[Shape]:
        """Iterate read-only views of all shards at ``grade``."""
        for key, shape in self._shards.items():
            if key[0] == grade:
                yield shape

    def iter_shards(self, grade: int | None = None) -> Iterator[Shape]:
        """Every shard (optionally at ``grade``) — the one shard-metadata view, so
        callers that need op-symbol/arity metadata (not live rows) do not touch the raw
        ``_shards`` dict."""
        for key, shape in self._shards.items():
            if grade is None or key[0] == grade:
                yield shape

    def scan(self, grade: int | None = None, op_ids=None, *, exclude=frozenset()):
        """The one live-cell scan seam: yield ``(shape, k)`` for every cell —
        optionally at ``grade`` and/or with ``op_id ∈ op_ids`` — that is not dead and
        not in ``exclude`` (pass ``program_cells`` to skip rule-pattern cells). Callers
        do not iterate ``_shards.values()`` or hand-roll the dead/program skip; they
        read canon rows / op symbols off the yielded ``(shape, k)``."""
        dead = self.dead_cells
        skip = (dead | exclude) if exclude else dead
        for key, shape in self._shards.items():
            if grade is not None and key[0] != grade:
                continue
            if op_ids is not None and shape.op_id not in op_ids:
                continue
            for k in range(shape.K):
                if int(shape.gid[k]) in skip:
                    continue
                yield shape, k

    def n_cells_at(self, grade: int) -> int:
        return sum(s.K for k, s in self._shards.items() if k[0] == grade)

    def n_cells(self) -> int:
        """Total cell rows across all shards (live-ish; a monotone progress signature —
        canonizers only ever add rows). Public so the canonizer ladder reads store progress
        without reaching ``_shards``."""
        return sum(int(s.K) for s in self._shards.values())


__all__ = ["Shape", "SoAStore", "ShardKey"]
