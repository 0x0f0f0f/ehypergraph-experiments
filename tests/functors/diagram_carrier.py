# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``diagram_carrier`` integration notebook.

**Cite:** [tiurin-2024-e-hypergraphs]; [bonchi-2022-string-diagrams-ii];
`SEMANTICS §8, §10.3`.

The lowering functor. The five theorems witness the functorial laws +
the symbol-table fixpoint:

  * ``functor_id``              — ``lower(id_X)`` interns no cells; frame width = |X|.
  * ``functor_compose``         — ``lower(f >> g)`` interns exactly two grade-1 cells.
  * ``functor_tensor``          — ``lower(f @ g)`` interns exactly two grade-1 cells.
  * ``coarity_1_collapse``      — a coarity-1 ``+``-diagram yields a single output wire.
  * ``symbol_table_round_trip`` — re-lowering the same Box reuses its op_sym.
"""
from __future__ import annotations

import marimo

from discopy.monoidal import Box, Id, Ty

from ehyp.core import Carrier
from ehyp.functors.diagram_carrier import lower, _op_sym_of
from ehyp.rewrite import vars
from ehyp.rewrite._trace import to_diagram


_TITLE = "diagram_carrier — the lowering functor (numpy ENTRY)"
_CITATIONS = (
    "[tiurin-2024-e-hypergraphs]; [bonchi-2022-string-diagrams-ii]; "
    "`SEMANTICS §8, §10.3`"
)


__generated_with = "0.23.9"
app = marimo.App(width="medium")


# --------------------------------------------------------------------------
# Plain pytest bodies — discovered by pytest, not by marimo's GUI
# --------------------------------------------------------------------------

def test_functor_id():
    """``lower(id_X)`` interns no grade-1 cells; the frame is |X| wires wide."""
    c = Carrier()
    X = Ty("X")
    n_before = c._store.n_cells_at(1)
    frame = lower(c, Id(X))
    assert frame.shape == (1,)
    assert c._store.n_cells_at(1) == n_before


def test_functor_compose():
    """``lower(f >> g)`` interns exactly TWO grade-1 cells."""
    c = Carrier()
    X, Y, Z = Ty("X"), Ty("Y"), Ty("Z")
    f, g = Box("f", X, Y), Box("g", Y, Z)
    n_before = c._store.n_cells_at(1)
    frame = lower(c, f >> g)
    assert c._store.n_cells_at(1) == n_before + 2
    assert frame.shape == (1,)  # cod = Z, one wire


def test_functor_tensor():
    """``lower(f @ g)`` interns exactly TWO grade-1 cells; cod = 2 wires."""
    c = Carrier()
    X, Y, A, B = Ty("X"), Ty("Y"), Ty("A"), Ty("B")
    f, g = Box("f", X, Y), Box("g", A, B)
    n_before = c._store.n_cells_at(1)
    frame = lower(c, f @ g)
    assert c._store.n_cells_at(1) == n_before + 2
    assert frame.shape == (2,)


def test_coarity_1_collapse():
    """A coarity-1 ``+``-diagram (``a + b``) yields a single output wire."""
    c = Carrier()
    a, b = vars("a b")
    frame = lower(c, to_diagram(a + b))
    assert frame.shape == (1,), (
        f"expected 1 output wire (coarity-1); got frame.shape={frame.shape}"
    )


def test_symbol_table_round_trip():
    """Re-lowering a Box with the same name returns the SAME ``op_sym``."""
    c = Carrier()
    X, Y = Ty("X"), Ty("Y")
    f1 = Box("f", X, Y)
    f2 = Box("f", X, Y)
    s1 = _op_sym_of(f1)
    s2 = _op_sym_of(f2)
    # The functor passes (op_sym, …) to the store; re-interning the same name
    # must hit the same symbol id, otherwise hashcons would split same-op cells.
    lower(c, f1)
    lower(c, f2)
    # Same name → same op_sym; hashcons would otherwise produce two distinct
    # cells. Assert via the symbol table (no escape to numpy).
    assert s1 == s2


# --------------------------------------------------------------------------
# Marimo cells — visualise the functor's source ↔ target and the laws
# --------------------------------------------------------------------------

@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell(hide_code=True)
def _intro(mo):
    intro = mo.md(rf"""
    # {_TITLE}

    **Cite:** {_CITATIONS}

    Lowering is the **numpy entry**: a discopy ``Diagram`` is walked box-by-box,
    each ``Box`` becomes one row in the grade-1 shard of the SoA store,
    and a single ``int64`` frame threads wire-ids through the
    ``(grade, n_in, n_out, op_sym)``-keyed shards.

    The five theorems witness that this preserves the monoidal-category
    structure of discopy:

    1. ``functor_id``        — identity wires are free (no cells).
    2. ``functor_compose``   — ``f >> g`` ↦ exactly two grade-1 cells.
    3. ``functor_tensor``    — ``f @ g`` ↦ exactly two grade-1 cells.
    4. ``coarity_1_collapse``— coarity-1 diagrams give a single output wire.
    5. ``symbol_table_round_trip`` — interning the same op-name is idempotent.
    """)
    intro
    return (intro,)


@app.cell
def _setup():
    c = Carrier()
    X, Y, Z = Ty("X"), Ty("Y"), Ty("Z")
    f = Box("f", X, Y)
    g = Box("g", Y, Z)
    composed = f >> g
    return c, composed, f, g


@app.cell
def _draw(composed, mo):
    draw_disp = mo.md(rf"""
    **Source diagram**: ``f >> g`` with ``f: X → Y``, ``g: Y → Z``.

    ``composed.dom`` = ``{composed.dom}`` · ``composed.cod`` = ``{composed.cod}``
    · ``len(boxes)`` = ``{len(composed.boxes)}``.
    """)
    draw_disp
    return (draw_disp,)


@app.cell
def _display(c, composed, mo):
    n_before = c._store.n_cells_at(1)
    frame = lower(c, composed)
    n_after = c._store.n_cells_at(1)
    disp = mo.md(rf"""
    **After ``lower(carrier, f >> g)``:**

    | item              | value      |
    |-------------------|------------|
    | grade-1 cells (Δ) | `{n_after - n_before}` |
    | frame shape       | `{frame.shape}` |
    | frame (wire ids)  | `{frame.tolist()}` |
    | UF size           | `{len(c._uf)}` |
    """)
    disp
    return (disp,)


if __name__ == "__main__":
    app.run()
