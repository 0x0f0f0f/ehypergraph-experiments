"""
``carrier_matcher._write`` — the shared WRITE (find-or-create) of the one matcher.

The interpreted bottom-up e-matcher (``_ematch``) does all the READ (coarity-1 and
coarity>1 conjunctive-query matching). This module holds the shared WRITE — the
find-or-create that derives a rule's RHS term/frame from the leaf bindings the matcher
produces: `_instantiate`/`_find_cell` (coarity-1) and `instantiate_cq`/`_find_cell_multi`
(coarity>1 frame), plus `walk_to_pattern`. One WRITE, shared by the additive
(`_ematch.run`), destructive (`rewrite_once`), and proof-replay paths.

A match binds leaves to actual carrier wires and the RHS is built from those same wires,
so a merge equates two terms present in the store. PROGRAM (rule-pattern) cells and
e-node-deduped DATUM duplicates are excluded from reuse/matching (SEMANTICS §14.1).
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class _Leaf:
    """A pattern leaf: the variable NAME (so LHS and RHS share variables by
    name, not by dom position — comm reorders its dom)."""
    name: str


@dataclass(frozen=True)
class _Node:
    """A pattern interior cell: op symbol + ordered child sub-patterns + the analysis
    VALUE-id (a ZX spider's phase; 0/⊥ for a plain cell) so the derived RHS cell is
    interned with the phase (colour-change ``H;Z(α);H → X(α)`` keeps α).

    ``child_signs`` / ``out_sign`` carry the colour-on-σ per-leg parities: each child
    slot's σ (relative to its join root) and this cell's own output σ. The WRITE derives a
    child leg at the σ-difference across the join (child-producer output parity XOR this
    slot's parity) — a cross-colour leg gets an H (σ=1) UF edge, so a derived spider is
    stored at its true colour. All-0 for op-colour doctrines."""
    op_sym: object
    children: tuple  # tuple[_Node | _Leaf, ...]
    value: int = 0
    child_signs: tuple = ()
    out_sign: int = 0


def _conjugate(uf, wire: int, parity: int) -> int:
    """Return ``wire`` when ``parity`` is 0, else a fresh wire H-JOINED to it (a σ=1 UF
    edge) — the colour-on-σ conjugation the ``diagram_carrier`` lowering applies on every
    X leg, reproduced on the matcher WRITE so a derived cross-colour leg carries its true
    σ instead of collapsing to the σ=0 reference colour."""
    if not (int(parity) & 1):
        return int(wire)
    nw = int(uf.fresh())
    uf.assert_eq(int(wire), nw, sign=1)
    return nw


def walk_to_pattern(rhs_conjuncts, store, rhs_root_name="?root"):
    """Build the RHS ``_Node``/``_Leaf`` instantiation pattern from a ``RuleWalk``'s
    root-first ``rhs_conjuncts`` (the matcher's WRITE template), rooted at
    ``rhs_root_name``.

    The conjuncts carry the op_id (resolved to the op SYMBOL via the store's table — a
    store-independent join key) + the wire-keyed var names (``?v{wire}`` leaf /
    ``?i{wire}`` interior join) that the LHS match binds. The matcher binds the
    LHS leaf wires; ``_instantiate(carrier, this_pattern, {leaf_name: wire})`` then
    DERIVES the RHS term (find-or-create).

    BARE-VARIABLE RHS (idempotence ``x+x→x``, units ``x*1→x``): ``rhs_conjuncts`` is
    empty and ``rhs_root_name`` is the LHS-leaf name ``?v{wire}`` — the pattern is a
    lone ``_Leaf``, so ``_instantiate`` returns the bound wire and the merge equates the
    LHS root with that leaf (no cell created)."""
    by_out = {c.out_name: c for c in rhs_conjuncts}

    def build(name):
        c = by_out.get(name)
        if c is None:
            return _Leaf(name)                       # an LHS-bound leaf variable
        op_sym = store.symbols.lookup(int(c.shard_sig[3]))
        return _Node(op_sym, tuple(build(nm) for nm in c.var_names), value=c.value,
                     child_signs=c.var_signs,        # colour-on-σ per src slot
                     out_sign=(c.out_signs[0] if c.out_signs else 0))

    return build(rhs_root_name)                       # ?root (tree) or ?v{wire} (bare)


def _find_cell(store, op_sym, child_wires, want_value: int = 0) -> int | None:
    """Hashcons lookup: the output wire of an existing DATUM cell with op
    ``op_sym``, ``canon(src) == canon(child_wires)`` AND analysis value ``want_value``
    (so ``Z(¼)`` is not reused for ``Z(½)``), else None. Keeps the WRITE
    idempotent so saturation reaches a fixpoint.

    PROGRAM (rule-pattern) cells are EXCLUDED: a WRITE-derived term must be a DATUM
    so it participates in matching. Reusing a structurally-equal PROGRAM cell (e.g.
    deriving ``e`` when the theory's rule patterns already contain an ``e`` cell)
    would alias the derived term to a cell the matcher skips (SEMANTICS §14.1 PROGRAM/DATUM),
    so a downstream rule (``e*x→x``) could never see the producer and would not fire
    — the group-theory chain (`(i(a)*a)*b == b`) hung on exactly this. E-node-deduped
    DATUM duplicates are excluded too (a live twin remains)."""
    uf = store.uf
    want = [int(uf.canon(int(w))[0]) for w in child_wires]
    # Route through the store's live-cell scan: grade-1, non-PROGRAM, non-dead.
    for shape, k in store.scan(grade=1, exclude=store.program_cells):
        if (shape.n_in != len(want) or shape.n_out == 0
                or int(shape.val[k]) != want_value
                or store.symbols.lookup(shape.op_id) != op_sym):
            continue                         # arity / value / op mismatch
        if [int(uf.canon(int(w))[0]) for w in shape.src[k]] == want:
            return int(shape.tgt[k][0])
    return None


def _resolve_value(store, value_id: int, phase_env: dict | None) -> int:
    """Resolve a pattern cell's analysis VALUE-id for the WRITE. A concrete value passes
    through; a phase variable / expression (a value-var rule) is evaluated
    against ``phase_env`` (the LHS variable bindings) to a concrete ``Phase`` and
    re-interned — so ``X(α)`` derives with the matched Z's phase (colour-change), ``-α``
    (π-copy), ``α + β`` (cap/cup)."""
    from ehyp.rewrite._phasevar import eval_phase, is_phase_var
    v = store.value_of(value_id)
    if not is_phase_var(v):
        return value_id                          # concrete value — fast path, no env
    # A phase VARIABLE/EXPRESSION MUST resolve to a concrete Phase before it is interned
    # onto a DATUM cell — else the symbolic value leaks into the store and a later
    # canonizer fusion (``_sum_values``) cannot add it. ``eval_phase`` raises loudly if a
    # var is unbound (a bind bug), rather than silently poisoning the datum.
    return store.intern_value(eval_phase(v, phase_env or {}))


def _child_out_sign(child) -> int:
    """The producer-output σ of a child sub-pattern: a ``_Node``'s own ``out_sign``; 0
    for a ``_Leaf`` (a bound boundary wire is the σ=0 reference)."""
    return int(child.out_sign) if isinstance(child, _Node) else 0


def _instantiate(carrier, pattern, binding: dict, phase_env: dict | None = None) -> int:
    """Build the term ``pattern`` under ``binding`` (var-name → wire), reusing
    existing cells by hashcons (idempotent WRITE). ``phase_env`` binds any phase
    VARIABLES the rule uses. Returns the root output wire."""
    if isinstance(pattern, _Leaf):
        return int(binding[pattern.name])
    base = [_instantiate(carrier, ch, binding, phase_env) for ch in pattern.children]
    value = _resolve_value(carrier._store, pattern.value, phase_env)
    existing = _find_cell(carrier._store, pattern.op_sym, base, value)
    if existing is not None:
        return existing                          # idempotent — no conjugate wires created
    uf = carrier._uf
    # Colour-on-σ: derive each child leg at the pattern's σ-difference across the join
    # (child-producer output parity XOR this slot's parity) — a cross-colour leg gets an H
    # (σ=1) UF edge. Conjugate ONLY when creating (the hashcons above joins on canon-root,
    # H-invariant, so a re-run reuses the existing cell and allocates no fresh wire).
    signs = pattern.child_signs or (0,) * len(base)
    child_wires = [_conjugate(uf, w, _child_out_sign(ch) ^ int(cs))
                   for w, ch, cs in zip(base, pattern.children, signs)]
    out = int(uf.fresh())
    carrier._store.intern(grade=1, op_sym=pattern.op_sym,
                          src=child_wires, tgt=[out], val=value)
    return out


def _find_cell_multi(store, op_sym, child_wires, n_out: int, want_value: int = 0):
    """Hashcons lookup (coarity>1): the OUTPUT wires of an existing cell with op
    ``op_sym``, ``canon(src) == canon(child_wires)`` AND analysis value ``want_value``,
    else None. Keeps the WRITE idempotent so coarity>1 saturation reaches a fixpoint."""
    uf = store.uf
    want = [int(uf.canon(int(w))[0]) for w in child_wires]
    for shape, k in store.scan(grade=1, exclude=store.program_cells):
        if (shape.n_in != len(want) or shape.n_out != n_out
                or int(shape.val[k]) != want_value
                or store.symbols.lookup(shape.op_id) != op_sym):
            continue
        if [int(uf.canon(int(w))[0]) for w in shape.src[k]] == want:
            return [int(w) for w in shape.tgt[k]]
    return None


def instantiate_cq(carrier, atoms, root_names, binding: dict,
                   phase_env: dict | None = None) -> list[int]:
    """Build the RHS CQ under ``binding`` (name → wire), reusing existing cells by
    hashcons (idempotent WRITE). Returns the RHS root-FRAME wires (one per
    ``root_names``). Multi-output dual of ``_instantiate``. Each atom is
    ``(op_sym, in_names, out_names, value, in_signs, out_signs)`` — the analysis VALUE-id
    is interned onto the derived cell so a phase survives the WRITE (a phase VARIABLE is
    evaluated against ``phase_env``); ``in_signs``/``out_signs`` are the
    colour-on-σ per-leg parities the WRITE reproduces."""
    uf = carrier._uf
    resolved: dict = dict(binding)
    prod_sign: dict = {}                 # producer-output σ per produced name
    by_out = {nm: atom for atom in atoms for nm in atom[2]}
    done: set = set()

    def resolve(nm: str) -> int:
        if nm in resolved:
            return resolved[nm]
        atom = by_out.get(nm)
        if atom is None:
            raise ValueError(f"instantiate_cq: name {nm} neither bound nor produced")
        build(atom)
        return resolved[nm]

    def build(atom) -> None:
        key = id(atom)
        if key in done:
            return
        done.add(key)
        op_sym, in_names, out_names, value, in_signs, out_signs = atom
        value = _resolve_value(carrier._store, value, phase_env)
        base = [resolve(nm) for nm in in_names]
        existing = _find_cell_multi(carrier._store, op_sym, base, len(out_names), value)
        if existing is not None:
            outs = existing                  # idempotent — no conjugate wires created
        else:
            # Colour-on-σ: derive each src leg at the pattern's σ-difference across the
            # join (producer-output parity XOR consumer-input parity) — a cross-colour leg
            # gets an H (σ=1) UF edge, so the derived spider is stored at its true colour
            # and `_same_op_components` will not fuse it with a same-root opposite-colour
            # spider (bialgebra's crossed X's). Conjugate only when
            # creating: the hashcons above joins on canon-root (H-invariant), so a re-run
            # reuses the existing cell and allocates no fresh wire (convergence preserved).
            in_wires = [_conjugate(uf, w, prod_sign.get(nm, 0) ^ int(s))
                        for nm, w, s in zip(in_names, base, in_signs)]
            outs = [int(uf.fresh()) for _ in out_names]
            carrier._store.intern(grade=1, op_sym=op_sym, src=in_wires, tgt=outs, val=value)
        for nm, w, s in zip(out_names, outs, out_signs):
            resolved[nm] = w
            prod_sign[nm] = int(s)

    for atom in atoms:
        build(atom)
    return [resolve(nm) for nm in root_names]


def _producer_cell(store, wire: int):
    """The LIVE grade-1 cell that outputs (canon) ``wire``, or None. Excludes dead
    (e-node-deduped / destructively-deleted) and PROGRAM (rule-pattern) cells — the
    producer-walk a destructive rewrite uses to find the matched redex (``μ*L``)."""
    uf = store.uf
    want = int(uf.canon(int(wire))[0])
    for shape, k in store.scan(grade=1, exclude=store.program_cells):
        for port in range(shape.n_out):
            if int(uf.canon(int(shape.tgt[k][port]))[0]) == want:
                return shape, k
    return None


def redex_cells(store, root_wires, leaf_wires, *, close_effects: bool = False) -> set[int]:
    """The cell gids of a matched LHS image ``μ*L`` — every LIVE cell on a
    producer-path from a ``root_wire`` down to (but not through) a ``leaf_wire``.

    This is the set a destructive rewrite (SEMANTICS §6.3) deletes: ``G ↦ (G ∖ μ*L) ∪ μ*R``.
    The match binds the redex's output roots (``root_wires``) and input leaves
    (``leaf_wires``); the interior is exactly the cells reachable upward from the
    roots before hitting a leaf. Cycle/▢-guarded by the visited-wire set.

    EFFECT CLOSURE (``close_effects``, mirrors ``_walk._read_cq``): a producer walk alone
    misses a matched EFFECT cell (``n_out==0`` — a ZX ``(2,0)`` cup) because it produces
    no wire to reach it by; yet it IS part of the redex ``μ*L`` (to delete destructively,
    and to read its phase for a value-var rule — cap/cup yank's ``β``). Set ONLY for a
    rule whose LHS actually has an effect conjunct, else a producer-walk redex must NOT
    swallow an unrelated datum cup/cap that merely shares a boundary wire (that would
    over-delete in a diagram carrying cups/caps, e.g. the large ZX reduction test)."""
    uf = store.uf

    def canon(w) -> int:
        return int(uf.canon(int(w))[0])

    leaf_roots = {canon(w) for w in leaf_wires}
    seen_wires: set[int] = set()
    produced_wires: set[int] = set()             # canon OUTPUT wires of collected cells
    cells: set[int] = set()
    stack = [int(w) for w in root_wires]

    def add_cell(shape, k) -> None:
        cells.add(int(shape.gid[k]))
        for t in shape.tgt[k]:
            produced_wires.add(canon(t))

    def drain() -> None:
        while stack:
            w = stack.pop()
            cw = canon(w)
            if cw in leaf_roots or cw in seen_wires:
                continue
            seen_wires.add(cw)
            loc = _producer_cell(store, cw)
            if loc is None:
                continue
            shape, k = loc
            add_cell(shape, k)
            for s in shape.src[k]:
                stack.append(int(s))

    drain()
    if not close_effects:
        return cells                             # producer-walk redex (no effect rule)
    changed = True
    while changed:
        changed = False
        for shape, k in store.scan(grade=1, exclude=store.program_cells):
            if shape.n_out != 0:
                continue                         # only EFFECTS are unreachable above
            if int(shape.gid[k]) in cells:
                continue
            if any(canon(shape.src[k][i]) in produced_wires
                   for i in range(shape.n_in)):
                add_cell(shape, k)
                changed = True
                for s in shape.src[k]:           # pull in the effect's own producers
                    stack.append(int(s))
        drain()
    return cells


def rule_has_effect(rule_walk) -> bool:
    """True iff the rule's LHS has an EFFECT conjunct (``n_out==0`` — a cup / bare
    effect). Gates the effect-closure in ``redex_cells`` (and the reader): only such a
    rule's redex may swallow a datum effect cell, so a plain producer-walk rule (the
    bialgebra/hopf rules of the large ZX reduction test) never over-deletes an unrelated
    cup/cap."""
    return any(c.shard_sig[2] == 0 for c in rule_walk.lhs_conjuncts)


def _ecls_value_of_op(store, wire, op_id, zero):
    """The analysis value of a LIVE datum cell of op ``op_id`` that outputs ``canon(wire)``,
    or None. Unlike a producer WALK this searches the whole e-CLASS of the wire, so it
    recovers the RIGHT cell even when the class holds several representatives of different
    ops (a saturated e-graph: ``X(α)`` and its ``H;Z(α);H`` expansion share one class —
    the walk may pick the H branch, this picks the ``X`` the rule's conjunct names)."""
    uf = store.uf
    want = int(uf.canon(int(wire))[0])
    for shape, k in store.scan(grade=1, op_ids=frozenset({int(op_id)}),
                               exclude=store.program_cells):
        if any(int(uf.canon(int(t))[0]) == want for t in shape.tgt[k]):
            return store.value_of(int(shape.val[k])) or zero
    return None


def colour_matches(store, rule_walk, root_wires, leaf_wires) -> bool:
    """Colour-on-σ guard: the redex's internal σ-diff signature must equal the
    LHS pattern's (``rule_walk.lhs_colour_sig``). Under a colourless spider op the
    interpreted match is colour-blind (canon-root join), so this stops a cross-colour rule
    (Hopf) from firing on its monochrome image (which would prove a false law). No-op for
    op-colour doctrines: every leg is σ=0, so both signatures are all-zero of the same
    length. A structurally-correct match has a redex isomorphic to the pattern ⇒
    same-length signature; a colour mismatch differs in a σ-diff entry."""
    from ehyp.functors.carrier_matcher._walk import sigma_diff_signature
    # Compare the COUNT of CROSS-colour (σ=1) internal edges — the H's. Colour lives ONLY in
    # the σ=1 edges; the σ=0 (same-colour) internal-wire COUNT varies with redex vs pattern
    # structure (extra congruent cells), so comparing full tuples over-rejects valid op-colour
    # matches. For op-colour doctrines both counts are 0 ⇒ a true no-op.
    want = sum(rule_walk.lhs_colour_sig)
    redex = redex_cells(store, list(root_wires), list(leaf_wires),
                        close_effects=rule_has_effect(rule_walk))
    locs = [(shape, k) for shape, k in store.scan(grade=1)
            if int(shape.gid[k]) in redex]
    return sum(sigma_diff_signature(store, locs)) == want


def bind_phase_vars(store, rule_walk, root_wires, leaf_wires):
    """Bind each LHS phase VARIABLE to the concrete phase of its matched DATUM cell.

    A value-var rule (colour-change ``H;Z(α);H → X(α)``, cap/cup yank) has an LHS conjunct
    whose analysis value is a ``PhaseVar``; the RHS reads/computes it. For a ROOT conjunct
    (``X(α)`` in ``X(α) → H;Z(α);H``) we read the phase from the e-CLASS of the matched
    root wire by op (robust under saturation); for an INTERIOR conjunct we op-index the
    match image ``μ*L`` (``redex_cells``). Returns ``{var_name -> Phase}``; ``{}`` for a
    plain rule (fast path). Returns ``None`` when a needed variable CANNOT be bound (the
    matched cell's phase is lost — a merged e-class ambiguity): the caller then SKIPS this
    firing (an under-fire — never derive an unresolved symbolic phase).
    TODO: have the matcher return matched values so binding is robust under merged
    e-classes; until then unbindable firings are skipped."""
    from collections import defaultdict

    from ehyp.functors._phase import Phase
    from ehyp.rewrite._phasevar import free_vars, is_phase_var

    var_atoms = [c for c in rule_walk.lhs_conjuncts
                 if is_phase_var(store.value_of(c.value))]
    if not var_atoms:
        return {}
    zero = Phase.from_turns(0)
    root_names = rule_walk.lhs_root_names
    redex = redex_cells(store, list(root_wires), list(leaf_wires),
                        close_effects=rule_has_effect(rule_walk))
    by_op: dict = defaultdict(list)
    for shape, k in store.scan(grade=1):
        if int(shape.gid[k]) in redex:
            by_op[shape.op_id].append(store.value_of(int(shape.val[k])) or zero)
    env: dict = {}
    used: dict = defaultdict(int)
    for c in var_atoms:
        op_id = int(c.shard_sig[3])
        names = free_vars(store.value_of(c.value))
        if not names:
            continue
        val = None
        if c.out_name in root_names:                 # ROOT conjunct — e-class by op
            rw = root_wires[list(root_names).index(c.out_name)]
            val = _ecls_value_of_op(store, rw, op_id, zero)
        if val is None:                              # INTERIOR conjunct — redex op-index
            vals = by_op.get(op_id, [])
            if used[op_id] < len(vals):
                val = vals[used[op_id]]
                used[op_id] += 1
        if val is not None:
            env[names[0]] = val
    needed = {n for c in var_atoms for n in free_vars(store.value_of(c.value))}
    if not needed <= set(env):
        return None                                  # unbindable → caller skips (sound)
    return env


__all__ = [
    "_Leaf", "_Node", "walk_to_pattern", "_find_cell", "_instantiate",
    "_find_cell_multi", "instantiate_cq", "_producer_cell", "redex_cells",
    "bind_phase_vars",
]
