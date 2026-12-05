# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``ribbon`` doctrine integration notebook.

Witnesses the ribbon doctrine: pivotal + balanced (twist + braid + duals coherently).

``ehyp.theories.ribbon`` is a stub (the pivotal theory unchanged; no braid or twist
laws), so this notebook only exercises the inherited fragment: the representative
theorem (monoidal associativity) proves by pure congruence closure (REBUILD), zero
rule firings, and the planar snake proves by wire bending. Cell bodies delegate to
``tests._notebook`` helpers so the per-doctrine narrative stays inline.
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

_AXIOMS_MODULE = "ehyp.theories.ribbon"
_TITLE = "Ribbon doctrine"
_BLURB = "pivotal + balanced (twist + braid + duals coherently)"
_HAS_ABSORPTION = True

__generated_with = "0.23.9"
app = marimo.App(width="medium")

def test_representative():
    """Representative cell — single-mode (no absorption for this doctrine)."""
    return representative_theorem(_AXIOMS_MODULE, absorbed=False)


def test_snake_yanking():
    """The snake `(id⊗η);(ε⊗id) = id` — the planar duals fragment of a ribbon
    category. Proved by construction (cup/cap = wire bending). Ribbon is
    not absorbed overall (the braid σ²≠1 and the twist θ are genuine cells) — only
    this planar snake is. Cite: `[selinger]` (ribbon/tortile)."""
    import discopy.ribbon as rb

    from ehyp.core import RIBBON
    from tests._harness import prove
    A = rb.Ty("A")
    snake = (rb.Id(A) @ rb.Cap(A.r, A)) >> (rb.Cup(A, A.r) @ rb.Id(A))
    out = prove(snake, rb.Id(A), load_axioms(_AXIOMS_MODULE),
                doctrine=RIBBON, fuel=16)
    assert out.verdict is True and out.matches == 0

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
