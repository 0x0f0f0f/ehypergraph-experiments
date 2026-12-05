"""``saturate_with_theory`` end-to-end.

The single-API saturation loop.
"""
from __future__ import annotations

import pytest

from ehyp.core import Carrier, MONOIDAL
from ehyp.functors import lower, lower_theory
from ehyp.functors.carrier_matcher import (
    compile_matcher,
    saturate_with_theory,
)
from ehyp.rewrite import equation, theory, vars
from ehyp.rewrite._trace import to_diagram


def _scenario():
    """``comm`` theory + a+b / b+a interned. Pre-saturate, out_ab !≡ out_ba."""
    c = Carrier(enrichment=MONOIDAL)
    x, y = vars("x y")
    t = theory(equation(x + y, y + x, name="comm"))
    theory_gid = lower_theory(c, t)
    a, b = vars("a b")
    env: dict = {}
    out_ab = int(lower(c, to_diagram(a + b), wire_env=env)[0])
    out_ba = int(lower(c, to_diagram(b + a), wire_env=env)[0])
    return c, theory_gid, out_ab, out_ba


# ─── core driver behaviour ─────────────────────────────────────────────────


def test_saturate_with_theory_reaches_fp_for_comm():
    c, theory_gid, out_ab, out_ba = _scenario()
    assert c._uf.eq(out_ab, out_ba) is False
    stats = saturate_with_theory(c, theory_gid)
    assert stats["reached_fp"] is True
    assert c._uf.eq(out_ab, out_ba) is True


def test_saturate_with_theory_immutable_isolates_changes():
    c, theory_gid, out_ab, out_ba = _scenario()
    stats = saturate_with_theory(c, theory_gid, immutable=True)
    assert "carrier" in stats
    new_c = stats["carrier"]
    assert new_c is not c
    # Original unchanged.
    assert c._uf.eq(out_ab, out_ba) is False
    # Copy saturated.
    assert new_c._uf.eq(out_ab, out_ba) is True


def test_lazy_safety_net_compiles_on_first_call():
    """``saturate_with_theory`` must build and cache the matcher on first call if
    ``compile_matcher`` was not invoked explicitly."""
    c, theory_gid, _, _ = _scenario()
    assert theory_gid not in c.matcher_cache._cache
    saturate_with_theory(c, theory_gid)
    assert theory_gid in c.matcher_cache._cache


# ─── compile_matcher idempotence (SEMANTICS §14.1 PROGRAM invariant) ──────


def test_compile_matcher_idempotent():
    c, theory_gid, _, _ = _scenario()
    k1 = compile_matcher(c, theory_gid)
    k2 = compile_matcher(c, theory_gid)
    assert k1 is k2   # cached


# ─── mask selects subset of rules ──────────────────────────────────────────


def test_mask_zero_disables_all_rules():
    c, theory_gid, out_ab, out_ba = _scenario()
    stats = saturate_with_theory(c, theory_gid, mask=0)
    assert stats["merges"] == 0
    assert c._uf.eq(out_ab, out_ba) is False


def test_mask_one_enables_first_rule():
    c, theory_gid, out_ab, out_ba = _scenario()
    saturate_with_theory(c, theory_gid, mask=0b1)
    # Single-rule theory: bit 0 fires comm.
    assert c._uf.eq(out_ab, out_ba) is True


# ─── congruence propagation through REBUILD ────────────────────────────────


def test_carrier_saturate_fires_compiled_matcher():
    """``Carrier.saturate`` proves the coarity-1 firing law ``comm`` through the
    theory's ``TheoryMatcher`` — via ``core._read.read`` →
    ``matcher_cache[gid].run`` — not by congruence-only closure. ``compile_matcher``
    arms the carrier (sets ``_theory_gid``); ``saturate`` then fires every round."""
    c, theory_gid, out_ab, out_ba = _scenario()
    compile_matcher(c, theory_gid)            # arms _theory_gid + fills cache
    assert c._theory_gid == theory_gid
    assert c._uf.eq(out_ab, out_ba) is False
    rounds, matches, reached_fp = c.saturate(fuel=16)
    assert reached_fp is True
    assert matches >= 1                        # the matcher fired
    assert c._uf.eq(out_ab, out_ba) is True


def test_unwired_matcher_is_a_blocker_not_a_fixpoint():
    """A carrier armed with a theory_gid whose matcher was never built must
    RAISE ``NotImplementedError`` (matcher-unwired) from ``saturate`` — an
    unwired matcher is a BLOCKER to report, never silently a fixpoint."""
    c, theory_gid, _, _ = _scenario()
    c._theory_gid = theory_gid                 # armed but matcher not built
    assert theory_gid not in c.matcher_cache._cache
    with pytest.raises(NotImplementedError):
        c.saturate(fuel=16)


# ─── matcher coverage: two theory-construction paths ───────────────────────
# A coarity-1 goal proves iff the one interpreted matcher
# (``saturate_with_theory`` → ``TheoryMatcher.run``) makes the two sides
# congruent. There is no separate "oracle" implementation — both helpers below
# run the same prover; ``_oracle_proves`` just builds the theory from raw
# equation diagrams. A goal-directed short-circuit (``until``) lets a divergent
# (assoc/AC) theory still prove.


def _proves(t, lhs, rhs) -> bool:
    """Does the interpreted matcher prove ``lhs == rhs`` under theory ``t``?"""
    c = Carrier(enrichment=MONOIDAL)
    gid = lower_theory(c, t)
    env: dict = {}
    L = int(lower(c, to_diagram(lhs), wire_env=env)[0])
    R = int(lower(c, to_diagram(rhs), wire_env=env)[0])
    saturate_with_theory(c, gid, until=lambda: c._uf.eq(L, R))
    return c._uf.eq(L, R)


def _oracle_proves(t_eqs, lhs, rhs) -> bool:
    """Build a theory from raw equation diagram-pairs and run the same prover."""
    from ehyp.rewrite import equation, theory as _theory
    t = _theory(*[equation(le, re) for le, re in t_eqs])
    return _proves(t, lhs, rhs)


def _compiled_proves(t, lhs, rhs) -> bool:
    """Run the per-theory matcher on the goal (the one matcher)."""
    return _proves(t, lhs, rhs)


def test_comm_is_proved():
    """``comm`` proves through the one matcher — whether the theory is built from a
    ``theory(...)`` value or from raw equation diagram-pairs (``_oracle_proves``,
    the same prover)."""
    x, y, a, b = vars("x y a b")
    t = theory(equation(x + y, y + x, name="comm"))
    eqs = [(to_diagram(x + y), to_diagram(y + x))]
    assert _oracle_proves(eqs, a + b, b + a) is True
    assert _compiled_proves(t, a + b, b + a) is True


def test_compiled_sound_across_ops_and_multirule():
    """SOUNDNESS BATTERY (broadened): the matcher behaves correctly across
    operators, multi-rule theories, and cross-op isolation — it must fire a
    rule on its OWN op only, never another op's cells. Sweeps that surfaced the
    permutation over-firing bug; kept as regression coverage."""
    x, y, a, b, cc, dd = vars("x y a b cc dd")
    comm_plus = theory(equation(x + y, y + x, name="cp"))
    comm_mul = theory(equation(x * y, y * x, name="cm"))
    both = theory(equation(x + y, y + x, name="cp"), equation(x * y, y * x, name="cm"))
    assert _compiled_proves(comm_plus, a + b, b + a) is True
    assert _compiled_proves(comm_mul, a * b, b * a) is True
    # comm-on-+ must NOT prove comm-on-* (fires its own op only).
    assert _compiled_proves(comm_plus, a * b, b * a) is False
    # multi-rule theory fires BOTH.
    assert _compiled_proves(both, a + b, b + a) is True
    assert _compiled_proves(both, a * b, b * a) is True


def test_compiled_proves_bare_variable_rhs_idempotence():
    """Bare-variable RHS proves: idempotence `x+x⤳x`
    has an RHS that is a lone LHS-bound leaf (no producing cell). The matcher matches
    `+(a,a)` (the repeated-var equality check fires it on the diagonal only) and
    emits the leaf binding; the WRITE's `walk_to_pattern` returns `_Leaf(?v{x})`, so
    `_instantiate` resolves it to the bound wire and the merge equates `a+a` with
    `a` — no cell created. `RuleWalk.rhs_root_name` carries the bare-var root name.
    Sound: the off-diagonal `a+b` does NOT fire (on either construction path)."""
    x, a, b = vars("x a b")
    t = theory(equation(x + x, x, name="idem"))
    eqs = [(to_diagram(x + x), to_diagram(x))]

    def compiled(le, re):
        c = Carrier(enrichment=MONOIDAL)
        gid = lower_theory(c, t)
        env: dict = {}
        L = int(lower(c, to_diagram(le), wire_env=env)[0])
        R = int(lower(c, to_diagram(re), wire_env=env)[0])
        stats = saturate_with_theory(c, gid)        # must not raise
        assert stats["reached_fp"] is True
        return c._uf.eq(L, R)

    assert _oracle_proves(eqs, a + a, a) is True
    assert compiled(a + a, a) is True               # bare-var RHS proves
    # off-diagonal a+b must NOT fire (the equality check rejects it) — sound.
    assert _oracle_proves(eqs, a + b, a) is False
    assert compiled(a + b, a) is False


def test_compiled_does_not_overfire_negative_controls():
    """SOUNDNESS BATTERY: on non-theorems the matcher must NOT prove. Guards
    against over-firing (an earlier matcher keyed on shape once fired comm for ANY
    binary rule; the matcher now matches each rule's own pattern)."""
    x, y, z, a, b, cc, dd = vars("x y z a b cc dd")
    comm = theory(equation(x + y, y + x, name="comm"))
    assoc = theory(equation((x + y) + z, x + (y + z), name="assoc"))
    comm_e = [(to_diagram(x + y), to_diagram(y + x))]
    assoc_e = [(to_diagram((x + y) + z), to_diagram(x + (y + z)))]
    # comm does NOT identify distinct atoms.
    assert _oracle_proves(comm_e, a + b, cc + dd) is False
    assert _compiled_proves(comm, a + b, cc + dd) is False
    # THE BUG GUARD: the assoc theory must NOT prove commutativity (assoc ⊬ comm).
    assert _oracle_proves(assoc_e, a + b, b + a) is False
    assert _compiled_proves(assoc, a + b, b + a) is False
    # assoc does not prove a non-instance reorder.
    assert _oracle_proves(assoc_e, (a + b) + cc, a + (cc + b)) is False
    assert _compiled_proves(assoc, (a + b) + cc, a + (cc + b)) is False


def test_compiled_handles_repeated_var_rules_via_equality_guard():
    """Repeated-var rules prove via the equality guard:
    a same-op diagonal rule `(x+x)+y ⤳ y+(x+x)` fires on the diagonal `(a+a)+b`
    (x:=a, y:=b) and does NOT fire on a distinct inner `(a+c)+b` (a≠c), because
    the matcher checks `canon(slot_a)==canon(slot_b)` for the repeated var. Sound
    on both construction paths."""
    x, y, a, b, c = vars("x y a b c")
    t = theory(equation((x + x) + y, y + (x + x), name="dup"))
    eqs = [(to_diagram((x + x) + y), to_diagram(y + (x + x)))]
    # diagonal x:=a, y:=b → fires on both paths.
    assert _oracle_proves(eqs, (a + a) + b, b + (a + a)) is True
    assert _compiled_proves(t, (a + a) + b, b + (a + a)) is True
    # distinct inner a≠c → the equality guard rejects it on both paths.
    assert _oracle_proves(eqs, (a + c) + b, b + (a + c)) is False
    assert _compiled_proves(t, (a + c) + b, b + (a + c)) is False


def test_compiled_multi_rule_theory_and_mask():
    """ONE `TheoryMatcher` per theory with N rules + int64 mask rule selection:
    a theory with BOTH `comm` and `assoc` proves both, and `mask` fires a
    subset — bit 0 only fires comm, leaving assoc unproven."""
    x, y, z, a, b, cc = vars("x y z a b cc")
    t = theory(equation(x + y, y + x, name="comm"),
               equation((x + y) + z, x + (y + z), name="assoc"))

    def _prove_both(mask):
        c = Carrier(enrichment=MONOIDAL)
        gid = lower_theory(c, t)
        env: dict = {}
        ab = int(lower(c, to_diagram(a + b), wire_env=env)[0])
        ba = int(lower(c, to_diagram(b + a), wire_env=env)[0])
        lhs = int(lower(c, to_diagram((a + b) + cc), wire_env=env)[0])
        rhs = int(lower(c, to_diagram(a + (b + cc)), wire_env=env)[0])
        saturate_with_theory(c, gid, mask=mask)
        return c._uf.eq(ab, ba), c._uf.eq(lhs, rhs)

    assert _prove_both(None) == (True, True)     # all rules: both prove
    assert _prove_both(0b01) == (True, False)    # bit 0 only: comm, not assoc
    assert _prove_both(0b10) == (False, True)    # bit 1 only: assoc, not comm
    assert _prove_both(0) == (False, False)      # no rules


def test_compiled_gates_cross_op_rules():
    """SOUNDNESS: a CROSS-OP rule (`x*y ⤳ x+y`, mixing `*` and `+`) must not
    over-fire on an unrelated pair `a*b vs c+d` (False on both paths)."""
    x, y, a, b, cc, dd = vars("x y a b cc dd")
    t = theory(equation(x * y, x + y, name="xop"))
    eqs = [(to_diagram(x * y), to_diagram(x + y))]
    assert _oracle_proves(eqs, a * b, cc + dd) is False
    assert _compiled_proves(t, a * b, cc + dd) is False


def test_general_join_corpus_is_proved():
    """The matcher proves the `test_general_join` reference corpus —
    INCLUDING the term-derivation cases that fabricate intermediate terms (the
    depth-2 assoc rule reassociating a 4-atom sum), via the driver's WRITE
    (`_write._instantiate`). One matcher, coarity-1 single-op rules.

    Notable: full-AC `(a+b)+c == c+(b+a)` proves with [comm, assoc] — the
    outer/inner comm find+merge + congruence reach AC-equivalence; the deep reassoc
    proves by DERIVING the missing `(a+b)+(c+d)`-style intermediates."""
    x, y, z, a, b, cc, dd = vars("x y z a b cc dd")
    comm = (to_diagram(x + y), to_diagram(y + x))
    assoc = (to_diagram((x + y) + z), to_diagram(x + (y + z)))
    both_t = theory(equation(x + y, y + x, name="c"),
                    equation((x + y) + z, x + (y + z), name="a"))
    both_e = [comm, assoc]

    def compiled_t(t, le, re):
        c = Carrier(enrichment=MONOIDAL)
        gid = lower_theory(c, t)
        env: dict = {}
        L = int(lower(c, to_diagram(le), wire_env=env)[0])
        R = int(lower(c, to_diagram(re), wire_env=env)[0])
        saturate_with_theory(c, gid)
        return c._uf.eq(L, R)

    def compiled(le, re):
        return compiled_t(both_t, le, re)

    # COVERED (proved == True), both theory-construction paths:
    assert compiled(a + b, b + a) is True                    # comm
    assert compiled((a + b) + cc, a + (b + cc)) is True      # assoc (both present)
    assert compiled((a + b) + cc, cc + (b + a)) is True      # full-AC via comm
    assert _oracle_proves(both_e, (a + b) + cc, cc + (b + a)) is True
    # NEGATIVE (proved == False):
    assert compiled((a + b) + cc, a + (b + dd)) is False     # unrelated
    assert _oracle_proves(both_e, (a + b) + cc, a + (b + dd)) is False
    # TERM-DERIVATION (proved == True): the deep reassoc fabricates the missing
    # intermediates via the WRITE.
    assoc_e = [assoc]
    assoc_t = theory(equation((x + y) + z, x + (y + z), name="a"))
    deep_l, deep_r = ((a + b) + cc) + dd, a + (b + (cc + dd))
    assert _oracle_proves(assoc_e, deep_l, deep_r) is True   # from raw eq-pairs
    assert compiled_t(assoc_t, deep_l, deep_r) is True       # from a theory value


def test_compiled_term_derivation_matches_oracle_deep():
    """TERM-DERIVATION at depth, on both construction paths: the WRITE fabricates
    the chain of intermediate sums needed to reassociate a 5-atom term, and an AC
    theory (comm+assoc) derives a fully-permuted+reassoc'd goal. The matched
    negatives (a transposed leaf) stay UNPROVEN on both paths. This gates that the
    matcher neither under-fires (it derives) nor over-fires (sound)."""
    x, y, z = vars("x y z")
    a, b, cc, dd, ee = vars("a b cc dd ee")
    assoc = theory(equation((x + y) + z, x + (y + z), name="a"))
    assoc_e = [(to_diagram((x + y) + z), to_diagram(x + (y + z)))]
    both = theory(equation(x + y, y + x, name="c"),
                  equation((x + y) + z, x + (y + z), name="a"))
    both_e = [(to_diagram(x + y), to_diagram(y + x)),
              (to_diagram((x + y) + z), to_diagram(x + (y + z)))]

    def compiled(t, le, re):
        c = Carrier(enrichment=MONOIDAL)
        gid = lower_theory(c, t)
        env: dict = {}
        L = int(lower(c, to_diagram(le), wire_env=env)[0])
        R = int(lower(c, to_diagram(re), wire_env=env)[0])
        saturate_with_theory(c, gid)
        return c._uf.eq(L, R)

    # depth-5 reassociation — many derived intermediates.
    d5l, d5r = (((a + b) + cc) + dd) + ee, a + (b + (cc + (dd + ee)))
    assert _oracle_proves(assoc_e, d5l, d5r) is True
    assert compiled(assoc, d5l, d5r) is True
    # negative: one transposed leaf must NOT prove on either path.
    d5bad = a + (b + (cc + (ee + dd)))
    assert _oracle_proves(assoc_e, d5l, d5bad) is False
    assert compiled(assoc, d5l, d5bad) is False
    # AC theory: permute + reassociate a 4-atom term (derivation + comm).
    acl, acr = ((a + b) + cc) + dd, dd + (cc + (b + a))
    assert _oracle_proves(both_e, acl, acr) is True
    assert compiled(both, acl, acr) is True
    assert _oracle_proves(both_e, acl, ((a + b) + cc) + ee) is False
    assert compiled(both, acl, ((a + b) + cc) + ee) is False


def test_compiled_derives_rhs_via_write_when_rhs_absent():
    """TERM-DERIVATION WRITE: when ONLY the LHS is interned, the matcher DERIVES
    the RHS — it e-matches the LHS and emits the leaf bindings, then the driver's
    WRITE (`_instantiate`, an idempotent find-or-create) fabricates the absent RHS
    cell `a+(b+cc)` and merges it with the matched root. So the input `(a+b)+cc`
    becomes equiv to its derived reassociation.

    Idempotent: re-deriving the same term finds the existing cell, so saturation
    reaches a fixpoint (no unbounded cell growth)."""
    x, y, z, a, b, cc = vars("x y z a b cc")
    t = theory(equation((x + y) + z, x + (y + z), name="assoc"))
    c = Carrier(enrichment=MONOIDAL)
    gid = lower_theory(c, t)
    env: dict = {}
    lhs_root = int(lower(c, to_diagram((a + b) + cc), wire_env=env)[0])   # ONLY the LHS
    before = c.stats().n_cells_by_grade.get(1, 0)
    stats = saturate_with_theory(c, gid)
    after = c.stats().n_cells_by_grade.get(1, 0)
    assert stats["reached_fp"] is True       # idempotent WRITE ⇒ fixpoint
    assert after > before                    # the RHS subterms were DERIVED (WRITE)
    # The derived reassociation a+(b+cc) is now present AND equiv to the LHS root.
    # Re-intern the RHS probe (same env) + one REBUILD so congruence connects the
    # probe cell to the derived one (intern dedups at REBUILD, not at intern time).
    from ehyp.core._rebuild import rebuild
    rhs_root = int(lower(c, to_diagram(a + (b + cc)), wire_env=env)[0])
    rebuild(c._store)
    assert c._uf.eq(lhs_root, rhs_root) is True


def test_compiled_handles_arbitrary_arity():
    """Arbitrary arity — the matcher's finds are k-ary. A UNARY rule
    `f(f(x))⤳f(x)` (n_in=1) and a TERNARY `g(x,y,z)⤳g(z,y,x)` (n_in=3) prove,
    with the ternary negative control (a non-matching permutation) rejected.
    comm (n_in=2) is unaffected."""
    from ehyp.rewrite import rulestr

    def D(e):
        return rulestr(e, e).lhs                 # the diagram of expression e

    def compiled(rule_str_pair, lhs_e, rhs_e):
        c = Carrier(enrichment=MONOIDAL)
        gid = lower_theory(c, theory(rulestr(*rule_str_pair)))
        env: dict = {}
        L = int(lower(c, D(lhs_e), wire_env=env)[0])
        R = int(lower(c, D(rhs_e), wire_env=env)[0])
        saturate_with_theory(c, gid, until=lambda: c._uf.eq(L, R))
        return c._uf.eq(L, R)

    unary = ("f(f(x))", "f(x)")
    assert compiled(unary, "f(f(a))", "f(a)") is True
    ternary = ("g(x,y,z)", "g(z,y,x)")
    assert compiled(ternary, "g(a,b,c)", "g(c,b,a)") is True
    assert compiled(ternary, "g(a,b,c)", "g(c,a,b)") is False   # wrong perm — sound


def test_compiled_matches_oracle_on_assoc3():
    """DEPTH-3: the matcher proves the deep reassociation
    `((x+y)+z)+w == x+(y+(z+w))` (4-atom LHS, 2 producer-finds). Sound: a WRONG
    reassociation must NOT prove."""
    x, y, z, w, a, b, cc, dd = vars("x y z w a b cc dd")
    t = theory(equation(((x + y) + z) + w, x + (y + (z + w)), name="assoc3"))
    eqs = [(to_diagram(((x + y) + z) + w), to_diagram(x + (y + (z + w))))]
    goal_l, goal_r = ((a + b) + cc) + dd, a + (b + (cc + dd))
    assert _oracle_proves(eqs, goal_l, goal_r) is True
    assert _compiled_proves(t, goal_l, goal_r) is True
    # negative: a permuted (wrong) reassociation must not prove.
    bad = a + (b + (dd + cc))
    assert _oracle_proves(eqs, goal_l, bad) is False
    assert _compiled_proves(t, goal_l, bad) is False


def test_compiled_matches_oracle_on_assoc():
    """The matcher proves `assoc` `(x+y)+z == x+(y+z)` on both construction paths
    via the general walk-driven join: match the LHS nesting, FIND the
    (prove-path-present) RHS cells, emit the merge witness. READ-only (no WRITE —
    vacuous when both sides interned)."""
    x, y, z, a, b, cc = vars("x y z a b cc")
    t = theory(equation((x + y) + z, x + (y + z), name="assoc"))
    eqs = [(to_diagram((x + y) + z), to_diagram(x + (y + z)))]
    assert _oracle_proves(eqs, (a + b) + cc, a + (b + cc)) is True
    assert _compiled_proves(t, (a + b) + cc, a + (b + cc)) is True


def test_congruence_propagates_through_rebuild():
    """(a+b)+c and (b+a)+c become equivalent via REBUILD congruence after
    comm merges (a+b) ≡ (b+a)."""
    c, theory_gid, _, _ = _scenario()
    a, b, cc = vars("a b cc")
    d_abc = to_diagram((a + b) + cc)
    d_bac = to_diagram((b + a) + cc)
    env: dict = {}
    out_abc = int(lower(c, d_abc, wire_env=env)[0])
    out_bac = int(lower(c, d_bac, wire_env=env)[0])
    saturate_with_theory(c, theory_gid)
    assert c._uf.eq(out_abc, out_bac) is True
