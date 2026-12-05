# Yarrow Diagrams (upstream reference)

**Upstream:** https://github.com/yarrow-id/diagrams · **Paper:** arXiv [2305.01041](https://arxiv.org/abs/2305.01041) · **PyPI:** `yarrow-diagrams`

License: MIT. Fetch a local clone with `python3 scripts/fetch_references.py --repos --only yarrow-diagrams` (into `references/repos/yarrow-diagrams/`, gitignored; pinned in `references/repos.toml`).

## When to consult

- **GPU / data-parallel string diagram IR** — alternative to DisCoPy's layered term encoding
- Implementing **composition / tensor** on diagram graphs without DisCoPy term trees
- **Bipartite multigraph + finite-function** array algorithms (prefix sum, stable sort, connected components)
- **Frobenius / hypergraph** native representation (spiders, copy) — see `yarrow/decompose/frobenius.py`
- **Optics / reverse derivatives** case study (paper §10) — gradient learners

## Entry points

| Module | Use |
|--------|-----|
| `yarrow/diagram.py` | `AbstractDiagram` — cospan `(s, t, G)` of bipartite multigraph |
| `yarrow/bipartite_multigraph.py` | Internal wiring `G` (W, Ei, Eo, X ports) |
| `yarrow/finite_function.py` | Array-backed maps `A → B` (legs `s`, `t`) |
| `yarrow/array/numpy.py` | Default numpy backend |
| `yarrow/segmented/operations.py` | Segmented finite functions (N-fold tensor) |
| `yarrow/functor/optic.py` | Functor to optics (paper §9–10) |
| `GPU_ACCELERATION.md` | CuPy backend notes |

## Core data model (paper Def 4.1 / Prop 4.3)

```python
class Diagram:
    s: FiniteFunction   # A → G(W)
    t: FiniteFunction   # B → G(W)
    G: BipartiteMultigraph
```

- **Tensor:** `s = s0 @ s1`, `t = t0 @ t1`, `G = G0 @ G1` — PRAM **O(1)** (Prop 4.12)
- **Composition:** tensor then coequalize shared boundary wires via connected components — sequential **linear**, parallel **O(log n)** (§4.4, Prop 4.16)
- **From Σ-term:** ancestor maps + wiring maps — §7–8

## vs the e-hyp engine

| Yarrow | e-hyp engine |
|--------|------------|
| Diagram as graph cospan | Columnar SoA carrier of cells (`ehyp/core/_store.py`), lowered from discopy diagrams |
| Parallel array ops | Single-threaded numba loops; interpreted join matcher (`ehyp/functors/carrier_matcher/_ematch.py`) |
| Frobenius native | Frobenius doctrine presentation (`ehyp/theories/frobenius.py`) |
| No equality saturation | `Carrier.saturate()` (READ / WRITE / REBUILD) |

Use Yarrow when the bottleneck is **diagram combinatorics at scale**; use the e-hyp engine when the bottleneck is **equational search / proofs**.

## Related references

- Paper: `references/papers/data-parallel-string-diagrams/` `[wilson-2023-data-parallel-string-diagrams]`
- DisCoPy: `[discopy]` (term-level diagrams)
- Bonchi hypergraphs: `papers/bonchi-string-diagrams-i|ii/`
