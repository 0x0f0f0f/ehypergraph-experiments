---
type: repo
key: foresight
name: foresight
title: "foresight — Parallel and Customizable Equality Saturation (Scala)"
authors: [Van der Cruysse]
year: 2026
repo_url: "https://github.com/jonathanvdc/foresight"
paper: vandercruysse-2026-parallel-customizable-eqsat
entry_points: ["foresight/src/main/scala/foresight/eqsat/saturation/Strategy.scala", "commands/CommandSchedule.scala", "hashCons/mutable/SlottedUnionFind.scala", "examples/incremental/"]
fetch: "python3 scripts/fetch_references.py --repos --only foresight"
summary: >
  Scala reference implementation of Parallel and Customizable Equality Saturation:
  lock-free atomic union-find, deferred SSA command batching, composable saturation
  strategy DSL, and generalized metadata callbacks (incremental EqSat via versions).
consult_for: >
  Thread-safe union-find, deferred add/union batching, Strategy combinators, Analysis callbacks.
---

# foresight — Parallel and Customizable Equality Saturation (Scala)

**Cite as:** `[foresight]` (the repository, https://github.com/jonathanvdc/foresight, Apache-2.0) and
`[vandercruysse-2026-parallel-customizable-eqsat]` (the paper: Van der Cruysse, Zayed, Peng & Dubach,
CC 2026, DOI 10.1145/3771775.3786266). Fetch a local clone with `python3 scripts/fetch_references.py --repos --only foresight` (into `references/repos/foresight/`, gitignored; pinned in `references/repos.toml`). Companion to
`references/papers/parallel-customizable-eqsat/` `[vandercruysse-2026-parallel-customizable-eqsat]`.

The repo also implements **slotted e-graphs** (binding-aware eclasses for λ-calculus /
De Bruijn–free variable handling) on top of the parallel core.

## Directory map

```
foresight/src/main/scala/foresight/eqsat/
  hashCons/
    mutable/
      SlottedUnionFind.scala     ← union-find (AtomicReferenceArray, path-compression-safe reads)
      HashConsEGraph.scala       ← mutable e-graph: add/union/rebuild loop
      MutableEClassData.scala    ← per-eclass node list
    immutable/
      SlottedUnionFind.scala     ← immutable snapshot of UF
      HashConsEGraph.scala       ← immutable e-graph (copy-on-write via FreezableEGraph)
    AbstractMutableSlottedUnionFind.scala  ← findAndCompressOrNull (shared path compression)
    ReadOnlyHashConsEGraph.scala  ← read interface
    PermutationGroup.scala        ← slot permutation group (for λ-substitution)

  commands/
    CommandSchedule.scala              ← the deferred SSA batch structure + apply()
    CommandScheduleBuilder.scala       ← sequential builder
    ConcurrentCommandScheduleBuilder.scala  ← concurrent builder (ConcurrentLinkedQueue per batch)

  saturation/
    Strategy.scala                     ← Strategy[Node, EGraph, Data] DSL (the main abstraction)
    SearchAndApply.scala               ← one round: parallel match → collect → apply schedule
    RepeatUntilStableBuilder.scala     ← repeatUntilStable combinator
    BackoffRuleApplication.scala       ← egg-parity BackOff scheduler
    MaximalRuleApplication.scala       ← apply all matches (no banning)
    StochasticRuleApplication.scala    ← random subset sampling
    priorities/                        ← match priority weighting (curve-fitted, reweighted, uniform)

  rewriting/patterns/
    PatternCompiler.scala              ← pattern → VM instruction sequence
    Machine.scala                      ← VM runner (iterate e-classes, bind vars, check constraints)
    Instruction.scala                  ← Bind / CheckSameClass / CheckNode / etc.
    PatternApplier.scala               ← produce CommandSchedule from pattern match + RHS template
    CompiledPattern.scala              ← compiled pattern + searcher/applier pair

  metadata/
    Analysis.scala                     ← Analysis[A] typeclass: make/join/onAddMany/onUnionMany

  immutable/
    EGraph.scala                       ← immutable EGraph interface
    EGraphWithMetadata.scala           ← EGraph + typed metadata map
    EGraphWithRecordedApplications.scala  ← records which rules fired (for caching)

  mutable/
    EGraph.scala                       ← mutable EGraph: tryAddMany / unionMany
    FreezableEGraph.scala              ← wraps mutable, produces immutable via freeze()
    AnalysisMetadata.scala             ← mutable metadata, updated via callbacks

  parallel/
    ParallelMap.scala                  ← parallelism abstraction (map over collection)
    TimedParallelMap.scala             ← wraps ParallelMap, records wall-time per phase

foresight/src/main/scala-3/foresight/eqsat/lang/
    Language.scala                     ← Scala 3 enum-based language definition DSL
    LanguageAnalysis.scala             ← lattice analysis on Language
    LanguageOp.scala                   ← operator encoding/decoding

examples/src/main/scala/foresight/eqsat/examples/
    incremental/
      IncrementalSaturation.scala      ← Soi et al. incremental EqSat via VersionMetadata
      ImmutableVersionMetadata.scala   ← version metadata (eclass version numbers)
      TopKCostAnalysis.scala           ← top-k cheapest enodes per eclass (the runaway guard)
    liar/                              ← LIAR compiler benchmark (the paper's main evaluation)
    arith/, poly/, mm/, vector/, sdql/ ← other example domains
```

## Key algorithms with file pointers

### Thread-safe union-find
`hashCons/mutable/SlottedUnionFind.scala`

Parent array is `AtomicReferenceArray[EClassCall]`. `findOrNull` calls
`findAndCompressOrNull` (in the abstract base), which does iterative path compression
via `parents.lazySet` — safe for concurrent readers because each read of a stale
pointer just does one extra hop. Write operations (`add`, `union`) are NOT called
concurrently; they run on a single thread after the parallel match phase completes.

### Deferred SSA command batching
`commands/CommandSchedule.scala` + `ConcurrentCommandScheduleBuilder.scala`

During parallel match, each rule thread appends to `ConcurrentLinkedQueue` per batch
bucket (batch 0 = nodes with no symbol dependencies; batch N = nodes that reference
virtual symbols from batch N-1). After all rules finish, `CommandSchedule.apply()`:
1. `egraph.tryAddMany(batch0)` — adds ground nodes, gets real `EClassCall`s
2. For each batch k>0: reify virtual symbols → `tryAddMany`
3. `egraph.unionMany(unions)` — all unions after all adds

This breaks the sequential match→apply dependency while preserving correctness.

### Strategy DSL
`saturation/Strategy.scala`

`Strategy[NodeT, EGraph, Data]` is a function `(egraph, data, cancel) → (egraph', data', changed)`.
Key combinators (all return `Strategy`):
- `thenApply(other)` — sequence
- `repeatUntilStable` — loop until `changed == false`
- `withIterationLimit(n)` — cap iterations
- `withTimeout(d)` — honour cancellation token
- `withChangeLogger(f)` — side-effecting debug hook

`SearchAndApply` wraps a `RuleApplication` (Backoff / Maximal / Stochastic) into a Strategy.

### Pattern matching VM
`rewriting/patterns/PatternCompiler.scala` + `Machine.scala`

`PatternCompiler` converts a `Pattern[NodeT]` to a list of `Instruction`s.
`Machine.run(egraph, instructions)` iterates e-classes, binding pattern variables;
instructions are `Bind(var, node_shape)`, `CheckSameClass(var1, var2)`,
`CheckNode(var, op, children)`, `Yield(subst)`. Matches are returned as `PatternMatch`
(a substitution `var → EClassCall`).

### Metadata / Analysis callbacks
`metadata/Analysis.scala` + `mutable/AnalysisMetadata.scala`

`Analysis[A]` requires: `make(node) → A`, `join(A, A) → A`, and optionally
`onAddMany(nodes, results)` / `onUnionMany(pairs)` called in parallel after each
`tryAddMany`/`unionMany`. Registered analyses run concurrently. This is what hosts:
- `ConstantAnalysis` (constant folding)
- `TopKCostAnalysis` (incremental EqSat's runaway guard)
- `ImmutableVersionMetadata` (version numbers for incremental EqSat)

### Incremental EqSat (Soi et al. via metadata)
`examples/incremental/IncrementalSaturation.scala`

Uses `VersionMetadata` (Analysis) to assign per-eclass version numbers. Rule matching
is filtered to only fire at the root position of eclasses at the current version (via
`LatestVersionOrTopKInstruction` searcher wrapper). `TopKCostAnalysis` maintains top-k
cheapest enodes per eclass for the non-root positions. This is the full Soi et al.
incremental EqSat algorithm, implemented entirely within the metadata + strategy DSL
— no fork of foresight core required.

## Paper section → source file mapping

| Paper section | Source |
|---|---|
| §3 Thread-safe union-find | `hashCons/mutable/SlottedUnionFind.scala` + `AbstractMutableSlottedUnionFind.scala` |
| §4 Deferred SSA commands | `commands/CommandSchedule.scala`, `ConcurrentCommandScheduleBuilder.scala` |
| §5 Strategy DSL | `saturation/Strategy.scala`, `SearchAndApply.scala`, `RepeatUntilStableBuilder.scala` |
| §6 Generalized metadata | `metadata/Analysis.scala`, `mutable/AnalysisMetadata.scala` |
| §7 Incremental EqSat | `examples/incremental/` |
| §8 LIAR evaluation | `examples/liar/` |

## Navigation guide

- **Union-find internals**: start at `SlottedUnionFind.scala` (mutable), look at
  `AbstractMutableSlottedUnionFind.findAndCompressOrNull` for path compression.
- **How parallel match works**: `SearchAndApply.scala` → see how it calls
  `RuleApplication.apply(egraph, rules, parallelize)` which returns a `CommandSchedule`,
  then calls `schedule.apply(egraph, parallelize)`.
- **How to add a new analysis**: implement `Analysis[A]`, register via
  `EGraphWithMetadata.withAnalysis(myAnalysis)`.
- **Strategy composition**: `Strategy.scala` — all combinators are in the companion
  object or as extension methods. Start from `SearchAndApply.apply`.
- **Slots / λ-binding**: `Slot.scala`, `Permutation.scala`, `PermutationGroup.scala`,
  `SlottedUnionFind` (both variants). Slots are De Bruijn–free variable handles;
  eclasses carry a slot set and morphisms carry permutations.
- **Incremental EqSat**: `examples/incremental/IncrementalSaturation.scala` is
  self-contained; `VersionMetadata` + `TopKCostAnalysis` are the two analyses.

## Relation to the e-hyp engine

| foresight concept | e-hyp engine equivalent |
|---|---|
| `CommandSchedule` batches | phase-split READ → WRITE → REBUILD (`ehyp/core/_rebuild.py`) |
| `Strategy` DSL | `Carrier.saturate(fuel=…, until=…)` + the `mask: int64` rule selection of `TheoryMatcher.run` |
| `Analysis` callbacks | enrichment values on the union-find pointer (`ehyp/core/enrichment.py`) + proof rows (`ehyp/core/proof.py`) |
| `VersionMetadata` | no analogue (no incremental versioning) |
| `TopKCostAnalysis` | no analogue (only a fuel limit) |
| `ParallelMap` | none: matching is single-threaded |
