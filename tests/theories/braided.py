# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``braided`` doctrine integration notebook.

Witnesses the braided doctrine: + braid (σ²≠id) + hexagon + Yang–Baxter.

The representative theorem (monoidal associativity) and the hexagon are silent in
the cospan substrate — they prove by pure congruence closure (REBUILD), zero
firings. Braid naturality (coarity-2, 3-atom) and Yang–Baxter (coarity-3, depth-3,
3-atom) fire through the matcher: the braid op is type-erased so a pattern braid
over type-variables matches a concrete one, while ``is_dagger`` keeps σ≠σ⁻¹
(``test_braid_soundness_guards``). Cell bodies delegate to ``tests._notebook``
helpers so the per-doctrine narrative stays inline.
"""
from __future__ import annotations

import marimo

from tests._notebook import (
    doctrine_draw_md,
    doctrine_intro_md,
    doctrine_theorem_doc_md,
    load_axioms,
    representative_theorem,
)

_AXIOMS_MODULE = "ehyp.theories.braided"
_TITLE = "Braided doctrine"
_BLURB = "+ braid (σ²≠id) + hexagon"
_HAS_ABSORPTION = False

__generated_with = "0.23.9"
app = marimo.App(width="medium")

def test_representative():
    """Representative cell — single-mode (no absorption for this doctrine)."""
    return representative_theorem(_AXIOMS_MODULE, absorbed=False)


def test_hexagon():
    """b_{A,B⊗C} == (b_{A,B}⊗id_C);(id_B⊗b_{A,C}) — the braided hexagon
    coherence: braiding past a composite decomposes into elementary braids.
    Definitional in the cospan substrate (both sides lower to the SAME two
    braid cells), so it proves by congruence — unlike σ²=id, the braid is NOT
    absorbed (σ²≠id, OUT tier; braids are genuine cells). Cite: `[selinger]`
    braided; `[joyal-street]` hexagon."""
    import discopy.braided as br

    from ehyp.core import BRAIDED
    from tests._harness import prove
    A, B, C = br.Ty("A"), br.Ty("B"), br.Ty("C")
    lhs = br.Diagram.braid(A, B @ C)
    rhs = (br.Braid(A, B) @ br.Id(C)) >> (br.Id(B) @ br.Braid(A, C))
    out = prove(lhs, rhs, load_axioms(_AXIOMS_MODULE), doctrine=BRAIDED, fuel=16)
    assert out.verdict is True


def test_yang_baxter_fires():
    """The Yang–Baxter / braid relation `(β⊗id);(id⊗β);(β⊗id) ==
    (id⊗β);(β⊗id);(id⊗β)` is a firing law: σ²≠id forbids the
    frame-permutation absorption that proves the SYMMETRIC version, so the two
    sides are distinct braid-cell sequences related only by firing the braid
    relation (a defining Artin relation, `[guiraud]` App. C — an axiom here). This
    exercises the matcher on a coarity-3, depth-3, multi-atom rule: the
    pattern braids match the concrete instance because the braid op is type-erased
    (``diagram_carrier._braid_op_sym``; a pattern ``Braid(?A,?B)`` over type-vars
    matches ``Braid(C,D)``), while ``is_dagger`` keeps σ≠σ⁻¹ (see the negative
    controls below). Cite: `[joyal-street]`; `[delpeuch-vicary]` (braid eqsat is
    unknot-hard)."""
    import discopy.braided as br

    from ehyp.core import BRAIDED
    from tests._harness import prove
    A, B, C = br.Ty("A"), br.Ty("B"), br.Ty("C")
    lhs = ((br.Braid(A, B) @ br.Id(C)) >> (br.Id(B) @ br.Braid(A, C))
           >> (br.Braid(B, C) @ br.Id(A)))
    rhs = ((br.Id(A) @ br.Braid(B, C)) >> (br.Braid(A, C) @ br.Id(B))
           >> (br.Id(C) @ br.Braid(A, B)))
    out = prove(lhs, rhs, load_axioms(_AXIOMS_MODULE),
                doctrine=BRAIDED, fuel=16, proofs=False)
    assert out.verdict is True and out.matches > 0   # FIRES the braid relation


def test_braid_naturality_fires():
    """`(f⊗g);β == β;(g⊗f)` — braid naturality fires (matches>0): a coarity-2,
    3-atom rule (two boxes + a braid), proved by rewriting (not congruence).
    Cite: `[joyal-street]`."""
    import discopy.braided as br

    from ehyp.core import BRAIDED
    from tests._harness import prove
    A, B, C = br.Ty("A"), br.Ty("B"), br.Ty("C")
    f, g = br.Box("f", A, B), br.Box("g", C, A)
    lhs = (f @ g) >> br.Braid(B, A)
    rhs = br.Braid(A, C) >> (g @ f)
    out = prove(lhs, rhs, load_axioms(_AXIOMS_MODULE),
                doctrine=BRAIDED, fuel=16, proofs=False)
    assert out.verdict is True and out.matches > 0


def test_braid_soundness_guards():
    """NEGATIVE CONTROLS — the type-erased braid op MUST NOT over-identify: σ²≠id
    (the defining braided property), a braid is not the identity, and σ≠σ⁻¹ (the
    ``is_dagger`` bit is kept in the op key). If any of these flipped to True the
    type-erasure (or YB firing) would be unsound. Cite: `[delpeuch-vicary]`."""
    import discopy.braided as br

    from ehyp.core import BRAIDED
    from tests._harness import prove
    A, B = br.Ty("A"), br.Ty("B")
    thy = load_axioms(_AXIOMS_MODULE)
    sigma_sq = prove(br.Braid(A, B) >> br.Braid(B, A), br.Id(A @ B), thy,
                     doctrine=BRAIDED, fuel=16, proofs=False)
    is_id = prove(br.Braid(A, B), br.Id(A @ B), thy,
                  doctrine=BRAIDED, fuel=16, proofs=False)
    dagger = prove(br.Braid(A, B), br.Braid(A, B).dagger(), thy,
                   doctrine=BRAIDED, fuel=16, proofs=False)
    assert sigma_sq.verdict is False    # σ² ≠ id (braided, not symmetric)
    assert is_id.verdict is False       # a braid is not the identity
    assert dagger.verdict is False      # σ ≠ σ⁻¹  (is_dagger discriminates)

@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _intro(mo):
    intro = mo.md(doctrine_intro_md(
        title=_TITLE, axioms_module=_AXIOMS_MODULE,
        discopy_blurb=_BLURB, has_absorption=_HAS_ABSORPTION,
    ))
    return (intro,)


@app.cell
def _setup():
    axioms = load_axioms(_AXIOMS_MODULE)
    return (axioms,)


@app.cell
def _draw(axioms, mo):
    draw_disp = mo.md(doctrine_draw_md(axioms))
    return (draw_disp,)


@app.cell
def _starting(axioms):
    representative = axioms.rules[0]
    lhs_start = representative.lhs
    rhs_start = representative.rhs
    return (lhs_start, representative, rhs_start)


@app.cell
def _theorem_doc(mo, representative):
    thm_doc = mo.md(doctrine_theorem_doc_md(representative.name))
    return (thm_doc,)


@app.cell
def _display(mo):
    from tests._notebook import doctrine_result_md
    disp = mo.md(doctrine_result_md(_AXIOMS_MODULE))
    return (disp,)


if __name__ == "__main__":
    app.run()
