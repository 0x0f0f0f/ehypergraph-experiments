# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``carrier_egglog`` integration notebook.

**Cite:** ``[egglog]``; ``[zhang-2023-egglog]``.

The egglog source emitter. Integration tests:

  * ``test_emit_well_formed``   — emitted source has the expected shape
                                  (``datatype T``, ``(rewrite …)``, ``(check …)``).
  * ``test_emit_runs_in_cli``   — `egglog` CLI accepts the emitted source.
  * ``test_differential_agree`` — carrier verdict == egglog verdict on the
                                  representative commutativity instance.

The CLI tests are SKIPPED when the ``egglog`` binary isn't on PATH (CI
without cargo) — never xfail-strict, since the functor is wired.
"""
from __future__ import annotations

import marimo

import pytest

from ehyp.functors.carrier_egglog import (
    check_egglog_available,
    emit_egglog,
    run_egglog,
)
from ehyp.rewrite import equation, vars
from ehyp.rewrite._trace import to_diagram


_CITATIONS = "``[egglog]``; ``[zhang-2023-egglog]``"
_TITLE = "carrier_egglog — egglog source emitter"


__generated_with = "0.23.9"
app = marimo.App(width="medium")


# --------------------------------------------------------------------------
# Plain pytest bodies — discovered by pytest, not by marimo's GUI
# --------------------------------------------------------------------------

def _commutativity_setup():
    x, y = vars("x y")
    rule = equation(x + y, y + x, name="comm")
    a, b = vars("a b")
    return rule, to_diagram(a + b), to_diagram(b + a)


def test_emit_well_formed():
    rule, lhs, rhs = _commutativity_setup()
    src = emit_egglog([rule], lhs, rhs)
    assert "(datatype T" in src
    assert "(rewrite" in src
    assert "(check (= lhs rhs))" in src
    assert "(let lhs" in src
    assert "(let rhs" in src


@pytest.mark.skipif(
    not check_egglog_available(), reason="egglog CLI not on PATH",
)
def test_emit_runs_in_cli():
    rule, lhs, rhs = _commutativity_setup()
    src = emit_egglog([rule], lhs, rhs, fuel=10)
    result = run_egglog(src)
    assert result.verdict is True


@pytest.mark.skipif(
    not check_egglog_available(), reason="egglog CLI not on PATH",
)
def test_differential_agree():
    """The differential oracle — carrier ↔ egglog must agree."""
    from ehyp.core import MONOIDAL, Carrier
    from ehyp.functors import lower, lower_theory, saturate_with_theory
    from ehyp.rewrite import theory

    rule, lhs_d, rhs_d = _commutativity_setup()

    carrier = Carrier(enrichment=MONOIDAL)
    theory_gid = lower_theory(carrier, theory(rule))
    shared: dict = {}
    out_lhs = lower(carrier, lhs_d, wire_env=shared)
    out_rhs = lower(carrier, rhs_d, wire_env=shared)
    saturate_with_theory(carrier, theory_gid, max_rounds=20)
    carrier_verdict = carrier._uf.eq(int(out_lhs[0]), int(out_rhs[0]))

    egglog_verdict = run_egglog(emit_egglog([rule], lhs_d, rhs_d, fuel=10)).verdict
    assert carrier_verdict == egglog_verdict == True


# --------------------------------------------------------------------------
# Marimo cells — display the emitted source + the agreement
# --------------------------------------------------------------------------

@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _intro(mo):
    intro = mo.md(rf"""
    # {_TITLE}

    **Cite:** {_CITATIONS}

    The emitter writes a `.egg` program from a `Rule` + two `Diagram`s. The program
    declares one `datatype T` with one constructor per `(op, arity)`,
    emits `(rewrite lhs rhs)` per rule, binds the two diagrams via
    `(let lhs …)` / `(let rhs …)`, and finishes with
    `(run K)` + `(check (= lhs rhs))`. egglog's exit code is the verdict.
    """)
    return (intro,)


@app.cell
def _setup():
    _rule, _lhs, _rhs = _commutativity_setup()
    src = emit_egglog([_rule], _lhs, _rhs, fuel=10)
    return (src,)


@app.cell
def _draw(mo, src):
    draw_disp = mo.md(f"""
    **Emitted egglog source:**

    ```
    {src}
    ```
    """)
    return (draw_disp,)


@app.cell
def _display(mo, src):
    if check_egglog_available():
        result = run_egglog(src)
        verdict = result.verdict
        disp = mo.md(
            f"egglog exit `{result.exit_code}` — verdict **`{verdict}`** "
            f"(want `True`)"
        )
    else:
        disp = mo.md("_egglog binary not on PATH; CLI verdict SKIPPED_")
    return (disp,)


if __name__ == "__main__":
    app.run()
