# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""Integration-notebook template — fill the TODO markers. See
``tests/_templates/example_integration.py`` for a worked-out copy.

8-slot anatomy (`ARCHITECTURE.md §8a`):
  Slot 1 PEP 723 header + ``app = marimo.App(width="medium")``.
  Slot 2 module-level ``test_<name>`` functions (NO marimo import).
  Slot 3 intro markdown.
  Slot 4 setup (theory + harness).
  Slot 5 draw the category: ``theory.draw(figsize=auto)``.
  Slot 6 starting diagrams.
  Slot 7 per-theorem QUAD: (a) doc · (b) ingredients · (c) test · (d) display.
  Slot 8 ``if __name__ == "__main__": app.run()``.
"""
from __future__ import annotations

import marimo

__generated_with = "0.23.9"
app = marimo.App(width="medium")


# ===========================================================================
# Slot 2 — module-level test_* (NO marimo import here)
# ===========================================================================

def test_example():
    """TODO: implement the theorem assertion. For RED rails, wrap with
    ``pytest.xfail(strict=True, reason='carrier-unwired')`` and re-raise."""
    raise NotImplementedError("TODO: implement test_example")


# ===========================================================================
# Slot 3 — intro markdown (first cell must import marimo)
# ===========================================================================

@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _intro(mo):
    intro = mo.md(r"""
    # TODO: theorem title

    State the theorem here in prose + LaTeX:

    $$ \text{TODO: the equation we are proving} $$
    """)
    return (intro,)


# ===========================================================================
# Slot 4 — setup (theory + harness)
# ===========================================================================

@app.cell
def _setup():
    # TODO: import the doctrine theory + the Theorem seam:
    # from ehyp.theories.<doctrine> import axioms
    # from tests._theorem import Theorem       # build A≅B, sweep configs, display .matrix()
    # from tests._lean import lean_check
    return ()


# ===========================================================================
# Slot 5 — draw the category
# ===========================================================================

@app.cell
def _draw(mo):
    # TODO: figsize = (8, max(2, min(12, len(axioms.rules))))
    #       axioms.draw(figsize=figsize)
    draw_placeholder = mo.md("_TODO: theory.draw(figsize=auto)_")
    return (draw_placeholder,)


# ===========================================================================
# Slot 6 — starting diagrams
# ===========================================================================

@app.cell
def _starting(mo):
    starting = mo.md("_TODO: the starting diagrams_")
    return (starting,)


# ===========================================================================
# Slot 7 — per-theorem QUAD
# ===========================================================================

@app.cell
def _theorem_doc(mo):
    doc = mo.md(r"""
    ## TODO: theorem statement (markdown)
    """)
    return (doc,)


@app.cell
def _ingredients():
    # TODO: returns (lhs, rhs, theory, expected, doctrine_explicit, doctrine_absorbed)
    return ()


@app.cell
def _display(mo):
    # TODO: call test_example() then lean_check(...); render side-by-side
    display = mo.md("_TODO: Lean source · verdict · proof formulae · diagrams_")
    return (display,)


# ===========================================================================
# Slot 8 — entry point
# ===========================================================================

if __name__ == "__main__":
    app.run()
