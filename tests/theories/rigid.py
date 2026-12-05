# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``rigid`` doctrine integration notebook.

Witnesses the rigid doctrine: closed + planar duals.

The representative theorem (monoidal associativity, inherited by every doctrine)
is silent in the cospan substrate — it proves by pure congruence closure
(REBUILD), zero rule firings. The left and right snakes prove by wire bending.
Cell bodies delegate to ``tests._notebook`` helpers so the per-doctrine narrative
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

_AXIOMS_MODULE = "ehyp.theories.rigid"
_TITLE = "Rigid doctrine"
_BLURB = "closed + planar duals"
_HAS_ABSORPTION = True

__generated_with = "0.23.9"
app = marimo.App(width="medium")

def test_representative():
    """Representative cell — single-mode (no absorption for this doctrine)."""
    return representative_theorem(_AXIOMS_MODULE, absorbed=False)


def test_snake_yanking():
    """The snake / zigzag `(id⊗η);(ε⊗id) = id` — the defining adjunction of a
    rigid (autonomous) category. Proved by construction under RIGID: a cap is a
    bent (doubled) wire, a cup a wire union, so the wire yanks straight. Zero
    cells. Rigid is not symmetric — only the planar duals/snakes. Cite:
    `[selinger]` §4 (autonomous)."""
    import discopy.rigid as rg

    from ehyp.core import RIGID
    from tests._harness import prove
    A = rg.Ty("A")
    snake = (rg.Id(A) @ rg.Cap(A.r, A)) >> (rg.Cup(A, A.r) @ rg.Id(A))
    out = prove(snake, rg.Id(A), load_axioms(_AXIOMS_MODULE),
                doctrine=RIGID, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_snake_yanking_right():
    """The right snake `(η⊗id);(id⊗ε) = id` — the other planar adjunction
    (left adjoint ``A.l`` rather than the right adjoint ``A.r``). Rigid has both
    one-sided duals; the right zigzag yanks straight by the same wire-bend
    absorption (a cap unions, a cup bends). Zero cells, zero firings; cod is the
    genuine wire ``A``. Cite: `[selinger]` §4 (autonomous, two-sided duals)."""
    import discopy.rigid as rg

    from ehyp.core import RIGID
    from tests._harness import prove
    A = rg.Ty("A")
    snake = (rg.Cap(A, A.l) @ rg.Id(A)) >> (rg.Id(A) @ rg.Cup(A.l, A))
    out = prove(snake, rg.Id(A), load_axioms(_AXIOMS_MODULE),
                doctrine=RIGID, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_snake_not_absorbed_under_monoidal():
    """Enrichment-gating guard: the snake is NOT structurally ABSORBED under MONOIDAL
    (cups/caps are then genuine cells — no wire-bend canonizer). It still PROVES, but by
    FIRING the explicit ``rigid_snake_L`` axiom (``matches >= 1``), not by zero-firing
    absorption — the contrast with RIGID's ``matches == 0`` IS the gating guard. This is
    the codebase's firing principle: an axiom in the theory fires unless the enrichment's
    canonizer makes it redundant (here there is none). See ``test_snake_yanking``."""
    import discopy.rigid as rg

    from ehyp.core import MONOIDAL
    from tests._harness import prove
    A = rg.Ty("A")
    snake = (rg.Id(A) @ rg.Cap(A.r, A)) >> (rg.Cup(A, A.r) @ rg.Id(A))
    out = prove(snake, rg.Id(A), load_axioms(_AXIOMS_MODULE),
                doctrine=MONOIDAL, fuel=16, proofs=False)
    assert out.verdict is True and out.matches >= 1   # fired the axiom, NOT absorbed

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
