"""
``ehyp.functors.proof_replay`` — the proof as a destructive reduction
(alifib "proof is a rewrite path"), with typed steps.

The proof of ``L ≡ R`` is rendered as a single-path reduction ``L = D₀ → D₁ → … → Dₙ``
on a fresh ``add=OFF`` carrier, where each step is either:

  * a ``"rule"`` step — an explicit theory-rule firing (``TheoryMatcher.
    rewrite_once``: delete the matched redex ``μ*L``, glue the derived ``μ*R`` —
    SEMANTICS §6.3, destructive DPO). Checked by destructive re-derivation and by
    re-instantiation under μ (``make_ruleapp_checker``); to Lean it is ``rw [name]``.
  * a ``"structural"`` step — an absorbed structural law the carrier/discopy quotients
    by (spider fusion, swap, snake, interchange). It is "trivial": the two sides are
    hypergraph-equal by construction, and Lean discharges it with a coherence tactic
    (``simp``/``coherence``/``rfl``).

Which equations are explicit vs structural is set by the carrier (the enrichment's
absorb policy), not by a second code path: the same spider law fires as a ``"rule"`` on
a ``SYMMETRIC`` carrier (nothing absorbs it) and is a ``"structural"`` fusion on a
``FROBENIUS`` carrier (the canonizer absorbs it).

Because a destructive store holds exactly one current term, ``extract_to_diagram`` is
unambiguous — the rendered chain is the reduction, ``verified`` is the reduction
reaching ``R``. The egg-style additive-LCA ``carrier.explain`` stays as the formal
equality certificate (``verify_proof``); this reduction is the readable,
destructive-rewrite witness — the two reference modes (LCA + reduction) over
one ``ProofTree``/verify surface.

Cite: SEMANTICS §6.3 (destructive DPO); ``[alifib]`` (proof-producing destructive);
the predecessor prototype (not published; replay → calc).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class ReplayStep:
    """One step of the reduction. ``kind`` ∈ {``"start"``, ``"rule"``,
    ``"structural"``}; ``label`` is the rule name (rule step) or the absorbed law
    (structural step); ``diagram`` is the term REACHED after this step."""
    kind: str
    label: str
    diagram: Any


@dataclass
class ReplayChain:
    """The reconstructed reduction: ``steps`` (first is the ``"start"`` = lhs);
    ``verified`` is True iff the destructive reduction reached a diagram equal (as a
    hypergraph) to the goal RHS; ``reached`` is the final diagram."""
    steps: list[ReplayStep]
    verified: bool
    reached: Any


def _is_zx_diagram(d) -> bool:
    """True for a ``discopy.quantum.zx`` diagram (the ZX PROP)."""
    try:
        import discopy.quantum.zx as zx
        return isinstance(d, zx.Diagram)
    except Exception:
        return False


def _zx_canon(d):
    """A ZX diagram with every spider phase canonicalised to an exact rational mod 1
    (discopy full-turn units), so ``==`` is phase-numeric: the reconstructed
    ``Z(¾)`` (an exact `Fraction`) equals a user-authored ``Z(0.75)`` (a float) —
    discopy's own ``==`` compares phases by name string (``"3/4" != "0.75"``) and would
    spuriously differ. Structure/layout is compared as-is (no more strict than the raw
    ``==`` it replaces)."""
    import discopy.quantum.zx as zx

    from ehyp.functors._phase import _to_fraction

    res = zx.Id(zx.PRO(len(d.dom)))
    width = len(d.dom)
    for box, off in zip(d.boxes, d.offsets):
        nb = box
        ph = getattr(box, "phase", None)
        if ph is not None and isinstance(box, (zx.Z, zx.X)):
            nb = type(box)(len(box.dom), len(box.cod), _to_fraction(ph) % 1)
        left, right = off, width - off - len(box.dom)
        res = res >> (zx.Id(zx.PRO(left)) @ nb @ zx.Id(zx.PRO(right)))
        width = left + len(nb.cod) + right
    return res


def _hypergraph_eq(a, b) -> bool:
    """Diagram equality up to wiring iso.

    For non-ZX (frobenius/monoidal) diagrams discopy's hypergraph normal form is
    faithful — it quotients only by the structural (Frobenius/naturality) laws the
    carrier also absorbs — so we compare ``to_hypergraph()``.

    For ZX diagrams it is unsound: ``zx.Diagram.to_hypergraph()`` forgets spider
    colour and phase (``Z.to_hypergraph() == X.to_hypergraph()`` and ``Z(0).hg ==
    Z(.5).hg`` both hold — the ZX hypergraph carries no box data). Comparing via it
    would declare every same-boundary ZX pair equal — a false positive that hides the
    rewrite (bialgebra's L and R would read equal ⇒ the reduction shows no step) and
    would "verify" a false ZX equation. So for ZX we compare colour+phase-aware via
    strict discopy ``==`` on the canonical extraction layout: no false
    positives; a pure layout difference is a safe false negative (``verified=False`` =
    "the reduction did not visibly reach R"), not an unsound pass."""
    if _is_zx_diagram(a) or _is_zx_diagram(b):
        try:
            return _zx_canon(a) == _zx_canon(b)
        except Exception:
            return False
    try:
        if a.to_hypergraph() == b.to_hypergraph():
            return True
    except Exception:
        try:
            if a == b:
                return True
        except Exception:
            pass
    # Category-neutral structural fallback: the extractor rebuilds a ``frobenius``
    # diagram, but a compact/rigid goal is a ``discopy.compact`` diagram — same structure,
    # different discopy category, so ``to_hypergraph``/``==`` read unequal (frob.Id(A) vs
    # compact.Id(A)). After a snake yank the reduced term is cup/cap-free, so compare by
    # (boundary object names, box name+arity, offsets) — as strict as ``==`` minus the
    # category class, so it never false-positives.
    return _structural_eq(a, b)


def _structural_eq(a, b) -> bool:
    """Category-NEUTRAL diagram equality: same boundary object names, same box
    (name, arity) sequence, same offsets. Rescues a frobenius-extraction vs a
    compact/rigid goal without loosening equality (matches discopy ``==`` up to the
    category class)."""
    def names(ty):
        return tuple(str(getattr(o, "name", o)) for o in ty.inside)

    def boxes(d):
        return tuple((getattr(bx, "name", ""), len(bx.dom), len(bx.cod)) for bx in d.boxes)

    try:
        return (names(a.dom) == names(b.dom) and names(a.cod) == names(b.cod)
                and boxes(a) == boxes(b) and tuple(a.offsets) == tuple(b.offsets))
    except Exception:
        return False


def _build_destructive_carrier(theory, enrichment):
    """Fresh ``add=OFF`` carrier with ``theory`` lowered and its matcher built (matcher
    + program cells + ac ops set up exactly as ``prove`` does, minus additive saturation)."""
    from dataclasses import replace as _replace

    from ehyp.core import Carrier
    from ehyp.functors import compile_matcher, lower_theory

    enr = _replace(enrichment, add=False) if getattr(enrichment, "add", True) else enrichment
    carrier = Carrier(theory, enrichment=enr, proofs=False)
    carrier._store.hashcons = enr.hashcons
    theory_gid = lower_theory(carrier, theory)
    kernel = compile_matcher(carrier, theory_gid)
    return carrier, kernel


# The canonizer → replay-label map (structural steps in a destructive reduction).
_CANON_LABEL = {"SpiderFusion": "spider fusion",
                "PiCommute": "π-commute",
                "SnakeYank": "snake yank"}


def _destructive_step(carrier, kernel, reducing) -> tuple[str, str] | None:
    """ONE destructive reduction step ON THE CARRIER (add=OFF) — the single carrier-based
    destructive engine shared by ``saturate_destructive`` and ``forward_replay``.
    Destructive is nothing but the carrier's data structure with additive mode OFF: fire a
    size-reducing rule (``rewrite_once`` deletes the redex), else the variadic colour-change
    rule, else a structural canonizer (``run_destructive``) — all mutating ``carrier._store``
    in place. Returns ``(kind, label)`` of the step taken, or ``None`` at a normal form. NOT
    a diagram rewrite engine — every step is a carrier mutation."""
    from ehyp.functors.carrier_matcher._variadic import fire_variadic_colour_change

    rules = kernel.walk.rules
    for ri in reducing:                              # size-reducing rule (redex delete)
        if kernel.rewrite_once(carrier, ri) is not None:
            return "rule", rules[ri].name
    for from_op, to_sym, conj_op in kernel._variadic_cc_rules(carrier):  # variadic colour-change
        if fire_variadic_colour_change(carrier, from_op, to_sym, conj_op, destructive=True):
            return "rule", "color_change"
    for c in carrier._enrichment.canonizers:         # absorbed structural law
        if c.run_destructive(carrier._store) > 0:
            return "structural", _CANON_LABEL.get(type(c).__name__, "structural")
    return None


def forward_replay(theory, lhs, rhs, *, enrichment,
                   max_steps: int = 64) -> ReplayChain:
    """Reduce ``lhs`` to ``rhs`` by a destructive, size-reducing reduction and
    return the step-by-step chain — the alifib "proof is a rewrite path" witness.

    Each step is a real in-place rewrite: a size-reducing theory rule
    (``rewrite_once``: delete the matched redex, glue the derived RHS) or one batch of
    destructive spider fusion (``fuse_spiders(…, destructive=True)``: collapse connected
    components, delete the originals). After each step we ``extract_to_diagram`` the
    single current term (the destructive store is monogamous, so extraction is exact
    and faithfully typed). ``verified`` is True iff the reduction reaches ``rhs``.

    This is independent of ``carrier.explain``: the additive e-graph merges everything
    equal, so the LCA path between the goal legs is often the trivial congruence (both
    sides are the same fused spider over shared inputs), which hides the f-involution +
    fusion that actually did the work. The destructive reduction surfaces them — it is
    the readable, rewrite-checkable half; ``explain`` is the egg
    certificate half.

    The rule orientation is Knuth–Bendix (size-reducing only) so the ``_bwd``
    expansions of an equation cannot diverge (a destructive normal form only shrinks).
    """
    import copy as _copy

    from ehyp.functors.carrier_diagram import extract_to_diagram
    from ehyp.functors.diagram_carrier import lower

    carrier, kernel = _build_destructive_carrier(theory, enrichment)

    dom: list[int] = []
    cod_a = lower(carrier, lhs, dom_out=dom, share_by="occurrence")
    cod = [int(w) for w in cod_a]

    rules = kernel.walk.rules
    # Redundant-after-canon rules are the canonizer's job, not a firing rule's: under an
    # enrichment whose canonizer absorbs the law (a compact-closed snake under `SnakeYank`,
    # a spider law under `SpiderFusion`), the explicit rule collapses to ``LHS≡RHS`` and
    # must be skipped so the structural canonizer is the sole path (mirrors the additive
    # `run`, where such a rule proposes no merge). Without this the effect-closed
    # LHS (the reader's effect closure) would let a redundant snake rule fire and preempt
    # the "snake yank" canonizer step. Under MONOIDAL (no canonizer) the same rule is not
    # redundant → it fires (the axiom proves the snake).
    from ehyp.functors.diagram_carrier import _rule_is_redundant_after_canon
    redundant = {r.name for r in theory.rules
                 if _rule_is_redundant_after_canon(carrier, r)}
    reducing = [i for i, rw in enumerate(rules)
                if len(rw.rhs_conjuncts) < len(rw.lhs_conjuncts)
                and rw.name not in redundant]
    chain: list[ReplayStep] = [ReplayStep("start", "start", lhs)]
    reached = lhs

    # Reduce to a NORMAL FORM (until nothing fires) — NOT merely until the term
    # hypergraph-equals the RHS: discopy's frobenius hypergraph already quotients by
    # spider fusion (so ``μ;δ`` and ``S(2,2)`` compare equal from the start), and we
    # want the fusion STEP shown, not skipped.
    for _ in range(max_steps):
        goal_reaching = False
        step = _destructive_step(carrier, kernel, reducing)   # (1) the ONE carrier engine
        kind, label = step if step is not None else (None, None)
        if kind is None and not _hypergraph_eq(reached, rhs):
            # (2) GOAL-REACHING rule: a same-size / expanding axiom (monoid_assoc,
            # frobenius_law, …) that CLOSES the goal. On a lower doctrine where the
            # spider laws are explicit, this is how `frobenius` proves by EXPLICIT
            # firings. Trial each rule on a copy CARRIER (``rewrite_once`` mutates the
            # carrier in place); adopt the one whose reduced term MATCHES the target R.
            for ri in range(kernel.n_rules):
                if rules[ri].name in redundant:
                    continue                          # canonizer's job, not a firing rule
                trial = _copy.copy(carrier)
                if (kernel.rewrite_once(trial, ri) is not None
                        and _hypergraph_eq(extract_to_diagram(trial, dom, cod), rhs)):
                    carrier = trial
                    kind, label = "rule", rules[ri].name
                    goal_reaching = True
                    break
        if kind is None:
            break                                     # normal form reached
        reached = extract_to_diagram(carrier, dom, cod)
        chain.append(ReplayStep(kind, label, reached))
        # STOP after a GOAL-REACHING (branch 3) firing: that branch adopts a rule ONLY
        # when the trial already reaches R, so we are AT the goal — terminal. Without
        # this an EXPANDING equation OSCILLATES: its ``_bwd`` orientation is SIZE-
        # REDUCING (RHS fewer cells), so the NEXT round's step (1) fires it to UNDO the
        # ``_fwd`` step, and the two alternate to ``max_steps`` (bialgebra: fwd→bwd→…).
        # We do NOT stop on a mere hypergraph-equality after a reducing/canonizer step:
        # discopy's frobenius hypergraph quotients spider fusion, so a web hypergraph-
        # equals S(n,n) BEFORE the structural fusion step is shown — that flow must run
        # on to the literal normal form (test_forward_replay_web_shows_rule_then_
        # structural_fusion). Only the goal-reaching branch is terminal.
        if goal_reaching:
            break

    return ReplayChain(steps=chain, verified=_hypergraph_eq(reached, rhs),
                       reached=reached)


def saturate_destructive(carrier, theory_gid, *, max_steps: int = 256) -> dict:
    """[SEMANTICS §6.3 — destructive WRITE, ``add=OFF``] Reduce to a normal form
    by the same carrier-based destructive engine ``forward_replay`` uses
    (``_destructive_step``: a size-reducing rule / variadic colour-change / a structural
    canonizer, all mutating ``carrier._store``), until no step fires. Destructive is the
    carrier with additive mode off — not a separate reducer. Returns
    ``{steps, reached_normal_form}``.

    Confluence is the theory's responsibility; this only reduces, it does not check it."""
    from ehyp.functors.carrier_matcher import compile_matcher

    kernel = compile_matcher(carrier, theory_gid)
    # Size-reducing orientation: a destructive normal form only ever shrinks the term, so fire
    # only size-reducing rules (RHS fewer cells than LHS) — an equation's inflationary
    # ``_bwd`` direction would diverge (standard Knuth–Bendix orientation).
    reducing = [
        ri for ri, rw in enumerate(kernel.walk.rules)
        if len(rw.rhs_conjuncts) < len(rw.lhs_conjuncts)
    ]
    steps = 0
    for _ in range(max_steps):
        if _destructive_step(carrier, kernel, reducing) is None:
            return {"steps": steps, "reached_normal_form": True}
        steps += 1
    return {"steps": steps, "reached_normal_form": False}


__all__ = ["ReplayStep", "ReplayChain", "forward_replay", "saturate_destructive"]
