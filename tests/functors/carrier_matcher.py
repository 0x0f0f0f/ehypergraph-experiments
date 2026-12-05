# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``carrier_matcher`` integration notebook.

**Cite:** `SEMANTICS §11`; ``[egg]``, ``[egglog]``, ``[foresight]``;
``[zucker-2025-omelets-onions]`` (bottom-up e-matching).

The matcher is the interpreted (n,m) bottom-up e-matcher (`_ematch`). Each rule's LHS
is a conjunctive query of grade-1 pattern cells (the homoiconic ``_walk``); a match
scans the term bank (the SoA shards) to ground the variables and joins on the
enriched-UF canon root, and the driver's WRITE (`_write._instantiate`) derives each
rule's RHS — fabricating absent intermediates. Each conjunct binds a real datum cell
and the RHS is built from those wires.

Theorem:

  * ``compiled_theory_kernel_proves_the_coarity1_fragment`` — comm, assoc, assoc³,
    deep term-derivation, cross-op (`f(g(x))=h(x)`, distributivity), and bare-var RHS
    (idempotence) all prove via the interpreted matcher.
"""
from __future__ import annotations

import marimo

from ehyp.core import Carrier, MONOIDAL
from ehyp.functors import (
    compile_matcher,
    lower,
    lower_theory,
    saturate_with_theory,
)
from ehyp.rewrite import equation, theory, vars
from ehyp.rewrite._trace import to_diagram


_TITLE = "carrier_matcher — the interpreted bottom-up (n,m) matcher"
_CITATIONS = (
    "`SEMANTICS §11`; ``[egg]``, ``[egglog]``, ``[foresight]``; "
    "``[zucker-2025-omelets-onions]``"
)


__generated_with = "0.23.9"
app = marimo.App(width="medium")


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def _comm_carrier():
    """Build a Carrier with the ``comm`` theory lowered + armed and ``a+b``/``b+a``
    interned. Returns ``(c, theory_gid)``."""
    c = Carrier(enrichment=MONOIDAL)
    x, y = vars("x y")
    theory_gid = lower_theory(c, theory(equation(x + y, y + x, name="comm")))
    compile_matcher(c, theory_gid)
    a, b = vars("a b")
    env: dict = {}
    lower(c, to_diagram(a + b), wire_env=env)
    lower(c, to_diagram(b + a), wire_env=env)
    return c, theory_gid


def _comm_query():
    """The conjunctive-query view of the ``comm`` rule (the interpreted matcher's
    pattern) — the LHS conjuncts with their named ports."""
    from ehyp.functors.carrier_matcher import walk_theory_cell
    c, theory_gid = _comm_carrier()
    rule = walk_theory_cell(c, theory_gid).rules[0]
    return [(store_sym(c, conj), conj.var_names, conj.out_names)
            for conj in rule.lhs_conjuncts]


def store_sym(c, conj):
    return c._store.symbols.lookup(int(conj.shard_sig[3]))


# --------------------------------------------------------------------------
# Plain pytest bodies
# --------------------------------------------------------------------------

def test_compiled_theory_kernel_proves_the_coarity1_fragment():
    """The interpreted matcher proves these coarity-1 cases — comm, assoc, assoc³,
    deep term-derivation, cross-op (`f(g(x))=h(x)` and distributivity), and bare-var
    RHS (idempotence) — through one walk-driven ``TheoryMatcher`` + the driver
    WRITE. (The test name predates the interpreted matcher.)"""
    from ehyp.rewrite import rulestr

    def D(e):
        return rulestr(e, e).lhs                 # the diagram of expression ``e``

    def compiled(rule, gl, gr):
        c = Carrier(enrichment=MONOIDAL)
        gid = lower_theory(c, theory(rule))
        env: dict = {}
        L = int(lower(c, D(gl), wire_env=env)[0])
        R = int(lower(c, D(gr), wire_env=env)[0])
        # Goal-directed short-circuit so a divergent assoc/AC theory still proves.
        saturate_with_theory(c, gid, until=lambda: c._uf.eq(L, R))
        return c._uf.eq(L, R)

    # Each case: (rule_str_pair, lhs_expr_str, rhs_expr_str).
    cases = [
        (("x + y", "y + x"), "a + b", "b + a"),                       # comm
        (("(x + y) + z", "x + (y + z)"), "(a + b) + cc", "a + (b + cc)"),  # assoc
        (("((x + y) + z) + w", "x + (y + (z + w))"),
         "((a + b) + cc) + dd", "a + (b + (cc + dd))"),              # assoc³
        # Deep: the binary assoc rule derives intermediates (term-derivation WRITE).
        (("(x + y) + z", "x + (y + z)"),
         "((a + b) + cc) + dd", "a + (b + (cc + dd))"),
        (("f(g(x))", "h(x)"), "f(g(a))", "h(a)"),                    # cross-op
        (("m(x, p(y, z))", "p(m(x, y), m(x, z))"),
         "m(a, p(b, cc))", "p(m(a, b), m(a, cc))"),                  # distributivity
        (("x + x", "x"), "a + a", "a"),                              # bare-var (idem)
    ]
    for (rl, rr), gl, gr in cases:
        r = rulestr(rl, rr)
        assert compiled(r, gl, gr) is True       # the theorem proves (one matcher)


# --------------------------------------------------------------------------
# Marimo cells — show the conjunctive query + the merge proposals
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

    The matcher is the **interpreted (n,m) bottom-up e-matcher** (`_ematch`). Each
    rule's LHS is a **conjunctive query** of grade-1 pattern cells (from the homoiconic
    `_walk`); a match scans the term bank (the SoA shards) to ground the variables and
    **joins on the enriched-UF canon root**, and the driver's **WRITE**
    (`_write._instantiate`) **derives** each rule's RHS — fabricating absent
    intermediates. Each conjunct binds a real datum cell; the RHS is built from those
    wires. Merges carry an `APPLY` proof step, so `Explain`/`Verify` replay them.

    Theorem: ``compiled_theory_kernel_proves_the_coarity1_fragment`` — the interpreted
    matcher proves comm, assoc, assoc³, deep term-derivation, cross-op (`f(g(x))=h(x)`,
    distributivity), and idempotence.
    """)
    intro
    return (intro,)


@app.cell
def _setup():
    c, theory_gid = _comm_carrier()
    return c, theory_gid


@app.cell
def _draw(mo):
    query = _comm_query()
    draw_disp = mo.md(rf"""
    **The conjunctive query** the interpreted matcher runs for ``comm`` — one grade-1
    pattern cell ``+(?a, ?b) → ?root``; a match grounds ``?a``/``?b`` by scanning the
    ``+`` shard and reads its output as ``?root`` (the WRITE then derives ``+(?b, ?a)``):

    ```
    {query}
    ```
    """)
    draw_disp
    return (draw_disp,)


@app.cell
def _unified(mo):
    # The interpreted matcher on a set of coarity-1 cases.
    from ehyp.rewrite import rulestr

    def _D(e):
        return rulestr(e, e).lhs

    def _compiled(rule, gl, gr):
        cc = Carrier(enrichment=MONOIDAL)
        gid = lower_theory(cc, theory(rule))
        env: dict = {}
        L = int(lower(cc, _D(gl), wire_env=env)[0])
        R = int(lower(cc, _D(gr), wire_env=env)[0])
        # Goal-directed short-circuit so a divergent assoc/AC theory still proves.
        saturate_with_theory(cc, gid, until=lambda: cc._uf.eq(L, R))
        return cc._uf.eq(L, R)

    rows = []
    for nm, rl, rr, gl, gr in [
        ("comm  x+y=y+x", "x + y", "y + x", "a + b", "b + a"),
        ("assoc (x+y)+z=x+(y+z)", "(x + y) + z", "x + (y + z)",
         "(a + b) + cc", "a + (b + cc)"),
        ("assoc³ depth-3", "((x + y) + z) + w", "x + (y + (z + w))",
         "((a + b) + cc) + dd", "a + (b + (cc + dd))"),
        ("assoc DERIVES deep (binary rule, 4 atoms)", "(x + y) + z", "x + (y + z)",
         "((a + b) + cc) + dd", "a + (b + (cc + dd))"),
        ("cross-op f(g(x))=h(x)", "f(g(x))", "h(x)", "f(g(a))", "h(a)"),
        ("distributivity", "m(x, p(y, z))", "p(m(x, y), m(x, z))",
         "m(a, p(b, cc))", "p(m(a, b), m(a, cc))"),
        ("idempotence x+x=x (bare-var RHS)", "x + x", "x", "a + a", "a"),
    ]:
        r = rulestr(rl, rr)
        comp = _compiled(r, gl, gr)
        rows.append(f"| `{nm}` | {'✓' if comp else '✗'} |")
    unified = mo.md(
        "### The interpreted matcher on coarity-1 cases\n\n"
        "Deep reassoc uses the binary `assoc` rule on a 4-atom term (the WRITE "
        "**derives** the intermediate sums); the cross-op rows scan an op-tagged "
        "concatenation; idempotence is a bare-var RHS.\n\n"
        "| law | proved |\n|---|---|\n"
        + "\n".join(rows)
    )
    unified
    return (unified,)


@app.cell
def _display(c, mo, theory_gid):
    # The matcher's merge proposals on the comm carrier (SoA join → leaf bindings →
    # WRITE-derived RHS → (root_L, rhs_root) merge pairs).
    kernel = compile_matcher(c, theory_gid)

    def canon(w):
        return int(c._uf.canon(int(w))[0])
    proposals = sorted({
        tuple(sorted((canon(a), canon(b))))
        for (a, b) in kernel.run(c)
        if canon(a) != canon(b)
    })
    disp = mo.md(rf"""
    **Matcher merge proposals** (canonicalised) on the comm
    carrier — `a+b ≡ b+a`: `{proposals}`
    """)
    disp
    return (disp,)


if __name__ == "__main__":
    app.run()
