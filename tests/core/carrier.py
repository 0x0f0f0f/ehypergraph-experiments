# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""Carrier conformance notebook.

**Theorem suite** — `ehyp.core.Carrier` duck-types a discopy category
in the abstract sense and satisfies the category laws *up to e-graph equality*
(`.equiv()`, not `==`). Each law is witnessed by interning both sides as discopy
composites (sharing the boundary) and proving them congruent — the silent-
fragment path.

T1–T4 and T6 prove by pure congruence with zero rule firings; T5 checks that
`Carrier.union` absorbs the other carrier's store.

Structure (per ARCHITECTURE.md §8a): module-level ``test_*`` are the pytest
entry points; ``@app.cell`` cells are the marimo display.
"""
from __future__ import annotations

import marimo

__generated_with = "0.23.9"
app = marimo.App(width="medium")


# ─── pytest entry points (module-level; self-contained) ─────────────────────

def _boxes():
    from discopy.monoidal import Box, Id, Ty
    return Box, Id, Ty


def test_identity_left():
    """T1.L — ``id_A ; f ≅ f`` by congruence (0 firings)."""
    from ehyp.theories.monoidal import axioms
    from tests._harness import prove
    Box, Id, Ty = _boxes()
    A, B = Ty("A"), Ty("B")
    f = Box("f", A, B)
    out = prove(Id(A) >> f, f, axioms, doctrine=None, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_identity_right():
    """T1.R — ``f ; id_B ≅ f``."""
    from ehyp.theories.monoidal import axioms
    from tests._harness import prove
    Box, Id, Ty = _boxes()
    A, B = Ty("A"), Ty("B")
    f = Box("f", A, B)
    out = prove(f >> Id(B), f, axioms, doctrine=None, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_then_associative():
    """T2 — ``(f;g);h ≅ f;(g;h)`` up to e-graph equality."""
    from ehyp.theories.monoidal import axioms
    from tests._harness import prove
    Box, _Id, Ty = _boxes()
    A, B, C, D = (Ty(s) for s in "ABCD")
    f, g, h = Box("f", A, B), Box("g", B, C), Box("h", C, D)
    out = prove((f >> g) >> h, f >> (g >> h), axioms, doctrine=None, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_tensor_interchange():
    """T3 — ``(p⊗q);(r⊗s) ≅ (p;r)⊗(q;s)`` (bifunctoriality)."""
    from ehyp.theories.monoidal import axioms
    from tests._harness import prove
    Box, _Id, Ty = _boxes()
    A, B, C, D, E, F = (Ty(s) for s in "ABCDEF")
    p, q = Box("p", A, B), Box("q", C, D)
    r, s = Box("r", B, E), Box("s", D, F)
    out = prove((p @ q) >> (r @ s), (p >> r) @ (q >> s), axioms, doctrine=None, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_dom_cod_typing():
    """T4 — the extracted diagram's boundary ARITY round-trips."""
    from ehyp.core import MONOIDAL, Carrier
    from ehyp.functors import extract_diagram
    from ehyp.functors.diagram_carrier import lower
    Box, _Id, Ty = _boxes()
    A, B = Ty("A"), Ty("B")
    f = Box("f", A, B)
    c = Carrier(enrichment=MONOIDAL)
    frame = lower(c, f)
    d = extract_diagram(c, int(frame[0]))
    assert len(d.dom) == len(f.dom)
    assert len(d.cod) == len(f.cod)


def test_union_homomorphism():
    """T5 — ``union`` absorbs the other carrier's store: ``c1`` holds ``f``,
    ``c2`` holds ``g``; after ``c1.union(c2)`` the merge contains both cells."""
    from ehyp.core import MONOIDAL, Carrier
    from ehyp.functors.diagram_carrier import lower
    Box, _Id, Ty = _boxes()
    A, B = Ty("A"), Ty("B")
    c1 = Carrier(enrichment=MONOIDAL)
    c2 = Carrier(enrichment=MONOIDAL)
    lower(c1, Box("f", A, B))
    lower(c2, Box("g", A, B))
    merged = c1.union(c2)
    assert merged.stats().n_cells_by_grade.get(1, 0) == 2   # f AND g absorbed


def test_adequacy_ablation():
    """T6 — the representative monoidal law proves with **0 rule firings**
    (silent in the cospan substrate)."""
    from ehyp.theories.monoidal import axioms
    from tests._harness import prove
    rep = axioms.rules[0]
    out = prove(rep.lhs, rep.rhs, axioms, doctrine=None, fuel=16)
    assert out.verdict is True and out.matches == 0


# ─── marimo display cells ────────────────────────────────────────────────────

@app.cell
def _imports():
    import marimo as mo
    return (mo,)


@app.cell
def _intro(mo):
    intro = mo.md(r"""
    # The ``Carrier`` duck-types a discopy category (up to e-graph equality)

    Each law is witnessed by interning both sides as discopy composites that
    share their boundary, then checking ``equiv`` after a congruence rebuild —
    **zero rule firings** (the laws are silent in the cospan substrate).

    - **T1** identity · **T2** ``;`` assoc · **T3** ``⊗`` interchange ·
      **T4** ``dom``/``cod`` arity · **T5** ``union`` absorbs stores ·
      **T6** adequacy (0 firings)
    """)
    return (intro,)


@app.cell
def _results(mo):
    from ehyp.theories.monoidal import axioms
    from tests._harness import prove
    rep = axioms.rules[0]
    out = prove(rep.lhs, rep.rhs, axioms, doctrine=None, fuel=16)
    disp = mo.md(
        f"### Representative law ``{rep.name}``\n\n"
        f"- verdict: **{'✓ proved' if out.verdict else '✗'}**\n"
        f"- rounds: **{out.rounds}** · rule firings: **{out.matches}** "
        f"(0 ⇒ absorbed by congruence)"
    )
    return (disp,)


if __name__ == "__main__":
    app.run()
