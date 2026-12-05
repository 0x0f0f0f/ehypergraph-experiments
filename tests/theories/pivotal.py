# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``pivotal`` doctrine integration notebook.

Witnesses the pivotal doctrine: rigid + pivot iso A^l ≅ A^r.

The representative theorem (monoidal associativity, inherited by every doctrine)
is silent in the cospan substrate — it proves by pure congruence closure
(REBUILD), zero rule firings. The snake proves by wire bending; the pivot-inverse
axiom fires through the matcher. Cell bodies delegate to ``tests._notebook``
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

_AXIOMS_MODULE = "ehyp.theories.pivotal"
_TITLE = "Pivotal doctrine"
_BLURB = "rigid + pivot iso A^l ≅ A^r"
_HAS_ABSORPTION = True

__generated_with = "0.23.9"
app = marimo.App(width="medium")

def test_representative():
    """Representative cell — single-mode (no absorption for this doctrine)."""
    return representative_theorem(_AXIOMS_MODULE, absorbed=False)


def test_snake_yanking():
    """The snake `(id⊗η);(ε⊗id) = id`, inherited from the rigid fragment. A
    pivotal category is rigid with a pivot ``A^l ≅ A^r``; the snake proves the
    same way (cup/cap = wire bending, 0 cells). Cite: `[selinger]` (pivotal)."""
    import discopy.pivotal as pv

    from ehyp.core import PIVOTAL
    from tests._harness import prove
    A = pv.Ty("A")
    snake = (pv.Id(A) @ pv.Cap(A.r, A)) >> (pv.Cup(A, A.r) @ pv.Id(A))
    out = prove(snake, pv.Id(A), load_axioms(_AXIOMS_MODULE),
                doctrine=PIVOTAL, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_pivot_inverse_fires():
    """The pivotal axiom `PIVOT_INVERSE` — the double-dual pivot is an
    isomorphism — fires through the matcher (matches>0). The cup/cap and
    pivot generators are type-erased (`_generator_op_sym`), so the rule patterns
    match the concrete instances. Cite: `[selinger]` (pivotal)."""
    from ehyp.functors import enrichment_for
    from ehyp.theories.pivotal import PIVOT_INVERSE
    from tests._harness import prove
    out = prove(PIVOT_INVERSE.lhs, PIVOT_INVERSE.rhs, load_axioms(_AXIOMS_MODULE),
                doctrine=enrichment_for(PIVOT_INVERSE.lhs), fuel=16, proofs=False)
    assert out.verdict is True and out.matches > 0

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
