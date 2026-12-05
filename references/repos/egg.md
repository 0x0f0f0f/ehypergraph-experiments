---
type: repo
key: egg
name: egg
title: "egg: Fast and Extensible Equality Saturation"
authors: [Willsey, Nandi, Wang, Flatt, Tatlock, Panchekha]
year: 2021
venue: "POPL 2021"
repo_url: "https://github.com/egraphs-good/egg"
arxiv: "2004.03082"
paper: willsey-2021-egg
entry_points: ["src/egraph.rs", "src/run.rs", "src/explain.rs"]
fetch: "python3 scripts/fetch_references.py --repos --only egg"
summary: >
  Rust e-graph + equality-saturation library; the canonical match → apply → merge →
  rebuild loop, plus explain() proofs (spanning-tree LCA) and cost-based extraction.
consult_for: >
  Classic EqSat loop, rebuild, explain (Flatt et al. 2022 LCA), test ports (tests/math.rs).
---

# egg (upstream reference)

**Upstream:** https://github.com/egraphs-good/egg · **Paper:** Willsey et al., POPL 2021 ([arXiv:2004.03082](https://arxiv.org/abs/2004.03082)) · **Cite as:** Willsey et al. (2021), *egg* `[willsey-2021-egg]`

Rust library: **e-graphs + equality saturation**. License: MIT. Fetch a local clone with `python3 scripts/fetch_references.py --repos --only egg` (into `references/repos/egg/`, gitignored; pinned in `references/repos.toml`).

## When to consult

- **Classic EqSat loop:** match rules → apply → `merge` → `rebuild` until fixpoint
- **Proof production:** `explain.rs` — spanning-tree LCA algorithm (Flatt et al. 2022 style)
- **Extraction:** `extract.rs`, `lp_extract.rs` — cost-based best term from e-graph
- **Pattern matching:** `pattern.rs`, `machine.rs` — top-down e-matching (contrast with relational / bottom-up)
- Test ports: `tests/math.rs` (ring-law identities)

## Entry points

| File | Use |
|------|------|
| `src/egraph.rs` | `EGraph<L, A>` — hashcons, union-find, `add`, `union`, `rebuild` |
| `src/unionfind.rs` | Union-by-size + path compression |
| `src/rewrite.rs` | `Rewrite`, `Searcher`, rule application |
| `src/run.rs` | `Runner` — saturation loop, limits, scheduling hooks |
| `src/explain.rs` | `Explanation` — proof trees between e-classes |
| `src/extract.rs` | `Extractor` — pick cheapest e-node per class |
| `src/language.rs` | `Language` trait, `define_language!` macro |
| `tests/math.rs` | Ring-law benchmarks / identities |

## Core algorithm (ehyp alignment)

```
for each iteration:
  for each rule:
    matches = ematch(pattern, egraph)
    for m in matches:
      rhs_id = instantiate(rule.rhs, m)
      egraph.union(lhs_id, rhs_id)
  egraph.rebuild()   # congruence closure until quiescent
```

Maps to `Carrier.saturate` (READ → WRITE → REBUILD; `ehyp/core/carrier.py`).

| egg | this repository |
|-----|------------|
| `Language` / `define_language!` | discopy generators lowered through `SymbolTable` (`ehyp/core/_symbols.py`) |
| `Id` e-class | enriched union-find root (`ehyp/core/_uf.py`) |
| `Runner` | `Carrier.saturate` |
| Top-down `ematch` | bottom-up join matcher (`ehyp/functors/carrier_matcher/_ematch.py`) |
| `explain()` | `ehyp/core/proof.py` (`explain`) |

## Key differences from egglog

- **Library API** (Rust types) vs **Datalog language**
- **Destructive** term representation in e-graph nodes vs egglog's relational ENodes
- egg is the **historical baseline** that both this engine and egglog build on

## Related references

- egglog: `[egglog]` (`repos/egglog.md`)
- Relational e-matching: `papers/relational-e-matching/`
- Semantic foundations: `papers/semantic-foundations-eqsat/`
