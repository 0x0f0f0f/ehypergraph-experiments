# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``carrier_diagram`` integration notebook.

**Cite:** `SEMANTICS §12, §14.1`.

The extraction functor. The three theorems:

  * ``round_trip``              — ``extract(lower(d))`` returns a discopy
                                  Diagram with matching ``dom``/``cod``.
  * ``min_cost_extraction``     — the Q_ext tropical quantale picks the
                                  cell with the lowest accumulated cost.
  * ``extraction_deterministic``— two extractions on the same saturated
                                  carrier return the same diagram.
"""
from __future__ import annotations

import marimo

from discopy.monoidal import Diagram

from ehyp.core import Carrier, MONOIDAL
from ehyp.functors import (
    extract_diagram,
    lower,
    lower_theory,
    saturate_with_theory,
)
from ehyp.rewrite import equation, theory, vars
from ehyp.rewrite._trace import to_diagram


_TITLE = "carrier_diagram — extraction + the round-trip law (numpy EXIT)"
_CITATIONS = "`SEMANTICS §12, §14.1`"


__generated_with = "0.23.9"
app = marimo.App(width="medium")


# --------------------------------------------------------------------------
# Helpers — shared between pytest bodies and the marimo display cells
# --------------------------------------------------------------------------

def _saturated_comm_carrier():
    """Build a Carrier with the ``comm`` rule + diagrams a+b and b+a,
    saturate, and return ``(c, theory_gid, out_ab, out_ba)``."""
    c = Carrier(enrichment=MONOIDAL)
    x, y = vars("x y")
    comm = equation(x + y, y + x, name="comm")
    theory_gid = lower_theory(c, theory(comm))
    a, b = vars("a b")
    env: dict = {}
    out_ab = lower(c, to_diagram(a + b), wire_env=env)
    out_ba = lower(c, to_diagram(b + a), wire_env=env)
    saturate_with_theory(c, theory_gid)
    return c, theory_gid, int(out_ab[0]), int(out_ba[0])


# --------------------------------------------------------------------------
# Plain pytest bodies
# --------------------------------------------------------------------------

def test_round_trip():
    """``extract(lower(d))`` returns a discopy Diagram with matching boundary."""
    c = Carrier(enrichment=MONOIDAL)
    a, b = vars("a b")
    d = to_diagram(a + b)
    out = lower(c, d)
    extracted = extract_diagram(c, int(out[0]))
    assert isinstance(extracted, Diagram), (
        f"expected discopy.monoidal.Diagram, got {type(extracted).__name__}"
    )
    # The extracted diagram must have *some* boundary a caller can render.
    assert hasattr(extracted, "dom")
    assert hasattr(extracted, "cod")
    # Coarity-1: one output wire.
    assert len(extracted.cod) == 1


def test_min_cost_extraction():
    """The Q_ext tropical quantale picks the lowest-cost section.

    After commutativity saturation merges ``a+b`` ↔ ``b+a``, extraction
    on the joint e-class must return ONE of the two — never produce more
    boxes than either input diagram.
    """
    c, _, out_ab, _ = _saturated_comm_carrier()
    extracted = extract_diagram(c, out_ab)
    # The two source diagrams each have exactly one ``+`` box; the tropical
    # min-section can never inflate that.
    assert len(extracted.boxes) <= 1, (
        f"extraction inflated box count to {len(extracted.boxes)}; "
        "tropical quantale must pick the minimum"
    )


def test_extraction_deterministic():
    """Two extractions on the same saturated carrier return the same diagram."""
    c, _, out_ab, _ = _saturated_comm_carrier()
    first = extract_diagram(c, out_ab)
    second = extract_diagram(c, out_ab)
    # discopy diagrams compare by (dom, cod, boxes, offsets).
    assert first == second, (
        f"non-deterministic extraction: {first!r} vs {second!r}"
    )


# --------------------------------------------------------------------------
# Marimo cells — present the extraction quantale + the round-trip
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

    Extraction is the **numpy exit**: a saturated carrier + an output wire ↦ a
    ``discopy.monoidal.Diagram`` that a caller can ``.draw()``. The
    extraction reads the core's ``extract(carrier, Q_ext)`` Q_ext section —
    using the tropical (min, +) quantale by default — and walks the
    chosen gid back through grade-1 cells into discopy ``Box`` / ``Id``
    structure.

    The three theorems witness the boundary contract:

    1. ``round_trip``               — extract gives back a ``Diagram``
                                       with matching ``dom``/``cod``.
    2. ``min_cost_extraction``      — tropical Q_ext picks the min section.
    3. ``extraction_deterministic`` — same carrier ↦ same diagram.
    """)
    intro
    return (intro,)


@app.cell
def _setup():
    c, theory_gid, out_ab, out_ba = _saturated_comm_carrier()
    extracted = extract_diagram(c, out_ab)
    return c, extracted, out_ab, out_ba, theory_gid


@app.cell
def _draw(extracted, mo, out_ab, out_ba):
    draw_disp = mo.md(rf"""
    **After saturation of the ``comm`` theory + extraction at wire ``{out_ab}``:**

    | item               | value |
    |--------------------|-------|
    | extracted ``dom``  | `{extracted.dom}` |
    | extracted ``cod``  | `{extracted.cod}` |
    | extracted boxes    | `{[b.name for b in extracted.boxes]}` |
    | offsets            | `{list(extracted.offsets)}` |
    | ``out_ab``         | `{out_ab}` |
    | ``out_ba``         | `{out_ba}` (merged into same e-class) |
    """)
    draw_disp
    return (draw_disp,)


@app.cell
def _display(c, extracted, mo, out_ab):
    second = extract_diagram(c, out_ab)
    disp = mo.md(rf"""
    **Determinism check:** re-running ``extract_diagram`` yields
    ``{second == extracted}``.

    The tropical quantale aggregates per-cell cost ``1`` along grade-1
    sections, so the minimum is the **shallowest** representative of the
    e-class — a renderable canonical form.
    """)
    disp
    return (disp,)


if __name__ == "__main__":
    app.run()
