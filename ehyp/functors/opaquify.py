"""
``ehyp.functors.opaquify`` — Enrichment Descent via ``opaquify`` (SEMANTICS §10.6).

An invertible diagram endofunctor ``F_c`` that renames a doctrine's **structural
generators** (the spiders / cups / caps a canonizer absorbs) into **opaque boxes**,
leaving wires, swaps and non-structural generators alone. Under ``F_c`` the
canonizer can no longer silently fuse the structure, so re-proving ``F_c(A) ≟
F_c(B)`` under ``F_c(relevant_subtheory)`` forces the explicit axioms to fire — a
granular proof of the same equation (SEMANTICS §10.6). ``F_c`` has a retraction
``de_opaquify`` (``F_c⁻¹ ∘ F_c = id`` on the relevant fragment), so a sub-proof
lifts back along it.

The opaque box is a functorial box in the sense of `[tiurin-2025-e-graphs-bindings]`
(an opaque relabelled generator) — not the ``⊥`` e-box of the nondeterministic join,
which is not shipped (SEMANTICS §3.5); the
restricted sub-theory is Rossel's ``egg_basket`` (`[rossel-2026-pen-paper-eqsat-lean]`);
the abstract-into-one-symbol-then-rebuild loop is E-Stitch (`[gupta-2026-e-stitch]`).

Pure diagram/theory layer — no numpy, no carrier. The Theorem seam
(``tests/_theorem.py``) and ``Proof.descend`` (via ``proof_render``) call it.
"""
from __future__ import annotations

from discopy import symmetric

# the opaque-name delimiters — a structural box ``Spider(2,1,X)`` becomes an
# opaque box named ``⟦Spider|2→1⟧`` (invertible: kind + dom/cod arity + phase).
_L, _R = "⟦", "⟧"


def _sym_ty(ty) -> symmetric.Ty:
    """Map any discopy Ty into a plain ``symmetric.Ty`` (by object name)."""
    return symmetric.Ty(*[str(getattr(o, "name", o)) for o in ty.inside])


def _is_swap(box) -> bool:
    return type(box).__name__ in ("Swap", "Braid")   # wire permutations — kept


def _opaque_name(box) -> str:
    kind = type(box).__name__
    phase = getattr(box, "phase", None)
    tail = "" if phase is None else f"|φ={phase}"
    return f"{_L}{kind}|{len(box.dom)}→{len(box.cod)}{tail}{_R}"


def opaquify(diagram, opaque_kinds: frozenset[str]):
    """The endofunctor ``F_c``: rebuild ``diagram`` in ``symmetric``, relabelling
    every box whose kind ∈ ``opaque_kinds`` to an opaque ``Box`` (structure hidden),
    keeping swaps as swaps and every other box under its own name."""
    result = symmetric.Id(_sym_ty(diagram.dom))
    for box, off in zip(diagram.boxes, diagram.offsets):
        cod = result.cod
        dom_n = len(box.dom)
        if _is_swap(box):
            new = symmetric.Swap(_sym_ty(box.dom[:1]), _sym_ty(box.dom[1:]))
        else:
            name = _opaque_name(box) if type(box).__name__ in opaque_kinds else box.name
            new = symmetric.Box(name, _sym_ty(box.dom), _sym_ty(box.cod))
        left = symmetric.Id(cod[:off])
        right = symmetric.Id(cod[off + dom_n:])
        result = result >> (left @ new @ right)
    return result


def is_opaque(box) -> bool:
    """Whether a box was produced by :func:`opaquify` (for ``de_opaquify``)."""
    return isinstance(getattr(box, "name", None), str) and box.name.startswith(_L)


def de_opaquify_name(name: str) -> tuple[str, int, int]:
    """The retraction on names: ``⟦Spider|2→1⟧`` → ``("Spider", 2, 1)``. The kind +
    arity recover the structural generator (F_c⁻¹ on the relevant fragment)."""
    body = name[len(_L):-len(_R)]
    kind, _, rest = body.partition("|")
    arity = rest.split("|", 1)[0]
    n, _, m = arity.partition("→")
    return kind, int(n), int(m)


def relevant_subtheory(theory, opaque_kinds: frozenset[str]):
    """The ``egg_basket`` for these generators: the theory's rules that MENTION a
    structural generator, each ``opaquify``-ed — a smaller, granular axiom bag. No
    flag table: it is DISCOVERED by scanning each rule's diagrams for the kinds."""
    from ehyp.rewrite import Rule, theory as _theory

    def _mentions(diagram) -> bool:
        return any(type(b).__name__ in opaque_kinds for b in diagram.boxes)

    rules = []
    for r in theory.rules:
        if _mentions(r.lhs) or _mentions(r.rhs):
            rules.append(Rule(
                opaquify(r.lhs, opaque_kinds), opaquify(r.rhs, opaque_kinds),
                name=r.name, equiv=getattr(r, "equiv", True)))
    return _theory(*rules, name=f"{theory.name}|opaque")


def enrichment_opaque_generators(enrichment) -> frozenset[str]:
    """The structural generators the enrichment's canonizers absorb — the union of
    each rung's ``opaque_generators``. Empty ⇒
    opaquify does not apply (no structure to hide)."""
    out: set[str] = set()
    for c in getattr(enrichment, "canonizers", ()):
        out |= c.opaque_generators()
    return frozenset(out)


def absorbed_rules(enrichment, sub) -> list:
    """The canonizer's absorbed law, re-emitted as explicit firing rules over the opaque
    boxes ("fire, not absorb"). A cocommutative spider rung
    (``wire_symmetry.reorders``) absorbs leg permutation as a multiset; once the spider is an
    opaque box at the SYMMETRIC rung it is no longer cocommutative, so the descended proof
    must fire commutativity explicitly. Emit ``Swap ; S(2,1) = S(2,1)`` and ``S(1,2) ; Swap
    = S(1,2)`` for every opaque spider box present in ``sub`` (matched by exact name+phase,
    so no object/phase guesswork). Reordering-free rungs (snake/cup-cap) emit nothing —
    their coherence is already a stated axiom. Returns a list of ``Rule``."""
    from ehyp.rewrite import Rule

    if not any(getattr(getattr(c, "wire_symmetry", None), "reorders", False)
               for c in getattr(enrichment, "canonizers", ())):
        return []
    mul: dict[str, object] = {}
    com: dict[str, object] = {}
    for r in sub.rules:
        for d in (r.lhs, r.rhs):
            for b in d.boxes:
                if not is_opaque(b):
                    continue
                if len(b.dom) == 2 and len(b.cod) == 1:
                    mul[b.name] = b
                elif len(b.dom) == 1 and len(b.cod) == 2:
                    com[b.name] = b
    out = []
    for b in mul.values():                                   # μ cocommutativity
        sw = symmetric.Swap(b.dom[:1], b.dom[1:])
        out.append(Rule(sw >> b, b, name=f"absorbed_comm[{b.name}]"))
    for b in com.values():                                   # δ cococommutativity
        sw = symmetric.Swap(b.cod[:1], b.cod[1:])
        out.append(Rule(b >> sw, b, name=f"absorbed_cocomm[{b.name}]"))
    return out


__all__ = [
    "opaquify", "de_opaquify_name", "is_opaque", "relevant_subtheory",
    "enrichment_opaque_generators", "absorbed_rules",
]
