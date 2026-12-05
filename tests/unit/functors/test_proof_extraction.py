"""End-to-end proof-extraction behaviour tests (reference-inspired).

These drive the full pipeline — lower → saturate → ``carrier.explain`` →
``verify_proof`` — and assert the extracted certificate is non-empty and
independently replays. The goals are lifted from the referenced papers and engines:

  * **congruence witness** — the predecessor prototype's (not published) canonical
    proof-forest test ``f(a) ≡ f(b)`` given ``a ≡ b`` (its ``proof.py``
    ``add_cong_edges`` / ``_cong_step``): the
    extracted proof MUST be a CONGRUENCE whose child is the ``a≡b`` rule step.
  * **spider fusion** — the Frobenius special law ``μ;δ ≡ S(2,2)`` (discopy
    ``frobenius`` + ZX ``identity_removal``): closed by the canonizer with ZERO
    rule firings, yet ``explain`` still yields a checkable congruence/definition
    chain (the zero-firing proof that used to return ``None``).
  * **involution + absorption** — a depth-2 rule-firing chain (chyp-style
    sequence of rewrite-in-context steps): ``(f⊗id);g;f;f ≡ g`` extracts a TRANS
    of the two authored rule names.

Every case asserts: verdict True, ``explain`` non-None, ``verify_proof`` True, and
the rendered ``proof_table`` is non-empty — i.e. the chain is auto-extracted, never
hand-written.
"""
from __future__ import annotations

import discopy.frobenius as frob

from ehyp.core import FROBENIUS, flatten_steps, proof_table, verify_proof
from ehyp.core.proof import ProofOp
from ehyp.rewrite import bind
from tests._harness import prove

tX = frob.Ty("X")


def _id(n=1):
    return frob.Id(tX ** n)


def _flatten_ops(tree):
    ops = []

    def walk(n):
        if n.children:
            for c in n.children:
                walk(c)
        else:
            ops.append(n.op)
    walk(tree)
    return ops


# ── congruence witness: f(a) ≡ f(b) from a ≡ b ──────────────────────────────

def test_congruence_witness_extracts_congruence_proof():
    R = bind(frob)
    # u ≡ v (a firing rule on unary boxes), then congruence under k:
    #   (u ; k) ≡ (v ; k)  because  u ≡ v.
    u = frob.Box("u", tX, tX)
    v = frob.Box("v", tX, tX)
    k = frob.Box("k", tX, tX)
    U_EQ_V = R.equation(u, v, name="u_eq_v")
    theory = R.theory(U_EQ_V, name="cong_witness")

    out = prove(u >> k, v >> k, theory, doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True
    assert out.proof is not None
    assert verify_proof(out.proof, theory) is True
    rows = proof_table(out.proof)
    assert rows, "proof table must be auto-extracted, not empty"
    # The proof witnesses f(a) ≡ f(b) by congruence on f (recursing to a ≡ b).
    ops = _flatten_ops(out.proof)
    assert ProofOp.CONGRUENCE in (
        [out.proof.op] + ops
    ), f"expected a congruence step, got {out.proof.op} / {ops}"


# ── spider fusion: the zero-firing special law still extracts a proof ────────

def test_special_law_zero_firing_still_extracts_proof():
    from ehyp.theories.frobenius import axioms as FROB

    X = frob.Ty("X")
    m, d = frob.Spider(2, 1, X), frob.Spider(1, 2, X)
    out = prove(m >> d, frob.Spider(2, 2, X), FROB, doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True
    # Closed by the canonizer (zero rule firings) — the headline regression:
    # explain used to return None here.
    assert out.proof is not None, "zero-firing canonizer proof must NOT be None"
    assert verify_proof(out.proof, FROB) is True
    assert proof_table(out.proof), "spider-fusion proof table is empty"


# ── involution + absorption: a TRANS of authored rule names ─────────────────

def test_rule_firing_chain_names_the_authored_rules():
    R = bind(frob)
    f = frob.Box("f", tX, tX)
    g = frob.Box("g", tX @ tX, tX)
    F_INVOL = R.equation(f >> f, frob.Id(tX), name="f_invol")
    G_ABSORB = R.equation((f @ frob.Id(tX)) >> g, g, name="g_absorb_f")
    theory = R.theory(F_INVOL, G_ABSORB, name="involution_min")

    lhs = (f @ frob.Id(tX)) >> g >> f >> f
    out = prove(lhs, g, theory, doctrine=FROBENIUS, fuel=32)
    assert out.verdict is True
    assert out.proof is not None
    assert verify_proof(out.proof, theory) is True
    rows = proof_table(out.proof)
    names = {r["rule"] for r in rows}
    # The authored rule names (alpha-renamed with a direction suffix) appear — NOT
    # a synthetic ``rule@gid`` and NOT the theory cell. This is the rule_gid fix.
    assert any("f_invol" in n for n in names), names
    assert any("g_absorb_f" in n for n in names), names
    assert not any(n.startswith("rule@") for n in names), names


# ── Lean bridge: the REPLAY chain (real reconstructed diagrams) feeds Lean ───

def test_replay_chain_feeds_lean_calc():
    """The Lean ``calc`` is fed EXCLUSIVELY by the destructive-replay reduction —
    each step's diagram is a real reconstruction, not an additive-e-graph extraction."""
    from ehyp.functors import forward_replay
    from ehyp.functors.carrier_as_proof_lean import emit_from_replay, to_source

    R = bind(frob)
    f = frob.Box("f", tX, tX)
    g = frob.Box("g", tX @ tX, tX)
    F_INVOL = R.equation(f >> f, frob.Id(tX), name="f_invol")
    G_ABSORB = R.equation((f @ frob.Id(tX)) >> g, g, name="g_absorb_f")
    theory = R.theory(F_INVOL, G_ABSORB, name="involution_min")
    lhs = (f @ frob.Id(tX)) >> g >> f >> f

    out = prove(lhs, g, theory, doctrine=FROBENIUS, fuel=32)
    chain = forward_replay(theory, lhs, g, enrichment=FROBENIUS)
    lean_file = emit_from_replay("involution_min_thm", doctrine="frobenius", chain=chain)
    src = to_source(lean_file)
    assert "theorem involution_min_thm" in src
    assert "calc" in src
    # the authored rule names drive the rw tactics, off the replay's labelled steps
    assert "f_invol" in src and "g_absorb_f" in src


# ── store-coupled verify_proof: re-instantiate each firing under μ ───────────

def test_store_coupled_verify_catches_tampering():
    """``verify_proof(..., check_ruleapp=)`` re-instantiates each rule firing in the
    proving carrier under the recorded μ and confirms the endpoints — so a corrupted
    substitution is REJECTED."""
    from ehyp.core.proof import ProofOp
    from ehyp.functors import make_ruleapp_checker

    R = bind(frob)
    f = frob.Box("f", tX, tX)
    g = frob.Box("g", tX @ tX, tX)
    theory = R.theory(
        R.equation(f >> f, frob.Id(tX), name="f_invol"),
        R.equation((f @ frob.Id(tX)) >> g, g, name="g_absorb_f"),
        name="involution_min")
    lhs = (f @ frob.Id(tX)) >> g >> f >> f

    out = prove(lhs, g, theory, doctrine=FROBENIUS, fuel=32)
    check = make_ruleapp_checker(out.carrier)
    assert verify_proof(out.proof, theory, check_ruleapp=check) is True
    # every APPLY leaf carries its μ certificate
    applies = [s for s in flatten_steps(out.proof) if s.op is ProofOp.APPLY]
    assert applies and all(s.subst for s in applies)
    # tamper one binding → the store-coupled replay no longer reaches the endpoint
    for node in applies:
        if node.subst:
            node.subst = tuple((nm, w + 9999) for nm, w in node.subst)
            break
    assert verify_proof(out.proof, theory, check_ruleapp=check) is False


# ── destructive forward replay: reconstruct + verify the chain by rewriting ──

def test_forward_replay_reconstructs_and_verifies_chain():
    """The proof chain is reconstructed by DESTRUCTIVE rewrites (SEMANTICS §4.1
    (4.2b)) from the LHS, rendering a real reduction D0→D1→…→RHS that VERIFIES by
    reaching the goal RHS — the alifib proof-is-a-rewrite-path model."""
    from ehyp.functors import forward_replay

    R = bind(frob)
    f = frob.Box("f", tX, tX)
    g = frob.Box("g", tX @ tX, tX)
    F_INVOL = R.equation(f >> f, frob.Id(tX), name="f_invol")
    G_ABSORB = R.equation((f @ frob.Id(tX)) >> g, g, name="g_absorb_f")
    theory = R.theory(F_INVOL, G_ABSORB, name="involution_min")
    lhs = (f @ frob.Id(tX)) >> g >> f >> f

    out = prove(lhs, g, theory, doctrine=FROBENIUS, fuel=32)
    chain = forward_replay(theory, lhs, g, enrichment=FROBENIUS)
    assert chain.verified is True
    # the reconstructed reduction: start → (f_invol) → (g_absorb_f) → g — the box rules
    # fire EXPLICITLY (kind="rule"), shown by name.
    labels = [s.label for s in chain.steps]
    assert labels[0] == "start"
    assert any("f_invol" in s for s in labels)
    assert any("g_absorb_f" in s for s in labels)
    assert all(s.kind == "rule" for s in chain.steps[1:])    # explicit firings
    # every step is a real, typed discopy diagram; the last reaches the RHS
    for s in chain.steps:
        assert s.diagram.dom == lhs.dom and s.diagram.cod == lhs.cod
    assert chain.reached.to_hypergraph() == g.to_hypergraph()


def test_forward_replay_web_shows_rule_then_structural_fusion():
    """A spider web with a box detour: the reduction shows the EXPLICIT ``f_invol``
    rule firing AND a STRUCTURAL spider-fusion step, reaching S(5,5)."""
    from ehyp.functors import forward_replay

    R = bind(frob)
    f = frob.Box("f", tX, tX)
    F_INVOL = R.equation(f >> f, frob.Id(tX), name="f_invol")
    theory = R.theory(F_INVOL, name="web")

    def S(a, b):
        return frob.Spider(a, b, tX)
    lhs = (S(3, 1) @ S(2, 1)) >> S(2, 1) >> f >> f >> S(1, 5)
    out = prove(lhs, S(5, 5), theory, doctrine=FROBENIUS, fuel=32)
    chain = forward_replay(theory, lhs, S(5, 5), enrichment=FROBENIUS)
    assert chain.verified is True
    assert chain.reached.to_hypergraph() == S(5, 5).to_hypergraph()
    kinds = [(s.kind, s.label) for s in chain.steps]
    assert ("rule", "f_invol_fwd") in kinds          # the box rule fires explicitly
    assert ("structural", "spider fusion") in kinds  # the absorbed law is structural


def test_same_law_is_rule_on_symmetric_structural_on_frobenius():
    """ONE configurable mechanism: the SAME spider equation fires as an EXPLICIT rule
    on a SYMMETRIC carrier (nothing absorbs it) and is absorbed as a STRUCTURAL fusion
    on a FROBENIUS carrier (the canonizer)."""
    from ehyp.core import SYMMETRIC
    from ehyp.functors import forward_replay
    from ehyp.theories.frobenius import axioms as FROB

    def S(a, b):
        return frob.Spider(a, b, tX)
    lhs, rhs = S(2, 1) >> S(1, 2), S(2, 2)

    out_s = prove(lhs, rhs, FROB, doctrine=SYMMETRIC, fuel=16)
    chain_s = forward_replay(FROB, lhs, rhs, enrichment=SYMMETRIC)
    assert chain_s.verified and any(s.kind == "rule" for s in chain_s.steps[1:])

    out_f = prove(lhs, rhs, FROB, doctrine=FROBENIUS, fuel=16)
    chain_f = forward_replay(FROB, lhs, rhs, enrichment=FROBENIUS)
    assert chain_f.verified and any(s.kind == "structural" for s in chain_f.steps[1:])


def test_lower_doctrine_fires_frobenius_axioms_explicitly():
    """On a doctrine LOWER than the base (SYMMETRIC/MONOIDAL — no SpiderFusion
    canonizer), the reduction must NOT fuse spiders structurally; the Frobenius
    axioms fire as EXPLICIT rules. With opaque μ,δ generators (discopy can't auto-fuse
    them) the firing is visible."""
    from ehyp.core import MONOIDAL, SYMMETRIC
    from ehyp.functors import forward_replay

    R = bind(frob)
    mu = frob.Box("μ", tX @ tX, tX)
    de = frob.Box("δ", tX, tX @ tX)
    frob_law = R.equation(mu >> de, (frob.Id(tX) @ de) >> (mu @ frob.Id(tX)),
                          name="frob_law")
    theory = R.theory(frob_law, name="frob_explicit")
    lhs, rhs = mu >> de, (frob.Id(tX) @ de) >> (mu @ frob.Id(tX))

    for doctrine in (SYMMETRIC, MONOIDAL):
        out = prove(lhs, rhs, theory, doctrine=doctrine, fuel=32)
        assert out.verdict is True
        chain = forward_replay(theory, lhs, rhs, enrichment=doctrine)
        assert chain.verified is True
        kinds = [(s.kind, s.label) for s in chain.steps[1:]]
        assert ("rule", "frob_law_fwd") in kinds, kinds       # explicit firing
        assert not any(k == "structural" for k, _ in kinds), kinds  # NOT fused


# ── ZX: phase-aware spider fusion + Hopf reconstruct as real Z/X spiders ─────

def test_zx_extraction_preserves_colour_and_phase():
    """ZX-aware extraction: the carrier's Z/X spiders + phases
    survive ``extract_to_diagram`` (there is no ``zx.Hypergraph`` — we encode the
    colour+phase, reuse ``to_diagram`` for wiring, then remap to ``discopy.quantum.zx``).

    NB: discopy main's ``Diagram.to_hypergraph()`` is broken for ZX (``PRO`` objects raise
    ``Expected frobenius.Ob, got rigid.PRO``), so we compare the extracted diagram to the
    original by its (colour, arity, phase) box-signature multiset + boundary — a main-safe
    structural comparison that tests exactly the preserved property."""
    import discopy.quantum.zx as zx

    from ehyp.core import ZX, Carrier
    from ehyp.functors.carrier_diagram import extract_to_diagram
    from ehyp.functors.diagram_carrier import lower

    def _sig(diagram):
        boxes = sorted((type(b).__name__, len(b.dom), len(b.cod), float(b.phase))
                       for b in diagram.boxes)
        return (len(diagram.dom), len(diagram.cod), tuple(boxes))

    for d in (zx.Z(2, 1, 0.25) >> zx.Z(1, 2, 0.5),
              zx.X(2, 2, 0.5),
              zx.Z(1, 2, 0.25) >> (zx.X(1, 1, 0.5) @ zx.X(1, 1, 0.5))):
        c = Carrier(enrichment=ZX, proofs=False)
        dom = []
        cod = lower(c, d, dom_out=dom)
        ext = extract_to_diagram(c, dom, [int(w) for w in cod])
        assert _sig(ext) == _sig(d)
        assert all(isinstance(b, (zx.Z, zx.X, zx.Spider)) for b in ext.boxes)


def test_zx_spider_fusion_replay_is_phase_aware():
    """ZX spider fusion renders + verifies as a destructive reduction:
    Z(2,1,¼);Z(1,2,½) ⇒ Z(2,2,¾) (the canonizer adds the phases)."""
    import discopy.quantum.zx as zx

    from ehyp.core import ZX
    from ehyp.functors import forward_replay

    R = bind(zx)
    theory = R.theory(R.equation(zx.H >> zx.H, zx.Id(zx.PRO(1)), name="h2"), name="zx")
    lhs, rhs = zx.Z(2, 1, 0.25) >> zx.Z(1, 2, 0.5), zx.Z(2, 2, 0.75)
    out = prove(lhs, rhs, theory, doctrine=ZX, fuel=16)
    assert out.verdict is True
    chain = forward_replay(theory, lhs, rhs, enrichment=ZX)
    assert chain.verified is True
    assert any(s.kind == "structural" for s in chain.steps[1:])
    final = chain.reached
    assert len(final.boxes) == 1 and isinstance(final.boxes[0], zx.Z)
    assert abs(float(final.boxes[0].phase) - 0.75) < 1e-9      # phases added


def test_zx_colour_change_explicit_vs_absorbed():
    """ZX colour-change ``H;Z(α);H = X(α)``: it fires as ONE
    phase-VARIABLE RULE — the SAME ``color_change`` rule proves the law at EVERY α (¼ and ½
    below), no per-phase family — driven by the one interpreted matcher (α bound on the LHS,
    PRESERVED on the RHS). On ZX_ABSORBED it ALSO fires as this rule (there is no
    `HadamardColorChange` canonizer); the arity-PARAMETRIC ``(2,1)`` case fires
    through the variadic matcher — not a hand-coded canonizer."""
    import discopy.quantum.zx as zx
    from fractions import Fraction

    from ehyp.core import ZX_ABSORBED, ZX_EXPLICIT
    from ehyp.functors import forward_replay
    from ehyp.rewrite import PhaseVar

    R = bind(zx)
    W = zx.PRO(1)
    a = PhaseVar("a")
    cc = R.equation(zx.H >> zx.Z(1, 1, a) >> zx.H, zx.X(1, 1, a), name="color_change")
    h2 = R.equation(zx.H >> zx.H, zx.Id(W), name="h2")

    # EXPLICIT: H is a box, colour-change is a fired phase-VARIABLE rule — ONE rule, MANY
    # phases (no per-phase rule family).
    th_e = R.theory(h2, cc, name="zx_explicit")
    for p in (Fraction(1, 2), Fraction(1, 4)):
        lhs, rhs = zx.H >> zx.Z(1, 1, p) >> zx.H, zx.X(1, 1, p)
        out_e = prove(lhs, rhs, th_e, doctrine=ZX_EXPLICIT, fuel=24)
        chain_e = forward_replay(th_e, lhs, rhs, enrichment=ZX_EXPLICIT)
        assert out_e.verdict and chain_e.verified, f"colour-change rule at α={p}"
        assert any(s.kind == "rule" and "color_change" in s.label
                   for s in chain_e.steps[1:])

    # ZX_ABSORBED: there is no `HadamardColorChange` canonizer — colour-change fires
    # as the same phase-variable rule here too, at any arity, through the variadic
    # matcher (the tall-incidence path). Parametric ``(2,1)`` recolours as ONE rule (no
    # canonizer, no per-arity family): the matcher, not a hand-coded scanner, covers it.
    th_a = R.theory(h2, cc, name="zx_absorbed")
    big_l = (zx.H @ zx.H) >> zx.Z(2, 1, 0.25) >> zx.H
    out_b = prove(big_l, zx.X(2, 1, 0.25), th_a, doctrine=ZX_ABSORBED, fuel=24)
    chain_b = forward_replay(th_a, big_l, zx.X(2, 1, 0.25), enrichment=ZX_ABSORBED)
    assert out_b.verdict is True and chain_b.verified
    assert any(s.kind == "rule" and "color_change" in s.label for s in chain_b.steps[1:])


def test_zx_colour_change_variadic_any_arity():
    """Colour-change ``Hⁿ;Z(α);Hᵐ → X(α)`` as ONE VARIADIC rule fired by the interpreted
    matcher's tall-incidence path (the wide/tall split): a static-arity rule
    matches a fixed-width pattern, but a VARIADIC spider (any arity, a Hadamard on every
    leg) is matched by the ``variadic_cc`` path of the interpreted matcher over the
    store's TALL incidence view (one row per PORT). The SAME single rule — written once
    at ``(1,1)`` — proves the law at ``(1,1)``, ``(2,1)``, ``(2,2)`` AND ``(1,2)`` on
    ZX_EXPLICIT, arity-agnostically, with the phase PRESERVED. The matcher, not a
    hand-coded canonizer, covers any arity."""
    import discopy.quantum.zx as zx
    from fractions import Fraction

    from ehyp.core import ZX_EXPLICIT
    from ehyp.rewrite import PhaseVar

    R = bind(zx)
    W = zx.PRO(1)
    a = PhaseVar("a")
    cc = R.equation(zx.H >> zx.Z(1, 1, a) >> zx.H, zx.X(1, 1, a), name="color_change")
    h2 = R.equation(zx.H >> zx.H, zx.Id(W), name="h2")
    th = R.theory(h2, cc, name="zx_variadic")
    p = Fraction(1, 4)
    cases = [
        (zx.H >> zx.Z(1, 1, p) >> zx.H, zx.X(1, 1, p)),
        ((zx.H @ zx.H) >> zx.Z(2, 1, p) >> zx.H, zx.X(2, 1, p)),
        ((zx.H @ zx.H) >> zx.Z(2, 2, p) >> (zx.H @ zx.H), zx.X(2, 2, p)),
        (zx.H >> zx.Z(1, 2, p) >> (zx.H @ zx.H), zx.X(1, 2, p)),
    ]
    for lhs, rhs in cases:
        out = prove(lhs, rhs, th, doctrine=ZX_EXPLICIT, fuel=24)
        assert out.verdict is True, f"variadic colour-change {lhs.dom}->{lhs.cod}"


def test_zx_pi_commute_fires_as_rule():
    """ZX π-commute ``Z(α);X(π) = X(π);Z(-α)`` (van der Wetering Fig 1, rule (π)) as a
    phase-VARIABLE RULE with RHS phase ARITHMETIC (the ``-α`` negation is a ``PhaseExpr``
    built by ``-a``), fired by the one interpreted matcher on ZX_EXPLICIT at ARBITRARY α.
    This is the interaction law AS A REWRITE — the (1,1) shape the matcher supports —
    complementing the `PiCommute` canonizer, which remains only for ZX_ABSORBED's
    degenerate state/effect π-shapes."""
    import discopy.quantum.zx as zx
    from fractions import Fraction

    from ehyp.core import ZX_EXPLICIT
    from ehyp.functors import forward_replay
    from ehyp.rewrite import PhaseVar

    R = bind(zx)
    a = PhaseVar("a")
    pic = R.equation(zx.Z(1, 1, a) >> zx.X(1, 1, 0.5),
                     zx.X(1, 1, 0.5) >> zx.Z(1, 1, -a), name="pi_commute")
    th = R.theory(pic, name="zx_pi")
    for p in (Fraction(1, 4), Fraction(3, 8)):
        lhs = zx.Z(1, 1, p) >> zx.X(1, 1, Fraction(1, 2))
        rhs = zx.X(1, 1, Fraction(1, 2)) >> zx.Z(1, 1, -p)      # α negated
        out = prove(lhs, rhs, th, doctrine=ZX_EXPLICIT, fuel=24)
        chain = forward_replay(th, lhs, rhs, enrichment=ZX_EXPLICIT)
        assert out.verdict and chain.verified, f"π-commute rule at α={p}"
        assert any(s.kind == "rule" and "pi_commute" in s.label
                   for s in chain.steps[1:])


def test_zx_cap_cup_yank_fires_as_effect_rule():
    """Cross-colour cap/cup YANK as a RULE with an EFFECT conjunct:
    ``(id ⊗ Z(0,2,α)) ; (X(2,0,β) ⊗ id) = Z(1,1,α) ; X(1,1,β)`` — a ``(0,2)`` cap and a
    ``(2,0)`` cup (an EFFECT, ``n_out==0``) sharing a wire straighten into two ``(1,1)``
    spiders carrying the two phases. The cup produces no wire, so the matcher's output-
    rooted LHS reader used to DROP it (the rule silently could not fire); the reader's
    effect-closure now reads it as a semi-join conjunct, and the one interpreted matcher
    fires the rule — additively (``prove``) AND destructively (``forward_replay``), at
    arbitrary phases (the effect-conjunct RULE path, on ZX_EXPLICIT); the structural
    ZX_ABSORBED residual is the phase-carrying `SnakeYank` mode (former ``CapCupYank``)."""
    import discopy.quantum.zx as zx
    from fractions import Fraction

    from ehyp.core import ZX_EXPLICIT
    from ehyp.functors import forward_replay
    from ehyp.rewrite import PhaseVar

    R = bind(zx)
    W = zx.PRO(1)
    a, b = PhaseVar("a"), PhaseVar("b")
    yank = R.equation(
        (zx.Id(W) @ zx.Z(0, 2, a)) >> (zx.X(2, 0, b) @ zx.Id(W)),
        zx.Z(1, 1, a) >> zx.X(1, 1, b), name="cap_cup_yank")
    th = R.theory(yank, name="zx_yank")
    for pa, pb in ((Fraction(1, 4), Fraction(1, 2)), (Fraction(3, 8), Fraction(1, 8))):
        lhs = (zx.Id(W) @ zx.Z(0, 2, pa)) >> (zx.X(2, 0, pb) @ zx.Id(W))
        rhs = zx.Z(1, 1, pa) >> zx.X(1, 1, pb)
        out = prove(lhs, rhs, th, doctrine=ZX_EXPLICIT, fuel=32)
        chain = forward_replay(th, lhs, rhs, enrichment=ZX_EXPLICIT, max_steps=32)
        assert out.verdict and chain.verified, f"cap/cup yank rule at α={pa},β={pb}"
        assert any(s.kind == "rule" and "cap_cup_yank" in s.label
                   for s in chain.steps[1:])


def test_destructive_saturate_reaches_normal_form():
    """The destructive WRITE lens (`add=False`, the former NotImplementedError)
    reduces a diagram to its normal form in place: (f⊗id);g;f;f →* g."""
    from ehyp.core import Carrier
    from ehyp.core.enrichment import FROBENIUS as FROB_ENR
    from dataclasses import replace
    from ehyp.functors import lower_theory, saturate_destructive
    from ehyp.functors.carrier_diagram import extract_to_diagram
    from ehyp.functors.diagram_carrier import lower

    R = bind(frob)
    f = frob.Box("f", tX, tX)
    g = frob.Box("g", tX @ tX, tX)
    theory = R.theory(
        R.equation(f >> f, frob.Id(tX), name="f_invol"),
        R.equation((f @ frob.Id(tX)) >> g, g, name="g_absorb_f"),
        name="involution_min")

    carrier = Carrier(theory, enrichment=replace(FROB_ENR, add=False), proofs=False)
    gid = lower_theory(carrier, theory)
    dom = []
    cod = lower(carrier, (f @ frob.Id(tX)) >> g >> f >> f, dom_out=dom)
    res = saturate_destructive(carrier, gid)
    assert res["reached_normal_form"] is True
    nf = extract_to_diagram(carrier, dom, [int(w) for w in cod])
    assert nf.to_hypergraph() == g.to_hypergraph()


def test_extract_preserves_effects_not_only_scalars():
    """Regression (de Felice's disconnected-spider report): `extract_to_diagram` must
    keep EFFECT cells (``n_out==0`` with ``n_in>0`` — a cup, a Bell/measurement effect),
    dropping ONLY true ``0→0`` scalars. Dropping an effect strands its input wires, so
    the extraction renders a CONNECTED term as disconnected garbage (a Bell state capped
    by two spurious effects, detached from the boundary — rank-collapsed).

    The shape is a cap/cup snake ``(id⊗Z(0,2));(X(2,0,¼)⊗id)`` (one ``n_in=2`` cup
    effect). The invariant: the count of effect boxes in the extracted diagram equals the
    count of live effect cells in the store — with the bug it was 1→2 (the real ``X(2,0)``
    dropped, two floating ``Z(1,0)`` invented)."""
    import discopy.quantum.zx as zx
    from fractions import Fraction

    from ehyp.core import Carrier, ZX_ABSORBED
    from ehyp.functors.carrier_diagram import extract_to_diagram
    from ehyp.functors.diagram_carrier import lower

    R = bind(zx)
    W = zx.PRO(1)
    th = R.theory(R.equation(zx.H >> zx.H, zx.Id(W), name="h2"), name="zx")
    d = (zx.Id(W) @ zx.Z(0, 2, 0)) >> (zx.X(2, 0, Fraction(1, 4)) @ zx.Id(W))  # 1→1, one cup
    carrier = Carrier(th, enrichment=ZX_ABSORBED, proofs=False)
    dom: list[int] = []
    cod = [int(w) for w in lower(carrier, d, dom_out=dom, share_by="occurrence")]
    store = carrier._store
    store_effects = sum(
        1 for sh in store._shards.values()
        if sh.grade == 1 and sh.n_in > 0 and sh.n_out == 0
        for k in range(sh.K)
        if int(sh.gid[k]) not in (store.dead_cells | store.program_cells))
    got = extract_to_diagram(carrier, [int(w) for w in dom], cod)
    diagram_effects = sum(1 for b in got.boxes if len(b.cod) == 0 and len(b.dom) > 0)
    assert len(got.dom) == 1 and len(got.cod) == 1                 # arity preserved
    assert store_effects == 1                                      # sanity: one cup effect
    assert diagram_effects == store_effects, (
        f"effect count mismatch {diagram_effects} != {store_effects} — an effect was "
        "dropped and replaced by floating scalars (the disconnection bug)")


# ─── ZX bialgebra + state-copy: the coarity>1 cross-op molecules ────────────────────


def test_zx_bialgebra_matches_proves_and_replays():
    """ZX bialgebra ``X(2,1);Z(1,2) = (Z(1,2)⊗Z(1,2));(id⊗σ⊗id);(X(2,1)⊗X(2,1))`` —
    a deep coarity>1 rule. Its RHS is 4-conjunct (dim=4); the interpreted matcher
    matches it (single-root coarity-2 frame + cross-op producer find), it PROVES, and
    the destructive reduction shows the ``bialgebra_fwd`` firing reaching the RHS (the
    terminal goal-reaching step)."""
    import discopy.quantum.zx as zx

    from ehyp.core import ZX_EXPLICIT
    from ehyp.functors import forward_replay

    R = bind(zx)
    W = zx.PRO(1)
    lhs = zx.X(2, 1, 0.0) >> zx.Z(1, 2, 0.0)
    rhs = ((zx.Z(1, 2, 0.0) @ zx.Z(1, 2, 0.0))
           >> (zx.Id(W) @ zx.SWAP @ zx.Id(W))
           >> (zx.X(2, 1, 0.0) @ zx.X(2, 1, 0.0)))
    theory = R.theory(R.equation(lhs, rhs, name="bialgebra"), name="bialg")

    out = prove(lhs, rhs, theory, doctrine=ZX_EXPLICIT, fuel=32)
    assert out.verdict is True and out.matches >= 1

    chain = forward_replay(theory, lhs, rhs, enrichment=ZX_EXPLICIT)
    assert chain.verified is True
    assert any(s.kind == "rule" and "bialgebra_fwd" in s.label
               for s in chain.steps[1:])


def test_zx_state_copy_matches_and_proves():
    """ZX state-copy ``X(0,1);Z(1,2) = X(0,1)⊗X(0,1)`` — a coarity>1 rule with a
    NULLARY inner producer (the ``X(0,1)`` state). The interpreted matcher scans the
    nullary shard and joins on its output, so the rule MATCHES and PROVES. The destructive
    REPLAY of this shape is covered by the next test."""
    import discopy.quantum.zx as zx

    from ehyp.core import ZX_EXPLICIT

    R = bind(zx)
    lhs = zx.X(0, 1, 0.0) >> zx.Z(1, 2, 0.0)
    rhs = zx.X(0, 1, 0.0) @ zx.X(0, 1, 0.0)
    theory = R.theory(R.equation(lhs, rhs, name="copy"), name="copy")

    out = prove(lhs, rhs, theory, doctrine=ZX_EXPLICIT, fuel=32)
    assert out.verdict is True and out.matches >= 1


def test_zx_state_copy_destructive_replay_reaches_rhs():
    """The destructive replay of ZX state-copy reconstructs ``X(0,1)⊗X(0,1)``. Hashcons
    deduplicates the two structurally-identical states into ONE e-class (they ARE equal);
    the extraction MONOGAMY LIFT (``carrier_diagram.extract_to_diagram``) splits
    that shared single-output STATE producer back into two parallel output ports — one
    duplicated producer box per aliasing cod port — so the two legs no longer collapse."""
    import discopy.quantum.zx as zx

    from ehyp.core import ZX_EXPLICIT
    from ehyp.functors import forward_replay

    R = bind(zx)
    lhs = zx.X(0, 1, 0.0) >> zx.Z(1, 2, 0.0)
    rhs = zx.X(0, 1, 0.0) @ zx.X(0, 1, 0.0)
    theory = R.theory(R.equation(lhs, rhs, name="copy"), name="copy")

    chain = forward_replay(theory, lhs, rhs, enrichment=ZX_EXPLICIT)
    assert chain.verified is True


# ─── operators + rational phases end-to-end ─────────────────────────────────


def test_zx_phase_specific_rule_is_sound():
    """SOUNDNESS: a phase-SPECIFIC rule fires ONLY at its phase. The
    colour-change rule ``H;Z(½);H = X(½)`` must NOT fire on ``H;Z(¼);H`` — else the
    matcher (phase-AGNOSTIC on the operator) would 'prove' ``Z(¼) = X(½)``. The
    scan-buffer value filter prevents this."""
    import discopy.quantum.zx as zx
    from fractions import Fraction

    from ehyp.core import ZX_EXPLICIT

    R = bind(zx)
    cc = R.equation(zx.H >> zx.Z(1, 1, Fraction(1, 2)) >> zx.H,
                    zx.X(1, 1, Fraction(1, 2)), name="cc")
    theory = R.theory(cc, name="cc")
    lhs = zx.H >> zx.Z(1, 1, Fraction(1, 4)) >> zx.H          # phase ¼, rule wants ½
    out = prove(lhs, zx.X(1, 1, Fraction(1, 2)), theory,
                doctrine=ZX_EXPLICIT, fuel=16)
    assert out.verdict is False                              # the rule must NOT apply


def test_zx_fusion_is_a_parametric_phase_variable_rule():
    """"phase variables = data-analysis variables": spider fusion is the parametric rule
    ``Z(α);Z(β) → Z(α+β)`` — it BINDS each spider's phase VALUE and computes the sum,
    for ARBITRARY rationals, EXACTLY. ``Z(1/10);Z(1/5) = Z(3/10)`` (a float engine gets
    ``0.1+0.2 ≠ 0.3`` wrong); ``Z(¾);Z(¾) = Z(½)`` wraps mod 1 (full turn). Verified +
    reconstructed through the whole pipeline."""
    import discopy.quantum.zx as zx
    from fractions import Fraction

    from ehyp.core import ZX
    from ehyp.functors import forward_replay

    R = bind(zx)
    theory = R.theory(R.equation(zx.H >> zx.H, zx.Id(zx.PRO(1)), name="h2"), name="zx")

    exact = forward_replay(theory, zx.Z(1, 1, Fraction(1, 10)) >> zx.Z(1, 1, Fraction(1, 5)),
                           zx.Z(1, 1, Fraction(3, 10)), enrichment=ZX)
    assert exact.verified is True                            # 1/10 + 1/5 = 3/10 exactly
    assert exact.reached.boxes[0].phase == Fraction(3, 10)

    wrap = forward_replay(theory, zx.Z(1, 1, Fraction(3, 4)) >> zx.Z(1, 1, Fraction(3, 4)),
                          zx.Z(1, 1, Fraction(1, 2)), enrichment=ZX)
    assert wrap.verified is True                             # 3/4 + 3/4 = 3/2 ≡ 1/2 (mod 1)
    assert wrap.reached.boxes[0].phase == Fraction(1, 2)


def test_zx_extraction_round_trips_exact_rational_phase():
    """Lowering a spider stores its phase as an exact rational ANALYSIS VALUE; extraction
    reconstructs it EXACTLY (π-units mod 2 in the store ↔ full-turn `Fraction` in
    discopy). No float dust across the round trip."""
    import discopy.quantum.zx as zx
    from fractions import Fraction

    from ehyp.core import Carrier, ZX
    from ehyp.functors.carrier_diagram import extract_to_diagram
    from ehyp.functors.diagram_carrier import lower

    carrier = Carrier(enrichment=ZX)
    dom: list = []
    cod = lower(carrier, zx.Z(1, 1, Fraction(1, 8)), dom_out=dom)
    got = extract_to_diagram(carrier, dom, [int(w) for w in cod])
    assert got.boxes[0].phase == Fraction(1, 8)


def test_operators_are_a_core_concept_colour_only_in_zx():
    """The DATA STRUCTURE knows OPERATORS, not colours. Under the universal
    core (``ZX`` = colour-on-σ) the op key is a BARE COLOURLESS ``("spider",)`` —
    neither colour NOR phase is baked in. Colour rides the
    enriched-UF SIGN (recovered at extraction), phase rides the cell's value. The EXPLICIT
    presentation (``ZX_EXPLICIT``, H-as-box) keeps the operator NAME in the key
    (``("spider","Z")``) so the H-mentioning colour-change rule stays matchable — same
    configurable mechanism, its choice what the op carries."""
    import discopy.quantum.zx as zx
    from fractions import Fraction

    from ehyp.core import Carrier, ZX, ZX_EXPLICIT
    from ehyp.functors.diagram_carrier import lower

    # Universal core: colourless op — colour is NOWHERE in the key (it is on the sign).
    carrier = Carrier(enrichment=ZX)
    lower(carrier, zx.Z(1, 1, Fraction(1, 4)))
    syms = {carrier._store.symbols.lookup(s.op_id) for s in carrier._store.view_cells_at(1)}
    assert syms == {("spider",)}                            # no colour, no phase in the key
    # X interns as the SAME colourless op — the colour distinction is purely on the sign.
    cx = Carrier(enrichment=ZX)
    lower(cx, zx.X(1, 1, Fraction(1, 4)))
    assert {cx._store.symbols.lookup(s.op_id) for s in cx._store.view_cells_at(1)} == {("spider",)}

    # EXPLICIT presentation: the operator NAME is in the key (still no phase). A
    # ``(1,2)`` spider is a store cell whose op key we can read.
    ce = Carrier(enrichment=ZX_EXPLICIT)
    lower(ce, zx.Z(1, 2, Fraction(1, 4)))
    esyms = {ce._store.symbols.lookup(s.op_id) for s in ce._store.view_cells_at(1)}
    assert ("spider", "Z") in esyms                          # operator identity only
    assert all(len(s) == 2 for s in esyms if isinstance(s, tuple) and s[0] == "spider")


# ─── van der Wetering §5 worked reductions — genuine multi-step ZX proofs ────


def _zx_axioms(colour_change=False):
    """The ZX explicit ruleset (van der Wetering Fig 1) as a discopy.zx `Theory`.
    Spider fusion is the carrier's canonizer; colour-change, when
    requested, is BOTH phase-VARIABLE ``color_change`` rules (``H;Z(α);H → X(α)`` and
    ``H;X(α);H → Z(α)`` at EVERY α), fired by the interpreted matcher's variadic path
    at any arity."""
    import discopy.quantum.zx as zx

    from ehyp.rewrite import PhaseVar

    R = bind(zx)
    W = zx.PRO(1)
    rules = [
        R.equation(zx.H >> zx.H, zx.Id(W), name="h2"),
        R.equation(zx.Z(1, 2, 0) >> zx.X(2, 1, 0),
                   zx.Z(1, 0, 0) >> zx.X(0, 1, 0), name="hopf"),
    ]
    if colour_change:
        a = PhaseVar("a")
        rules.append(R.equation(zx.H >> zx.Z(1, 1, a) >> zx.H, zx.X(1, 1, a),
                                name="color_change"))
        rules.append(R.equation(zx.H >> zx.X(1, 1, a) >> zx.H, zx.Z(1, 1, a),
                                name="color_change_x"))
    return R.theory(*rules, name="zx")


def test_zx_worked_reduction_multistep_explicit():
    """A genuine MULTI-STEP proof mixing an EXPLICIT axiom firing with a canonizer
    (van der Wetering §5, colour-change + fusion): H;Z(¼);H;X(⅛);X(⅛) ⇒ X(½), via the
    `color_change` RULE then spider fusion — NOT a single firing."""
    import discopy.quantum.zx as zx
    from fractions import Fraction

    from ehyp.core import ZX_EXPLICIT
    from ehyp.functors import forward_replay

    lhs = ((zx.H >> zx.Z(1, 1, Fraction(1, 4)) >> zx.H)
           >> zx.X(1, 1, Fraction(1, 8)) >> zx.X(1, 1, Fraction(1, 8)))
    chain = forward_replay(_zx_axioms(colour_change=True), lhs,
                           zx.X(1, 1, Fraction(1, 2)), enrichment=ZX_EXPLICIT)
    kinds = [(s.kind, s.label) for s in chain.steps[1:]]
    assert chain.verified is True
    assert len(kinds) >= 2                                    # genuinely multi-step
    assert ("rule", "color_change_fwd") in kinds             # the axiom fires
    assert any(k == "structural" for k, _ in kinds)          # + a canonizer step


def test_zx_worked_reduction_two_qubit_absorbed():
    """A two-qubit circuit reducing in THREE interleaved steps (fusion · colour-change
    · fusion) on the ZX_ABSORBED carrier: (H;Z(¼);H ⊗ Z(⅛);Z(⅛));(X(¼) ⊗ Z(¼)) ⇒
    X(½) ⊗ Z(½)."""
    import discopy.quantum.zx as zx
    from fractions import Fraction

    from ehyp.core import ZX_ABSORBED
    from ehyp.functors import forward_replay

    lhs = (((zx.H >> zx.Z(1, 1, Fraction(1, 4)) >> zx.H)
            @ (zx.Z(1, 1, Fraction(1, 8)) >> zx.Z(1, 1, Fraction(1, 8))))
           >> (zx.X(1, 1, Fraction(1, 4)) @ zx.Z(1, 1, Fraction(1, 4))))
    rhs = zx.X(1, 1, Fraction(1, 2)) @ zx.Z(1, 1, Fraction(1, 2))
    chain = forward_replay(_zx_axioms(colour_change=True), lhs, rhs, enrichment=ZX_ABSORBED)
    assert chain.verified is True
    assert len([s for s in chain.steps[1:]]) >= 2            # multi-step (variadic cc + fusion)


def test_zx_worked_reduction_annihilates_to_identity():
    """An annihilation to a BARE WIRE mixing both colour-change directions + EXACT
    non-dyadic rationals: Z(⅓);Z(⅙);H;X(¼);H;Z(¼) ⇒ id  (⅓+⅙+¼+¼ = 1, a full turn — a
    float engine cannot certify this)."""
    import discopy.quantum.zx as zx
    from fractions import Fraction

    from ehyp.core import ZX_ABSORBED
    from ehyp.functors import forward_replay

    lhs = (zx.Z(1, 1, Fraction(1, 3)) >> zx.Z(1, 1, Fraction(1, 6))
           >> zx.H >> zx.X(1, 1, Fraction(1, 4)) >> zx.H >> zx.Z(1, 1, Fraction(1, 4)))
    chain = forward_replay(_zx_axioms(colour_change=True), lhs, zx.Id(zx.PRO(1)), enrichment=ZX_ABSORBED)
    assert chain.verified is True
    assert len([s for s in chain.steps[1:]]) >= 2
    # reaches a bare wire (identity), not a spider.
    assert len(chain.reached.boxes) == 0


def test_zx_large_reduction_all_generators():
    """A large ZX reduction: a 17-box two-qubit circuit interleaving TWO
    bialgebra webs, an interacting Hopf, Hadamard colour-change, multi-leg spiders,
    swaps and cups/caps. Full workflow: read the normal form B
    off the carrier, PROVE A ≡ B in E-GRAPH MODE (additive saturation) + extract the
    ``explain`` certificate + store-coupled ``verify_proof``, THEN reconstruct + re-verify
    the same equality as a SIX-step destructive reduction (bialgebra ×2 · Hopf · fusion ·
    colour-change). van der Wetering §5."""
    import discopy.quantum.zx as zx
    from fractions import Fraction
    from dataclasses import replace

    from ehyp.core import Carrier, ZX_ABSORBED, verify_proof
    from ehyp.core.enrichment import ZX_ABSORBED as ZXA_ENR
    from ehyp.functors import (
        compile_matcher, forward_replay, lower_theory, make_congruence_checker,
        make_ruleapp_checker,
        saturate_destructive,
    )
    from ehyp.functors.carrier_diagram import extract_to_diagram
    from ehyp.functors.diagram_carrier import lower

    from ehyp.rewrite import PhaseVar
    R = bind(zx)
    I, W, Sw = zx.Id, zx.PRO(1), zx.SWAP
    _a = PhaseVar("a")
    theory = R.theory(
        R.equation(zx.H >> zx.H, I(W), name="h2"),
        R.equation(zx.Z(1, 2, 0) >> zx.X(2, 1, 0),
                   zx.Z(1, 0, 0) >> zx.X(0, 1, 0), name="hopf"),
        R.equation(zx.X(2, 1, 0) >> zx.Z(1, 2, 0),
                   (zx.Z(1, 2, 0) @ zx.Z(1, 2, 0)) >> (I(W) @ Sw @ I(W))
                   >> (zx.X(2, 1, 0) @ zx.X(2, 1, 0)), name="bialgebra"),
        # colour-change as the phase-variable VARIADIC rule
        R.equation(zx.H >> zx.Z(1, 1, _a) >> zx.H, zx.X(1, 1, _a), name="color_change"),
        name="zx")
    web = ((zx.Z(1, 2, 0) @ zx.Z(1, 2, 0)) >> (I(W) @ Sw @ I(W))
           >> (zx.X(2, 1, 0) @ zx.X(2, 1, 0)))
    big = (((zx.Z(1, 1, Fraction(1, 8)) >> zx.Z(1, 1, Fraction(1, 8)))
                @ (zx.H >> zx.Z(1, 1, Fraction(1, 4)) >> zx.H))
               >> web >> web
               >> (zx.X(1, 1, Fraction(1, 8)) @ zx.Z(1, 1, Fraction(1, 8))))
    assert len(big.boxes) >= 15                              # genuinely large

    # read the normal form off the destructive carrier
    c = Carrier(theory, enrichment=replace(ZXA_ENR, add=False), proofs=False)
    c._store.hashcons = ZXA_ENR.hashcons
    gid = lower_theory(c, theory)
    dom: list = []
    cod = lower(c, big, dom_out=dom, share_by="occurrence")
    compile_matcher(c, gid)
    saturate_destructive(c, gid, max_steps=256)
    nf = extract_to_diagram(c, dom, [int(w) for w in cod])
    assert len(nf.boxes) < len(big.boxes)                    # it reduced

    # (1) E-GRAPH MODE: additive saturation PROVES A ≡ B, and ``explain`` extracts a
    #     store-coupled-checkable certificate from the saturated e-graph.
    out = prove(big, nf, theory, doctrine=ZX_ABSORBED, fuel=128, proofs=True)
    assert out.verdict is True                               # the e-graph proves it
    assert out.proof is not None                             # explain certificate
    # The certificate contains a cocommutative-legs CONGRUENCE: its equality
    # is witnessed by the STORE (the common/congruent cocommutative cell), so store-FREE
    # verify is correctly INSUFFICIENT — the independent check needs the store-coupled hooks.
    # ``Proof.verify`` auto-supplies them from the carrier (``set_verify_backend``).
    assert out.proof.verify() is True
    assert verify_proof(out.proof, theory,
                        check_ruleapp=make_ruleapp_checker(out.carrier),
                        check_congruence=make_congruence_checker(out.carrier)) is True

    # (2) The destructive-rewrite replay reconstructs + re-verifies the SAME equality as
    #     the drawable step-by-step chain.
    chain = forward_replay(theory, big, nf, enrichment=ZX_ABSORBED, max_steps=256)
    labels = [s.label for s in chain.steps[1:]]
    assert chain.verified is True
    assert len(labels) >= 5                                   # a genuine multi-step proof
    assert {"bialgebra_bwd", "hopf_fwd", "spider fusion"} <= set(labels)
    assert any("color_change" in lbl for lbl in labels)   # the (1,1) colour-change RULE
    assert labels.count("bialgebra_bwd") == 2                 # both webs contract


# ─── compact closed: cups/caps/snakes — η-abstraction & β-reduction ──────────


def test_compact_closed_snake_yank_egraph_and_replay():
    """The compact-closed SNAKE / yanking `(id⊗η);(ε⊗id)=id` — the real category
    (`discopy.compact`, Cup/Cap/A.r), absorbed by the `SnakeYank` CANONIZER (a
    replayable structural step, not lowering-time). Full workflow: PROVE in e-graph
    mode + `explain`, then the destructive `snake yank` replay re-verifies."""
    import discopy.compact as cc

    from ehyp.core import COMPACT_CLOSED, verify_proof
    from ehyp.functors import forward_replay

    R = bind(cc)
    A = cc.Ty("A")
    cap, cup = cc.Cap(A.r, A), cc.Cup(A, A.r)
    snake = (cc.Id(A) @ cap) >> (cup @ cc.Id(A))
    theory = R.theory(
        R.equation(snake, cc.Id(A), name="snake_L"),
        R.equation((cc.Cap(A, A.r) @ cc.Id(A)) >> (cc.Id(A) @ cc.Cup(A.r, A)),
                   cc.Id(A), name="snake_R"),
        name="closed")

    out = prove(snake, cc.Id(A), theory, doctrine=COMPACT_CLOSED, fuel=16, proofs=True)
    assert out.verdict is True                              # e-graph proves the yanking
    assert out.matches == 0                                 # absorbed (canonizer), not fired
    assert out.proof is not None and verify_proof(out.proof, theory) is True

    chain = forward_replay(theory, snake, cc.Id(A), enrichment=COMPACT_CLOSED, max_steps=16)
    assert chain.verified is True
    assert any(s.label == "snake yank" for s in chain.steps[1:])   # the replayable step
    assert len(chain.reached.boxes) == 0                    # straightened to a bare wire


def test_compact_closed_beta_reduction_name_eval():
    """β-REDUCTION: naming a box `f` (abstract with the cap η) then evaluating (the cup
    ε) recovers `f` — the box slides straight down as the snake yanks. The
    Curry–Howard reading of the yanking law: `(λ.f) applied = f`."""
    import discopy.compact as cc

    from ehyp.core import COMPACT_CLOSED, verify_proof
    from ehyp.functors import forward_replay

    R = bind(cc)
    A = cc.Ty("A")
    cap, cup = cc.Cap(A.r, A), cc.Cup(A, A.r)
    f = cc.Box("f", A, A)
    beta_lhs = (cc.Id(A) @ cap) >> (cc.Id(A) @ cc.Id(A.r) @ f) >> (cup @ cc.Id(A))
    theory = R.theory(
        R.equation((cc.Id(A) @ cap) >> (cup @ cc.Id(A)), cc.Id(A), name="snake_L"),
        name="closed")

    out = prove(beta_lhs, f, theory, doctrine=COMPACT_CLOSED, fuel=16, proofs=True)
    assert out.verdict is True
    assert out.proof is not None and verify_proof(out.proof, theory) is True

    chain = forward_replay(theory, beta_lhs, f, enrichment=COMPACT_CLOSED, max_steps=16)
    assert chain.verified is True
    assert any(s.label == "snake yank" for s in chain.steps[1:])
    # β recovers exactly the box f (a single box survives the yank).
    assert [b.name for b in chain.reached.boxes] == ["f"]


def test_snake_yank_skips_closed_loop_scalar():
    """SOUNDNESS of the `SnakeYank` canonizer: a cap;cup CLOSED LOOP (a scalar
    ``dim(A)`` — the cap and cup share BOTH wires) is NOT a snake and must NOT be
    straightened; only an exactly-one-shared-wire zig-zag yanks."""
    import discopy.compact as cc

    from ehyp.core import Carrier
    from ehyp.core.enrichment import COMPACT_CLOSED as CC_ENR
    from ehyp.core._canonizer import TopologicalSnake, yank_snakes
    from ehyp.functors.diagram_carrier import lower

    A = cc.Ty("A")
    bubble = cc.Cap(A, A.r) >> cc.Cup(A, A.r)                # scalar dim(A), shares both
    c = Carrier(enrichment=CC_ENR, proofs=False)
    lower(c, bubble, dom_out=[])
    assert yank_snakes(c._store, TopologicalSnake(), destructive=True) == 0  # loop NOT a snake

    snake = (cc.Id(A) @ cc.Cap(A.r, A)) >> (cc.Cup(A, A.r) @ cc.Id(A))
    c2 = Carrier(enrichment=CC_ENR, proofs=False)
    lower(c2, snake, dom_out=[])
    assert yank_snakes(c2._store, TopologicalSnake(), destructive=True) == 1  # genuine zig-zag


# ─── van der Wetering §5.3/§5.4 — both now close (π-commute + cap/cup yank) ──


def _zx_5354_axioms():
    """H2, Hopf, bialgebra, copy + phase-variable colour-change (both directions).
    Delegates to ``ehyp.theories.zx.explicit_axioms``."""
    from ehyp.theories.zx import explicit_axioms
    return explicit_axioms


def test_zx_magic_state_injection_proves_with_pi_commute():
    """§5.3 — prepare |T>, CNOT onto target, measure ancilla (outcome a), apply
    S^a. Claim: equals a bare T-gate, for a=0 AND a=1. The diagram is transcribed
    from the paper's own figure (eq. 82, cross-checked against the compiled PDF)
    and INDEPENDENTLY VERIFIED correct as a linear map (a from-scratch numpy ZX
    evaluator, calibrated against CNOT/Bell/Z/X-gate matrices, confirms LHS ≡
    T-gate up to the expected scalar-free ZX scalar, for both a=0 and a=1).

    Closing the goal needs more than `zx_axioms()` (H2, Hopf, bialgebra, copy) +
    fusion/colour-change: it needs the GENERAL π-commute rule (van der Wetering
    Fig 1, rule (π)) — a phase-π cell of one colour commuting through a
    total-arity-2 cell of the OPPOSITE colour, negating (a=1) or preserving (a=0,
    the "(id)" branch) the far boundary's phase. The `PiCommute` canonizer on
    `ZX_ABSORBED` (`ehyp/core/_canonizer.py`) provides it."""
    import discopy.quantum.zx as zx
    from fractions import Fraction

    from ehyp.core import ZX_ABSORBED
    from ehyp.functors import forward_replay

    W = zx.PRO(1)
    theory = _zx_5354_axioms()
    rhs = zx.Z(1, 1, Fraction(1, 8))

    def lhs(a):
        a = Fraction(a)
        T = zx.Z(0, 1, Fraction(1, 8))
        Z13 = zx.Z(1, 2, 0)
        X15 = zx.X(2, 1, 0)
        X8 = zx.X(1, 0, a * Fraction(1, 2))
        Z18 = zx.Z(1, 1, a * Fraction(1, 4))
        return (Z13 @ T) >> (zx.Id(W) @ X15) >> (Z18 @ X8)

    verdicts = []
    for a in (0, 1):
        out = prove(lhs(a), rhs, theory, doctrine=ZX_ABSORBED, fuel=64, proofs=True)
        chain = forward_replay(theory, lhs(a), rhs, enrichment=ZX_ABSORBED, max_steps=64)
        verdicts.append(out.verdict and chain.verified)
    assert all(verdicts), f"magic-state injection should prove for a=0,1: {verdicts}"


def test_zx_teleportation_proves_with_cap_cup_yank():
    """§5.4 — Alice CNOTs her Bell-half onto the qubit-to-teleport (CNOT target),
    Hadamards her Bell-half, measures both halves (outcomes a,b); Bob applies Z^b
    then X^a. Claim: the whole protocol equals the identity channel, for all four
    (a,b). The diagram is transcribed from the paper's own figure (§5.4,
    cross-checked against the compiled PDF, CNOT control/target wiring matching the
    figure) and INDEPENDENTLY VERIFIED
    correct as a linear map (a numpy ZX evaluator confirms LHS ≡ identity, up to
    the scalar-free ZX scalar, for all four (a,b) in {0,1}^2).

    The gap differs from magic-state injection's: after `PiCommute`, the reduction
    would stop one step short of `Id`, stuck on a Bell-state/Bell-effect pair (a
    phase-α `(0,2)` state and a phase-β `(2,0)` effect of the OPPOSITE colour)
    sharing one wire. It closes via the `SnakeYank(colours=("Z","X"))` canonizer —
    the ONE compact-closed snake rung in its phase-carrying mode — on `ZX_ABSORBED`
    (`ehyp/core/_canonizer.py`); confirmed by direct tensor computation that such
    a pair equals exactly
    ``cap-colour(1,1,α) >> cup-colour(1,1,β)`` (a generalized, phase-carrying
    cap/cup snake — a corollary of Hopf/strong-complementarity via bending)."""
    import discopy.quantum.zx as zx
    from fractions import Fraction

    from ehyp.core import ZX_ABSORBED
    from ehyp.functors import forward_replay

    W = zx.PRO(1)
    theory = _zx_5354_axioms()
    rhs = zx.Id(W)

    def lhs(a, b):
        # Wiring matches teleport-state-zx.tikz / paper.pdf p.31: the EXTERNAL
        # input (state to teleport) feeds the CNOT TARGET (X15), not the
        # control; the CONTROL (Z13) is fed by one leg of the Bell pair.
        a, b = Fraction(a), Fraction(b)
        Bell = zx.Z(0, 2, 0)
        Z13 = zx.Z(1, 2, 0)
        X15 = zx.X(2, 1, 0)
        Xeff_a = zx.X(1, 0, a * Fraction(1, 2))
        Xeff_b = zx.X(1, 0, b * Fraction(1, 2))
        Zcorr = zx.Z(1, 1, b * Fraction(1, 2))
        Xcorr = zx.X(1, 1, a * Fraction(1, 2))
        I = zx.Id(W)
        return (
            (I @ Bell)
            >> (I @ Z13 @ I)
            >> (X15 @ I @ I)
            >> (Xeff_a @ zx.H @ Zcorr)
            >> (Xeff_b @ Xcorr)
        )

    verdicts = []
    for a in (0, 1):
        for b in (0, 1):
            out = prove(lhs(a, b), rhs, theory, doctrine=ZX_ABSORBED, fuel=64, proofs=True)
            chain = forward_replay(theory, lhs(a, b), rhs, enrichment=ZX_ABSORBED, max_steps=64)
            verdicts.append(out.verdict and chain.verified)
    assert all(verdicts), f"teleportation should prove for all (a,b): {verdicts}"
