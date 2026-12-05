# DisCoPy (upstream reference)

**Upstream:** https://github.com/discopy/discopy · **Docs:** https://docs.discopy.org ·
**License:** BSD-3-Clause · **Pin:** `references/repos.toml` (the same commit as the
`discopy` dependency in `pyproject.toml`).
Fetch a local clone with `python3 scripts/fetch_references.py --repos --only discopy`
(into `references/repos/discopy/`, gitignored).

## When to consult

- **`ehyp/theories/`** — every doctrine presentation is written with discopy
  `Ty`/`Box`/`Diagram` (monoidal → symmetric → frobenius → …); check the upstream class
  hierarchy when a presentation relies on a specific module's axioms.
- **`ehyp/functors/diagram_carrier.py`** (lower) and
  **`ehyp/functors/carrier_diagram.py`** (extract) — the only bridges between discopy
  diagrams and the numeric carrier; consult `monoidal.Diagram`'s layer/offset encoding.
- **Conformance** (`tests/core/carrier.py`) — the carrier duck-types a discopy category
  (`then`/`tensor`/`id`); laws hold up to e-graph equality, not `==`.
- **E-hypergraphs** — DisCoPy's `Hypergraph` is the combinatorial view Bonchi et al. use;
  compare with `papers/e-hypergraphs/` and `papers/bonchi-string-diagrams-i/`.

## Entry points (read these first)

| Module | Use |
|--------|-----|
| `discopy/monoidal.py` | `Ty`, `Box`, `Diagram`, `Layer`, `>>` / `@`, whiskering |
| `discopy/symmetric.py` | `Swap`, symmetric monoidal structure |
| `discopy/frobenius.py` | Spiders, special commutative Frobenius algebras |
| `discopy/hypergraph.py` | `Hypergraph`, cospans, pushout — Bonchi-style combinatorics |
| `discopy/drawing/` | `Equation(lhs, rhs)` and diagram rendering |
| `discopy/quantum/zx.py` | ZX diagrams |

## Key DisCoPy concepts for this project

- **Planar vs symmetric:** `monoidal.Diagram` is planar; `symmetric` adds swaps.
- **Hypergraph equality:** `frobenius`/`hypergraph` diagrams compare up to Frobenius/spider
  laws without expanding to SMC — the same equational intent as saturation, decided differently.
- **Functors:** `Functor` evaluation into Python/NumPy — the semantics side of a rewrite.

## Tests worth grepping (upstream)

- `test/syntax/monoidal.py`, `test/syntax/frobenius.py`, `test/syntax/hypergraph.py`
- `test/drawing/drawing.py` — `Equation` rendering

## Related references

- Papers: `[defelice-2020-discopy]`, `papers/bonchi-string-diagrams-i/`, `papers/e-hypergraphs/`
- Repos: `[chyp]` (rewrite prover implementing Bonchi et al. Part II), `[pyzx]` (ZX rewriting)
- Toumi, de Felice & Yeung (2022), *DisCoPy for the quantum computer scientist*, arXiv:2205.05190
  `[toumi-2022-discopy-quantum-cs]`
