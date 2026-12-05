# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``traced`` doctrine integration notebook.

Witnesses the traced doctrine: + trace operator Tr_X(f).

``ehyp.theories.traced`` is a stub (the monoidal theory unchanged; no trace axiom),
so the traced laws here are not rules: the representative theorem proves by pure
congruence closure (REBUILD), and **yanking** ``Tr(σ) = id`` and **vanishing**
``Tr(f⊗id) = f`` prove by construction under the SYMMETRIC enrichment, which
lowers a trace as a feedback loop (the traced wire's output is unioned back to a
fresh interior input). Symmetric trace is modelled as plain feedback (no twist);
a balanced/ribbon trace would not be absorbed this way.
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

_AXIOMS_MODULE = "ehyp.theories.traced"
_TITLE = "Traced doctrine"
_BLURB = "+ trace operator Tr_X(f)"
_HAS_ABSORPTION = True

__generated_with = "0.23.9"
app = marimo.App(width="medium")

def test_representative():
    """Representative cell — single-mode (no absorption for this doctrine)."""
    return representative_theorem(_AXIOMS_MODULE, absorbed=False)


def test_yanking():
    """Tr(σ) = id — yanking. Proved by construction under SYMMETRIC: the trace
    feeds the swap's output back to a fresh interior wire, so the swapped wire
    yanks straight (``x ≡ u``). Zero firings. Uses ``discopy.symmetric`` (the
    doctrine with both Trace and Swap). **Cite:** `[joyal-street-verity-1996]`;
    `[selinger]` traced MC."""
    import discopy.symmetric as sym

    from ehyp.core import SYMMETRIC
    from tests._harness import prove
    U = sym.Ty("U")
    yank = sym.Swap(U, U).trace(n=1, left=False)
    out = prove(yank, sym.Id(U), load_axioms(_AXIOMS_MODULE),
                doctrine=SYMMETRIC, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_vanishing():
    """Tr(f⊗id) = f — vanishing (tracing an untouched wire is a no-op). Proved
    by construction: the traced id-wire feeds straight back, leaving ``f``.
    **Cite:** `[joyal-street-verity-1996]` vanishing axiom."""
    import discopy.symmetric as sym

    from ehyp.core import SYMMETRIC
    from tests._harness import prove
    U = sym.Ty("U")
    f = sym.Box("f", U, U)
    traced = (f @ sym.Id(U)).trace(n=1, left=False)
    out = prove(traced, f, load_axioms(_AXIOMS_MODULE),
                doctrine=SYMMETRIC, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_trace_not_absorbed_under_monoidal():
    """The trace does NOT collapse under MONOIDAL (no `absorb_trace`) — guards
    that the feedback absorption is enrichment-gated. Yanking must NOT prove
    when the trace is left as a genuine cell."""
    import discopy.symmetric as sym

    from ehyp.core import MONOIDAL
    from tests._harness import prove
    U = sym.Ty("U")
    yank = sym.Swap(U, U).trace(n=1, left=False)
    out = prove(yank, sym.Id(U), load_axioms(_AXIOMS_MODULE),
                doctrine=MONOIDAL, fuel=16, proofs=False)
    assert out.verdict is False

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
