"""
``ehyp.core.carrier`` — the public Carrier.

# === CARRIER — THE ONE COLUMNAR HOMOICONIC CARRIER ===
# SEMANTICS.md §3.2 + §14.1 bind here. DATA = SoAStore. PROGRAM =
# matcher_cache. PROOF = proof_buffer. Three readings of one object
# (homoiconicity, SEMANTICS.md §14.1).
#
# Public surface = algebraic discopy.Category duck-type + intern/saturate/
# equiv/explain. Internals (_-prefixed) are columnar numba.
# Mutable + eager + in-place per ARCHITECTURE.md §1 boundary 1.
# The categorical interface is implemented but internal — the syntax category (lazy,
# user-facing) is the public surface; Carrier is the internal numerical realisation.
#
# === CATEGORICAL TARGET — (G,h,Q_UF)-ENRICHED STRONG-STEINER ω-CAT ===
# Intended model (soundness is established only for the cartesian, coarity-1 fragment
# with trivial enrichment): a semistrict ω-cat per [hk-book], closed under Gray product
# on strong Steiner complexes. Per tier: SAFE = SMC/Cartesian closed; AMBER =
# SMC closed; RED = compact closed; OUT = braided closed (Gray ω-cat).
# Type-theoretic reading: TTT Hom_A(a,b) at grade ℓ+1; directed-J = REBUILD;
# judgmental DTT dual zone Γ|Δ = generators|wires+UF.
#
# Cite: ARCHITECTURE.md §1 boundary 1 (duck-type discopy);
#       SEMANTICS.md §3.4–3.5 (the enriched UF);
#       SEMANTICS.md §3.2 (columnar store), §10.4 (typed ops), §14.1 (homoiconicity);
#       [hk-book] constructions.tex:333, [ttt], [neumann-2025-judgmental-dtt].
"""
from __future__ import annotations

from typing import Any, Iterator

import copy as _copy
from dataclasses import dataclass, replace as _replace


from ehyp.core._mutability import immutable_option
from ehyp.core._read import MatcherCache
from ehyp.core._store import Shape, SoAStore
from ehyp.core._uf import IntUF, UnionFind
from ehyp.core.enrichment import (
    MONOIDAL,
    Enrichment,
)
from ehyp.core.proof import ProofForest

class CarrierStats:
    """Read-only snapshot of carrier internals for the planner."""

    def __init__(self, store: SoAStore) -> None:
        self.n_cells_by_grade: dict[int, int] = {}
        self.n_wires: int = len(store.uf)
        n_shards = 0
        for shape in store.iter_shards():        # metadata view (counts all rows, incl. dead)
            n_shards += 1
            self.n_cells_by_grade.setdefault(shape.grade, 0)
            self.n_cells_by_grade[shape.grade] += shape.K
        self.n_shards: int = n_shards

    def __repr__(self) -> str:
        grades = ", ".join(f"g{g}:{n}"
                           for g, n in sorted(self.n_cells_by_grade.items()))
        return (f"CarrierStats({self.n_wires} wires, {self.n_shards} shards"
                + (f"; {grades}" if grades else "") + ")")


@dataclass(frozen=True)
class Morphism:
    """A carrier morphism = its boundary wire ids ``dom → cod``, interned in one
    ``Carrier``'s union-find. Composition is the boundary pushout (discopy
    ``Hypergraph.then``: identify ``self.cod_wires`` with ``other.dom_wires``) — ``then``
    unions ``cod ↔ dom``, ``tensor`` juxtaposes. The categorical laws hold up to e-graph
    equality (``.equiv``), not ``==`` — the ARCHITECTURE boundary-1 contract."""
    carrier: Any
    dom: tuple[int, ...]
    cod: tuple[int, ...]

    def equiv(self, other: "Morphism") -> bool:
        """Two morphisms are equal iff same-shape and their boundary wires are pairwise
        e-graph-equal (``Carrier.equiv``) — the up-to-``=`` conformance the laws use."""
        return (len(self.dom) == len(other.dom) and len(self.cod) == len(other.cod)
                and all(self.carrier.equiv(a, b) for a, b in zip(self.dom, other.dom))
                and all(self.carrier.equiv(a, b) for a, b in zip(self.cod, other.cod)))


class Carrier[C]:
    """The one columnar carrier (ARCHITECTURE.md §1 boundary 1).

    PEP 695 generic over the **source discopy category** ``C``. The type parameter
    is intentionally unbounded (not ``C: discopy.Category``) so ``core`` stays
    discopy-free per the dependency DAG; the source category is carried as the
    ``source_category`` value and enforced at the functor boundary, not here.
    ``Carrier[closed.Category]`` is valid subscript syntax for callers.

    Duck-types ``discopy.monoidal.Category`` (the discopy conformance contract).
    Public surface = algebraic operations. Internals (_-prefixed) = columnar
    numba. Mutable + eager + in-place.

    Roles (SEMANTICS §14.1):
      - DATA: ``_store`` (SoA shards), ``_uf``.
      - PROGRAM: ``matcher_cache`` (the interpreted matcher, per theory).
      - PROOF: ``_proof_buffer`` (when ``enrichment.h ≥ 0``).

    The 5-coordinate value is the ``Enrichment`` (distinct from the syntactic discopy
    doctrine). The constructor takes ``enrichment=``; the source discopy category is
    a separate ``source_category``.
    """

    def __init__(
        self, theory: Any = None,
        enrichment: Enrichment | None = MONOIDAL,
        *,
        source_category: Any = None,
        fuel: int = -1,
        proofs: bool | None = None,    # convenience: override enrichment.h
    ) -> None:
        if enrichment is None:
            enrichment = MONOIDAL
        # Convenience: the ``proofs`` flag overrides the enrichment's h coord.
        # ``dataclasses.replace`` preserves every OTHER field (ac_ops,
        # absorb_swaps, absorb_copy, absorb_discard, canonizers, …) — a manual
        # reconstruction would silently drop them.
        if proofs is True and enrichment.h < 0:
            enrichment = _replace(enrichment, h=0)
        elif proofs is False and enrichment.h >= 0:
            enrichment = _replace(enrichment, h=-1)
        self._enrichment = enrichment
        self._fuel = fuel
        self._source_category = source_category
        # The UF folds ``σ ∈ G`` and ``v ∈ Q_uf`` via the group objects' own ``compose``/``inverse``
        # (``build_group()`` = a generic call: a ready group returns itself, a PhaseGroupSpec builds
        # its codec). No ``from_spec`` name-switch — the enrichment is the algebra.
        # There is no separate phase-UF overlay: a phased spider is a store cell whose phase
        # rides the one enriched analysis value (the ``_val`` column) that congruence keys on —
        # two equal-phase spiders FD-merge, different phases stay distinct — so the phase
        # carrier and the equality UF are one.
        self._uf: UnionFind = IntUF(sign_group=enrichment.G,
                                    value_group=enrichment.Q_uf.build_group())
        self._store = SoAStore(uf=self._uf)
        # The enrichment is the substrate at the proof/rebuild boundary. ``core``'s
        # hot loops (_rebuild, _canonizer, proof) read the abstract enrichment objects
        # (per-op WireSymmetry, groups) off the store — one polymorphic seam, no enum
        # branch — so leg-canon witnesses and Descent operands can be recorded.
        self._store._enrichment = enrichment
        self._proof_buffer: ProofForest | None = (
            ProofForest() if enrichment.h >= 0 else None
        )
        # PROOF role: bind the forest onto the store so the hot loops (REBUILD
        # congruence, the canonizer's absorbed laws, the matcher's firings) record
        # a justified merge edge each — without importing the carrier (SEMANTICS §14.1).
        self._store._proof_forest = self._proof_buffer
        # Public attribute — the functor layer fills this (functors/carrier_matcher).
        self.matcher_cache: MatcherCache = MatcherCache()
        # The grade-3 theory cell this carrier fires during ``saturate`` (set by
        # the functor ``lower_theory`` once the theory is interned and its matcher built).
        # ``None`` ⇒ no firing rules; ``saturate`` then proves only by the
        # enrichment canonizers + congruence closure (the silent-law path).
        self._theory_gid: int | None = None
        # The source theory, if provided (lowered by the functor layer).
        self._theory = theory

    # ─── Properties ──────────────────────────────────────────────────────
    @property
    def enrichment(self) -> Enrichment:
        return self._enrichment

    @property
    def source_category(self) -> Any:
        return self._source_category

    @source_category.setter
    def source_category(self, value: Any) -> None:
        self._source_category = value

    # ─── Copy semantics (SEMANTICS §14.1 PROGRAM/DATUM/PROOF invalidation) ──

    def __copy__(self) -> "Carrier":
        """Shallow-copy semantics for `@immutable_option`.

        - ``_store`` and ``_uf`` are deep-copied: the new Carrier's appends
          must not bleed back into the original (additive engine invariant).
        - ``_symbols`` (SymbolTable) is SHARED: append-only; both copies
          benefit from the same id space.
        - ``matcher_cache`` is SHARED: content-addressed by ``theory_gid``
          (SEMANTICS §14.1 PROGRAM invariant; no DATUM step invalidates it).
        - ``_enrichment`` is SHARED (a frozen value type).
        - ``_proof_buffer`` is deep-copied when present (PROOF role lives
          per-carrier).

        TODO: copy-on-write per shard buffer. Today we deep-copy the whole
        SoAStore for safety; CoW would save memory once Shape buffers have
        write-barriers.
        """
        new = Carrier.__new__(Carrier)
        new._enrichment = self._enrichment
        new._fuel = self._fuel
        new._source_category = self._source_category
        new._store = _copy.deepcopy(self._store)
        # SoAStore owns its UF reference; rebind so wire ops stay consistent
        # with the cloned shard rows.
        new._uf = new._store._uf
        new._proof_buffer = (
            _copy.deepcopy(self._proof_buffer) if self._proof_buffer is not None else None
        )
        new._store._proof_forest = new._proof_buffer
        new.matcher_cache = self.matcher_cache   # shared by design
        new._theory = self._theory
        new._theory_gid = self._theory_gid
        return new

    # ─── discopy.Category duck-type (public conformance surface) ─────────

    def wires(self, n: int) -> tuple[int, ...]:
        """Mint ``n`` fresh boundary wires — the carrier's realisation of an object/type
        of width ``n`` (a discopy ``Ty`` of length ``n``)."""
        return tuple(self._uf.fresh() for _ in range(n))

    def id(self, ty) -> "Morphism":
        """The identity morphism on ``ty`` — dom == cod (a wire passthrough). ``ty`` may
        be a tuple of boundary wire ids or an int width (fresh wires are minted). Duck-
        types ``discopy.Category.id``; ``then(id(A), f).equiv(f)`` holds up to ``=``."""
        w = self.wires(ty) if isinstance(ty, int) else tuple(ty)
        return Morphism(self, w, w)

    def then(self, f: "Morphism", g: "Morphism") -> "Morphism":
        """[ARCHITECTURE.md §1 boundary 1] Sequential composition ``f ; g`` — the boundary
        pushout (discopy ``Hypergraph.then``): union ``f``'s cod wires with ``g``'s dom
        wires. Mutable + eager (the union happens in place); returns the composite
        ``f.dom → g.cod``. Laws hold up to ``.equiv``."""
        return self._then(f, g)

    def tensor(self, f: "Morphism", g: "Morphism") -> "Morphism":
        """Parallel composition ``f ⊗ g`` — juxtapose the boundaries (no wire merge).
        Returns ``(f.dom ++ g.dom) → (f.cod ++ g.cod)``."""
        return self._tensor(f, g)

    @immutable_option
    def union(self, other: "Carrier") -> "Carrier":
        """Mutable union; returns self after absorbing ``other``."""
        return self._union(other)

    def union_immutable(self, other: "Carrier") -> "Carrier":
        """Copy-first union; returns a new Carrier."""
        new = Carrier(enrichment=self._enrichment, source_category=self._source_category)
        new._union(self)
        new._union(other)
        return new

    # ─── Core algebraic operations ───────────────────────────────────────

    @immutable_option
    def intern(self, diagram, *, wire_env: dict | None = None,
               share_by: str = "name") -> int:
        """Lower via ``functors.diagram_carrier`` + intern into store. Returns the output-wire id.

        For coarity-1 diagrams (single output wire), returns the int wire-id.
        For higher coarity, returns the first wire-id (caller can also access
        the full frame via ``functors.diagram_carrier.lower`` directly).

        ``wire_env`` — optional shared ``dict[str, int]`` mapping ``VarTy``
        boundary names → wire ids. Passing the same dict to two ``intern``
        calls shares the boundary variables (the two sides of an equation/goal
        must agree on their interface — this is what lets congruence prove a
        silent law: both sides anchor to the same boundary wires, so REBUILD's
        functional-dependency closure can connect them). When ``None``, every
        boundary slot gets a fresh wire (an isolated term).
        """
        from ehyp.functors.diagram_carrier import lower
        frame = lower(self, diagram, wire_env=wire_env, share_by=share_by)
        if frame.shape[0] == 0:
            return -1
        return int(frame[0])

    @immutable_option
    def _run_canonizers(self) -> int:
        """Run the enrichment's canonizer ladder (Omelets & Onions: AC → spider →
        snake → …) over the current store, in place, before congruence, to a fixpoint.
        Called once on the freshly-interned state and again after each firing round (a
        rule merge can connect regions a canonizer must re-fuse).

        One seam: each rung (`ehyp.core._canonizer.Canonizer`) declares the ops
        it marks commutative (folded into ``store.ac_op_ids`` so REBUILD's signature
        sorts their src multiset) and runs its fusion. No ``if semantic_eid`` dispatch
        — the rungs and their order are the enrichment's ``canonizers`` tuple.

        Fixpoint: one rung can unlock another — ZX colour-change
        ``H;Z(α);H → X(α)`` interns an ``X(α)`` that a later spider fusion must then
        absorb (``X(α);X(β) → X(α+β)``). A single top-to-bottom pass misses that, and
        (unlike after a rule firing) the additive loop does not re-enter the ladder when
        there are no firings — so ``prove`` could not certify a colour-change-then-fusion
        equivalence. We therefore iterate the whole ladder until the store stops changing
        (a cell/UF signature stabilises). Terminating: every rung is hashcons-idempotent
        (a re-fused / re-recoloured cell dedups to the same gid, a done merge is a no-op),
        so the signature is monotone and converges; bounded as a backstop. Returns the
        total progress count."""
        # The fixpoint loop + state-key live in ``_canonizer.run_canonizer_ladder``,
        # which reads store/UF progress via the public interface (``store.n_cells()`` /
        # ``store.uf.n_nonroots()``), not the raw ``_shards``/``_parent``. The cap is a
        # backstop, not a canonicity guarantee (a goal-directed prover short-circuits;
        # goal-less saturation reports non-convergence).
        from ehyp.core._canonizer import run_canonizer_ladder
        return run_canonizer_ladder(self._store, self._enrichment.canonizers)

    def saturate(self, *, fuel: int = -1, until=None) -> tuple[int, int, bool]:
        """Run rounds until fixpoint or fuel. Returns (rounds, total_matches, reached_fp).

        Per the SEMANTICS.md §10.1 loop (additive branch, ``add=True``). This method runs
        the additive READ/WRITE/REBUILD loop. The destructive (``add=False``) reduction is
        driven by ``functors.saturate_with_theory`` → ``saturate_destructive`` (the alifib
        reducer), which may itself call back here for the additive canonizer/congruence
        sub-steps. TODO: unify the two saturate entries.

        ``until`` is an optional goal predicate ``() -> bool`` checked after the
        initial congruence close and after every round's REBUILD; when it returns
        True saturation stops early (a prover proves ``A == B`` the moment the two
        are congruent — it need not saturate the whole e-graph to a fixpoint). This
        is a prover early-exit optimization, not a termination crutch: goal-less
        saturation of an associativity/AC theory converges in the tested cases
        (incremental merge + e-node dedup; regression-guarded by
        ``test_ac_ablation.TestGoalLessConvergence``). ``until`` just avoids the
        needless extra rounds once the goal already holds. ``reached_fp`` is True on
        an early ``until`` stop.
        """
        # Determinism / congruence knob (Enrichment.hashcons): when False
        # (MARKOV, stochastic), REBUILD must not FD-merge grade-1 cells that
        # share (op, canon_src) — a box is not a function. Threaded onto the
        # store so `_signature` can suppress the functional-dependency collapse.
        # Commutative (AC) op ids are declared by the canonizers
        # (`SpiderFusion.ac_op_ids`), folded into `store.ac_op_ids` in
        # `_run_canonizers` — no separate field.
        self._store.hashcons = self._enrichment.hashcons

        # Run the enrichment's canonizer (spider fusion) over the
        # freshly-interned state before congruence.
        self._run_canonizers()

        # Close congruence on everything interned so far. ``intern``/``lower``
        # write cells directly into the store. A full-seed congruence rebuild here is
        # the chase that restores the functional dependencies (`[suciu]`); for
        # a silent law (e.g. monoidal associativity) this single closure is the
        # entire proof — zero rule firings.
        from ehyp.core._rebuild import rebuild
        rebuild(self._store)

        # A silent law (canonizer/congruence only) is already proved here — stop
        # before any firing if the goal predicate holds.
        if until is not None and until():
            return 0, 0, True

        max_rounds = fuel if fuel >= 0 else 1000
        total_matches = 0
        rounds = 0
        for _ in range(max_rounds):
            rounds += 1
            # READ+WRITE — fire the theory's rules through the late-bound matcher
            # plug (``matcher_cache[theory_gid].run``, the interpreted
            # theory-matcher): it e-matches each LHS and the matcher's WRITE
            # derives the RHS term from the bindings (fabricating absent
            # intermediates — term-derivation), proposing merges here. When no
            # theory is lowered (``_theory_gid is None``) there are no firing rules
            # and the proof is the congruence closure alone (the silent-law /
            # canonizer path). An unwired matcher for a lowered theory raises
            # ``NotImplementedError`` — a blocker to report, never silently a fixpoint.
            n_new = 0
            if self._theory_gid is not None:
                # READ+WRITE half of the round: the late-bound matcher plug
                # (``matcher_cache``, filled by ``functors.carrier_matcher``) e-matches
                # each rule and applies each merge incrementally, returning this
                # round's merge delta. We do not re-guard on ``uf.eq`` — the returned
                # list is the delta. The PROOF edge for each firing is recorded at the
                # merge site (the matcher's WRITE, which knows the actual rule name)
                # into ``store._proof_forest``. We only count here.
                _entry = self.matcher_cache[self._theory_gid]
                _run = getattr(_entry, "run", None)
                for _w_a, _w_b in (_run(self) if _run is not None else _entry(self)):
                    n_new += 1
            if n_new == 0:
                # A fixpoint for the rules — but the previous round's REBUILD (congruence)
                # may have connected two spider/AC regions after that round's canonizer ran
                # (the post-firing canonizer runs before its rebuild, so the rebuild's own
                # merges are never re-fused). Close the canonizer↔rebuild mutual recursion to
                # its fixpoint before declaring convergence, else a shared-structure web stays
                # unfused — e.g. under ``share_by="occurrence"`` the shared cup and the rhs δ,
                # whose linking wire is a saturation-time congruence merge, never fuse
                # (`test_cup_coassoc`). ``_canonizer_state_key`` is monotone ⇒ this terminates.
                from ehyp.core._canonizer import canonize_and_rebuild_to_fixpoint
                canonize_and_rebuild_to_fixpoint(
                    self._store, self._enrichment.canonizers)
                if until is not None and until():
                    return rounds, total_matches, True
                return rounds, total_matches, True
            total_matches += n_new
            # Re-run the canonizer after this round's firings: a rule merge can
            # connect two spider/AC regions that the pre-round canonizer did not see
            # (e.g. `f;f→id` cancels a box between two spider chains, after which they
            # must fuse). Without this, a firing that only matters via the canonizer
            # never converges. Gated on a firing having happened so a
            # true fixpoint (`n_new==0`, handled above) never re-interns idempotently.
            self._run_canonizers()
            # WRITE → congruence REBUILD (the chase) propagates the firings'
            # merges to a fixpoint (`[suciu]`); seminaive on the next round.
            rebuild(self._store)
            # Goal-directed short-circuit: stop the moment the goal holds, so a
            # prover over a divergent (assoc/AC) theory terminates.
            if until is not None and until():
                return rounds, total_matches, True
        return rounds, total_matches, False

    def equiv(self, a: int, b: int) -> bool:
        """``canon(a).wire == canon(b).wire`` (the ``equiv`` operation, SEMANTICS.md §10.4).

        Reads the wire UF directly."""
        if a == b:
            return True
        # For wire-ids (grade 0 → check via UF directly).
        # For higher grades, we'd need to walk the cell's canon. v1 impl: just
        # check the UF-canon when a, b are wires.
        try:
            return self._uf.eq(a, b)
        except (IndexError, ValueError):
            return False

    def boundary_equiv(self, a: int, b: int) -> bool:
        """Cocommutativity-aware boundary equality (the scoped fragment).

        Plain ``equiv`` (wire UF) plus: two output wires are equal if they are
        **legs of congruent cocommutative spiders** — same op, same coarity, and
        same input multiset. This relies on a special commutative Frobenius spider
        being cocommutative (its legs are interchangeable), so the Frobenius law
        `frob` holds even though the two sides' output wires are a permutation of each
        other (which positional ``equiv`` cannot see). Gated on the enrichment carrying a
        cocommutative canonizer rung (``SpiderFusion``) so every other doctrine keeps the
        strict positional ``equiv`` — `id ≠ swap` is preserved (no spiders ⇒ this is
        exactly ``equiv``).

        Doctrine-generic: the σ-aware boundary-signature index is
        ``_canonizer.spider_boundary_index`` — the same σ-internal-leg notion the
        ``SpiderFusion`` canonizer uses (``iter_spider_cell_boundaries`` / ``_spider_cells``),
        homed next to those readers (it touches only store/uf/enrichment, nothing on the
        category facade). This method is the thin public entry that gates + queries it.
        """
        if self.equiv(a, b):
            return True
        if not any(c.wire_symmetry.reorders for c in self._enrichment.canonizers):
            return False
        # Two output wires are boundary-equal iff their spider vertices share a boundary
        # signature (a lone spider is a singleton vertex; a fused web is one vertex). Relies
        # on the cocommutativity gate; σ in the signature keeps colours distinct.
        from ehyp.core._canonizer import spider_boundary_index
        vidx = spider_boundary_index(self._store, self._enrichment)
        va = vidx.get(int(self._uf.canon(int(a))[0]))
        vb = vidx.get(int(self._uf.canon(int(b))[0]))
        return bool(va and vb and (va & vb))

    def explain(self, a: int, b: int):
        """Extract a proof ``a ≡ b``. Returns a first-class ``Proof`` (wrapping the
        ``explain`` certificate + this carrier for lazy replay/extraction) or None.

        Supplies the forest with a cell resolver + wire canon so congruence edges
        expand recursively (``f(x⃗) ≡ f(y⃗)`` ← each ``xᵢ ≡ yᵢ``) — the egg
        ``explain_adjacent`` / predecessor-prototype ``_cong_step`` recursion. The returned
        ``Proof`` forwards ``.op``/``.src``/``.tgt``/``.children`` so
        ``verify_proof(proof)`` and ``proof.op`` keep working."""
        if self._proof_buffer is None:
            return None
        from ehyp.core.proof import Proof
        tree = self._proof_buffer.explain(
            a, b, cell=self._resolve_cell, canon=self._canon_wire,
        )
        if tree is not None:
            return Proof(certificate=tree, lhs=int(a), rhs=int(b),
                         carrier=self, theory=self._theory)
        # Egg-term fusion: the merged cell's output-leg cocommutativity (two
        # interchangeable output legs of one fused spider) is proved by `boundary_equiv`, which the
        # positional congruence forest does not record an edge for — so the forest walk returns None
        # even though the two legs are equal. The checkable certificate is a congruence citing the
        # common cocommutative cell G (both wires are output legs of G): the store-coupled
        # `check_congruence` re-derives from the store that G is a live cocommutative spider whose
        # output multiset holds both wires — a witness strictly more primitive than
        # `boundary_equiv` (which also matches legs of two distinct same-signature cells), so verify
        # does not trust the same predicate that produced the leaf.
        if a != b and self.boundary_equiv(int(a), int(b)):
            from ehyp.core.proof import ProofOp, ProofTree
            # Two witnesses, both checkable against the store (never trust `boundary_equiv`):
            #   * a common cocommutative cell G (interchangeable output legs) — `cong_cells=(G,G)`;
            #   * else the two wires are already one e-class (`canon(a)==canon(b)` — the forest
            #     merely lacks a spanning-tree path; the e-graph is the authority), checked from
            #     `src`/`tgt` alone. Either way `check_congruence` re-derives it from the store.
            from ehyp.core._canonizer import cocommutative_witness
            gp = cocommutative_witness(self._store, self._enrichment, int(a), int(b))
            same_class = self._uf.canon(int(a))[0] == self._uf.canon(int(b))[0]
            if gp is not None or same_class:
                leaf = ProofTree(
                    op=ProofOp.CONGRUENCE, src=(int(a),), tgt=(int(b),),
                    label="cocommutative legs" if gp is not None else "same e-class",
                    cong_cells=(gp if gp is not None else ()))
                return Proof(certificate=leaf, lhs=int(a), rhs=int(b),
                             carrier=self, theory=self._theory)
        return None


    def _canon_wire(self, w: int) -> int:
        return int(self._uf.canon(int(w))[0])

    def _resolve_cell(self, gid: int):
        """``gid -> (op_name, raw_src_wires, raw_tgt_wires)`` for a grade-1 cell, or
        None — the congruence-recursion resolver ``explain`` calls. Raw (un-canon'd)
        wires so the recursive ``explain`` can walk the forest to connect them."""
        for shape in self._store.view_cells_at(1):
            for k in range(shape.K):
                if int(shape.gid[k]) == gid:
                    op_name = self._store.symbols.lookup(shape.op_id)
                    src = tuple(int(w) for w in shape.src[k])
                    tgt = tuple(int(w) for w in shape.tgt[k])
                    return (op_name, src, tgt)
        return None

    # ─── Introspection ───────────────────────────────────────────────────

    def stats(self) -> CarrierStats:
        return CarrierStats(self._store)

    def __repr__(self) -> str:
        st = self.stats()
        n1 = st.n_cells_by_grade.get(1, 0)
        proofs = "proofs" if self._proof_buffer is not None else "no-proofs"
        theory = "theory✓" if self._theory_gid is not None else "no-theory"
        return (f"Carrier[{self._enrichment.name}] "
                f"{st.n_wires} wires · {n1} cells · {proofs} · {theory}")

    def _repr_html_(self) -> str:
        st = self.stats()
        rows = "".join(
            f"<tr><td>grade {g}</td><td style='text-align:right'>{n}</td></tr>"
            for g, n in sorted(st.n_cells_by_grade.items())
        )
        proofs = "on" if self._proof_buffer is not None else "off"
        theory = "lowered" if self._theory_gid is not None else "none"
        return (
            "<table style='border-collapse:collapse'>"
            f"<thead><tr><th colspan='2' style='text-align:left'>"
            f"Carrier · {self._enrichment.name}</th></tr></thead><tbody>"
            f"{rows}"
            f"<tr><td>wires</td><td style='text-align:right'>{st.n_wires}</td></tr>"
            f"<tr><td>proofs</td><td style='text-align:right'>{proofs}</td></tr>"
            f"<tr><td>theory</td><td style='text-align:right'>{theory}</td></tr>"
            "</tbody></table>"
        )

    def view_cells_at(self, grade: int) -> Iterator[Shape]:
        """Read-only views of all shards at ``grade``."""
        return self._store.view_cells_at(grade)

    @property
    def dom(self):
        """Discopy-compat property; returns a sentinel for the model's source."""
        return None

    @property
    def cod(self):
        """Discopy-compat property; returns a sentinel for the model's target."""
        return None

    # ─── Internal categorical interface ──────────────────────────────────

    def _then(self, f: "Morphism", g: "Morphism") -> "Morphism":
        """Boundary pushout: identify ``f.cod`` with ``g.dom`` (assert_eq per position),
        return ``f.dom → g.cod``. Mutable + in place (the merge is recorded in the UF)."""
        if len(f.cod) != len(g.dom):
            raise ValueError(
                f"then: cod/dom width mismatch ({len(f.cod)} vs {len(g.dom)})")
        for a, b in zip(f.cod, g.dom):
            self._uf.assert_eq(int(a), int(b), sign=0, val=0)   # the boundary pushout
        return Morphism(self, f.dom, g.cod)

    def _tensor(self, f: "Morphism", g: "Morphism") -> "Morphism":
        """Juxtapose the boundaries — no wire merge (parallel, not sequential)."""
        return Morphism(self, f.dom + g.dom, f.cod + g.cod)

    def _union(self, other: "Carrier") -> "Carrier":
        """Internal mutable union — absorb ``other``'s cells into ``self``.

        Two Carriers are two disjoint e-graphs over independent SymbolTables + wire spaces.
        Union re-interns every live ``other`` cell into ``self`` under ``self``'s own
        op-id table (``intern`` interns the op symbol, so op-ids remap automatically) with its
        wires/gids translated into ``self``'s space — then a single REBUILD congruence-closes,
        merging any cell the two share (egg union is O(n log n); the hard direction,
        intersection, is not finitely representable — `[flatt-2022-egraph-intersection]`
        https://www.oflatt.com/egraph-union-intersect.html — and is out of scope).

        Wire translation replays ``other``'s enriched union-find: each other-wire maps to a
        fresh self-wire asserted equal to its root's image at the same ``(σ, v)`` relation, so
        colour/phase enrichment survives the merge. Grade≥2 cells (theory/rule cells reference
        gids, not wires) map through a gid table built as they are interned lowest-grade-first."""
        if other is self:
            return self
        o_store, o_uf = other._store, other._uf
        wire_map: dict[int, int] = {}      # other wire  -> self wire
        gid_map: dict[int, int] = {}       # other gid   -> self gid

        def rw(w: int) -> int:
            w = int(w)
            hit = wire_map.get(w)
            if hit is not None:
                return hit
            root, sig, val = o_uf.canon(w)
            root = int(root)
            if root not in wire_map:
                wire_map[root] = int(self._uf.fresh())
            if w == root:
                return wire_map[root]
            nw = int(self._uf.fresh())     # a non-root: replay the (σ,v) edge to the root's image
            self._uf.assert_eq(nw, wire_map[root], sign=int(sig), val=int(val))
            wire_map[w] = nw
            return nw

        # Lowest-grade-first so a grade≥2 cell's gid operands are already remapped; the
        # ``scan`` seam skips dead + (via exclude) program cells. Grades enumerated off the
        # shard-metadata view, not the raw ``_shards`` dict.
        grades = sorted({shape.grade for shape in o_store.iter_shards()})
        for grade in grades:
            for shape, k in o_store.scan(grade=grade, exclude=o_store.program_cells):
                op_sym = o_store.symbols.lookup(shape.op_id)
                tr = rw if grade == 1 else (lambda x: gid_map[int(x)])
                src = [tr(w) for w in shape.src[k]]
                tgt = [tr(w) for w in shape.tgt[k]]
                new_gid = self._store.intern(
                    grade=grade, op_sym=op_sym, src=src, tgt=tgt,
                    val=int(shape.val[k]),
                    value=o_store.value_of(int(shape.val[k])))
                gid_map[int(shape.gid[k])] = int(new_gid)
        from ehyp.core._rebuild import rebuild
        rebuild(self._store)
        return self


__all__ = ["Carrier", "CarrierStats", "Morphism"]
