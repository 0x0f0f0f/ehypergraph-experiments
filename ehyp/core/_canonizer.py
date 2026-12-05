"""
``ehyp.core._canonizer`` — the omelets-&-onions absorption ladder (one seam).

A **canonizer** absorbs a structural axiom into the carrier's canonical form, in place,
before congruence — so the law holds without any rule firing. This is the
doctrine-aware half of "rewriting modulo absorbed axioms": the ladder

    AC  →  spider  →  snake  →  LinAlg  →  Polynomial

(`[zucker §3]` omelets & onions; SEMANTICS.md §3.4) is the same data structure +
algorithms for every category, parametrised only by which rungs the `Enrichment`
selects and in what order.

Each rung is a frozen `Canonizer` value (so `Enrichment` stays a hashable value type);
the `Enrichment` carries an ordered `tuple[Canonizer, ...]`, and
`Carrier._run_canonizers` runs them in order — no ``if semantic_eid`` dispatch, no
inline ``ac_op_ids`` side-effects scattered across `carrier.py`. Further rungs (LinAlg,
Polynomial; not implemented) would plug in by subclassing `Canonizer`; nothing in
`carrier.py` changes.

``fuse_spiders`` lives here as the engine behind the `SpiderFusion` rung;
``_rebuild.py`` keeps only congruence closure.

The **snake rung** is the compact-closed structural coherence: one ``SnakeYank`` rung
straightens the zig-zag in both its topological form (phaseless named ``Cup``/``Cap``
generators — union the free legs) and its phase-carrying ZX form (a cross-colour spider
cap/cup — intern two ``(1,1)`` spiders so the phases survive), selected by the rung's
``colours`` field. The phased cap/cup snake is a corollary of Hopf via bending, not an
interaction axiom — so it belongs with the topological snake as one structural rung.
``PiCommute`` is the van der Wetering (π) axiom on degenerate state/effect shapes (a
matcher-capability gap; its ``(1,1)`` form is a fired rule). The genuine interaction
rewrite — colour-change — is not here: it is a fired rule via the interpreted variadic
matcher. A canonizer is for fundamental normalisation (fusion, AC-flatten, compact-closed
coherence), never an interaction rewrite of convenience.

Cite: SEMANTICS.md §3.4 (canonizer ladder), §10.6 (proofs for absorbed steps); `[zucker §3]`.
"""
from __future__ import annotations

import abc
from collections import defaultdict
from dataclasses import dataclass
from typing import ClassVar

from ehyp.core._store import SoAStore


# ─── the leg-symmetry group G_wire (a match-time quotient on a cell's legs) ───


class WireSymmetry(abc.ABC):
    """The leg-symmetry group ``G_wire`` acting on a cell's legs — a match-time quotient. A generic
    callsite canonicalises legs via ``canonicalize`` and the concrete subclass specialises (not a
    ``cocommutative`` bool): ``Symmetric`` (``S_n``) forgets leg order (a multiset — cocommutative
    spider legs are interchangeable); ``Free`` (``1``) keeps the exact order (an opaque/ordered
    box). ``Z_n`` cyclic / ``B_n`` braided plug in the same way.

    One object owns both the canonical form and its witness: ``canonicalize`` returns
    ``(canon_legs, perm)`` so it is impossible to sort without producing the permutation the proof
    replays; ``decompose(perm)`` is that permutation as a word in the symmetry's legal generators
    (the leg-canon proof steps); and ``reorders`` is derived from ``canonicalize`` (it cannot drift
    from a hand-set flag)."""

    @abc.abstractmethod
    def canonicalize(self, legs) -> tuple:
        """``(canon_legs, perm)`` — the canonical form under this symmetry AND the witness
        permutation ``perm`` (argsort): ``canon_legs[i] == legs[perm[i]]``. The callsite compares
        ``canon_legs``; the proof records ``perm``."""

    def decompose(self, perm) -> list[tuple[int, int]]:
        """``perm`` as a word of ADJACENT TRANSPOSITIONS ``(i, i+1)`` (the legal free-swap
        generators of ``S_n``; each is a recorded leg-canon proof move). Empty for the identity /
        an order-preserving symmetry. Generic (bubble decomposition); ``Z_n``/``B_n`` override with
        rotations / braid words."""
        p = list(perm)
        moves: list[tuple[int, int]] = []
        for i in range(len(p)):
            for j in range(len(p) - 1 - i):
                if p[j] > p[j + 1]:
                    p[j], p[j + 1] = p[j + 1], p[j]
                    moves.append((j, j + 1))
        return moves

    @property
    def reorders(self) -> bool:
        """Derived from ``canonicalize`` (single source — cannot drift from it): True iff the
        symmetry can forget leg order (probe: does it reorder a descending pair?). The
        cocommutative-boundary equality gates on this."""
        return self.canonicalize((1, 0))[0] != (1, 0)


class Symmetric(WireSymmetry):
    """``S_n`` — legs are a multiset (a cocommutative spider); canonicalise by sorting."""

    def canonicalize(self, legs) -> tuple:
        legs = tuple(legs)
        perm = tuple(sorted(range(len(legs)), key=lambda i: legs[i]))
        return tuple(legs[i] for i in perm), perm


class Free(WireSymmetry):
    """``1`` — legs stay in their exact order (an opaque/ordered box; the row index IS the rank)."""

    def canonicalize(self, legs) -> tuple:
        legs = tuple(legs)
        return legs, tuple(range(len(legs)))


class Cyclic(WireSymmetry):
    """``Z_n`` — the planar leg symmetry: legs may be rotated but not reordered (cups/caps of a
    rigid/pivotal box rotate the cyclic word of legs; the planar duality). Canonical form = the
    lexicographically-minimal rotation; the witness is the rotation offset. With ``Free`` legs a
    cyclic-rotation pair of a rigid/pivotal box would not prove equal."""

    def canonicalize(self, legs) -> tuple:
        legs = tuple(legs)
        n = len(legs)
        if n == 0:
            return legs, ()
        # the rotation offset r minimising the rotated word (planar cyclic-min)
        r = min(range(n), key=lambda r: tuple(legs[(r + i) % n] for i in range(n)))
        perm = tuple((r + i) % n for i in range(n))
        return tuple(legs[p] for p in perm), perm

    def decompose(self, perm) -> list[tuple]:
        """The rotation as ``r`` single-step cyclic generators ``ρ`` (``Z_n``'s legal move — one
        per recorded planar leg-canon proof step). ``perm[0]`` is the offset ``r``."""
        return [("ρ", 1)] * (perm[0] if perm else 0)


_SYMMETRIC = Symmetric()
_FREE = Free()
_CYCLIC = Cyclic()


def wire_symmetry_for(enrichment, store, op_id: int) -> WireSymmetry:
    """The per-operator leg symmetry ``G_wire`` for ``op_id``: the
    ``wire_symmetry`` of the canonizer that marks this op reordering, else ``Free`` (an
    ordered/opaque box). One polymorphic accessor over the abstract enrichment — no
    doctrine name, no enum. This makes ``G_wire`` first-class per-operator without
    splitting ``Supply``: the operators carry their symmetry through the canonizer that
    supplies them."""
    if enrichment is not None:
        for c in enrichment.canonizers:
            wsym = c.wire_symmetry
            if wsym.reorders and int(op_id) in c.ac_op_ids(store):
                return wsym
    return _FREE


# ─── the ladder rung abstraction ────────────────────────────────────────────


class Canonizer(abc.ABC):
    """One rung of the absorption ladder. Frozen + hashable (the concrete rungs are
    frozen dataclasses) so an `Enrichment` carrying a tuple of these stays a value
    type. The Carrier runs the enrichment's rungs in order, each saturate round."""

    wire_symmetry: ClassVar[WireSymmetry] = _FREE
    """This rung's leg-symmetry group ``G_wire`` (:class:`WireSymmetry`). ``Symmetric`` for a
    cocommutative spider (legs a multiset); ``Free`` otherwise. Callsites canonicalise legs via
    ``wire_symmetry.canonicalize`` and gate the cocommutative-boundary equality on
    ``wire_symmetry.reorders`` — no ``cocommutative`` bool."""

    tier: ClassVar[str] = "SAFE"
    """This rung's contribution to the SEMANTICS tier lattice (``derive_tier`` joins ``max``
    over the enrichment's group + its canonizers — no ``type(c).__name__`` string set)."""

    def opaque_generators(self) -> frozenset[str]:
        """The structural generator kinds this rung absorbs — the ``type(box).__name__``
        names ``opaquify`` (SEMANTICS §10.6) renames to opaque boxes. Default ∅ (a
        Free-legged rung absorbs no structure); each structural rung declares its own
        from the operators it already carries — no flag table, no doctrine branch."""
        return frozenset()

    @abc.abstractmethod
    def ac_op_ids(self, store: SoAStore) -> frozenset[int]:
        """The op_ids this rung marks commutative (REBUILD's signature sorts their
        src multiset). Resolved against the store's live symbol table."""

    # ── the interface: ``run`` / ``run_destructive`` are the seam.
    # The free-function engines below (``fuse_spiders`` / ``yank_snakes`` / ``pi_commute``)
    # are this rung's private implementation, not a shallow pass-through: they hold the
    # fusion/yank/π-commute algorithm, and a rung is deep = a small ``(run, run_destructive,
    # ac_op_ids, opaque_generators, wire_symmetry, tier)`` interface over a big algorithm. The
    # additive vs destructive pair is one normalisation read two ways: ``run`` keeps the
    # absorbed cells (for congruence), ``run_destructive`` marks them dead (monogamous
    # reduction). Generic across doctrines — the rung declares its operators, no ``if
    # doctrine ==``; a new rung plugs in by subclassing, nothing in ``carrier`` changes.
    @abc.abstractmethod
    def run(self, store: SoAStore) -> int:
        """Apply the canonizer to ``store`` in place (additive — keep the originals for
        congruence); return a progress count (cells fused / interned). Idempotent."""

    def run_destructive(self, store: SoAStore) -> int:
        """The destructive form (``add=OFF``): same normalisation as ``run`` but delete the
        cells it absorbed, so the store stays monogamous (one current term) for the
        reduction proof (``forward_replay`` / ``saturate_destructive``). Default: no
        destructive form (skip). Overridden by the rungs that have one."""
        return 0


_LADDER_FIXPOINT_CAP = 64


def _ladder_state_key(store: SoAStore) -> tuple[int, int]:
    """The canonizer ladder's monotone progress signature:
    ``(#cells, #non-root wires)`` — both grow only as canonizers intern cells / merge wires,
    so equality across two passes means no further progress. Read via the public store/UF
    interface (``store.n_cells()`` / ``store.uf.n_nonroots()``), never raw ``_shards``/``_parent``."""
    return (store.n_cells(), store.uf.n_nonroots())


def run_canonizer_ladder(store: SoAStore, canonizers, *, cap: int = _LADDER_FIXPOINT_CAP) -> int:
    """Run the enrichment's canonizer ladder (AC → spider → snake → …) over ``store``, in
    place, to a fixpoint.

    Each rung declares the ops it marks commutative (folded into ``store.ac_op_ids``) and
    runs its fusion; one rung can unlock another (a phased snake yank interns ``(1,1)``
    spiders a later spider fusion must absorb), so we iterate the whole ladder until
    ``_ladder_state_key`` stops changing. Terminating (every rung is hashcons-idempotent, so
    the signature is monotone); ``cap`` is a backstop, not a canonicity guarantee (a
    goal-directed prover short-circuits; goal-less saturation reports non-convergence).
    Returns the progress count."""
    total = 0
    prev = None
    for _ in range(cap):
        for canon in canonizers:
            store.ac_op_ids = store.ac_op_ids | canon.ac_op_ids(store)
            total += canon.run(store)
        key = _ladder_state_key(store)
        if key == prev:
            break
        prev = key
    return total


def canonize_and_rebuild_to_fixpoint(store: SoAStore, canonizers,
                                     *, cap: int = _LADDER_FIXPOINT_CAP) -> None:
    """The canonizer↔REBUILD mutual fixpoint: a REBUILD congruence
    merge can connect two spider/AC regions the ladder already passed, and the ladder can
    then re-fuse them — so alternate ``run_canonizer_ladder`` + ``rebuild`` until the store
    signature stabilises. Run at end-of-saturation (additive-fusion completeness; e.g.
    ``test_cup_coassoc``'s saturation-time congruence merge). Monotone ⇒ terminates;
    ``cap`` is a backstop."""
    from ehyp.core._rebuild import rebuild
    prev = None
    for _ in range(cap):
        before = _ladder_state_key(store)
        run_canonizer_ladder(store, canonizers, cap=cap)
        rebuild(store)
        key = _ladder_state_key(store)
        if key == before or key == prev:
            break
        prev = key


@dataclass(frozen=True)
class SpiderFusion(Canonizer):
    """Spider rung (special-commutative Frobenius / ZX): connected same-operator
    spiders fuse to one cell carrying the component's external legs; legs are a
    multiset (cocommutative). The fusable operators are declared here, not sniffed from a
    magic op-symbol prefix — the enrichment marks which named operators fuse
    (``SpiderFusion(operators=("Z","X"))`` for ZX, ``("Spider",)`` for Frobenius). Phase is a
    per-cell analysis value (the ``_val`` column), summed on fusion via the value's own ``+``.

    ``operators`` are the carrier op names (what ``ac_op_ids`` matches against interned
    ``("spider", …)`` cells). ``box_kinds`` are the discopy box kinds the same spiders
    appear as before lowering (what ``opaquify`` matches) — they differ for
    the colour-on-σ model, where the carrier op is a single colourless ``"spider"`` but the
    discopy diagram carries ``Z``/``X`` colour boxes. Empty ``box_kinds`` ⇒ the op names ARE
    the discopy kinds (the op-colour Frobenius case)."""

    operators: tuple[str, ...] = ()
    box_kinds: tuple[str, ...] = ()
    wire_symmetry: ClassVar[WireSymmetry] = _SYMMETRIC   # spider legs are a multiset (S_n)
    tier: ClassVar[str] = "RED"    # unrestricted spider (open hypergraph) connectivity

    def _op_ids(self, store: SoAStore) -> dict[int, str]:
        return _operator_op_ids(store, self.operators)

    def opaque_generators(self) -> frozenset[str]:
        # Discopy box kinds: the colour-on-σ model's carrier op is ``"spider"``
        # but its diagrams carry ``Z``/``X`` — ``opaquify`` matches box kinds, so yield those.
        return frozenset(self.box_kinds or self.operators)

    def ac_op_ids(self, store: SoAStore) -> frozenset[int]:
        return frozenset(self._op_ids(store).keys())

    def run(self, store: SoAStore) -> int:
        return fuse_spiders(store, self._op_ids(store))

    def run_destructive(self, store: SoAStore) -> int:
        return fuse_spiders(store, self._op_ids(store), destructive=True)


# NOTE: colour-change ``Hⁿ;S(α);Hᵐ = S'(α)`` is not a canonizer. It is a van der Wetering
# rule (h) — a rewrite, not fundamental normalisation — so it fires as a phase-variable
# rule through the interpreted variadic matcher (the tall-incidence ``variadic_cc`` path +
# ``functors/carrier_matcher/_variadic``), at any arity, in both the additive and
# destructive paths. A canonizer is reserved for fundamental normalisation (spider fusion,
# AC-flatten, compact-closed snake coherence).


@dataclass(frozen=True)
class PiCommute(Canonizer):
    """ZX π-commute rung (`[vandewetering-2020-zx-calculus]` Fig 1 rule (π)): a bare
    state or effect (0 other legs) of one colour, connected via its sole wire to a
    total-arity-2 cell of the opposite colour whose phase is exactly π — shape
    ``(1,1)``, ``(2,0)``, or ``(0,2)`` — commutes through it: the bare cell's phase
    negates and the π-cell vanishes, its far (other) wire becoming the negated cell's
    new sole wire (as a state or effect, decided by the far wire's own src/tgt role on
    the π-cell — see `pi_commute`). This is the state/effect-degenerate (``n=0`` "other
    legs" on the bare side) case of the general rule (a phase-π element of one colour
    copying through an n-legged spider of the other colour, negating its phase and
    placing a fresh π-copy on each of the n other legs) — the only case needed to
    close van der Wetering's own worked examples (§5.2 Pauli-pushing, §5.3 magic-state
    injection, where `SpiderFusion` first folds the CNOT-target spider and the
    measurement effect into one arity-``(2,0)`` cell before π-commute runs). The fully
    general ``n>0`` splicing form (creating n new π-spiders on a larger spider's other
    legs) is not built. Absorbed at the canonizer (zero firings), like fusion. The pair
    is declared (``pair=("Z","X")``), no hardcoded colour.

    "Exactly π" is a value-agnostic test (``core`` never inspects ``Phase``
    internals): π is the unique nonzero phase that is its own negation
    (``bool(v) and v == -v``) — valid for any mod-2π-periodic phase group, not just
    our ``Phase`` dataclass."""

    pair: tuple[str, str] = ("Z", "X")
    tier: ClassVar[str] = "RED"    # ZX interaction fragment

    def opaque_generators(self) -> frozenset[str]:
        return frozenset(self.pair)

    def ac_op_ids(self, store: SoAStore) -> frozenset[int]:
        return frozenset()

    def run(self, store: SoAStore) -> int:
        return pi_commute(store, self.pair, destructive=False)

    def run_destructive(self, store: SoAStore) -> int:
        return pi_commute(store, self.pair, destructive=True)


@dataclass(frozen=True)
class SnakeYank(Canonizer):
    """Compact-closed yanking rung (the "snake" rung the omelets-&-onions ladder
    anticipates, above spider) — one rung for both the topological and the
    phase-carrying snake. A cap ``η : I → x*⊗x`` and a cup ``ε : x⊗x* → I`` that share
    exactly one wire form a zig-zag (an S-bend); the snake identity
    ``(id⊗η);(ε⊗id) = id`` holds by straightening it. The ``colours`` field selects the
    variant (both dispatch to `yank_snakes`):

    * ``colours=None`` — topological snake over the declared named ``Cup``/``Cap``
      generators (real ``discopy.compact`` boxes). Straighten by unioning the two free
      legs (the cup's other input ≡ the cap's other output) and dropping cup+cap. No
      phase, no value — the compact-closed structure IS the wire bending (`[selinger]`).
    * ``colours=(c0, c1)`` — phase-carrying ZX cross-colour snake: a phase-α ``(0,2)``
      state of one colour and a phase-β ``(2,0)`` effect of the opposite colour
      straighten into two ``(1,1)`` spiders in series carrying both phases (interning
      the replacement, since — unlike a topological snake — the phases must survive on
      the resulting wire). Reduces to the topological snake when α=β=0 (the two new
      spiders are phaseless identities `SpiderFusion` then absorbs). It is fundamental
      normalisation, not an interaction rewrite — a corollary of Hopf/strong-complementarity
      via bending (checked by direct tensor computation across a phase grid; closes van der
      Wetering §5.4 teleportation's residual Bell-state/Bell-effect pair).

    The yank is a canonizer (a replayable structural step during saturation) — the
    compact-closed analogue of Frobenius spider fusion — rather than an invisible
    lowering-time absorption. Sharing both wires (a closed cap;cup loop, a dimension
    scalar) is not a snake and is left alone. Structure is declared (``cup``/``cap``
    names, or ``colours``) — no hardcoded generators."""

    cup: str = "Cup"
    cap: str = "Cap"
    colours: tuple[str, str] | None = None
    tier: ClassVar[str] = "AMBER"    # compact-closed snake (planar PTIME)

    def opaque_generators(self) -> frozenset[str]:
        # the cup/cap the snake straightens (+ the colour spiders for the ZX snake).
        return frozenset((self.cup, self.cap)) | frozenset(self.colours or ())

    def ac_op_ids(self, store: SoAStore) -> frozenset[int]:
        return frozenset()

    def _geometry(self) -> "SnakeGeometry":
        """This rung's zig-zag geometry — the strategy that owns which cells
        are cup/cap and how a matched S-bend straightens, so ``yank_snakes`` is one
        flag-free engine (mirrors ``wire_symmetry``). ``colours`` selects the variant."""
        if self.colours is not None:
            return PhasedSnake(self.colours)
        return TopologicalSnake(self.cup, self.cap)

    def run(self, store: SoAStore) -> int:
        # ADDITIVE: union/intern, KEEP the cup+cap for congruence (a merged wire or the
        # new spider pair links the boundaries) — like fuse_spiders(…, destructive=).
        return yank_snakes(store, self._geometry(), destructive=False)

    def run_destructive(self, store: SoAStore) -> int:
        return yank_snakes(store, self._geometry(), destructive=True)   # drop cup+cap


def _is_generator(op_sym, name: str) -> bool:
    """Whether ``op_sym`` is a lowered structural generator named ``name`` — a box
    ``name`` or a ``("gen", name, …)`` head (cup/cap lower to ``("gen", "Cup"/"Cap", …)``)."""
    if op_sym == name:
        return True
    return isinstance(op_sym, tuple) and len(op_sym) > 1 and op_sym[1] == name


# A cup/cap candidate: ``(members, key, value, [canon legs])`` — ``members`` the cell gids
# the yank consumes (a frozenset so a phased snake can bend a FUSED WEB spanning several
# rows), ``key`` the fusion class (colour|None), ``value`` the carried phase (or None).
_Bend = tuple[frozenset, object, object, list[int]]


class SnakeGeometry(abc.ABC):
    """The zig-zag geometry a `SnakeYank` straightens — the strategy that owns
    both which cells are cup/cap candidates and how a matched S-bend is straightened, so
    ``yank_snakes`` is one flag-free engine (the snake analogue of `WireSymmetry` for legs;
    no ``if phased`` fork). A cap ``(0,2)`` and a cup ``(2,0)`` sharing exactly one canon
    wire form an S-bend that straightens between the cup's other input and the cap's other
    output. The concrete subclass specialises (topological vs phase-carrying) — the engine
    never spells a colour or a generator name."""

    @abc.abstractmethod
    def candidates(self, store: SoAStore) -> tuple[list[_Bend], list[_Bend]]:
        """``(caps, cups)`` — the LIVE cap/cup candidates as ``_Bend`` tuples."""

    def same_class(self, cup: _Bend, cap: _Bend) -> bool:
        """Whether cup/cap are the SAME fusion class (skip — `SpiderFusion`'s job). Default
        False: a topological cup/cap carries no colour, so any pair may bend."""
        return False

    @abc.abstractmethod
    def straighten(self, store: SoAStore, cup: _Bend, cap: _Bend,
                   cup_free: int, cap_free: int) -> None:
        """Straighten the S-bend ``cup_free ─▶ cap_free`` IN PLACE (union or intern)."""


@dataclass(frozen=True)
class TopologicalSnake(SnakeGeometry):
    """Phaseless compact-closed snake over the named ``cup``/``cap`` generators (real
    ``discopy.compact`` boxes) — straighten by UNIONING the two free legs (record a
    ``snake yank`` proof edge). The compact-closed structure IS the wire bending."""

    cup: str = "Cup"
    cap: str = "Cap"

    def candidates(self, store: SoAStore) -> tuple[list[_Bend], list[_Bend]]:
        uf, syms = store.uf, store.symbols
        caps: list[_Bend] = []
        cups: list[_Bend] = []
        for shape, k in store.scan(grade=1, exclude=store.program_cells):
            op = syms.lookup(shape.op_id)
            cap_op, cup_op = _is_generator(op, self.cap), _is_generator(op, self.cup)
            is_cap = cap_op and shape.n_in == 0 and shape.n_out == 2
            is_cup = cup_op and shape.n_in == 2 and shape.n_out == 0
            if not (is_cap or is_cup):
                continue
            legs = [int(uf.canon(int(w))[0])
                    for w in (shape.tgt[k] if is_cap else shape.src[k])]
            (caps if is_cap else cups).append(
                (frozenset({int(shape.gid[k])}), None, None, legs))
        return caps, cups

    def straighten(self, store: SoAStore, cup: _Bend, cap: _Bend,
                   cup_free: int, cap_free: int) -> None:
        uf = store.uf
        if uf.eq(cup_free, cap_free):
            return                                # already identified — nothing to record
        forest = getattr(store, "_proof_forest", None)
        if forest is not None:
            # operands = the cup+cap cells the yank consumed — the pre-absorption sub-goal
            # Enrichment Descent re-poses (SEMANTICS §10.6).
            forest.record_canonizer(
                cup_free, cap_free, sign=0, val=0, label="snake yank",
                operands=tuple(sorted(cup[0] | cap[0])))
        uf.assert_eq(cup_free, cap_free)


@dataclass(frozen=True)
class PhasedSnake(SnakeGeometry):
    """Phase-carrying ZX cross-colour snake — the cup/cap are spiders of the two ``colours``
    (opposite colours only; same colour is `SpiderFusion`'s job). Vertex-aware: a ZX Bell
    state/effect is a colour spider vertex whose external boundary is ``(0,2)``/``(2,0)``
    — after fusion a fused web, not a single row. Straighten by interning two ``(1,1)``
    spiders in series so the phases survive."""

    colours: tuple[str, str]

    def candidates(self, store: SoAStore) -> tuple[list[_Bend], list[_Bend]]:
        op_map = _operator_op_ids(store, self.colours)
        if len(op_map) < 2:
            return [], []
        caps: list[_Bend] = []
        cups: list[_Bend] = []
        for colour, ext_in, ext_out, value, members in _spider_cells(store, op_map):
            if len(ext_in) == 0 and len(ext_out) == 2:
                caps.append((members, colour, value, list(ext_out)))
            elif len(ext_in) == 2 and len(ext_out) == 0:
                cups.append((members, colour, value, list(ext_in)))
        return caps, cups

    def same_class(self, cup: _Bend, cap: _Bend) -> bool:
        return cap[1] == cup[1]                   # same colour — SpiderFusion's job

    def straighten(self, store: SoAStore, cup: _Bend, cap: _Bend,
                   cup_free: int, cap_free: int) -> None:
        # The spider ADJACENT to cup_free carries the CUP's colour+phase, the one adjacent
        # to cap_free the CAP's: reading the wire input→output the cup-colour comes first
        # (verified by direct tensor computation — the reverse order is a DIFFERENT map, not
        # a scalar; the two colours do not commute).
        _cm, cup_colour, cup_value, _ins = cup
        _pm, cap_colour, cap_value, _outs = cap
        mid = store.uf.fresh()
        store.intern(grade=1, op_sym=("spider", cup_colour),
                     src=[cup_free], tgt=[mid], value=cup_value)
        store.intern(grade=1, op_sym=("spider", cap_colour),
                     src=[mid], tgt=[cap_free], value=cap_value)


def yank_snakes(store: SoAStore, geometry: SnakeGeometry,
                *, destructive: bool = True) -> int:
    """Straighten every cup/cap zig-zag (the snake / yanking identity) — one flag-free
    engine over a `SnakeGeometry` strategy. A cap cell (``n_in=0, n_out=2``) and a cup cell
    (``n_in=2, n_out=0``) sharing exactly one canon wire are an S-bend that straightens
    between the cup's other input (``cup_free``) and the cap's other output (``cap_free``);
    ``geometry`` owns which cells qualify (``candidates``), which pairs to skip
    (``same_class``), and how to straighten (``straighten`` — union for the topological
    snake, intern two spiders for the ZX one).

    When ``destructive``, mark the cup+cap dead (monogamous reducer); additively keep them
    for congruence. Returns the number of zig-zags straightened. Idempotent. A cup+cap
    sharing both wires is a closed loop (a scalar dimension ``dim(x)``), not a snake —
    skipped."""
    caps, cups = geometry.candidates(store)
    if not caps or not cups:
        return 0
    dead = store.dead_cells

    cap_by_out: dict[int, list[int]] = defaultdict(list)
    for i, (_m, _c, _v, outs) in enumerate(caps):
        for w in outs:
            cap_by_out[w].append(i)

    yanked = 0
    used_caps: set[int] = set()
    used_cups: set[int] = set()
    for cup_i, cup in enumerate(cups):
        if cup_i in used_cups:
            continue
        ins = cup[3]
        done = False
        for pos, w in enumerate(ins):
            for cap_i in cap_by_out.get(w, ()):
                if cap_i in used_caps:
                    continue
                cap = caps[cap_i]
                outs = cap[3]
                if geometry.same_class(cup, cap):
                    continue
                if len(set(ins) & set(outs)) != 1:
                    continue                      # closed loop (shares both) — not a snake
                if len(set(outs)) != 2 or len(set(ins)) != 2:
                    continue                      # a cap/cup whose two legs COINCIDE is a
                                                  # scalar self-loop (dim), not a snake
                cup_free = ins[1 - pos]           # the cup's OTHER input
                cap_free = next(o for o in outs if o != w)   # the cap's OTHER output
                if cup_free == cap_free:
                    continue                      # degenerate self-loop
                geometry.straighten(store, cup, cap, cup_free, cap_free)
                if destructive:
                    dead |= cup[0]                # bend consumes the whole cup+cap vertices
                    dead |= cap[0]
                used_caps.add(cap_i)
                used_cups.add(cup_i)
                yanked += 1
                done = True
                break
            if done:
                break
    return yanked


# ─── π-commute (engine behind PiCommute) ────────────────────────────────────


def iter_live_spider_cells(store: SoAStore, spider_ops: frozenset[int],
                           *, exclude_program: bool = False):
    """The scan shared by the canonizer boundary view (``_spider_cells``,
    σ-blind) and the boundary-signature index (``spider_boundary_index``,
    σ-aware): yield ``(gid, shape, k)`` for every LIVE grade-1 cell whose
    ``op_id ∈ spider_ops``. ``exclude_program`` also skips rule-pattern PROGRAM cells.
    ONE "which cells are spider vertices" authority; the caller extracts its own legs
    (σ-blind root vs σ-aware ``(root, σ)``) from ``(shape, k)``."""
    exclude = store.program_cells if exclude_program else frozenset()
    for shape, k in store.scan(grade=1, op_ids=spider_ops, exclude=exclude):
        yield int(shape.gid[k]), shape, k


def iter_spider_cell_boundaries(store: SoAStore, spider_ops: frozenset[int],
                                *, exclude_program: bool = False):
    """The one per-cell boundary reader: for every live spider cell that is
    NOT a realized ``(1,1)`` self-loop, yield ``(gid, op_id, src_cs, tgt_cs, value_id)`` where
    ``src_cs``/``tgt_cs`` are the ``[(canon_root, σ)]`` leg lists (σ-AWARE — the richer form).

    Both boundary consumers derive from this single scan+boundary authority, so the "which
    cells are spider vertices + what are their canonical legs" logic lives in one place:
    ``_spider_cells`` (σ-blind, for ``pi_commute``/``yank_snakes``) drops σ, and
    ``spider_boundary_index`` (σ-aware signature, for ``boundary_equiv``) keeps it. A
    realized self-loop (``S(1,1)=id`` already unioned its boundary) IS the bare wire and
    contributes no leg (dropping it here keeps every consumer consistent)."""
    uf = store.uf
    for g, shape, k in iter_live_spider_cells(store, spider_ops,
                                              exclude_program=exclude_program):
        sk, tk = shape.src[k], shape.tgt[k]
        if (len(sk) == 1 and len(tk) == 1
                and int(uf.canon(int(sk[0]))[0]) == int(uf.canon(int(tk[0]))[0])):
            continue                      # a realized self-loop (1,1) identity — no legs
        src_cs = [(int(uf.canon(int(w))[0]), int(uf.canon(int(w))[1])) for w in sk]
        tgt_cs = [(int(uf.canon(int(w))[0]), int(uf.canon(int(w))[1])) for w in tk]
        yield int(g), int(shape.op_id), src_cs, tgt_cs, int(shape.val[k])


# ─── the cocommutative-boundary reader ───────────────────────────────────────
# The σ-aware "which live cells are spider vertices + what is their boundary signature"
# authority. It reads only store/uf/enrichment — nothing on the category facade — so it
# lives here, next to the leg-list readers it builds on. ``Carrier.boundary_equiv`` +
# ``explain`` are thin entries; the proof checker's ``check_congruence`` re-derives from the
# same authority.

def reordering_spider_ops(store: SoAStore, enrichment):
    """``(spider_op_ids, WireSymmetry | None)`` — the op_ids the enrichment marks
    COCOMMUTATIVE (a reordering ``WireSymmetry`` rung, e.g. ``SpiderFusion``) plus that
    rung's leg-multiset sort authority. The ONE derivation the boundary index + the
    cocommutative witness + ``boundary_equiv``'s gate all share (no doctrine name)."""
    ops: frozenset[int] = frozenset()
    wire_sym = None
    for c in enrichment.canonizers:
        if c.wire_symmetry.reorders:
            ops = ops | c.ac_op_ids(store)
            wire_sym = c.wire_symmetry
    return ops, wire_sym


def spider_boundary_index(store: SoAStore, enrichment) -> dict[int, set]:
    """``canon output-wire -> {boundary SIGNATURE}`` for every live spider CELL — the
    cocommutative-OUTPUT equality the positional hashcons congruence cannot close (a spider's
    output legs are interchangeable). Under egg-term fusion a fused web IS a
    single merged cell, so this is a per-CELL scan: drop the internal wires (produced AND
    consumed at the SAME σ) and build ``(external-input (root,σ) multiset, external-output σ
    multiset, #ext-out, phase)``. Two output wires are boundary-equal iff their cells share a
    signature, so a fused ``Z(2,1);Z(1,2)`` (the merged ``Z(2,2)``) and a directly-built
    ``Z(2,2)`` prove equal. σ in the signature keeps colours distinct."""
    from collections import defaultdict as _dd
    spider_ops, wire_sym = reordering_spider_ops(store, enrichment)
    idx: dict[int, set] = {}
    # The σ-AWARE per-cell leg lists come from ``iter_spider_cell_boundaries`` (the
    # realized-self-loop skip lives there); this index only ADDS the σ-aware SIGNATURE on top.
    for _gid, _op, src_cs, tgt_cs, val_id in iter_spider_cell_boundaries(store, spider_ops):
        # σ-aware internal (colour on σ): a wire is internal only if produced
        # and consumed at the same σ (same colour). A cross-colour shared wire (σ differs) is a
        # colour boundary (an H between colours), not internal — it stays an external leg. Without
        # this a cross-colour interaction (bialgebra ``Z;X``) drops its internal H-wire and its
        # signature collapses onto a plain ``Z(2,2)`` (unsound).
        _src_sig = _dd(set); _tgt_sig = _dd(set)
        for r, s in src_cs:
            _src_sig[r].add(s)
        for r, s in tgt_cs:
            _tgt_sig[r].add(s)
        internal = {r for r in (_src_sig.keys() & _tgt_sig.keys())
                    if _src_sig[r] & _tgt_sig[r]}          # same-σ produced+consumed ⇒ internal
        # Leg multiset canon via the reordering ``WireSymmetry`` (the sort authority).
        ext_in = wire_sym.canonicalize([(r, s) for r, s in src_cs if r not in internal])[0]
        ext_out = [(r, s) for r, s in tgt_cs if r not in internal]
        pv = store.value_of(val_id)
        # NORMALISE phaseless: None and Phase(0) are BOTH the σ=0/phaseless identity (both falsy)
        # → id 0, so a lone Z(2,2) (val=None) and a fused Z;Z (merged Phase(0)) get the SAME phase
        # in the signature (else fusion would not equal the lone spider). A real phase → its id.
        phase_id = store.intern_value(pv) if pv else 0
        sig = (ext_in, wire_sym.canonicalize([s for _, s in ext_out])[0],
               len(ext_out), phase_id)
        # Index EVERY PRODUCED (tgt) leg root with the vertex signature, not only the externally-
        # facing ones: in a cocommutative web every output leg is interchangeable, so a produced
        # wire that ALSO fans into another leg of the SAME web is still a legitimate boundary
        # OUTPUT (``test_cup_coassoc``'s ``id``-passthrough of a shared cup).
        for r, _s in tgt_cs:
            idx.setdefault(r, set()).add(sig)
    return idx


def cocommutative_witness(store: SoAStore, enrichment, a: int, b: int):
    """The gid pair ``(Ga, Gb)`` of LIVE cocommutative spider cells witnessing ``a ≡ b`` by
    cocommutativity — ``a`` an output leg of ``Ga``, ``b`` of ``Gb`` — where either
    ``Ga == Gb`` (interchangeable legs of ONE spider) or ``Ga``/``Gb`` are CONGRUENT (same op
    + equal canon'd INPUT multiset AND equal phase/value ⇒ equal outputs). ``None`` if no such
    pair. The value guard matters: a phased spider's output depends on its phase, so
    ``Z(ins,α)`` and ``Z(ins,β)`` (α≠β) are not congruent."""
    spider_ops, _ = reordering_spider_ops(store, enrichment)
    if not spider_ops:
        return None
    uf = store.uf
    ra, rb = int(uf.canon(int(a))[0]), int(uf.canon(int(b))[0])

    def _rec(root):
        # LIVE cocommutative cells whose canon'd OUTPUT multiset holds ``root``, as
        # ``(gid, op_id, sorted canon'd INPUT multiset, value)``.
        hits = []
        for g, shape, k in iter_live_spider_cells(store, spider_ops):
            outs = {int(uf.canon(int(w))[0]) for w in shape.tgt[k]}
            if root in outs:
                src = tuple(sorted(int(uf.canon(int(w))[0]) for w in shape.src[k]))
                hits.append((int(g), int(shape.op_id), src, store.value_of(int(shape.val[k]))))
        return hits

    prods_a, prods_b = _rec(ra), _rec(rb)
    for ga, _opa, _srca, _va in prods_a:            # prefer a SINGLE common cell
        for gb, _opb, _srcb, _vb in prods_b:
            if ga == gb:
                return (ga, gb)
    for ga, opa, srca, va in prods_a:               # else a CONGRUENT pair (op + inputs + value)
        for gb, opb, srcb, vb in prods_b:
            if opa == opb and srca == srcb and va == vb:
                return (ga, gb)
    return None


def _spider_cells(store: SoAStore, op_map: dict[int, str]):
    """Yield ``(operator, ext_in, ext_out, value, {gid})`` for every LIVE fusable-op spider CELL —
    the σ-blind boundary view ``pi_commute``/``yank_snakes`` need. A thin σ-dropping derivation of
    the one ``iter_spider_cell_boundaries`` reader. Under egg-term fusion a
    fused web IS a single merged cell, so ``ext_in``/``ext_out`` = the cell's canon src/tgt legs (op-
    colour doctrines that carry ``PiCommute`` keep all legs at σ=0, so dropping σ is exact here)."""
    for g, op_id, src_cs, tgt_cs, val_id in iter_spider_cell_boundaries(
            store, frozenset(op_map), exclude_program=True):
        src = [r for r, _s in src_cs]
        tgt = [r for r, _s in tgt_cs]
        yield op_map[op_id], src, tgt, store.value_of(val_id), frozenset({g})


def _value_is_self_inverse(value) -> bool:
    """Whether an analysis ``value`` is its OWN inverse in the value monoid ``Q_uf`` —
    ``v == v⁻¹``. VALUE-AGNOSTIC (``core`` never imports the value type): the value's own
    unary ``-`` IS the monoid inverse (the polymorphic seam — a ``Phase`` negates mod 2, an
    explicit-group ``Q_uf`` element overrides ``__neg__``), so a ``None``/⊥ value (identity,
    ``0 = -0``) and π (the unique nonzero self-inverse phase) qualify and nothing else. This
    is the ``(id)``/``(π)`` gate of the ZX π-commute rule (`pi_commute`)."""
    return value is None or value == -value


def pi_commute(store: SoAStore, pair: tuple[str, str] = ("Z", "X"),
               *, destructive: bool = True) -> int:
    """State/effect-degenerate ZX π-commute (rule (π), ``n=0`` other legs — see
    `PiCommute`). A bare STATE ``(0,1)`` or EFFECT ``(1,0)`` of one colour, attached
    via its sole wire to a TOTAL-ARITY-2 π-phase cell of the OPPOSITE colour (``(1,1)``,
    ``(2,0)``, or ``(0,2)`` — same-colour SPIDER FUSION has already collapsed any
    larger same-colour chain touching that cell down to its minimal shape, so arity-2
    is the only case a bare degree-1 neighbour can reach), commutes through: the bare
    cell's phase negates and the π-cell vanishes, its FAR (other) wire becoming the
    negated cell's new sole wire.

    The negated cell's KIND (state vs effect) is decided by the FAR wire's OWN role on
    the π-cell, not by the original bare cell's kind: if the far wire was one of the
    π-cell's SRC wires (the π-cell was CONSUMING it), the far wire still needs a
    consumer, so the negated cell becomes an EFFECT; if it was one of the π-cell's TGT
    wires (the π-cell was PRODUCING it), the negated cell becomes a STATE. This is why
    a bare Z-STATE commuting through an X-EFFECT of arity ``(2,0)`` (both legs
    consumed) reattaches as a Z-EFFECT on the far wire, not a Z-state — the magic-state
    injection shape (`[vandewetering-2020-zx-calculus]` eq. 82's ``(π)`` step, where
    `SpiderFusion` has already folded the CNOT-target spider and the measurement effect
    into one ``(2,0)`` cell before π-commute runs).

    ``destructive`` mirrors ``fuse_spiders(…, destructive=)``: additively KEEP
    the originals (congruence links the new cell, which reuses the SAME far wire, to them)
    or destructively mark them DEAD (monogamous reducer). Returns the number of commutes
    performed.

    Residual canonizer: the ``(1,1)`` π-commute
    ``Z(α);X(π) = X(π);Z(-α)`` is the ``theories/zx.py:PI_COMMUTE`` phase-variable
    rule (α negated via a ``PhaseExpr``) fired by the interpreted matcher. This canonizer
    is retained only for ``ZX_ABSORBED``'s degenerate state/effect shape (a bare
    ``(0,1)``/``(1,0)`` neighbour of a total-arity-2 π-cell — magic-state §5.3), which
    reduces to an effect/dangling-input LHS conjunct the matcher's output-rooted reader
    cannot yet express — not a second matcher of convenience."""
    uf = store.uf
    program, dead = store.program_cells, store.dead_cells
    pi_derived = store.pi_commuted_cells
    op_map = _operator_op_ids(store, pair)
    if not op_map:
        return 0
    swap = {pair[0]: pair[1], pair[1]: pair[0]}

    # Egg-term fusion: a fused web IS a single merged cell, so the magic-state
    # ``(2,0)`` X-effect is a real physical row `_spider_cells` yields directly — a state/effect
    # commutes through it. ``member_gids`` = the cell(s) marked dead on commute.
    bare: dict[int, tuple[frozenset, str, object, bool]] = {}   # canon wire -> (members, op, value, is_state)
    # canon(leg) -> (members, op, (other wire, is_src), value) for total-external-arity-2 π-vertices.
    pi_leg: dict[int, tuple[frozenset, str, tuple[int, bool], object]] = {}

    for op, ext_in, ext_out, value, members in _spider_cells(store, op_map):
        n_ext = len(ext_in) + len(ext_out)
        # A commute-DERIVED lone companion is not a fresh bare candidate (a spurious round trip).
        if n_ext == 1 and len(members) == 1 and next(iter(members)) in pi_derived:
            continue
        if len(ext_in) == 0 and len(ext_out) == 1:
            bare[ext_out[0]] = (members, op, value, True)
        elif len(ext_in) == 1 and len(ext_out) == 0:
            bare[ext_in[0]] = (members, op, value, False)
        elif n_ext == 2 and _value_is_self_inverse(value):
            # SELF-INVERSE phases only: 0/None (the "(id)" branch — transparent, the bare
            # companion's phase passes UNCHANGED) and π (the "(π)" branch — negates). Any other
            # phase is not self-inverse and this shape does not (yet) reduce.
            legs = ([(w, True) for w in ext_in] + [(w, False) for w in ext_out])
            for i, (leg_w, _is_src) in enumerate(legs):
                other_w, other_is_src = legs[1 - i]
                pi_leg[leg_w] = (members, op, (other_w, other_is_src), value)

    if not bare or not pi_leg:
        return 0

    changed = 0
    for w, (bare_members, operator, value, _is_state) in bare.items():
        want = swap.get(operator)
        if want is None:
            continue
        hit = pi_leg.get(w)
        if hit is None:
            continue
        pi_members, pi_op, (far_w, far_is_src), pi_value = hit
        if pi_op != want:
            continue
        new_value = -value if (value is not None and bool(pi_value)) else value  # negate only for π
        if far_is_src:                       # far wire was CONSUMED by the π-cell
            new_gid = store.intern(grade=1, op_sym=_spider_op_sym(operator),
                                   src=[far_w], tgt=[], value=new_value)
        else:                                 # far wire was PRODUCED by the π-cell
            new_gid = store.intern(grade=1, op_sym=_spider_op_sym(operator),
                                   src=[], tgt=[far_w], value=new_value)
        pi_derived.add(int(new_gid))
        if destructive:
            dead |= bare_members            # the whole bare + π vertices are consumed (all darts)
            dead |= pi_members
        changed += 1
    return changed


# ─── spider fusion (engine behind SpiderFusion) ─────────────────────────────


def _operator_op_ids(store: SoAStore, operators) -> dict[int, str]:
    """Map ``op_id -> operator_name`` for every interned spider op whose operator is
    in the DECLARED ``operators`` set (symbol ``("spider", operator_name)`` — the
    operator IS the identity; phase is the cell's ``_val`` analysis value, NOT part of
    the op). The enrichment declares which operators fuse (``SpiderFusion.operators``),
    so there is no magic prefix-sniff — same pattern as ``SpiderFusion.operators``. Fusion
    *connectivity* is by operator name (same operator ⇒ may fuse)."""
    want = set(operators)
    if not want:
        return {}
    out: dict[int, str] = {}
    syms = store.symbols
    for shape in store.iter_shards():           # store shard view, not raw _shards
        oid = shape.op_id
        if oid in out:
            continue
        sym = syms.lookup(oid)
        if isinstance(sym, tuple) and sym and sym[0] == "spider":
            # ``("spider", colour)`` = op-colour doctrine; ``("spider",)`` = colour-on-σ
            # (colourless — colour rides the UF sign, so ALL spiders share the operator
            # "spider" and the σ-keyed component-linking separates colours).
            name = sym[1] if len(sym) == 2 else "spider"
            if name in want:
                out[oid] = name
    return out


def _spider_op_sym(operator: str) -> tuple:
    """Rebuild a spider cell's op_sym from its operator NAME — the inverse of
    ``_operator_op_ids``. The colourless sentinel ``"spider"`` maps back to the
    colourless key ``("spider",)`` (colour rides the UF sign); a named colour maps to
    ``("spider", colour)`` (op-colour doctrines). So a FUSED cell keeps the SAME op key
    as its constituents (colourless stays colourless — no spurious ``("spider","spider")``)."""
    return ("spider",) if operator == "spider" else ("spider", operator)


def _sum_values(values: list):
    """Combine a component's phase analysis VALUES: ``None`` (phaseless Frobenius) if
    every value is ⊥, else the running ``+`` of the non-⊥ values (ZX spider fusion —
    sum mod 2, via the value's own ``__add__``; ``core`` never imports the value type).
    A same-operator component is uniformly phaseless or phaseful, so this never mixes."""
    present = [v for v in values if v is not None]
    if not present:
        return None
    acc = present[0]
    for v in present[1:]:
        acc = acc + v
    return acc


def _same_op_components(
    ops: list, srcs: list[list[int]], tgts: list[list[int]],
    src_sig: list[list[int]] | None = None,
    tgt_sig: list[list[int]] | None = None,
) -> list[list[int]]:
    """The shared skeleton of every fusion rung: group fusable cells into the
    connected components that fuse to ONE variadic cell.

    ``ops[i]``/``srcs[i]``/``tgts[i]`` describe cell ``i`` (its operator key + its
    canonical input/output wires). Cell ``i`` links to cell ``j`` when ``i`` produces a
    wire ``j`` consumes (a composition edge) AND ``ops[i] == ops[j]`` (same operator).
    Returns the index components. Both spider fusion (``Z(α);Z(β)``) and AC-flatten
    (``(a+b)+c``) are this one algorithm; they differ only in how they SELECT cells and
    what they EMIT per component. Complexity O(cells + composition-edges).

    Colour-on-σ: ``src_sig``/``tgt_sig`` (optional, parallel to ``srcs``/``tgts``)
    give each leg's enriched-UF SIGN parity to the shared root. When present the
    composition edge is keyed by ``(root, σ)`` — a producer leg at σ=0 links a consumer
    leg at σ=0 (same colour) but NOT one at σ=1 (an H / colour boundary). This is how a
    COLOURLESS spider op (all colours share ``ops[i]``) still fuses only same-colour
    spiders: colour rides the sign, not the op key. With the args omitted every σ defaults
    to 0, so the key is ``(root, 0)`` on both sides — byte-identical to the σ-blind (op-only)
    case."""
    n = len(ops)
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def _key(i: int, legs: list[int], sig: list[list[int]] | None):
        return [(w, (sig[i][d] if sig is not None else 0)) for d, w in enumerate(legs)]

    src_of: dict[tuple, list[int]] = defaultdict(list)
    tgt_of: dict[tuple, list[int]] = defaultdict(list)
    for i in range(n):
        for key in _key(i, srcs[i], src_sig):
            src_of[key].append(i)
        for key in _key(i, tgts[i], tgt_sig):
            tgt_of[key].append(i)
    for key, producers in tgt_of.items():
        for i in producers:
            for j in src_of.get(key, ()):
                if i != j and ops[i] == ops[j]:   # SAME OPERATOR + SAME σ ⇒ may fuse
                    parent[find(i)] = find(j)

    comps: dict[int, list[int]] = defaultdict(list)
    for i in range(n):
        comps[find(i)].append(i)
    return list(comps.values())


def _collect_spider_cells(store: SoAStore, op_map: dict[int, str], *,
                          dedup: bool) -> list[tuple]:
    """The gather shared by additive + destructive spider fusion: live
    fusable-op spider cells as ``(gid, operator, value, src_roots, tgt_roots, src_σ,
    tgt_σ, src_orig, tgt_orig)`` — canon roots for connectivity, ORIGINAL wires (which
    carry σ/colour to the root) for the merged intern (colour-on-σ), per-leg σ for
    same-colour linking.

    ``dedup=True`` is the ADDITIVE path (a monotone store keeps a previously-fused
    spider alongside its constituents): also skip ``fused_cells``, drop a realized
    ``(1,1)`` self-loop (its wire is a resolved no-op that would spuriously internalise a
    genuine external leg — e.g. magic-state injection), and deduplicate by
    ``(operator, value, sorted-src, sorted-tgt)`` so a superset boundary is not
    double-legged. ``dedup=False`` is the DESTRUCTIVE (monogamous) path: no duplicates
    exist, and a lone ``(1,1)`` is realised in the fuse loop, not dropped here."""
    uf = store.uf
    seen: set[tuple] = set()
    out: list[tuple] = []
    for shape, k in store.scan(grade=1, op_ids=frozenset(op_map),
                               exclude=store.program_cells):
        operator = op_map[shape.op_id]
        g = int(shape.gid[k])
        if dedup and g in store.fused_cells:
            continue
        src_c = [uf.canon(int(w)) for w in shape.src[k]]
        tgt_c = [uf.canon(int(w)) for w in shape.tgt[k]]
        src = [int(c[0]) for c in src_c]
        tgt = [int(c[0]) for c in tgt_c]
        src_s = [int(c[1]) for c in src_c]     # colour-on-σ: per-leg σ (colour boundary)
        tgt_s = [int(c[1]) for c in tgt_c]
        if dedup and len(src) == 1 and len(tgt) == 1 and src[0] == tgt[0]:
            continue                            # realized self-loop — resolved no-op
        value = store.value_of(int(shape.val[k]))
        if dedup:
            bkey = (operator, value, tuple(sorted(src)), tuple(sorted(tgt)))
            if bkey in seen:
                continue
            seen.add(bkey)
        src_o = [int(w) for w in shape.src[k]]
        tgt_o = [int(w) for w in shape.tgt[k]]
        out.append((g, operator, value, src, tgt, src_s, tgt_s, src_o, tgt_o))
    return out


def _component_external_legs(cells: list[tuple], idxs: list[int]):
    """The merged-boundary computation shared by both fusion paths: ``(operator,
    fused_value, ext_in, ext_out)`` for a ≥2-cell component — sum the phase VALUES
    (Z(α);Z(β)=Z(α+β)), and keep only EXTERNAL legs (a leg root produced AND consumed
    inside the web is internal). ``None`` for a fully-closed scalar loop (every leg
    internal — interning ``S(0,0)`` would crash the hashcons; the wire merges already
    carry the proof). Internal detection is on canon roots; the returned
    ext legs are ORIGINAL wires so σ/colour survives the merged intern."""
    operator = cells[idxs[0]][1]
    fused_value = _sum_values([cells[i][2] for i in idxs])
    all_src = [(r, o) for i in idxs for r, o in zip(cells[i][3], cells[i][7])]
    all_tgt = [(r, o) for i in idxs for r, o in zip(cells[i][4], cells[i][8])]
    internal = {r for r, _ in all_src} & {r for r, _ in all_tgt}
    ext_in = [o for r, o in all_src if r not in internal]
    ext_out = [o for r, o in all_tgt if r not in internal]
    if not ext_in and not ext_out:
        return None
    return operator, fused_value, ext_in, ext_out


def fuse_spiders(store: SoAStore, op_map: dict[int, str],
                 *, destructive: bool = False) -> int:
    """Special-commutative-Frobenius **spider fusion** as a canonizer (RED tier) — ONE
    engine read two ways by ``destructive`` (mirroring ``pi_commute``/``yank_snakes``).

    Connected same-OPERATOR spiders (linked output→input by a shared wire) collapse to ONE
    spider carrying the component's EXTERNAL legs; the phase ANALYSIS VALUES are SUMMED
    (`_sum_values`, via the value's own ``+`` — ZX sum-mod-2). Spiders are genuine CELLS —
    fusion re-interns one fused cell per multi-spider component; it never unions boundary
    wires (that leaks).

    ``op_map`` is ``{op_id -> operator}`` for the enrichment's DECLARED fusable operators
    (``SpiderFusion.operators``). Run BEFORE ``rebuild``, with those ops marked AC so leg
    order is a multiset.

    The two lenses (the ONLY divergence — the gather/components/external-legs are shared):
      * **additive** (``destructive=False``, Q1/Q2): KEEP the constituents (a
        monotone store); REBUILD's (σ,v)-aware hashcons congruence closes the merged cell
        against any directly-built spider of the same boundary AND phase. The phaseless
        ``S(1,1)=id`` law is a POST-LOOP re-scan that records the absorbed-law proof edge.
      * **destructive** (``destructive=True``, Q3/Q4, ``[alifib]``): REPLACE each component —
        mark the originals DEAD — so the store stays MONOGAMOUS (one current term) and
        ``extract_to_diagram`` reads the merged cell. ``S(1,1)=id`` is realised PER-COMPONENT
        (lone or merged: union the boundary, mark dead) — no proof edge (the reducer's
        verdict is the hypergraph normal form). Realising a lone ``S(1,1)`` matters: without
        it a trailing ``X(1,1,0)``/``Z(1,1,0)`` survives forever (a real bug found reducing
        van der Wetering's teleportation).

    Returns the number of fused cells (destructive: + realised lone identities). Idempotent:
    a re-fused component hashcons-dedups (additive) / has no ≥2 component + no lone phaseless
    ``S(1,1)`` left (destructive). Complexity O(cells + composition-edges).
    """
    uf = store.uf
    forest = None if destructive else getattr(store, "_proof_forest", None)
    if not op_map:
        return 0
    dead = store.dead_cells
    # additive gather dedups by boundary + skips already-fused + drops realized self-loops;
    # the destructive (monogamous) gather has no duplicate originals so it does neither.
    cells = _collect_spider_cells(store, op_map, dedup=not destructive)
    if destructive and not cells:
        return 0
    comps = _same_op_components(
        [c[1] for c in cells], [c[3] for c in cells], [c[4] for c in cells],
        src_sig=[c[5] for c in cells], tgt_sig=[c[6] for c in cells],
    )

    fused = 0
    for idxs in comps:
        if len(idxs) < 2:
            # A lone spider is already canonical UNLESS it is a phaseless S(1,1) identity.
            # Additive leaves it for the post-loop re-scan (which also records the proof);
            # destructive must realise it here (union boundary + delete) so it cannot block
            # the normal form (mirrors the additive re-scan).
            if destructive:
                i = idxs[0]
                g, _operator, value, src, tgt = cells[i][:5]
                if len(src) == 1 and len(tgt) == 1 and not value and src[0] != tgt[0]:
                    uf.assert_eq(src[0], tgt[0])
                    dead.add(g)
                    fused += 1
            continue
        legs = _component_external_legs(cells, idxs)
        if legs is None:
            continue                      # fully-closed scalar loop — nothing to contribute
        operator, fused_value, ext_in, ext_out = legs
        # Egg-term fusion: intern the fused spider as ONE cell — the RULE RHS
        # `Z(a);Z(b) → Z(a+b)`, config-driven by ``op_map`` (NOT isinstance).
        gid = store.intern(grade=1, op_sym=_spider_op_sym(operator),
                           src=ext_in, tgt=ext_out, value=fused_value)
        if destructive:
            for i in idxs:
                dead.add(int(cells[i][0]))
            if len(ext_in) == 1 and len(ext_out) == 1 and not fused_value:
                # phaseless S(1,1) merged spider IS the identity wire — union + drop it.
                if uf.canon(ext_in[0])[0] != uf.canon(ext_out[0])[0]:
                    uf.assert_eq(ext_in[0], ext_out[0])
                dead.add(int(gid))
        else:
            store.fused_cells.add(int(gid))
        fused += 1

    # The "special" law of a special commutative Frobenius algebra: a phaseless S(1,1)
    # spider IS the identity (`δ;μ` fuses to S(1,1), then S(1,1)=id closes `δ;μ=id`).
    # Coarity-1, so no cocommutativity gap. Value-guarded (only ZERO-phase legs collapse:
    # a Z(1,1,α≠0) is NOT the identity). ADDITIVE only — re-scan AFTER fusion (so newly-fused
    # S(1,1) are caught) and record the absorbed-law proof; the destructive path realised its
    # S(1,1) per-component above.
    if not destructive:
        for shape, k in store.scan(grade=1, op_ids=frozenset(op_map)):
            if shape.n_in != 1 or shape.n_out != 1:
                continue
            if store.value_of(int(shape.val[k])):
                continue                       # nonzero phase ⇒ NOT the identity
            w_in, w_out = int(shape.src[k][0]), int(shape.tgt[k][0])
            if forest is not None and uf.canon(w_in)[0] != uf.canon(w_out)[0]:
                # PROOF: the special Frobenius / ZX identity-removal law — a phaseless
                # S(1,1) spider IS the identity, so its input wire ≡ its output wire.
                # Phaseless ⇒ relation (σ,v)=(0,0); operands = the absorbed S(1,1) cell.
                forest.record_canonizer(w_in, w_out, sign=0, val=0,
                                        operands=(int(shape.gid[k]),),
                                        label="spider_id (S(1,1)=id)")
            uf.assert_eq(w_in, w_out)
    return fused


__all__ = [
    "Canonizer", "SpiderFusion", "SnakeYank",
    "SnakeGeometry", "TopologicalSnake", "PhasedSnake",
    "fuse_spiders",
    "yank_snakes", "_operator_op_ids",
]
