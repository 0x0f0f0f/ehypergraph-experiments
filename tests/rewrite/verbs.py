# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``rewrite._verbs`` — verbs as arrows in the lazy Metalanguage category.

**Cite:** SEMANTICS §6 (the deduction calculus; judgmental DTT reading).

The same proof — ``a + b ≡ b + a`` under commutativity — two ways:

  * **Eager** — ``carrier.intern(...); carrier.saturate(...); equiv(...)``:
    each call mutates the carrier in place.
  * **Lazy** — ``R.saturate(theory, a+b, b+a) >> R.explain() >> R.verify()`` is a
    ``discopy.Diagram`` (a sequent-calculus derivation): drawable, inert, a
    VALUE. Nothing fires until ``R.eval(chain)`` — the lone LAZY→EAGER crossing.

The two MUST agree. ``>>`` is sequent CUT; ``R.eval`` is terminal evaluation.
"""
from __future__ import annotations

import marimo

from ehyp.core import MONOIDAL, Carrier
from ehyp.functors import compile_matcher, lower, lower_theory
from ehyp.rewrite import bind, equation, theory, vars
from ehyp.rewrite._trace import to_diagram

_TITLE = "rewrite._verbs — verbs as arrows in the LAZY Metalanguage category"
__generated_with = "0.23.9"
app = marimo.App(width="medium")


def _comm_chain():
    """The LAZY verb chain proving commutativity (a discopy.Diagram, inert)."""
    import discopy.monoidal as mon
    R = bind(mon)
    x, y = vars("x y")
    comm = theory(equation(x + y, y + x, name="comm"))
    a, b = vars("a b")
    chain = (R.saturate(comm, to_diagram(a + b), to_diagram(b + a), enrichment=MONOIDAL)
             >> R.explain() >> R.verify())
    return R, chain


# --------------------------------------------------------------------------
# Plain pytest bodies (no marimo import; assertions are the source of truth)
# --------------------------------------------------------------------------

def test_chain_is_a_lazy_inert_diagram():
    """Building the chain is pure AST: a discopy.Diagram, NO carrier touched."""
    _, chain = _comm_chain()
    assert [type(b).__name__ for b in chain.boxes] == ["Saturate", "Explain", "Verify"]
    assert len(chain.dom) == 0                   # a source (constants in .data)
    # The chain has no carrier/UF — it is a value, not an evaluation.
    assert all(hasattr(b, "data") for b in chain.boxes)


def test_eval_crosses_to_eager_and_proves():
    """``R.eval`` is the lone crossing: it builds the carrier, fires comm, and
    verifies ``a+b ≡ b+a``."""
    R, chain = _comm_chain()
    carrier, proof, verdict = R.eval(chain)
    assert verdict is True
    assert proof is not None                     # a firing proof was recorded


def test_lazy_eager_differential():
    """Same verdict, two paths — eager (direct) and lazy (verb chain)."""
    # eager
    ce = Carrier(enrichment=MONOIDAL)
    x, y = vars("x y")
    a, b = vars("a b")
    env: dict = {}
    e_ab = int(lower(ce, to_diagram(a + b), wire_env=env, share_by="occurrence")[0])
    e_ba = int(lower(ce, to_diagram(b + a), wire_env=env, share_by="occurrence")[0])
    compile_matcher(ce, lower_theory(ce, theory(equation(x + y, y + x))))
    ce.saturate()
    eager = ce._uf.eq(e_ab, e_ba)
    # lazy
    R, chain = _comm_chain()
    *_, lazy = R.eval(chain)
    assert eager is lazy is True


# --------------------------------------------------------------------------
# Marimo cells — present the lazy/eager duality
# --------------------------------------------------------------------------

@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _intro(mo):
    intro = mo.md(rf"""
    # {_TITLE}

    The proof ``a + b ≡ b + a`` under commutativity, two readings of one sequent.

    **Lazy** (the metalanguage) — build a `discopy.Diagram`, nothing fires:

    ```python
    chain = (R.saturate(comm, a+b, b+a)   # Ty() → CarrierT
             >> R.explain()               # CarrierT → ProofT   (CUT)
             >> R.verify())               # ProofT → BoolT      (CUT)
    ```

    **Eager** — `R.eval(chain)` crosses to evaluation (the lone Functor-free
    boundary) and returns the Python verdict.
    """)
    return (intro,)


@app.cell
def _build(mo):
    _, build_chain = _comm_chain()
    build_panel = mo.md(rf"""
    ### The chain is a LAZY value

    | item | value |
    |------|-------|
    | boxes | `{[type(b).__name__ for b in build_chain.boxes]}` |
    | dom → cod | `{build_chain.dom} → {build_chain.cod}` |
    | carrier built? | `False` (pure AST — drawable, inert) |
    """)
    return (build_panel,)


@app.cell
def _run(mo):
    run_R, run_chain = _comm_chain()
    run_carrier, run_proof, run_verdict = run_R.eval(run_chain)
    run_panel = mo.md(rf"""
    ### ``R.eval(chain)`` — the LAZY→EAGER crossing

    | result | value |
    |--------|-------|
    | carrier | `{type(run_carrier).__name__}` (now built + saturated) |
    | proof op | `{run_proof.op.value if run_proof else None}` |
    | **verify verdict** | **`{run_verdict}`** |

    The chain fired commutativity and the recorded proof replays — same verdict
    as the eager path.
    """)
    return (run_panel,)


if __name__ == "__main__":
    app.run()
