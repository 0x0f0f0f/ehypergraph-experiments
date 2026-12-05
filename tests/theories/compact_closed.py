# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``compact_closed`` doctrine integration notebook.

Witnesses the compact_closed doctrine: symmetric + duals + cup/cap + snake/zigzag.

The representative law is silent in the cospan substrate and proves by pure
congruence closure (zero rule firings) in both the explicit and the absorbed
configuration; the two snake identities prove by construction (cup/cap lower as
wire bending). Cell bodies delegate to ``tests._notebook`` helpers.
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

_AXIOMS_MODULE = "ehyp.theories.compact_closed"
_TITLE = "Compact-closed doctrine"
_BLURB = "symmetric + duals + cup/cap + snake/zigzag"
_HAS_ABSORPTION = True

__generated_with = "0.23.9"
app = marimo.App(width="medium")

def test_representative_explicit():
    """Representative cell — explicit-rewrites mode."""
    return representative_theorem(_AXIOMS_MODULE, absorbed=False)


def test_representative_absorbed():
    """Representative cell — absorbed-by-carrier mode
    (the two-mode adequacy ablation: explicit firing vs absorbed by the carrier)."""
    return representative_theorem(_AXIOMS_MODULE, absorbed=True)


def test_snake_yanking():
    """The snake / zigzag identity ``(id_A ⊗ η);(ε ⊗ id_A) = id_A`` — proved by
    construction under COMPACT_CLOSED: a cap η lowers as a bent (doubled) wire
    and a cup ε unions the two wires it consumes, so ``a — w`` (cup) and
    ``w — w`` (cap) chain to ``a ≡ w`` — the wire yanks straight. Zero cells,
    zero firings. Cite: `[selinger]` §4 (rigid/compact), `[bonchi-ii]` cospan
    encoding, `[chyp]` examples."""
    import discopy.compact as cc

    from ehyp.core import COMPACT_CLOSED
    from tests._harness import prove
    A = cc.Ty("A")
    snake = (cc.Id(A) @ cc.Cap(A.r, A)) >> (cc.Cup(A, A.r) @ cc.Id(A))
    out = prove(snake, cc.Id(A), load_axioms(_AXIOMS_MODULE),
                doctrine=COMPACT_CLOSED, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_snake_yanking_mirror():
    """The mirror snake / zigzag ``(η ⊗ id_A);(id_A ⊗ ε) = id_A`` — the cap and
    cup bent the other way. Same `absorb_snakes` wire-bending as the left snake:
    a cap unions its two wires and a cup bends, so the S-shape yanks straight to
    ``id_A``. Zero cells, zero firings — and the cod is the genuine wire ``A``
    (not a scalar). Cite: `[selinger]` §4; `[bonchi-ii]` cospan."""
    import discopy.compact as cc

    from ehyp.core import COMPACT_CLOSED
    from tests._harness import prove
    A = cc.Ty("A")
    snake = (cc.Cap(A, A.r) @ cc.Id(A)) >> (cc.Id(A) @ cc.Cup(A.r, A))
    out = prove(snake, cc.Id(A), load_axioms(_AXIOMS_MODULE),
                doctrine=COMPACT_CLOSED, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_snake_not_absorbed_under_monoidal():
    """The snake is NOT structurally ABSORBED under MONOIDAL — cups/caps are then genuine
    cells, not wire bends (no ``absorb_snakes`` canonizer). It still PROVES, but by FIRING
    the explicit ``snake_L`` axiom (``matches >= 1``), not by zero-firing absorption — the
    contrast with COMPACT_CLOSED's ``matches == 0`` IS the enrichment-gating guard. An
    axiom in the theory fires unless the enrichment makes it redundant (here none does)."""
    import discopy.compact as cc

    from ehyp.core import MONOIDAL
    from tests._harness import prove
    A = cc.Ty("A")
    snake = (cc.Id(A) @ cc.Cap(A.r, A)) >> (cc.Cup(A, A.r) @ cc.Id(A))
    out = prove(snake, cc.Id(A), load_axioms(_AXIOMS_MODULE),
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
