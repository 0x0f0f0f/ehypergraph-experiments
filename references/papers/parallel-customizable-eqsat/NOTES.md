---
type: paper
key: vandercruysse-2026-parallel-customizable-eqsat
title: "Parallel and Customizable Equality Saturation"
authors: [Van der Cruysse, Zayed, Peng, Dubach]
year: 2026
venue: "CC '26"
doi: "10.1145/3771775.3786266"
url: "https://doi.org/10.1145/3771775.3786266"
slug: parallel-customizable-eqsat
summary: >
  Foresight is a Scala equality-saturation library addressing egg/egglog's
  single-threaded execution, rigid loops, and lattice-locked analyses via a
  thread-safe union-find, deferred SSA-form commands for parallel rewriting, a
  combinator-based strategy DSL, and callback-based generalized metadata.
consult_for: >
  Thread-safe union-find design, deferred-command parallel rewriting, the
  composable saturation-strategy DSL, and generalized metadata callbacks
  (subsuming lattice analyses and incremental-EqSat e-class versions).
---

# Parallel and Customizable Equality Saturation — NOTES

**Cite as:** Van der Cruysse et al. (2026), *Parallel and Customizable Equality Saturation* · **DOI:** 10.1145/3771775.3786266 · **Source:** see `SOURCE.md`

## TL;DR

**Foresight** is a Scala equality saturation library that addresses three limitations of
egg/egglog: (1) single-threaded execution, (2) rigid/hard-coded saturation loops, and
(3) e-class analyses locked to a lattice structure. Solutions: a thread-safe union-find
enabling parallel e-matching; deferred SSA-form "commands" enabling parallel rewriting;
a combinator-based declarative strategy DSL replacing fixed saturation loops; and a
callback-based generalized metadata interface that subsumes e-class analyses and novel
data such as e-class versions. Evaluated on Horner's method, matrix associativity, latent
idiom recognition (LIAR), custom scalability strategies (Isaria, SymPy-style backoff),
and incremental equality saturation. Beats egglog on large matrix associativity (due to
parallelism); 16× geometric mean speedup over LIAR; egg remains faster in absolute terms
due to Rust vs. JVM overhead.

## When to Consult

- Designing **parallel e-matching** or a thread-safe e-graph: see §4.1 + atomic union-find.
- Implementing a **composable saturation strategy DSL** (backoff, timeout, rebase, phase
  separation, iteration limits): see §5 strategies + combinators.
- Adding **generalized e-graph metadata** that isn't a lattice (e.g., version tracking,
  proof provenance, per-eclass annotations beyond join-semilattice): see §6 + §6.2.
- Understanding **incremental equality saturation** (versioned e-classes, version-gated
  matching across a sequence of terms): see §7.5 + paper [24] (Soi et al., EGRAPHS 2025).
- Comparing saturation engine trade-offs (egg/egglog/hegg/slotted/Foresight): see §7.
- Expressing Isaria-style **phase-separated** or SymPy-style **bounded multi-round**
  strategies in ~10 lines: see §7.4.

## Key Contributions

1. **Parallel e-matching** via atomic union-find (parent array with atomic updates;
   path compression preserved; no global locks; fully parallel multi-thread find).

2. **Deferred commands + batching**: match application generates SSA-form commands
   (`add` = e-node insertion, `union` = e-class union) rather than immediately mutating
   the e-graph. Commands are: (a) simplified in parallel (pre-resolve already-present
   nodes), (b) topologically sorted into maximal dependency-free batches, (c) applied
   in bulk via `addMany`/`unionMany`. This breaks the sequential dependency in classic
   match application.

3. **Declarative saturation strategies**: composable building blocks —
   - *Base strategies*: `MaximalRuleApplication`, `BackoffRuleApplication` (exponential
     backoff quota + cooldown), stochastic application.
   - *Combinators*: `.repeatUntilStable`, `.withTimeout(t)`, `.withIterationLimit(n)`,
     `.thenApply(strat)`, `.thenRebase(extractor)`, analysis/metadata attachment, logging.
   - Type: `Strategy = EGraph → EGraph | None`; returning `None` signals fixpoint/stop.
   - Example (Fig. 4d):
     ```
     BackoffRuleApplication(rules, n, c)
       .withTimeout(timeout)
       .withIterationLimit(iterationLimit)
       .repeatUntilStable
     ```

4. **Generalized metadata** via callback interface:
   ```
   interface Metadata:
     def onAddMany(added: Seq[(ENode, EClass)], after: EGraph) -> Metadata
     def onUnionMany(equivalences: Set[Set[EClass]], after: EGraph) -> Metadata
   ```
   Multiple metadata instances' callbacks are invoked **in parallel** after each
   `addMany`/`unionMany` batch. This subsumes e-class analyses (lattice join expressed
   via `onUnionMany`) and non-lattice data (e-class versions, proof provenance).

## Method

### Thread-Safe Union-Find (§4.1)

Standard union-find with path compression is unsafe for concurrent reads because `find`
mutates parent pointers during compression. Foresight stores parents in an **atomically
updated array** so all writes are published via atomic operations. `find` still does path
compression but all CAS updates are safe from multiple threads. This allows all e-matching
threads to call `find` concurrently without locks.

### Deferred Commands + SSA (§4.2–4.3)

Classic approach (Fig. 2a): for each match, immediately call `egraph.apply(match)` —
sequential, since each insertion may return or create an e-class needed by the next.

Foresight (Fig. 2b):
```
matches = findMatches(rules, egraph.classes)     # fully parallel
commands = computeUpdates(matches)               # fully parallel
addCmds, unionCmds = simplifyAndBatch(commands)
return egraph.addMany(addCmds).unionMany(unionCmds)  # partially parallel
```

Commands are SSA over two operators:
- `%k = add(op, %i, %j, …)` — insert e-node with given arguments
- `union %i, %j` — merge two e-classes

**Simplification**: pre-resolve insertions already present in the e-graph from parallel
threads (e.g., inserting integer literal `2` that is already in class `b` → replace `%0`
with `b` everywhere). Reduces sequential work before batched application.

**Batching**: build dependency DAG of `add` commands; partition into maximal batches
where no intra-batch dependencies exist. Each batch can be applied in parallel. Unions
are applied after all add batches.

### Saturation Strategies (§5)

The classic saturation loop (Fig. 4a) is a degenerate strategy: `MaximalRuleApplication(rules).repeatUntilStable`.

A more typical instantiation is Fig. 4d above. `withIterationLimit` is implemented as
a simple closure wrapping an inner strategy (Fig. 5):
```
def withIterationLimit(inner_strat, limit):
  i = 0
  def apply(egraph):
    i += 1
    if i < limit: return inner_strat(egraph)
    return None
  return apply
```

Isaria's phased pipeline (§7.4.1) in Foresight:
```
def phase(rules):
  MaximalRuleApplication(rules).withTimeout(phaseTimeout).repeatUntilStable

phase(expansionRules)
  .thenApply(phase(simplificationRules))
  .withTimeout(expansionAndSimplTimeout)
  .thenRebase(extractor, areEquivalent)
  .repeatUntilStable
  .thenApply(phase(idiomRules))
```

SymPy-style bounded backoff (§7.4.2):
```
BackoffRuleApplication(rules, n, coolOff)
  .withIterationLimit(iterationLimit)
  .repeatUntilStable
  .thenRebase(extractor)
  .withIterationLimit(cycles)
  .repeatUntilStable
```

### Generalized Metadata (§6)

E-class analyses (§6.1): `onAddMany` initializes lattice value for fresh e-classes;
`onUnionMany` queries union-find for leader e-class, applies `join`, propagates upward.
Concerns separated from e-graph invariant maintenance (unlike egg where analysis updates
are interleaved with rebuild).

E-class versions (§6.2) — not expressible as e-class analyses because versions are not a
function of e-node structure and do not propagate upward through join. Implementation:
- `onAddMany`: set version of newly-inserted e-classes to version of latest term being
  processed.
- `onUnionMany`: version of merged e-class = `min` of member versions; no upward
  propagation.
- `onAddNewTerm(term)`: signals a new top-level term; assigns new version to all
  e-classes in that term.

This is what made incremental equality saturation [24] require forking egg. In Foresight
it is a library-level metadata implementation with no core changes.

## Results

### Horner's Method / Matrix Associativity (§7.2)

Saturation times normalized to egg (lower = faster):
- Sequential Foresight: 1.4–4.1× slower than egg across kernels.
- Parallel Foresight (8 threads): 1.4–3.9× slower than egg on Horner; on 80mm matrix
  associativity, parallel Foresight beats egglog (which is 3.6× slower than egg itself).
- Difference vs. egg attributed to JVM memory overhead (Table 1: Foresight heap 17–55 MB
  vs. egg RSS 3–13 MB) — not algorithmic.
- Parallel Foresight beats hegg and slotted on all benchmarks.

### LIAR / Latent Idiom Recognition (§7.3)

- **Geometric mean 16× speedup** over original LIAR (Scala, same language), across
  PolyBench/BLAS kernels (Figure 7).
- Finds **higher-quality idioms** than original LIAR on 2mm (gemm+memset vs. axpy+gemv;
  3× run-time speedup on the emitted code), gemm (1× gemm+transpose vs. 3× axpy+gemv;
  10× run-time speedup).
- Slotted e-graphs eliminate De Bruijn shift rules; type inference moved to e-class
  analysis.
- Parallel scalability (Fig. 8 / stencil2d kernel): e-matching + command generation scale
  near-linearly; metadata union plateaus when threads > number of active analyses;
  hashconsing is sequential (bottleneck). Overall saturation speedup on stencil2d: 1.7×;
  on 80mm: 2.6×.

### Scalability Strategies (§7.4)

Isaria strategy: 819 lines of Rust in original → ~10 lines of Foresight combinators.
SymPy strategy: similarly ~6 lines.
Expressiveness result: applying SymPy strategy to LIAR improves solutions; Isaria
strategy degrades them — cross-application insight enabled by reusable strategy encoding.

### Incremental EqSat (§7.5)

Foresight-based incremental saturation (Fig. 10): saturation time for a sequence of n
polynomial expressions grows much more slowly than isolated per-expression saturation,
reproducing the expected behavior of [24] without forking the library.

## Assumptions and Limitations

- **JVM overhead**: Foresight consistently loses to egg in absolute wall time on all
  tested benchmarks. The gap is attributed to memory allocation patterns (Table 1) and
  GC, not algorithmic inferiority.
- **Standard e-matching**: Foresight uses standard e-matching (Moura & Bjørner 2007 [15]),
  not relational e-matching (Zhang et al. 2022 [38]). The paper explicitly notes these
  are orthogonal. Relational e-matching is used by egglog and hegg.
- **Hashconsing is sequential**: the hashcons update in `addMany` cannot be parallelized
  across e-node insertions (sequential dependency). This is the bottleneck at high thread
  counts (30% of total at 8 threads for stencil2d).
- **Scala ecosystem**: strategies are Scala combinators; reuse outside Scala requires
  porting. Design generalizes to any modern language.
- **Slotted e-graphs**: Foresight's e-graph implementation is slotted (variable binding
  support), adding complexity vs. plain egg-style e-graphs.

## Open Questions / Future Directions (per §9)

- **Proof reconstruction**: metadata could record e-class merge provenance (congruence
  vs. rule application) as a path toward proof export. Not yet implemented.
- **E-graph segmentation** (Constable [32]) as a composable scalability strategy —
  orthogonal to current ideas, natural future combinator.
- **Learned / MCTS scheduling** (RL policy [1,2,23], MCTS [8]) as strategy implementations.
- Cost-based extraction and dynamic cost functions (already tested via egglog-experimental).

## Relation to the e-hyp engine

Mapping notes written against the predecessor prototype; names below are historical.

- **Parallel e-matching**: the predecessor used polars relational e-matching (single-threaded,
  one `.collect()` per query). Foresight's atomic union-find + per-rule parallel threads
  is an alternative design point.
- **Strategy DSL**: the predecessor's `saturate()` had a hard-coded loop + `BackOffScheduler`.
  Foresight's composable strategy system is a candidate design for a flexible front-end;
  the `BackoffRuleApplication.withTimeout.withIterationLimit.repeatUntilStable` pattern
  covers the scheduling knobs the predecessor hard-coded.
- **Generalized metadata**: the predecessor's proof bookkeeping (`ProofRecorder`, 7-tuple
  congruence witnesses) was a hand-rolled instance of what Foresight's `Metadata`
  interface generalizes. The `onAddMany`/`onUnionMany` design would cleanly host
  proof recording and other annotations (e.g., cost, types).
- **Incremental EqSat**: relevant to the predecessor's `updates_since` / dirty-tracked frame
  cache (`_enode_table.py`). Foresight's e-class version metadata is the mechanism
  that enables version-gated matching in [24], a route to O(touched) incremental rebuild.
- **Deferred commands**: the predecessor batched merges (`_apply_merges_batch` in
  `egraph.py`); the SSA command simplification + batching is a refinement that reduces
  sequential rebuild work by pre-resolving no-op insertions.

## References to Follow Up

- [24] Soi, Driscoll, Wang, Aiken — *Incremental Equality Saturation* (EGRAPHS 2025):
  the e-class version scheme implemented as Foresight metadata. Already in library:
  `references/papers/incremental-equality-saturation/`.
- [34] Willsey et al. — *egg* (POPL 2021): baseline. `references/repos/egg.md`.
- [37] Zhang et al. — *egglog* (PLDI 2023): the comparison target. `references/repos/egglog.md`.
- [38] Zhang et al. — *Relational E-Matching* (POPL 2022): the alternative e-matching
  approach used by egglog; orthogonal to Foresight's design.
  `references/papers/relational-e-matching/`.
- [21] Schneider et al. — *Slotted E-Graphs* (PLDI 2025): the slotted e-graph substrate
  used by Foresight.
- [27] Thomas & Bornholt — *Isaria* (ASPLOS 2024): auto-vectorization with phased EqSat.
- [9] Koehler et al. — *Guided Equality Saturation* (POPL 2024): extraction-based
  beta-reduction, phase separation.

## File Map

```
paper.pdf   — original CC '26 PDF (DOI 10.1145/3771775.3786266)
paper.txt   — plain-text extraction of the PDF (equations lossy; use PDF for math)
SOURCE.md   — provenance
NOTES.md    — this file
```
