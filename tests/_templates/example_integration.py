# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""Example integration notebook — the notebook anatomy on a hand-built ``Outcome``."""
from __future__ import annotations

import marimo

__generated_with = "0.23.9"
app = marimo.App(width="medium")


# ===========================================================================
# Slot 2 — module-level test_* (NO marimo import)
# ===========================================================================

def test_interchange_shape_demo():
    """Hand-built ``Outcome`` showing the integration anatomy without running
    the Carrier. Interchange ``(p⊗q);(r⊗s) == (p;r)⊗(q;s)`` is silent on
    the cospan substrate; here we just demonstrate the harness shape."""
    from tests._harness import Outcome
    outcome = Outcome(verdict=True, rounds=0, matches=0, proof=None)
    assert outcome.verdict is True
    assert outcome.rounds == 0
    return outcome


# ===========================================================================
# Slots 3–7 — marimo cells
# ===========================================================================

@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _intro(mo):
    intro = mo.md(r"""
    # Monoidal interchange (demo)

    An example showing the integration-notebook shape:

    $$ (p \otimes q) \mathbin{;} (r \otimes s) \;=\; (p \mathbin{;} r) \otimes (q \mathbin{;} s) $$
    """)
    return (intro,)


@app.cell
def _setup():
    from ehyp.theories.monoidal import INTERCHANGE, axioms
    return (INTERCHANGE, axioms)


@app.cell
def _draw(axioms, mo):
    n_axioms = len(axioms.rules)
    figsize = (8, max(2, min(12, n_axioms)))
    draw_note = mo.md(rf"_theory has **{n_axioms}** axioms; figsize would be {figsize}_")
    return (draw_note, figsize, n_axioms)


@app.cell
def _starting(INTERCHANGE):
    lhs_start = INTERCHANGE.lhs
    rhs_start = INTERCHANGE.rhs
    return (lhs_start, rhs_start)


@app.cell
def _theorem_doc(mo):
    doc = mo.md(r"""
    ## Theorem 1 — interchange

    The two sides of `INTERCHANGE` have the same ``dom``/``cod`` and the
    monoidal substrate makes them equal silently.
    """)
    return (doc,)


@app.cell
def _ingredients(INTERCHANGE):
    lhs_ing = INTERCHANGE.lhs
    rhs_ing = INTERCHANGE.rhs
    expected = True
    return (expected, lhs_ing, rhs_ing)


@app.cell
def _display(mo):
    from tests._lean import lean_check
    out = test_interchange_shape_demo()
    source, verdict = lean_check(out, doctrine="MONOIDAL")
    badge = (
        "placeholder theorem accepted by the Lean kernel" if verdict is True
        else "placeholder theorem rejected by the Lean kernel" if verdict is False
        else "skipped (no live Lean)"
    )
    display = mo.md(f"""
**Verdict:** {out.verdict}  ·  rounds={out.rounds}  ·  matches={out.matches}

**Lean (experimental; the emitted theorem is a placeholder, not this proof):** {badge}

```lean
{source}
```
""")
    return (display,)


if __name__ == "__main__":
    app.run()
