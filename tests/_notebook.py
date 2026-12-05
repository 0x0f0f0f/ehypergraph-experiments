"""
``tests/_notebook.py`` — shared bodies + markdown builders for the integration
notebooks (doctrine, carrier, and functor notebooks).

Per `ARCHITECTURE.md §8a` notebooks are the docs — the marimo GUI (and
``uvx marimo check``) requires every ``@app.cell``-decorated function to
live at module top level so the round-trip GUI editor can serialise it
back. Factoring whole cells behind a factory breaks that.

So this module owns only **what's safe to factor**:

  * :func:`representative_theorem` — the shared body of every doctrine
    test (runs the first axiom across the ``Theorem`` matrix and
    asserts it has no failing cell).
  * :func:`assert_functor_wired` — the shared body of every placeholder functor
    test (import the functor; raise ``NotImplementedError``).
  * :func:`doctrine_intro_md`, :func:`doctrine_draw_md`,
    :func:`doctrine_theorem_doc_md`, :func:`functor_intro_md` — the
    markdown text each cell renders. Cells call these as one-liners.

Each notebook file keeps its top-level ``app = marimo.App(...)`` and
``@app.cell`` decorators — that's the part marimo's tooling needs to see.
"""
from __future__ import annotations

import importlib
from dataclasses import dataclass
from typing import Iterable, Tuple


# ===========================================================================
# Test bodies (shared by every notebook in the same category)
# ===========================================================================

def representative_theorem(axioms_module: str, *, absorbed: bool = False):
    """Run the doctrine's representative axiom (``axioms.rules[0]``) across the
    ``Theorem`` matrix and assert it has no failing cell.

    The former two-mode (explicit vs absorbed) ablation is now folded into the
    matrix: the proofs-on/off × additive/destructive home-doctrine configs each
    prove the representative and must agree (the cross-config invariant, subsumed
    by asserting every cell against the single ground truth ``holds=True``). The
    ``absorbed`` flag is retained so the notebook keeps its two cell functions,
    but both now exercise the same matrix — the distinction is a config point, not
    a separate call path. Returns the ``Matrix`` for the notebook to display."""
    from tests.theories._catalog import theorems_for

    module = axioms_module.rsplit(".", 1)[-1]
    thm = theorems_for(module)[0]        # rules[0] — the representative axiom
    m = thm.matrix()
    bad = [(c.id, c.reason) for c in m.cells if c.status == "FAIL"]
    assert not bad, f"{thm.name}: representative matrix has failures {bad}"
    return m


def assert_functor_wired(functor_module: str, *, phase: str = "not implemented") -> None:
    """Import the functor; raise ``NotImplementedError``. Used by every
    placeholder functor test under ``@unwired(category=…)``."""
    importlib.import_module(functor_module)
    raise NotImplementedError(f"{functor_module} unwired ({phase})")


def load_axioms(axioms_module: str):
    """Resolve ``<axioms_module>.axioms``. Lazy so the setup cell does not
    pay import cost until evaluated."""
    return importlib.import_module(axioms_module).axioms


# ===========================================================================
# DoctrineNotebook — the presenter that collapses the per-notebook duplication
# ===========================================================================

@dataclass(frozen=True)
class DoctrineNotebook:
    """Bundles a doctrine notebook's four constants and owns its cell bodies, so
    each ``@app.cell`` shrinks to a one-liner (``mo.md(nb.intro())`` etc.).

    marimo requires the ``@app.cell`` *functions* at module top level (it
    serialises them back), so the decorators stay per-notebook — but everything
    behind them (the markdown, the representative run, the proof display) now
    lives here instead of being re-hand-rolled in all 19 theory notebooks.

    Usage (module top level of a theory notebook)::

        nb = DoctrineNotebook("ehyp.theories.frobenius",
                              "Frobenius doctrine", "special commutative Frobenius",
                              has_absorption=True)

        @app.cell
        def _intro(mo): return (mo.md(nb.intro()),)
        @app.cell
        def _display(mo): return (mo.md(nb.result()),)
    """

    axioms_module: str
    title: str
    blurb: str
    has_absorption: bool = False

    @property
    def axioms(self):
        return load_axioms(self.axioms_module)

    @property
    def representative(self):
        return self.axioms.rules[0]

    # ─── cell bodies (each notebook cell is now ``mo.md(nb.<x>())``) ────────
    def intro(self) -> str:
        return doctrine_intro_md(
            title=self.title, axioms_module=self.axioms_module,
            discopy_blurb=self.blurb, has_absorption=self.has_absorption)

    def draw(self) -> str:
        return doctrine_draw_md(self.axioms)

    def theorem_doc(self) -> str:
        return doctrine_theorem_doc_md(self.representative.name)

    def result(self) -> str:
        """The display cell — the representative theorem's proof, step-by-step."""
        return doctrine_result_md(self.axioms_module)

    # ─── the shared test body (both ablation modes) ────────────────────────
    def prove_representative(self, *, absorbed: bool = False):
        return representative_theorem(self.axioms_module, absorbed=absorbed)


# ===========================================================================
# Markdown text builders — cells render the returned strings via ``mo.md``
# ===========================================================================

def doctrine_intro_md(*, title: str, axioms_module: str, discopy_blurb: str,
                      has_absorption: bool) -> str:
    """Intro markdown for a doctrine notebook."""
    if has_absorption:
        ablation = (
            "**Config-matrix adequacy**: the representative axiom is "
            "swept across the home doctrine's ``proofs``×``additive`` corners "
            "(``Theorem.matrix()``); every cell must agree on the verdict — the "
            "cross-config soundness invariant that subsumes the old two-mode "
            "explicit-vs-absorbed rail."
        )
    else:
        ablation = "This doctrine's representative axiom is swept as a ``Theorem`` matrix."
    return (
        f"# {title}\n\n"
        f"Discopy module: **{axioms_module}** — _{discopy_blurb}_.\n\n"
        f"Authored against ``{axioms_module}.axioms`` (see ``len(axioms.rules)``).\n\n"
        f"{ablation}"
    )


def doctrine_draw_md(axioms) -> str:
    """Draw-cell markdown for a doctrine notebook (axiom count + cell names)."""
    n_axioms = len(axioms.rules)
    figsize = (8, max(2, min(12, n_axioms)))
    cells = ", ".join(sorted({r.name for r in axioms.rules}))
    return (
        f"**{n_axioms}** axioms · figsize=={figsize}\n\n"
        f"Cells: ``{cells}``"
    )


def doctrine_theorem_doc_md(representative_name: str) -> str:
    """Theorem-doc markdown for a doctrine notebook."""
    return (
        f"## Theorem — representative axiom ``{representative_name}``\n\n"
        "Ports a single representative cell from the doctrine theory."
    )


def doctrine_result_md(axioms_module: str) -> str:
    """Run the representative theorem (explicit mode) and render the proof
    outcome as markdown — the doctrine notebook's display cell. Shows the verdict, the
    saturation rounds, and whether it proved by pure congruence (silent in the
    cospan substrate — zero rule firings) or by firing rules. This is the
    notebook's "proof, displayed" cell (`ARCHITECTURE.md §8a`)."""
    from tests._harness import prove

    axioms = importlib.import_module(axioms_module).axioms
    rep = axioms.rules[0]
    out = prove(rep.lhs, rep.rhs, axioms, doctrine=None, fuel=64, proofs=True)
    verdict = "✓ **proved**" if out.verdict else "✗ not proved"
    if out.matches == 0:
        how = (
            "by **pure congruence closure** (REBUILD) — **0 rule firings**. "
            "The law is _silent in the cospan substrate_: it holds by the "
            "functional-dependency closure of the columnar ogcomplex, no "
            "rewriting needed."
        )
    else:
        how = f"by firing **{out.matches}** rule-match(es) over {out.rounds} round(s)."
    # The display cell returns the proof step-by-step as formulae:
    # render the Proof itself (the labelled reduction chain), not just counts.
    proof_md = (f"\n\n{out.proof._repr_markdown_()}"
                if out.proof is not None else "")
    return (
        f"### Result — ``{rep.name}`` : `lhs ≅ rhs`\n\n"
        f"{verdict} — {how}\n\n"
        f"- saturation rounds: **{out.rounds}**\n"
        f"- rule matches fired: **{out.matches}**"
        f"{proof_md}\n"
    )


def functor_intro_md(*, title: str, citations: str,
                     theorems: Iterable[Tuple[str, str]]) -> str:
    """Intro markdown for a functor notebook."""
    bullets = "\n".join(f"- **{name}** — {desc}" for name, desc in theorems)
    return (
        f"# {title}\n\n"
        f"**Theorem suite:**\n\n"
        f"{bullets}\n\n"
        f"**Cite:** {citations}."
    )


# ===========================================================================
# Named-theorem display helpers
# ===========================================================================

def state_theorem_md(name: str, reference: str, statement_md: str) -> str:
    """A theorem-statement cell: a section header, the citation, and the
    statement (a ``$…$`` LaTeX formula or prose). Notebook cells render the result
    via ``mo.md``. Pure formatting — no engine call."""
    return (
        f"### Theorem — `{name}`\n\n"
        f"{statement_md}\n\n"
        f"**Cite:** {reference}."
    )


def proof_steps_md(equation) -> str:
    """Render an Equation's text proof (the chyp-style ``lhs ≅ rhs`` + how it was
    shown) as a fenced block. Requires ``equation.prove(...)`` to have run (raises
    ``ProveNotCalled`` otherwise — the notebook proves in the ingredients cell first)."""
    return f"```\n{equation.print_proof()}\n```"


def lean_source_md(src: str) -> str:
    """Wrap emitted Lean source in a ```lean fenced block (the carrier-as-proof
    notebooks display the emitted Lean before calling the kernel)."""
    return f"```lean\n{src.rstrip()}\n```"


def lean_verdict_md(verdict) -> str:
    """A one-glyph verdict chip for the live Lean gate: ``✓`` (kernel accepted),
    ``✗`` (rejected), ``—`` (not run — the gate is CI-only on dev). ``verdict`` is
    ``True`` / ``False`` / ``None``."""
    chip = {True: "✓ **Lean: accepted**", False: "✗ **Lean: rejected**"}.get(
        verdict, "— _Lean gate not run (CI-only)_")
    return chip


__all__ = [
    "DoctrineNotebook",
    "representative_theorem",
    "assert_functor_wired",
    "load_axioms",
    "doctrine_intro_md",
    "doctrine_draw_md",
    "doctrine_theorem_doc_md",
    "doctrine_result_md",
    "functor_intro_md",
    "state_theorem_md",
    "proof_steps_md",
    "lean_source_md",
    "lean_verdict_md",
]
