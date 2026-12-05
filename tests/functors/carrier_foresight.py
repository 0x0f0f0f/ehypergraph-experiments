# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``carrier_foresight`` integration notebook — placeholder for an unimplemented emitter.

**Cite:** ``[foresight]``.

``ehyp.functors.carrier_foresight`` does not exist. Each ``test_*`` is a strict
``pytest.mark.xfail`` (``@unwired(category="foresight-emitter-unwired")``) recording a
property the emitter should satisfy. The bodies only import the module and raise
``NotImplementedError``; they are placeholders, not checks.
"""
from __future__ import annotations

import marimo

from tests._harness import unwired
from tests._notebook import assert_functor_wired, functor_intro_md

_FUNCTOR_MODULE = "ehyp.functors.carrier_foresight"
_TITLE = "carrier_foresight — Foresight source emitter"
_CITATIONS = "``[foresight]``"
_CATEGORY = "foresight-emitter-unwired"
_THEOREMS = (
    ("functor_laws", "emit preserves id/∘/⊗"),
    ("emit_compiles", "the emitted Foresight source compiles"),
    ("golden_snapshot", "the emitted source matches a golden snapshot"),
)

__generated_with = "0.23.9"
app = marimo.App(width="medium")

@unwired(category="foresight-emitter-unwired")
def test_functor_laws():
    """emit preserves id/∘/⊗."""
    assert_functor_wired(_FUNCTOR_MODULE)


@unwired(category="foresight-emitter-unwired")
def test_emit_compiles():
    """the emitted Foresight source compiles."""
    assert_functor_wired(_FUNCTOR_MODULE)


@unwired(category="foresight-emitter-unwired")
def test_golden_snapshot():
    """the emitted source matches a golden snapshot."""
    assert_functor_wired(_FUNCTOR_MODULE)


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _intro(mo):
    intro = mo.md(functor_intro_md(
        title=_TITLE, citations=_CITATIONS, theorems=_THEOREMS,
    ))
    return (intro,)


@app.cell
def _setup(mo):
    setup_disp = mo.md("_(emitter not implemented; no setup)_")
    return (setup_disp,)


@app.cell
def _draw(mo):
    draw_disp = mo.md("_(emitter not implemented; nothing to draw)_")
    return (draw_disp,)


@app.cell
def _display(mo):
    badge = f"_emitter not implemented ({_CATEGORY})_"
    disp = mo.md(badge)
    return (disp,)


if __name__ == "__main__":
    app.run()
