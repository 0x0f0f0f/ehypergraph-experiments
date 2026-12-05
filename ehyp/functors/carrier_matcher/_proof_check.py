"""
``carrier_matcher._proof_check`` — the store-coupled ``check_ruleapp`` for
``verify_proof``.

``core.proof.verify_proof(proof, theory, *, check_ruleapp=)`` exposes the same hook
the references use (the predecessor prototype's ``verify_proof``; egg/egglog re-apply
rewrites). The store-free default trusts an APPLY leaf; this module supplies the STRONG,
independent check: re-instantiate the rule under the recorded substitution μ and confirm
it reaches the step's endpoints — the diagram analogue of the predecessor prototype's
(not published) term ``apply_subst`` replay in its ``proof.py`` ``verify_proof``:
``expected = apply_subst(rule, subst); expected == recorded``.

It is STORE-COUPLED (not store-free): ``_instantiate`` finds-or-creates the rule's
LHS/RHS terms in the SAME carrier the proof was made in (μ's wires are valid there)
and the endpoints are compared by the carrier's union-find. Idempotent — after
saturation every cell already exists, so re-instantiation is read-mostly.
"""
from __future__ import annotations

from ehyp.functors.carrier_matcher._write import (
    _instantiate,
    bind_phase_vars,
    walk_to_pattern,
)


def make_ruleapp_checker(carrier):
    """Build the ``check_ruleapp(step) -> bool`` for ``carrier``'s theory matcher.

    For an APPLY step naming a coarity-1 theory rule with a recorded μ, re-instantiate
    the rule's LHS and RHS under μ and require ``canon(LHS) == src`` and
    ``canon(RHS) == tgt`` (the firing genuinely connects the endpoints). Steps that are
    NOT a theory rule (a canonizer/congruence law), carry no μ (legacy), or are
    coarity>1 (the CQ frame — re-instantiation is the c1 path) are TRUSTED, matching
    the predecessor prototype's treatment of congruence/term-less leaves."""
    kernel = carrier.matcher_cache[carrier._theory_gid]
    kernel._ensure_write_plans(carrier)
    rules = kernel.walk.rules
    name2idx = {rw.name: i for i, rw in enumerate(rules)}
    store, uf = carrier._store, carrier._uf

    def check(step) -> bool:
        idx = name2idx.get(step.label)
        if idx is None or not step.subst:
            return True                      # not a rule firing / no μ — trusted
        wp = kernel._write_plans[idx]
        if wp is None or wp[0] != "c1":
            return True                      # coarity>1 / non-firing law — trusted
        walk = rules[idx]
        binding = {nm: int(w) for nm, w in step.subst}
        # Re-bind any LHS phase VARIABLE off the matched cells (mirrors the firing path,
        # ``TheoryMatcher.run`` → ``bind_phase_vars``) so a value-var rule (colour-change ``H;Z(α);H→X(α)``)
        # re-instantiates with the SAME α — else ``_resolve_value`` cannot evaluate the
        # symbolic phase and the check spuriously fails. ``None`` ⇒ the phase is unreadable
        # post-saturation (a merged e-class): trust the structurally-verified step (the
        # under-check dual of the firing's under-fire).
        root_wires = [int(w) for w in step.src] if step.src else []
        phase_env = bind_phase_vars(store, walk, root_wires, list(binding.values()))
        if phase_env is None:
            return True
        lhs_pat = walk_to_pattern(walk.lhs_conjuncts, store, walk.lhs_root_names[0])
        rhs_pat = wp[3]                       # RHS pattern from the write plan
        try:
            lhs_w = _instantiate(carrier, lhs_pat, binding, phase_env)
            rhs_w = _instantiate(carrier, rhs_pat, binding, phase_env)
        except (KeyError, ValueError, TypeError, IndexError):
            return False
        if step.src and not uf.eq(lhs_w, int(step.src[0])):
            return False
        if step.tgt and not uf.eq(rhs_w, int(step.tgt[0])):
            return False
        return True

    return check


def make_congruence_checker(carrier):
    """Build the ``check_congruence(step) -> bool`` for ``carrier``.

    A CHILDLESS non-reflexive CONGRUENCE is one of two store-coupled cases, both RE-DERIVED
    from the carrier (verify does not trust ``explain``'s claim):

      * **NULLARY congruence** ``f() ≡ f()`` — the two ``cong_cells`` are the SAME op
        with ZERO inputs AND the SAME analysis value (a phased nullary state ``Z(0,1,α)``
        must NOT be deemed congruent to ``Z(0,1,β)``).
      * **COCOMMUTATIVE legs** — ``cong_cells=(g, g)`` name ONE live spider cell whose
        op REORDERS (cocommutative, read from the enrichment — no doctrine name), and the
        step's two endpoint wires are BOTH in that cell's canon'd OUTPUT multiset (two
        interchangeable legs of one spider). Strictly MORE PRIMITIVE than ``boundary_equiv``,
        which produced the leaf — so verify is not the same authority as the verdict.

    Any other childless congruence (arity mismatch, unresolvable/dead cell, legs not on the
    cited cell) is REJECTED (sound under-accept)."""
    store, uf = carrier._store, carrier._uf
    spider_ops: frozenset[int] = frozenset()
    for c in carrier._enrichment.canonizers:
        if c.wire_symmetry.reorders:
            spider_ops = spider_ops | c.ac_op_ids(store)

    def _cell(gid: int):
        # (op_id, n_in, value_id, {canon out roots}, sorted canon in-multiset) for a live
        # grade-1 cell gid, or None.
        for shape in store.view_cells_at(1):
            for k in range(shape.K):
                if int(shape.gid[k]) == gid:
                    outs = {int(uf.canon(int(w))[0]) for w in shape.tgt[k]}
                    ins = tuple(sorted(int(uf.canon(int(w))[0]) for w in shape.src[k]))
                    return (int(shape.op_id), int(shape.n_in), int(shape.val[k]), outs, ins)
        return None

    def check(step) -> bool:
        # (same e-class) the two endpoint wires are ALREADY one e-class — the e-graph
        # IS the equality authority; the proof forest merely lacked a spanning-tree path.
        # A primitive store-coupled check, independent of ``boundary_equiv``.
        if step.src and step.tgt and uf.canon(int(step.src[0]))[0] == uf.canon(int(step.tgt[0]))[0]:
            return True
        cc = getattr(step, "cong_cells", ())
        if len(cc) != 2:
            return False                     # no witnesses recorded — cannot confirm
        a, b = _cell(int(cc[0])), _cell(int(cc[1]))
        if a is None or b is None:
            return False                     # unresolvable/dead — do not trust
        op_a, nin_a, val_a, outs_a, ins_a = a
        op_b, nin_b, val_b, outs_b, ins_b = b
        # Cocommutative legs: both cells cocommutative, the endpoint wires are their
        # output legs, and they are ONE cell (interchangeable legs) OR CONGRUENT (same op +
        # equal canon'd input multiset AND equal phase/value ⇒ equal outputs). Independent of
        # ``boundary_equiv``. The value guard mirrors the nullary branch below: a phased spider's
        # output depends on its phase, so ``Z(ins,α)`` and ``Z(ins,β)`` (α≠β) are NOT congruent.
        if op_a in spider_ops and op_b in spider_ops and step.src and step.tgt:
            ra = int(uf.canon(int(step.src[0]))[0])
            rb = int(uf.canon(int(step.tgt[0]))[0])
            same_cell = int(cc[0]) == int(cc[1])
            congruent = (op_a == op_b and ins_a == ins_b
                         and store.value_of(val_a) == store.value_of(val_b))
            if ra in outs_a and rb in outs_b and (same_cell or congruent):
                return True
        # Vacuous nullary congruence: same op, zero inputs, same value.
        return (op_a == op_b and nin_a == 0 and nin_b == 0
                and store.value_of(val_a) == store.value_of(val_b))

    return check


def verify_hooks_for(carrier) -> dict:
    """The ``{"check_ruleapp":…, "check_congruence":…}`` store-coupled hook bundle for
    ``carrier`` — installed into ``core.proof`` via ``set_verify_backend`` so
    ``Proof.verify()`` auto-supplies independent checkers. ``check_ruleapp``
    needs a cached theory matcher; if none is cached it is omitted (the APPLY leaves stay
    store-trusted) while ``check_congruence`` — which needs only the store — is always
    supplied."""
    hooks: dict = {"check_congruence": make_congruence_checker(carrier)}
    gid = getattr(carrier, "_theory_gid", None)
    if gid is not None and gid in getattr(carrier, "matcher_cache", {}):
        hooks["check_ruleapp"] = make_ruleapp_checker(carrier)
    return hooks


__all__ = ["make_ruleapp_checker", "make_congruence_checker", "verify_hooks_for"]
