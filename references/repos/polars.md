---
type: repo
key: polars
name: polars
title: "Polars — columnar DataFrame query engine"
authors: [Vink, "and contributors"]
year: 2024
repo_url: "https://github.com/pola-rs/polars"
url: "https://github.com/pola-rs/polars"
entry_points: ["crates/polars-ops/src/frame/join/args.rs", "crates/polars-plan/src/plans/optimizer/join_utils.rs", "docs/source/user-guide/lazy/optimizations.md"]
fetch: "python3 scripts/fetch_references.py --repos --only polars"
summary: >
  Rust-core columnar DataFrame query engine. Not an e-graph rewriter; consulted for
  industrial relational join execution — hash-join internals, predicate/projection
  pushdown, cardinality-aware build-side selection.
consult_for: >
  Hash-join internals, pushdown, build_shortest_table, ExprOrigin routing (historical: drove a polars matcher in the predecessor prototype).
---

# polars (upstream reference)

> **Historical.** This overlay was written for the predecessor prototype (not published),
> whose matcher was built on polars joins. Every mention below of `_matcher_polars.py`,
> `match.py`, `QueryPlan`, `run_query*`, `theory.saturate()`, JAX or `tests/…` refers to
> that prototype, not to this repository; the shipped matcher
> (`ehyp/functors/carrier_matcher/_ematch.py`) does not use polars. The join-engineering
> notes remain useful background.

**Upstream:** https://github.com/pola-rs/polars · **License:** MIT · **Cite as:** Vink and the Polars contributors, *Polars* `[polars]`. Fetch a local clone with `python3 scripts/fetch_references.py --repos --only polars` (into `references/repos/polars/`, gitignored; pinned in `references/repos.toml`).

Polars is a **columnar DataFrame query engine** (Rust core, Python/R/Node frontends). It is **not** an e-graph or hypergraph rewriter. Consult it for **industrial relational join execution** — the same algorithm family as the predecessor prototype's relational e-matching (`match.py`, `_matcher_polars.py`), the interpreted join in `ehyp/functors/carrier_matcher/_ematch.py`, and egglog's `core-relations` free-join.

**Do not consult for:** DPO / DPOI, e-hypergraphs, convex subgraph matching, proof trees, or string-diagram semantics — use Bonchi I–II, Tiurin et al., and `repos/chyp.md` instead.

## When to consult

- Tuning **join order**, **build vs probe side**, or **seminaive delta** in `_matcher_polars.py`
- Comparing **lazy IR optimizations** (predicate pushdown, cardinality) to `QueryPlan.elim_order`
- Designing unified columnar e-graph / e-hypergraph tables
- Benchmarking CPU matcher vs JAX `_join_mask` (`tests/test_match_bench.py`)
- Understanding why **hash join + partitioned build** beats naive nested loops at scale

## What the predecessor prototype attempted (context)

| Attempt | Status | Polars relevance |
|---------|--------|------------------|
| **Relational e-matching** (Zhang et al.) via `QueryPlan` + JAX `_join_mask` | Shipped in `match.py` | Same CQ model; Polars adds hash-join engineering |
| **Polars CPU matcher** `_matcher_polars.py` | Shipped; `theory.saturate()` uses it when no `proof_forest` | Direct mapping — progressive inner/cross join chain |
| **Pre-split `(arity, op_id)` tables** | Shipped (`build_op_tables`, `get_canonical_frames`) | Analogous to projection pushdown / indexed relations |
| **Seminaive delta triggers** | Shipped (`build_delta_tables`, per-atom trigger union) | Same as Datalog Δ-rules; distinct from SQL semi-join |
| **Most-constrained atom first** (`compile_pattern` elim_order) | Shipped | Weak cousin of Polars build-side / cardinality heuristics |
| **E-hypergraph matcher** (`matcher.py` of the e-hypergraph package) | Backtracking over boxes | **Not** relational — Polars does not help here |
| **DPO / convex DPOI** (`dpo.py`, `destructive.py`) | Host-side pushouts | Out of scope for Polars |
| **Unified polars+numba e-hypergraph tables** | Planned, not built | Polars schema + join + groupby rebuild target |
| **Cost-based join reordering (WCOJ / free-join)** | Not shipped | See `repos/egglog/core-relations/src/free_join/` first; Polars has no generic WCOJ |

Profiling note (predecessor prototype): on realistic saturation, **`run_query_polars` was often ~5–15% of wall time**; rebuild and Python overhead dominated. Polars patterns help the matcher slice, not congruence closure.

## Architecture (relevant slices only)

```
Lazy DSL / SQL
  → IR arena (Filter, Scan, Join, …)     polars-plan/src/plans/ir/
  → Optimizer (predicate/projection pushdown, join ordering, CSE)
  → Physical plan / streaming graph       polars-stream/src/physical_plan/
  → Hash / semi-anti / cross join         polars-ops/src/frame/join/
  → Columnar chunks + SIMD + morsels      polars-core/, polars-compute/, polars-stream/morsel.rs
```

## Entry points

| Path | Use |
|------|-----|
| `docs/source/user-guide/lazy/optimizations.md` | Optimizer catalog (predicate pushdown, join ordering, cardinality) |
| `docs/source/user-guide/lazy/query-plan.md` | Lazy plan mental model |
| `crates/polars-plan/src/plans/ir/mod.rs` | `IR` enum — relational ops as plan nodes |
| `crates/polars-plan/src/plans/optimizer/mod.rs` | Optimizer pipeline orchestration |
| `crates/polars-plan/src/plans/optimizer/join_utils.rs` | `ExprOrigin` — classify predicates by join input (Left/Right/Both) |
| `crates/polars-plan/src/plans/optimizer/predicate_pushdown/join.rs` | Push filters below joins; cross→inner rewrites |
| `crates/polars-ops/src/frame/join/args.rs` | `build_shortest_table` — hash the smaller relation |
| `crates/polars-ops/src/frame/join/hash_join/single_keys_inner.rs` | Partitioned hash build + parallel probe |
| `crates/polars-ops/src/frame/join/hash_join/single_keys_semi_anti.rs` | Semi/anti = membership only, no row pairing |
| `crates/polars-ops/src/frame/join/cross_join.rs` | Explicit Cartesian product |
| `crates/polars-stream/src/nodes/joins/equi_join.rs` | Streaming build side from `CardinalitySketch` |
| `crates/polars-stream/src/morsel.rs` | Batch sizing for streaming execution |

## Maps to the predecessor prototype's matcher

| Polars concept | Predecessor prototype |
|----------------|------------|
| Relation / table scan | Per-`(arity, op_id)` enode table (`to_jax_tables`, `get_canonical_frames`) |
| Filter pushdown to scan | `const_vals` filters on atoms before join (`_matcher_polars.py` L96–102) |
| `ExprOrigin` (Left/Right/Both) | Tag atom slots as owner vs arg; push ground constants to earliest atom |
| Inner equi-join on keys | Progressive join on shared `v{i}` columns (`_matcher_polars.py` L137–146) |
| Cross join (no shared keys) | Same — cross when atom subgraphs share no variables yet |
| Hash **build shorter side** | Future: pick smallest post-filter atom table as build index |
| Semi/anti join | Existence check without materializing pairs — useful for "rule already fired?" dedup |
| Join ordering (cardinality estimate) | Stronger than current `elim_order` heuristic; candidate for `compile_pattern` v2 |
| Seminaive (not in Polars SQL sense) | `run_query_seminaive` / polars delta trigger-per-atom union |
| Morsels / SIMD batches | JAX pow2-padded binding batches + `_join_mask` static kernels |
| Lazy query plan DAG | `QueryPlan(atoms, elim_order)` — fixed small CQ, not general optimizer |

## Engineering patterns worth borrowing

1. **Pre-split relations by key** — avoid per-rule full-table scan. Already done via `(arity, op_id)` dict; keep this invariant.

2. **Build the smaller side** — `build_shortest_table` in `join/args.rs` (~L398–404). After filtering by `op_id`, build a hash index on the **smallest atom extension** before probing with larger tables.

3. **Partitioned hash tables + parallel probe** — `single_keys_semi_anti.rs` partitions keys across threads. Maps to sharded binding indexes when match volume grows.

4. **Semi-join as existence, not enumeration** — semi/anti only tracks membership in the build set. Analogue: "has this substitution been seen?" without widening the binding DataFrame.

5. **Predicate classification by input** — `ExprOrigin` bitfield in `join_utils.rs`. At compile time, attach each pattern constraint to the earliest atom that can enforce it.

6. **Cross only when no equi-keys** — both Polars and `_matcher_polars.py` use cross join only when join columns are disjoint; guards accidental Cartesian blowup on disconnected pattern atoms.

7. **Deterministic output order** — `_matcher_polars.py` uses `.unique().sort(sel)` after parallel joins. Match for proof replay / regression tests.

8. **Static kernel specialization** — Polars dtype dispatch + SIMD; the predecessor's `static_argnames` on `_join_mask`. Keep arity/`var_slots` static; batch size pow2 ≈ morsel sizing.

## What is NOT relevant

- Window functions, pivots, time series, Parquet I/O, cloud sinks
- Polars **GPU** path (RAPIDS/cuDF collect) — not JAX e-graph rebuild
- **IEJoin / asof / range joins** — inequality keys; e-matching is equality on eclass ids
- SQL **semi-join** in the relational-algebra sense — different from Datalog seminaive Δ
- Expression "pattern matching" in Polars docs — column name globs, not term patterns
- **Multi-way join reordering (Selinger / WCOJ)** — Polars does not implement generic worst-case optimal join for arbitrary hypergraph queries; see egglog free-join + Zhang et al. paper instead
- **Hypergraph / DPO / e-box** — zero implementation in this repo

## Relation to other references

| Topic | Consult instead |
|-------|-----------------|
| Relational e-matching theory | `papers/relational-e-matching/` |
| Datalog + EqSat fixpoint | `repos/egglog/` |
| Free-join / join planning | `repos/egglog/core-relations/src/free_join/` |
| Convex DPOI on hypergraphs | `papers/bonchi-string-diagrams-ii/`, `repos/chyp/` |
| E-hypergraphs / EDPOI | `papers/e-hypergraphs/` |
| GPU diagram IR (Wilson-Zanasi) | `[yarrow-diagrams]` |

## Fetch

`python3 scripts/fetch_references.py --repos --only polars` (shallow, at the pin in `references/repos.toml`).
Do not treat the full tree as required reading — use the entry points above and grep from there.
