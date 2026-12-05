---
type: repo
key: egglog
name: egglog
title: "egglog: Datalog + equality saturation (Rust)"
authors: [Zhang, Wang, Flatt, Cao, Zucker, Rosenthal, Tatlock, Willsey]
year: 2023
venue: "PLDI 2023"
repo_url: "https://github.com/egraphs-good/egglog"
arxiv: "2304.04332"
paper: zhang-2023-egglog
entry_points: ["core-relations/", "src/lib.rs"]
fetch: "python3 scripts/fetch_references.py --repos --only egglog"
summary: >
  Rust engine unifying Datalog and equality saturation: relational rules, semi-naïve
  evaluation, and free-join e-matching. Successor to egg; more composable for multi-pass analyses.
consult_for: >
  Relational rules, semi-naïve eval, free-join e-matching (core-relations/).
---

# egglog (upstream reference)

**Upstream:** https://github.com/egraphs-good/egglog · **Paper:** Zhang et al., PLDI 2023 ([arXiv:2304.04332](https://arxiv.org/abs/2304.04332) — "Better Together: Unifying Datalog and Equality Saturation") · **Cite as:** Zhang et al. (2023), *Better Together* `[zhang-2023-egglog]`

egglog = **equality saturation + Datalog**. Successor to egg; faster and more composable for multi-pass analyses.

License: MIT. Fetch a local clone with `python3 scripts/fetch_references.py --repos --only egglog` (into `references/repos/egglog/`, gitignored; pinned in `references/repos.toml`).

## When to consult

- **Relational e-matching as Datalog joins** — same design family as the join-based matcher `ehyp/functors/carrier_matcher/_ematch.py`; egglog is also the target of the `ehyp/functors/carrier_egglog` source emitter
- **Semi-naïve evaluation** for incremental rule firing
- **Fixpoint semantics** unifying EqSat and Datalog (see also `papers/semantic-foundations-eqsat/`)
- **Union actions / custom merges** on e-classes
- **`.egg` language** syntax for rules, facts, schedules

## Entry points

| Path | Use |
|------|-----|
| `src/lib.rs` | `EGraph` / `Core` API, `Command` enum, program execution |
| `src/ast/` | Parse `.egg` files, desugar, shadowing |
| `core-relations/src/lib.rs` | Relational engine: `Database`, `RuleSet`, `QueryBuilder` |
| `core-relations/src/free_join/` | **Free-join** query execution (join planning) |
| `core-relations/src/table/` | Relational tables backing e-nodes |
| `core-relations/src/uf/` | Union-find for equality |
| `union-find/` | Concurrent UF variant |
| `src/extract.rs` | Cost-based extraction |
| `src/proofs/` | Proof encoding / checking (newer) |
| `egglog-bridge/` | Rust API examples (`examples/math.rs`, `ac.rs`) |

## Architecture (high level)

```
.egg program
  → ast (rules, facts, actions)
  → core_relations::Database  (tables per relation/schema)
  → semi-naïve rule iteration + union-find merges
  → extract (optional cost model)
```

**Equality saturation** is expressed as Datalog rules that **add rows** (new enodes) and **merge** e-classes when LHS = RHS.

## Alignment with this repository

| egglog concept | this repository |
|----------------|------------|
| Relational join on tables | `TheoryMatcher.run` joins over the SoA shards (`ehyp/functors/carrier_matcher/_ematch.py`) |
| Rule selection / schedules | the `mask: int64` argument of `TheoryMatcher.run` |
| `core-relations` free join | the planner lineage of `[wang-2023-free-join]` |
| Union-find | the enriched union-find (`ehyp/core/_uf.py`) |
| `.egg` rules | discopy rules in `ehyp/theories/`; emitted as egglog by `ehyp/functors/carrier_egglog` |

## Running locally

```bash
cd references/repos/egglog
cargo run --release -- tests/math.egg   # example (if present)
cargo test
```

Tutorial: https://egraphs-good.github.io/egglog-tutorial/

## Related references

- egg: `[egg]` (`repos/egg.md`; predecessor API)
- Relational e-matching: `papers/relational-e-matching/`
- Semantic foundations / chase: `papers/semantic-foundations-eqsat/`
- Omelets (bottom-up EMT): `papers/omelets-onions/`
