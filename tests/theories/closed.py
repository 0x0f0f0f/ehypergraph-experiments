# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``closed`` doctrine integration notebook.

Witnesses the closed doctrine: + internal hom [A,B] with curry/eval.

The representative theorem (monoidal associativity) is silent in the cospan
substrate (congruence, zero firings). ``test_eval_triangle_fires`` is the
curry/eval universal property, a firing law proved through the matcher. Cell
bodies delegate to ``tests._notebook`` helpers so the per-doctrine narrative
stays inline.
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

_AXIOMS_MODULE = "ehyp.theories.closed"
_TITLE = "Closed doctrine"
_BLURB = "+ internal hom [A,B] with curry/eval"
_HAS_ABSORPTION = False

__generated_with = "0.23.9"
app = marimo.App(width="medium")

def test_representative():
    """Representative cell — single-mode (no absorption for this doctrine)."""
    return representative_theorem(_AXIOMS_MODULE, absorbed=False)


def test_eval_triangle_fires():
    """`(Λ(h)⊗id_A);ev == h` — the curry/eval universal property. A coarity-1
    firing law (β-reduction): the LHS composite of the curried `h` with `eval`
    rewrites to `h`. Fires through the matcher (matches>0). Cite:
    `[discopy/closed.py]`; the universal property of the internal hom."""
    from ehyp.functors import enrichment_for
    from ehyp.theories.closed import EVAL_TRIANGLE
    from tests._harness import prove
    out = prove(EVAL_TRIANGLE.lhs, EVAL_TRIANGLE.rhs, load_axioms(_AXIOMS_MODULE),
                doctrine=enrichment_for(EVAL_TRIANGLE.lhs), fuel=16, proofs=False)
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
