"""
``carrier_matcher._walk`` — walk a grade-3 ``theory_set`` cell into a
``TheoryWalk`` (the interpreted matcher's read side).

# Roles (SEMANTICS §14):
# PROGRAM: the grade-3 theory cell; the walker decodes it into a flat ``TheoryWalk``
#          the interpreted ``_ematch`` matcher reads.
# DATUM:   shard metadata (shard_sig, K) is the data the walker reads.
# PROOF:   the walk is a pure function — same theory_gid + same carrier ⇒
#          same TheoryWalk.
# (See SEMANTICS §14.1 for the theory cell.)
"""
from __future__ import annotations

from dataclasses import dataclass



# ─── Frozen output structures ───────────────────────────────────────────────


# ``shard_sig`` keeps the carrier's authoritative key shape: (grade, n_in,
# n_out, op_id). We do NOT store the shard itself — the matcher re-derives
# it from this signature at match time, so the walk stays cardinality-free
# (DATUM-decoupled).
ShardSig = tuple[int, int, int, int]


@dataclass(frozen=True)
class RuleConjunct:
    """One LHS or RHS conjunct of one rule.

    A conjunct is a single grade-1 cell shape that the LHS (or RHS) pattern
    must match against. A depth-d term tree decodes to d conjuncts joined on
    their interior wires (a multi-atom conjunctive query); a coarity-1 single
    cell (e.g. ``comm``) is exactly ONE conjunct.

    ``var_names`` is the per-src-slot symbolic name (length ``n_in``, in slot order) —
    either a LEAF variable ``?v{wire}`` (a rule boundary input) or an INTERIOR-JOIN name
    ``?i{wire}`` that equals an ``out_name`` of the conjunct producing that slot
    (the join edge). A slot is a join iff its ``var_name`` matches some conjunct's
    ``out_names``; otherwise it is a free leaf.

    ``out_names`` is the per-OUTPUT-PORT name tuple (length ``n_out``) — coarity>1
    cells (e.g. a Frobenius spider ``S(1,2)``) name EACH output port, so a wire
    that is a cell's k-th output is decoded as that cell's k-th out_name (not a
    spurious leaf). ``out_name`` is the convenience accessor for ``out_names[0]``
    (the coarity-1 single output / the cell's first output port)."""
    shard_sig: ShardSig
    var_names: tuple[str, ...]
    out_names: tuple[str, ...] = ()
    # The cell's analysis value-id (the ``_val`` — a `Phase` for a ZX spider; 0/⊥ for a
    # plain cell). Store-local: the rule pattern and the DATUM share the store, so this
    # id is valid for both the LHS match (a phase-specific rule must match only cells of
    # that value) and the RHS WRITE (a derived spider is interned with this value so the
    # phase survives — colour-change ``H;Z(α);H → X(α)`` keeps α).
    value: int = 0
    # Colour-on-σ: the enriched-UF sign parity of each src leg (``var_signs``, aligned
    # with ``var_names``) and each output port (``out_signs``, aligned with ``out_names``),
    # taken relative to that leg's canon-root. Under a colourless ``("spider",)`` op the
    # wire name is the canon root only (so an H / σ=1 edge joins) — the colour rides here,
    # not the name. The WRITE reproduces it: a derived leg whose parity differs from its
    # producer's output parity gets an H (σ=1) UF edge, so a cross-colour derived spider
    # (bialgebra's crossed X's) is stored at σ=1 and never fuses with a same-root Z
    # (colour is part of the UF enrichment σ on the WRITE side too). All-0
    # for op-colour doctrines ⇒ no conjugation, unchanged.
    var_signs: tuple[int, ...] = ()
    out_signs: tuple[int, ...] = ()

    @property
    def out_name(self) -> str:
        """The first output-port name (``out_names[0]``) — the coarity-1 output."""
        return self.out_names[0] if self.out_names else ""


@dataclass(frozen=True)
class RuleWalk:
    """One rule's flat description — name + the LHS/RHS conjunct patterns + the
    output-frame names each side equates leg-wise. The interpreted matcher reads the
    conjuncts directly (``_ematch``); there is no separate planner statistic."""
    rule_gid: int
    name: str
    lhs_conjuncts: tuple[RuleConjunct, ...]
    rhs_conjuncts: tuple[RuleConjunct, ...]
    # The output-FRAME names of each side (length = coarity). For coarity-1 these
    # are 1-tuples; the rule equates them leg-wise (``lhs_root_names[j]`` ≡
    # ``rhs_root_names[j]``). A bare-VARIABLE RHS (idempotence ``x+x→x``) names its
    # root ``?v{wire}`` (the bound LHS leaf) so the WRITE substitutes the bound wire.
    lhs_root_names: tuple[str, ...] = ("?root",)
    rhs_root_names: tuple[str, ...] = ("?root",)
    # Colour-on-σ guard: the sorted multiset of σ-differences on the LHS pattern's
    # internal wires (a wire produced by one LHS cell + consumed by another). Under a
    # colourless spider op the interpreted match is colour-blind (canon-root join), so a
    # cross-colour rule (Hopf: internal σ-diff 1) would also fire on its monochrome image
    # (σ-diff 0) and prove a false law. At firing time ``colour_matches`` requires the
    # redex's σ-diff signature to equal this (fires the real cross-colour interaction;
    # under-fires the monochrome image, which fusion proves anyway). Empty for op-colour
    # doctrines (all σ=0) ⇒ no constraint, unchanged.
    lhs_colour_sig: tuple[int, ...] = ()

    @property
    def rhs_root_name(self) -> str:
        """The first RHS-frame root name (``rhs_root_names[0]``) — the coarity-1
        RHS root, read by ``walk_to_pattern``."""
        return self.rhs_root_names[0] if self.rhs_root_names else "?root"


@dataclass(frozen=True)
class TheoryWalk:
    """One theory's flat description = name + ordered rules."""
    theory_gid: int
    name: str
    rules: tuple[RuleWalk, ...]


# ─── Implementation ────────────────────────────────────────────────────────


def _find_grade3_cell(store, theory_gid: int) -> tuple[object, int] | None:
    """Locate the grade-3 ``theory_set`` cell. Linear scan over grade-3
    shards (cheap — one theory cell per theory in current use).

    TODO: maintain a ``gid → (shape, k)`` index in REBUILD and make this O(1).
    """
    for shape in store.view_cells_at(3):
        for k in range(shape.K):
            if int(shape.gid[k]) == theory_gid:
                return shape, k
    return None


def _find_cell_by_gid(store, gid: int) -> tuple[object, int] | None:
    """Locate any cell by its tagged gid. Walks all shards once (via the
    store's shard view, not the raw ``_shards`` dict)."""
    for shape in store.iter_shards():
        for k in range(shape.K):
            if int(shape.gid[k]) == gid:
                return shape, k
    return None


def _rule_name_from_cell(store, rule_gid: int) -> str:
    """Recover a rule's authored name from its homoiconic grade-2 cell.

    ``diagram_carrier.lower_rule`` interns the rule cell with
    ``op_sym=("rule", name, equiv)``; this reads it back so the proof certificate
    names the real rule. Falls back to ``rule@{gid}`` if the symbol is malformed."""
    loc = _find_cell_by_gid(store, rule_gid)
    if loc is not None:
        shape, _k = loc
        sym = store.symbols.lookup(int(shape.op_id))
        if isinstance(sym, tuple) and len(sym) >= 2 and sym[0] == "rule":
            return str(sym[1])
    return f"rule@{rule_gid}"


def _find_cell_by_output_wire(store, wire: int) -> tuple[object, int] | None:
    """Locate the grade-1 cell that produces ``wire`` at ANY output port (the
    bridge from a rule-cell frame wire to its grade-1 LHS/RHS cell). Port-aware:
    a coarity>1 cell (e.g. a spider ``S(1,2)``) produces several wires; a wire
    that is its k-th output is found here (the coarity-1 path only ever has
    ``n_out==1``, so this is identical there)."""
    # Match by CANON e-class root, not exact wire id: under colour-on-σ a producer's
    # output leg and the consumer's input leg are separated by an H (σ=1) UF edge — same
    # e-class, DIFFERENT wire ids — so an exact-id test misses the producer (the rule-walk
    # then drops a whole LHS cell, e.g. bialgebra's X(2,1)). Canon-root is the connection
    # relation; σ (the colour) rides the store/congruence, not this producer link. For
    # op-colour doctrines (no H edge between the legs) canon-root == exact id ⇒ unchanged.
    uf = store.uf
    root = uf.canon(int(wire))[0]
    for shape in store.view_cells_at(1):
        for k in range(shape.K):
            for port in range(shape.n_out):
                if uf.canon(int(shape.tgt[k][port]))[0] == root:
                    return shape, k
    return None


def _walk_producers(store, root_wires, seen: set):
    """The single producer-walk: a ROOT-FIRST DFS over producer edges yielding
    ``(shape, k, wire)`` for every grade-1 cell reachable from ``root_wires``, each once
    (deduped in ``seen`` = ``{(id(shape), gid)}``). ``wire`` is the REQUESTED wire that led
    to this cell (a root, or a parent's src slot) — a caller names the cell's output by the
    name its CONSUMER gave it, which under colour-on-σ differs from the producer's own
    output-wire id (an H / σ=1 edge separates them). Passing ``seen`` in lets a second walk
    (the ``_read_cq`` effect closure) continue without re-emitting. `_read_term_tree`,
    `_read_cq`, `_collect_cells` and `_reaches_coarity_gt1` all sit on this generator."""
    def rec(wire: int):
        loc = _find_cell_by_output_wire(store, wire)
        if loc is None:
            return                               # a leaf wire — no producing cell
        shape, k = loc
        key = (id(shape), int(shape.gid[k]))
        if key in seen:
            return
        seen.add(key)
        yield shape, k, wire
        for i in range(shape.n_in):              # recurse AFTER yielding (root-first)
            yield from rec(int(shape.src[k][i]))
    for w in root_wires:
        yield from rec(int(w))


def _read_term_tree(store, root_wire: int) -> tuple[RuleConjunct, ...]:
    """Decode the coarity-1 term tree rooted at ``root_wire`` into a ROOT-FIRST tuple of
    conjuncts joined on their interior wires (over the one `_walk_producers` DFS).

    A src wire produced by a grade-1 cell is an INTERIOR join (named ``?i{wire}`` on both
    the parent slot and the child's ``out_name``); a src wire with no producer is a LEAF
    variable ``?v{wire}``. A cell's OWN output name is the name its consumer requested
    (``?root`` for the root wire, else ``?i{requested wire}``) — read off the walk's
    requested wire, so it is correct under colour-on-σ (where the producer's output-wire id
    differs from the requested wire). Root-first keeps ``conjuncts[0]`` = the root shard."""
    conjuncts: list[RuleConjunct] = []
    uf = store.uf
    for shape, k, wire in _walk_producers(store, [root_wire], set()):
        out_name = "?root" if wire == root_wire else f"?i{wire}"
        var_names = [
            (f"?i{int(shape.src[k][i])}"
             if _find_cell_by_output_wire(store, int(shape.src[k][i])) is not None
             else f"?v{int(shape.src[k][i])}")
            for i in range(shape.n_in)
        ]
        conjuncts.append(RuleConjunct(
            shard_sig=(1, shape.n_in, shape.n_out, shape.op_id),
            var_names=tuple(var_names),
            out_names=(out_name,),          # coarity-1 ⇒ a single output port
            value=int(shape.val[k]),        # the phase analysis value
            # colour-on-σ: per-leg sign parity to canon-root (see RuleConjunct).
            var_signs=tuple(int(uf.canon(int(shape.src[k][i]))[1])
                            for i in range(shape.n_in)),
            out_signs=(int(uf.canon(int(shape.tgt[k][0]))[1]),),
        ))
    return tuple(conjuncts)


def _collect_cells(store, root_wires: list[int]) -> list[tuple]:
    """Producer-walk from ``root_wires`` collecting the ``(shape, k)`` of every reachable
    grade-1 cell (the redex/pattern support), each once — for the σ-colour signature."""
    return [(shape, k) for shape, k, _w in _walk_producers(store, root_wires, set())]


def sigma_diff_signature(store, cells: list[tuple]) -> tuple[int, ...]:
    """The sorted multiset of σ-DIFFERENCES on the INTERNAL wires of a cell set — a wire
    canon-produced by one cell (a tgt leg, sign ``σ_p``) and consumed by another (a src
    leg, sign ``σ_c``) contributes ``σ_p ⊕ σ_c``. This is the COLOUR fingerprint of a
    (colourless-op) sub-diagram: a cross-colour connection (an H / σ=1 edge between the
    two cells) contributes 1, a same-colour connection 0. Root-INVARIANT (a σ-difference
    within one e-class), so it is comparable pattern↔redex."""
    uf = store.uf
    producers: dict[int, int] = {}
    consumers: dict[int, list[int]] = {}
    for shape, k in cells:
        for w in shape.tgt[k]:
            r, s, _ = uf.canon(int(w))
            producers[r] = s
        for w in shape.src[k]:
            r, s, _ = uf.canon(int(w))
            consumers.setdefault(r, []).append(s)
    diffs: list[int] = []
    for r, sp in producers.items():
        for sc in consumers.get(r, ()):
            diffs.append(sp ^ sc)
    return tuple(sorted(diffs))


def _read_cq(store, root_wires: list[int],
             *, include_effects: bool = False) -> tuple[RuleConjunct, ...]:
    """Decode the sub-diagram producing the output FRAME ``root_wires`` into a
    conjunctive query — a ROOT-FIRST tuple of conjuncts (one per cell, visited
    ONCE), uniform-named ``?w{wire}``. Port-INDEXED + multi-output: a coarity>1
    cell names EACH output port in ``out_names``, so a wire that is its k-th output
    is decoded correctly (NOT a spurious leaf — the coarity-1 walk's bug on
    multi-output cells). A wire with no producer is a leaf var. Conjuncts[0] is the
    producer of ``root_wires[0]`` (the molecule arm's seed cell). The CQ join is on
    shared names: a slot ``?w{s}`` is a JOIN iff some conjunct has it in
    ``out_names``, else a LEAF.

    EFFECT CLOSURE (dangling-input conjuncts): a producer walk from the OUTPUT frame
    alone drops an EFFECT cell (``n_out==0`` — a ZX ``(2,0)`` cup / ``(1,0)`` bare
    effect), because it produces no wire to reach it by. Such a cell is a pattern
    conjunct too (a semi-join: its inputs must match already-bound wires, it binds no
    new output), so after the producer walk we CLOSE the connected component over the
    rule's own effect cells — any grade-1 ``n_out==0`` PROGRAM cell sharing a wire with
    the component is added, then its input producers are walked in. Rule wires are
    unique (alpha-renamed, freshly interned), so the closure never leaves this rule.
    This is what lets the cross-colour cap/cup yank + degenerate π-commute be rules."""
    conjuncts: list[RuleConjunct] = []
    seen: set = set()
    produced_wires: set[int] = set()             # OUTPUT wires of collected cells only
    uf = store.uf

    def nm(w: int) -> str:
        # Name by CANON e-class ROOT so an H (σ=1) UF edge between a producer leg and its
        # consumer leg collapses to ONE join variable (colour-on-σ). Otherwise the RHS
        # H-edge intermediate wire is a fresh name the RHS-binding gate (``_ematch._rhs_derivable``) sees as
        # unbound → the rule is gated off. op-colour: canon==id ⇒ unchanged.
        return f"?w{int(uf.canon(int(w))[0])}"

    def emit(shape, k) -> None:
        sig: ShardSig = (1, shape.n_in, shape.n_out, shape.op_id)
        conjuncts.append(RuleConjunct(
            shard_sig=sig,
            var_names=tuple(nm(int(shape.src[k][i])) for i in range(shape.n_in)),
            out_names=tuple(nm(int(shape.tgt[k][j])) for j in range(shape.n_out)),
            value=int(shape.val[k]),             # the phase analysis value
            # Colour-on-σ: per-leg sign parity to canon-root (see RuleConjunct). The
            # name is the canon root (colour-blind join); the sign carries the colour so
            # the WRITE re-derives a cross-colour leg at σ=1 (an H edge) — else the
            # derived crossed X's fuse with the Z's.
            var_signs=tuple(int(uf.canon(int(shape.src[k][i]))[1])
                            for i in range(shape.n_in)),
            out_signs=tuple(int(uf.canon(int(shape.tgt[k][j]))[1])
                            for j in range(shape.n_out)),
        ))
        for j in range(shape.n_out):
            produced_wires.add(int(shape.tgt[k][j]))

    for shape, k, _w in _walk_producers(store, root_wires, seen):
        emit(shape, k)

    if not include_effects:
        return tuple(conjuncts)                  # RHS read: no effect closure (WRITE-side)

    # Effect closure — fixpoint over grade-1 PROGRAM effects that CONSUME a wire PRODUCED
    # by an LHS cell (an interior wire). Gating on produced (not merely touched) wires is
    # what keeps a rule's OWN RHS effect out of its LHS: ``lower_rule`` shares the wire_env
    # across sides, so an RHS effect (hopf's ``Z(1,0)``) touches a shared BOUNDARY wire —
    # but not one PRODUCED by an LHS cell — so it is correctly excluded.
    program = store.program_cells
    changed = True
    while changed:
        changed = False
        for shape in store.view_cells_at(1):
            if shape.n_out != 0:
                continue                         # only EFFECTS are unreachable above
            for k in range(shape.K):
                key = (id(shape), int(shape.gid[k]))
                if key in seen or int(shape.gid[k]) not in program:
                    continue
                if any(int(shape.src[k][i]) in produced_wires
                       for i in range(shape.n_in)):
                    seen.add(key)
                    emit(shape, k)
                    changed = True
                    # pull in the effect's own producers (shared ``seen`` — no re-emit)
                    for p_shape, p_k, _w in _walk_producers(
                            store, [int(shape.src[k][i]) for i in range(shape.n_in)], seen):
                        emit(p_shape, p_k)
    return tuple(conjuncts)


def _reaches_coarity_gt1(store, root_wires: list[int]) -> bool:
    """True if any grade-1 cell reachable (producer-wise) from ``root_wires`` has
    ``n_out > 1`` — i.e. the rule is genuinely coarity>1 and the tree decode would
    mis-read a multi-output cell. Lazily short-circuits on the first multi-output cell."""
    return any(shape.n_out > 1
               for shape, _k, _w in _walk_producers(store, root_wires, set()))


def _read_rule(store, rule_gid: int) -> tuple[
    tuple[RuleConjunct, ...], tuple[RuleConjunct, ...], int,
    tuple[str, ...], tuple[str, ...],
]:
    """Decode a grade-2 rule cell into ``(lhs_conjuncts, rhs_conjuncts, dim,
    lhs_root_names, rhs_root_names)``.

    The rule cell carries the full OUTPUT FRAME of each side: ``src=lhs_frame``,
    ``tgt=rhs_frame`` (``lower_rule`` stores all frame wires). Coarity-1 (single
    frame wire + no multi-output cell): the term-tree decode (``?root``/``?i``/``?v``
    names). Coarity>1 (multi-output frame or a multi-output interior cell): the
    port-indexed CQ decode (``_read_cq``, uniform ``?w`` names)."""
    rule_loc = _find_cell_by_gid(store, rule_gid)
    if rule_loc is None:
        raise ValueError(f"rule_gid {rule_gid} not in store")
    rule_shape, rule_k = rule_loc
    lhs_root_wires = [int(w) for w in rule_shape.src[rule_k]]
    rhs_root_wires = [int(w) for w in rule_shape.tgt[rule_k]]

    coarity_gt1 = (
        len(lhs_root_wires) > 1 or len(rhs_root_wires) > 1
        or _reaches_coarity_gt1(store, lhs_root_wires + rhs_root_wires)
    )

    if not coarity_gt1:
        # Coarity-1 path — the term-tree decode.
        lhs_conjuncts = _read_term_tree(store, lhs_root_wires[0])
        rhs_conjuncts = _read_term_tree(store, rhs_root_wires[0])
        lhs_root_names = ("?root",)
        # A bare-VARIABLE RHS (idempotence ``x+x⤳x``): no producing cell ⇒ the
        # leaf naming ``?v{wire}`` so the WRITE substitutes the bound LHS wire.
        rhs_root_names = (("?root",) if rhs_conjuncts
                          else (f"?v{rhs_root_wires[0]}",))
    else:
        # Coarity>1 — the port-indexed CQ; root frame = the rule cell's frame. The LHS
        # read closes over effect conjuncts (n_out=0 cups the producer walk can't reach —
        # the semi-join that lets cap/cup yank be a rule); the RHS read does
        # not (the WRITE derives only produced cells — an effect RHS is a scalar, dropped,
        # so hopf's ``Z(1,0);X(0,1)`` scalar tail is unchanged).
        lhs_conjuncts = _read_cq(store, lhs_root_wires, include_effects=True)
        rhs_conjuncts = _read_cq(store, rhs_root_wires)
        # Root-frame names by CANON e-class ROOT — the SAME naming ``_read_cq`` uses — so a
        # colour-on-σ root reached across an H (σ=1) edge equals the producing cell's
        # out_name (else the RHS-binding gate sees the root unbound and gates the rule off).
        # Colour (σ) is not carried by the name; the colour check is the redex
        # σ-diff signature guard (``colour_matches``, _write) applied at firing time.
        # op-colour doctrines: canon==id ⇒ unchanged.
        _root_nm = lambda w: f"?w{int(store.uf.canon(int(w))[0])}"
        lhs_root_names = tuple(_root_nm(w) for w in lhs_root_wires)
        rhs_root_names = tuple(_root_nm(w) for w in rhs_root_wires)

    # An identity-rooted LHS (no producing cell — a unit/identity law like
    # ``id_A ; f == f`` whose LHS root frame wires are boundary leaves) yields empty
    # ``lhs_conjuncts``. It has nothing for the cell-matcher to fire on — it is a
    # silent law (proved by REBUILD congruence / the canonizer, not by firing). Do
    # not raise: return empty conjuncts; every matcher consumer treats an
    # empty-LHS rule as non-firing.
    # Colour-on-σ: the LHS pattern's internal σ-diff signature (the colour fingerprint).
    # Empty for op-colour doctrines (all σ=0) ⇒ the firing-time guard is a no-op.
    lhs_colour_sig = sigma_diff_signature(store, _collect_cells(store, lhs_root_wires))
    return (lhs_conjuncts, rhs_conjuncts, lhs_root_names, rhs_root_names,
            lhs_colour_sig)


def walk_theory_cell(carrier, theory_gid: int) -> TheoryWalk:
    """Decode a grade-3 ``theory_set`` cell into a ``TheoryWalk``.

    Pure read; never mutates the carrier. Per the SEMANTICS §14.1 PROGRAM-role guarantee.
    """
    store = carrier._store
    cell = _find_grade3_cell(store, theory_gid)
    if cell is None:
        raise ValueError(
            f"theory_gid {theory_gid} not found at grade-3 in this carrier"
        )
    theory_shape, k = cell

    # Theory name lives in the (op_sym = ("theory_set", name)) tuple via
    # the symbol table.
    op_sym = carrier._store._symbols.lookup(int(theory_shape.op_id))
    name = op_sym[1] if isinstance(op_sym, tuple) and len(op_sym) > 1 else "theory"

    rule_gids = [int(g) for g in theory_shape.tgt[k] if int(g) >= 0]

    rule_walks: list[RuleWalk] = []
    for rule_gid in rule_gids:
        (lhs_conjuncts, rhs_conjuncts,
         lhs_root_names, rhs_root_names, lhs_colour_sig) = _read_rule(store, rule_gid)
        rule_walks.append(RuleWalk(
            rule_gid=rule_gid,
            # The REAL rule name is homoiconic: the grade-2 rule cell was interned
            # with ``op_sym=("rule", name, equiv)`` (``diagram_carrier.lower_rule``).
            # Recover it so the proof certificate / Lean export names the actual rule
            # (``f_invol``, ``special``, …) instead of a synthetic ``rule@gid``.
            name=_rule_name_from_cell(store, rule_gid),
            lhs_conjuncts=lhs_conjuncts,
            rhs_conjuncts=rhs_conjuncts,
            lhs_root_names=lhs_root_names,
            rhs_root_names=rhs_root_names,
            lhs_colour_sig=lhs_colour_sig,
        ))

    return TheoryWalk(
        theory_gid=theory_gid,
        name=str(name),
        rules=tuple(rule_walks),
    )


__all__ = [
    "ShardSig", "RuleConjunct", "RuleWalk", "TheoryWalk", "walk_theory_cell",
]
