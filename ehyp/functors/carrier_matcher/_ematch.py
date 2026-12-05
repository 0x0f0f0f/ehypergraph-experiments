"""
``carrier_matcher._ematch`` — the interpreted, universal (n,m) bottom-up e-matcher.

Contract:

    compile_matcher(carrier, gid) -> TheoryMatcher   (cached in carrier.matcher_cache)
    TheoryMatcher.run(carrier, mask=None) -> [(a, b), …]   merge proposals

The engine is READ + WRITE:

  * READ  — interpreted **bottom-up conjunctive-query e-matching** (Zucker, *Omelets
    Need Onions*): each rule's LHS is a set of grade-1 pattern *cells* (the
    ``RuleConjunct``s from ``_walk``) with named wire ports; a match assigns each
    conjunct to a real DATUM cell so that ports sharing a NAME agree on their
    enriched-UF **canon root**. We scan the term bank (the SoA shards) to ground the
    variables and join on canon roots.

  * WRITE — the shared find-or-create in ``_write``: derive the rule's
    RHS term/frame from the leaf bindings, hashcons-dedup, and propose the boundary
    merge.

Enrichment-aware and universal in (n, m):

  * the join is on the enriched-UF canon root, so colour rides ``σ`` and phase rides
    the analysis value — the colour guard (``colour_matches``) and phase
    binding (``bind_phase_vars``) are ``_write`` helpers;
  * a conjunct names every input slot and every output port, so coarity>1 (n outputs)
    is matched directly and the frame merge is leg-wise. Leg-wise merging is not sound
    for multi-output generators in non-cartesian doctrines (``docs/SEMANTICS.md``,
    Status and known issues, issue 1).

Firing gate: a CQ match binds each conjunct to an actual DATUM cell and derives the RHS
from those same wires, so a proposed merge equates two terms present in the store. A
rule fires iff it has an LHS to match and its RHS is derivable from the LHS bindings
(see ``_classify_rule``).
"""
from __future__ import annotations

from dataclasses import dataclass

from ehyp.functors.carrier_matcher._walk import (
    RuleWalk, TheoryWalk, walk_theory_cell,
)


# ─── pattern shape helpers (pure, on a RuleWalk) ─────────────────────────────


def _is_coarity_gt1(rw: RuleWalk) -> bool:
    """True iff the rule's LHS produces a multi-wire output frame (a multi-root rule,
    or an interior cell with >1 output port) — fired leg-wise via ``instantiate_cq``
    rather than the single-root ``_instantiate``."""
    return (len(rw.lhs_root_names) > 1
            or any(len(c.out_names) > 1 for c in rw.lhs_conjuncts))


def _lhs_leaf_names(rw: RuleWalk) -> tuple[str, ...]:
    """The LHS BOUNDARY-leaf variable names, in first-occurrence order: a name that
    appears in some conjunct's input slots but is NOT produced by any conjunct's
    output port. These are exactly the wires a match binds and the WRITE substitutes
    into the RHS."""
    produced = {nm for c in rw.lhs_conjuncts for nm in c.out_names}
    seen: list[str] = []
    for c in rw.lhs_conjuncts:
        for nm in c.var_names:
            if nm not in produced and nm not in seen:
                seen.append(nm)
    return tuple(seen)


def _rhs_derivable(rw: RuleWalk, leaf_names: tuple[str, ...]) -> bool:
    """The one real firing gate: every name the RHS NEEDS must be an LHS leaf or be
    produced by an RHS conjunct — otherwise the WRITE has no wire to substitute (it
    would ``KeyError``).

    A bare-variable RHS (idempotence ``x+x→x``, units ``x*1→x``) has no RHS conjuncts;
    its root must itself be an LHS leaf."""
    leaves = set(leaf_names)
    produced = {nm for c in rw.rhs_conjuncts for nm in c.out_names}
    if not rw.rhs_conjuncts:
        return all(nm in leaves for nm in rw.rhs_root_names)
    needed = {nm for c in rw.rhs_conjuncts for nm in c.var_names} | set(rw.rhs_root_names)
    return all(nm in leaves or nm in produced for nm in needed)


def _atoms_of(conjs, store):
    """``(op_symbol, in_names, out_names, value, in_signs, out_signs)`` per conjunct —
    the ``instantiate_cq`` atom form (op SYMBOLS resolved from the SymbolTable, a
    store-independent join key; ``value`` keeps a derived spider's phase; the σ-signs
    reproduce the colour-on-σ H edges on the WRITE side)."""
    return [(store.symbols.lookup(int(c.shard_sig[3])), c.var_names, c.out_names,
             c.value, c.var_signs, c.out_signs)
            for c in conjs]


# ─── READ: interpreted bottom-up conjunctive-query match ─────────────────────


def _is_phase_var(store, value_id: int) -> bool:
    from ehyp.rewrite._phasevar import is_phase_var
    return is_phase_var(store.value_of(value_id))


def _conjunct_rows(store, conj) -> list[tuple[tuple[int, ...], tuple[int, ...]]]:
    """Every DATUM cell that could match ``conj``, as ``(src_roots, tgt_roots)`` canon
    tuples. A candidate is a LIVE (non-PROGRAM, non-dead) grade-1 cell with the
    conjunct's ``(op_id, n_in, n_out)`` and — for a CONCRETE-phase conjunct — the
    conjunct's analysis value (so a ``Z(¼)`` rule never matches a ``Z(½)`` cell). A
    phase-VARIABLE conjunct matches any value (it is bound later by the WRITE)."""
    _g, n_in, n_out, op_id = conj.shard_sig
    want_val = None if _is_phase_var(store, conj.value) else int(conj.value)
    uf = store.uf
    rows: list[tuple[tuple[int, ...], tuple[int, ...]]] = []
    for shape, k in store.scan(grade=1, exclude=store.program_cells):
        if int(shape.op_id) != op_id or shape.n_in != n_in or shape.n_out != n_out:
            continue
        if want_val is not None and int(shape.val[k]) != want_val:
            continue
        src_roots = tuple(int(uf.canon(int(w))[0]) for w in shape.src[k])
        tgt_roots = tuple(int(uf.canon(int(w))[0]) for w in shape.tgt[k])
        rows.append((src_roots, tgt_roots))
    return rows


def _match_lhs(store, rw: RuleWalk) -> list[dict]:
    """All matches of the LHS conjunctive query, each a ``binding`` dict
    ``name -> canon_root_wire`` covering every port name.

    Backtracking join over conjuncts (root-first): assign conjunct ``i`` to one of its
    candidate cells, unifying each of the cell's ports with the binding of its NAME.
    A repeated name (a joined interior wire, or a repeated variable ``f(x,x)``) is
    forced to one canon root by the consistency check, so join edges and equality
    constraints are handled in one uniform step."""
    conjs = rw.lhs_conjuncts
    if not conjs:
        return []                              # identity/empty-LHS law — never fires
    rows_per_conj = [_conjunct_rows(store, c) for c in conjs]
    if any(not rows for rows in rows_per_conj):
        return []                              # some conjunct has no candidate cell
    out: list[dict] = []

    def rec(i: int, binding: dict) -> None:
        if i == len(conjs):
            out.append(binding)
            return
        conj = conjs[i]
        names = conj.var_names + conj.out_names
        for src_roots, tgt_roots in rows_per_conj[i]:
            nb = dict(binding)
            ok = True
            for nm, root in zip(names, src_roots + tgt_roots):
                cur = nb.get(nm)
                if cur is None:
                    nb[nm] = root
                elif cur != root:
                    ok = False
                    break
            if ok:
                rec(i + 1, nb)

    rec(0, {})
    return out


def _dedup(matches: list[dict], rw: RuleWalk, leaf_names: tuple[str, ...]) -> list[dict]:
    """Keep one binding per distinct (root-frame, leaf-frame) boundary — two matches
    that agree on the redex boundary are the SAME rewrite (they differ only in which
    congruent interior cell was chosen), so firing both is redundant."""
    seen: set = set()
    keep: list[dict] = []
    for b in matches:
        key = (tuple(b[nm] for nm in rw.lhs_root_names),
               tuple(b[nm] for nm in leaf_names))
        if key not in seen:
            seen.add(key)
            keep.append(b)
    return keep


# ─── the per-theory matcher object (the matcher_cache value) ─────────────────


@dataclass
class _CompiledRule:
    rule_walk: RuleWalk
    fireable: bool
    coarity_gt1: bool
    leaf_names: tuple[str, ...]
    # ``_proof_check``-compatible write-plan tuple:
    #   ("c1", None, leaf_names, rhs_pattern)                       coarity-1
    #   ("cN", None, leaf_names, n_out, rhs_atoms, rhs_root_names)  coarity>1
    #   None                                                        non-firing
    write_plan: tuple | None


def _classify_rule(rw: RuleWalk, store) -> _CompiledRule:
    """Decide, once, whether ``rw`` fires and precompute its WRITE template."""
    from ehyp.functors.carrier_matcher._write import walk_to_pattern

    leaf = _lhs_leaf_names(rw)
    coarity = _is_coarity_gt1(rw)
    # A coarity-1 LHS with a multi-output interior cell on the RHS has no single-root
    # WRITE (no current rule has this shape).
    rhs_multi_out = not coarity and any(len(c.out_names) > 1 for c in rw.rhs_conjuncts)
    fireable = bool(rw.lhs_conjuncts) and _rhs_derivable(rw, leaf) and not rhs_multi_out
    if not fireable:
        wp = None
    elif coarity:
        wp = ("cN", None, leaf, len(rw.lhs_root_names),
              _atoms_of(rw.rhs_conjuncts, store), tuple(rw.rhs_root_names))
    else:
        wp = ("c1", None, leaf,
              walk_to_pattern(rw.rhs_conjuncts, store, rw.rhs_root_name))
    return _CompiledRule(rw, fireable, coarity, leaf, wp)


class TheoryMatcher:
    """Interpreted per-theory matcher — the value in ``carrier.matcher_cache``.

    Exposes the same small surface the rest of the engine reads: ``run`` (the firing
    entry), ``walk.rules`` (the ordered ``RuleWalk``s — indexed ``walk.rules[i]`` by
    ``_proof_check`` / ``proof_replay``), ``_write_plans`` + ``_ensure_write_plans`` (for
    ``_proof_check``), and ``_variadic_cc_rules`` (the tall colour-change path)."""

    def __init__(self, theory_gid: int, walk: TheoryWalk):
        self.theory_gid = theory_gid
        self.walk = walk
        self._compiled: tuple[_CompiledRule, ...] | None = None
        self._write_plans: tuple | None = None
        self._variadic_cc_cache = None

    @property
    def n_rules(self) -> int:
        return len(self.walk.rules)

    # -- write-plan classification (lazy: needs the store's SymbolTable) --------

    def _ensure_write_plans(self, carrier) -> tuple:
        if self._write_plans is None:
            store = carrier._store
            self._compiled = tuple(_classify_rule(rw, store) for rw in self.walk.rules)
            self._write_plans = tuple(cr.write_plan for cr in self._compiled)
        return self._write_plans

    # -- the firing entry ------------------------------------------------------

    def run(self, carrier, mask: int | None = None) -> list[tuple[int, int]]:
        """READ every fireable rule's LHS against the round-start store, then WRITE +
        MERGE each match incrementally. Returns the newly-applied merges ``[(a,b),…]``
        (the caller records a proof step per pair and REBUILDs)."""
        from ehyp.functors.carrier_matcher._write import (
            _instantiate, bind_phase_vars, colour_matches, instantiate_cq,
        )
        from ehyp.functors.carrier_matcher._variadic import (
            fire_variadic_colour_change,
        )
        from ehyp.core._convex import is_convex, needs_convex_for_rule

        self._ensure_write_plans(carrier)
        store, uf = carrier._store, carrier._uf
        forest = getattr(store, "_proof_forest", None)
        # Axis 2 (topological): the convex/path-induced filter runs per RULE — at RED/OUT
        # (drop-monogamy) for any rule, and at AMBER only for a rule whose LHS is NOT
        # strongly connected (Bonchi II Def. 37); a left-connected rule's matches are all
        # convex (Bonchi II Thm 38). At RED the filter is conservative. Precomputed once.
        convex_check_crs = {
            id(cr)
            for cr in self._compiled
            if cr.fireable and needs_convex_for_rule(carrier._enrichment, cr.rule_walk)
        }
        n = len(self._compiled)
        if mask is None:
            mask = (1 << n) - 1

        # READ: snapshot all matches against the round-start store (the READ/WRITE
        # split — WRITE below may merge, but the match set is fixed for this round).
        matches: list[tuple[_CompiledRule, dict]] = []
        for idx, cr in enumerate(self._compiled):
            if not ((mask >> idx) & 1) or not cr.fireable:
                continue
            for binding in _dedup(_match_lhs(store, cr.rule_walk),
                                  cr.rule_walk, cr.leaf_names):
                matches.append((cr, binding))

        # WRITE + incremental MERGE.
        proposals: list[tuple[int, int]] = []
        for cr, binding in matches:
            rw = cr.rule_walk
            root_wires = [int(binding[nm]) for nm in rw.lhs_root_names]
            leaf_wires = [int(binding[nm]) for nm in cr.leaf_names]
            # Colour guard: the redex's σ-diff signature must equal the pattern's
            # (a colourless-op join is colour-blind, so this stops a cross-colour rule
            # from firing on its monochrome image). No-op for op-colour doctrines.
            if not colour_matches(store, rw, root_wires, leaf_wires):
                continue
            # Axis 2: reject a NON-CONVEX (non-path-induced) redex — firing across a
            # feedback path that isn't part of the pattern is topologically unsound.
            # W = the matched redex's output cells (trivially convex when singleton).
            if id(cr) in convex_check_crs:
                canon_roots = {int(uf.canon(int(w))[0]) for w in root_wires}
                W = {
                    int(shape.gid[k])
                    for shape, k in store.scan(grade=1)
                    if any(int(uf.canon(int(t))[0]) in canon_roots
                           for t in shape.tgt[k])
                }
                if not is_convex(W, store):
                    continue
            # value-var rule (colour-change H;Z(α);H→X(α)): bind α off the matched cells.
            phase_env = bind_phase_vars(store, rw, root_wires, leaf_wires)
            if phase_env is None:
                continue                       # unbindable phase → skip (sound under-fire)
            write_binding = {nm: int(binding[nm]) for nm in cr.leaf_names}
            if not cr.coarity_gt1:
                rhs_pattern = cr.write_plan[3]
                rhs_root = _instantiate(carrier, rhs_pattern, write_binding, phase_env)
                pairs = [(root_wires[0], rhs_root)]
            else:
                _, _, _, _n_out, rhs_atoms, rhs_roots = cr.write_plan
                rhs_frame = instantiate_cq(carrier, rhs_atoms, rhs_roots,
                                           write_binding, phase_env)
                pairs = list(zip(root_wires, rhs_frame))   # leg-wise frame merge
            subst = tuple((nm, write_binding[nm]) for nm in cr.leaf_names)
            for a, b in pairs:
                if not uf.eq(a, b):
                    # A rule firing merges LHS≡RHS at the SAME enrichment relation
                    # (σ,v)=(0,0): the colour/phase σ lives in the canon'd endpoints,
                    # not the rewrite edge. Thread it explicitly so the relation the
                    # proof records is the one the merge asserted (no silent drop).
                    uf.assert_eq(int(a), int(b))
                    if forest is not None:
                        forest.record_apply(int(a), int(b), sign=0, val=0,
                                            label=rw.name, subst=subst)
                    proposals.append((int(a), int(b)))

        # VARIADIC colour-change (``Kⁿ;S(α);Kᵐ → S'(α)`` at every arity) — the tall
        # incidence-view path. ``conj_op`` = the colour-swap generator the rule names.
        for from_op, to_sym, conj_op in self._variadic_cc_rules(carrier):
            for _spider_gid, _x_out in fire_variadic_colour_change(
                    carrier, from_op, to_sym, conj_op):
                pass
        return proposals

    # -- destructive single rewrite (the add=OFF / proof-replay lens) ----------

    def rewrite_once(self, carrier, rule_idx: int, *, prefer_root: int | None = None):
        """[SEMANTICS §6.3, destructive DPO] Apply ONE match of rule ``rule_idx`` IN PLACE:
        ``G ↦ (G ∖ μ*L) ∪ μ*R`` — delete the matched LHS image, derive the RHS, rewire
        the boundary. Returns ``(rule_idx, root_l, rhs_root)`` or ``None`` if no match.

        Same WRITE as the additive :meth:`run`; the only extra is selecting ONE match
        (preferring ``prefer_root`` so a proof replay re-applies at the recorded redex)
        and marking its redex cells dead (``dead_cells`` is invisible to every scan)."""
        from ehyp.functors.carrier_matcher._write import (
            _instantiate, bind_phase_vars, colour_matches, instantiate_cq,
            redex_cells, rule_has_effect,
        )
        self._ensure_write_plans(carrier)
        cr = self._compiled[rule_idx]
        if not cr.fireable:
            return None
        store, uf = carrier._store, carrier._uf
        rw = cr.rule_walk

        # READ + colour filter (the same guard the additive run applies).
        matches = []
        for binding in _dedup(_match_lhs(store, rw), rw, cr.leaf_names):
            root_wires = [int(binding[nm]) for nm in rw.lhs_root_names]
            leaf_wires = [int(binding[nm]) for nm in cr.leaf_names]
            if colour_matches(store, rw, root_wires, leaf_wires):
                matches.append((root_wires, leaf_wires, binding))
        if not matches:
            return None
        if prefer_root is not None:
            pr = int(uf.canon(int(prefer_root))[0])
            matches.sort(key=lambda m: int(uf.canon(m[0][0])[0]) != pr)

        root_wires, leaf_wires, binding = matches[0]
        phase_env = bind_phase_vars(store, rw, root_wires, leaf_wires)
        if phase_env is None:
            return None                            # unbindable phase → no rewrite (sound)
        write_binding = {nm: int(binding[nm]) for nm in cr.leaf_names}
        store.dead_cells |= redex_cells(store, root_wires, leaf_wires,      # (G ∖ μ*L)
                                        close_effects=rule_has_effect(rw))
        if not cr.coarity_gt1:
            rhs_root = _instantiate(carrier, cr.write_plan[3], write_binding, phase_env)
            if not uf.eq(root_wires[0], rhs_root):
                uf.assert_eq(root_wires[0], rhs_root)
            return (rule_idx, int(root_wires[0]), int(rhs_root))
        _, _, _, _n_out, rhs_atoms, rhs_roots = cr.write_plan
        rhs_frame = instantiate_cq(carrier, rhs_atoms, rhs_roots, write_binding, phase_env)
        for lw, rw2 in zip(root_wires, rhs_frame):
            if not uf.eq(int(lw), int(rw2)):
                uf.assert_eq(int(lw), int(rw2))
        return (rule_idx, int(root_wires[0]), int(rhs_frame[0]))

    # -- variadic colour-change detection --------------------------------------

    def _variadic_cc_rules(self, carrier):
        """The theory's variadic colour-change rules as ``(from_op, to_sym, conj_op)``
        triples — ``conj_op`` the colour-swap generator read from the rule (no literal
        ``"H"``). ``spider_ops`` come from the enrichment's reordering canonizers, so the
        engine spells no doctrine symbol."""
        if self._variadic_cc_cache is not None:
            return self._variadic_cc_cache
        from ehyp.functors.carrier_matcher._variadic import detect_variadic_cc
        spider_ops: frozenset = frozenset()
        for cz in carrier._enrichment.canonizers:
            if getattr(getattr(cz, "wire_symmetry", None), "reorders", False):
                spider_ops |= cz.ac_op_ids(carrier._store)
        out = []
        for rw in self.walk.rules:
            hit = detect_variadic_cc(rw, carrier._store, spider_ops)
            if hit is not None:
                out.append(hit)
        self._variadic_cc_cache = out
        return out


def build_matcher(carrier, theory_gid: int) -> TheoryMatcher:
    """Walk the grade-3 theory cell into a ``TheoryMatcher`` (the interpreted kernel).
    Pure read; the classification of each rule is deferred to first ``run`` (it needs
    the store's SymbolTable)."""
    walk = walk_theory_cell(carrier, theory_gid)
    return TheoryMatcher(theory_gid, walk)


__all__ = ["TheoryMatcher", "build_matcher"]
