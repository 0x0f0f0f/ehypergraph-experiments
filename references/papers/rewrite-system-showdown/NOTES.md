---
type: paper
key: hong-2026-rewrite-showdown
title: "Rewrite System Showdown: Stochastic Search vs. EqSat"
authors: [Hong, Soi, Zhang, Aiken]
year: 2026
venue: "EGRAPHS 2026"
arxiv: "2605.19005"
url: "https://arxiv.org/abs/2605.19005"
slug: rewrite-system-showdown
summary: >
  First head-to-head comparison of equality saturation (EqSat) against MCMC
  stochastic search for equational program optimization, over five benchmarks
  (matrix-chain, trig simplification, integration, Szalinski CAD decompilation,
  Halide inequalities). Neither technique Pareto-dominates the other: EqSat wins
  on broad shallow shared-subexpression search, stochastic search wins on deep
  dependent-rewrite chains and scales embarrassingly in parallel at constant
  memory.
consult_for: >
  When to expect EqSat to pay off vs. a cheaper search, benchmarking methodology
  and fair-time accounting for cross-engine comparisons, cost-function and
  rule-scheduling design, and directed-rule unsoundness (equivalence vs.
  refinement) relevant to directed equality saturation.
---

# Rewrite System Showdown: Stochastic Search vs. EqSat

**Cite as:** Hong et al. (2026), *Rewrite System Showdown: Stochastic Search vs. EqSat* · **arXiv:** [2605.19005](https://arxiv.org/abs/2605.19005) · **Source:** see `SOURCE.md`

## TL;DR

A short EGRAPHS '26 paper that finally runs the comparison the egg paper never
did: equality saturation vs. MCMC-based stochastic search on the *same* set of
rewrite rules, over five benchmarks. Both are hosted behind an egg-like
interface (per-node analyses + non-purely-syntactic rules). The headline result:
**neither dominates**. EqSat exploits the e-graph's compression to do wide,
shallow exploration well (near-optimal matrix-chain up to n≈300 in O(n³) space);
stochastic search wins on problems needing long dependent rewrite chains and
scales embarrassingly in parallel at constant memory per thread. The authors
suggest a hybrid may be the "ultimate" engine.

## When to consult this paper

Concrete situations for the e-hyp engine (a string-diagram equality
saturation engine):

- **Deciding whether eqsat is worth it.** The paper's per-benchmark reasoning
  (compression vs. long-chain depth, cost-function guidance) is a checklist for
  when the carrier's saturation loop beats a cheaper local search.
- **Benchmark methodology.** They give a concrete fair-comparison protocol: fixed
  wall-clock budget (10 s, 3 s for Halide), single-threaded EqSat vs. 128-thread
  stochastic search, accounting explicitly for the 128× CPU-time asymmetry. Good
  precedent for how a cross-engine comparison should report time/thread budgets.
- **Scheduling.** egg's `BackOffScheduler`, "pulsing" (extract-and-reseed), and
  guidance are discussed as EqSat's own hyperparameters — relevant to the
  e-hyp engine's bitmask rule selection (`docs/SEMANTICS.md` §12).
- **Directed-rule soundness.** Their equivalence-vs-refinement distinction maps
  onto *directed* equality saturation (a design goal of the e-hyp engine, not
  yet realised): a directed rule that is safe as a refinement can be unsound
  once undirected in an e-graph.
## Key contributions

- First rigorous empirical comparison of EqSat against stochastic search for
  equational program optimization (the comparison absent even from the egg paper).
- A stochastic-search implementation behind an egg-like interface supporting
  per-node analyses and non-syntactic rules, so existing EqSat apps port over
  with mild effort.
- Five benchmarks spanning toy-to-application scale; a reusable methodology.
- The observation that **directionality changes soundness**: a directed rule
  induces an *equivalence* under EqSat but only a *refinement* under stochastic
  search, so some rules unsound for EqSat are fine for stochastic search.

## Method

**Stochastic search (Algorithm 1).** From an initial term `t`, explore
equivalent terms by MCMC. A proposal function `P(t)` yields candidate terms by
applying the ruleset to any sub-term; a successor `t' ∈ P(t)` is accepted with
probability proportional to

```
$$ \exp\!\left(-\frac{\beta}{2}\,(C(t') - C(t))\right) $$
```

where `C` is the cost function and `β ∈ ℝ` is the *inverse temperature*.
Restarting is essential (heavy-tailed run-quality distribution): a **soft
restart** sets `β = 0` periodically to escape local minima; a **hard restart**
resets to `t₀` after `n_hard` stalled steps. The exploration/exploitation phase
is chosen by `n mod n_soft < E`:

```
$$ \beta_i \gets 0 \text{ (exploration) if } n \bmod n_{\text{soft}} < E,\quad
   \beta_i \gets \beta \text{ (exploitation) otherwise} $$
```

Advantages called out: embarrassingly parallel (many seeds, different regions),
constant memory per thread (one term at a time), scales with time — vs. EqSat's
non-trivial parallelization and memory blow-up.

**EqSat side.** Standard egg with the default `BackOffScheduler`; "pulsing"
(3 iterations → extract best → reseed a fresh e-graph until the time limit) is
tried as a mitigation for saturation blow-up.

**Unsoundness from directed rules (trig benchmark).** Two rules are unsound
because LHS/RHS domains differ:

```
$$ \frac{b}{a} \Rightarrow \frac{1}{\frac{a}{b}} \quad \text{if } b \neq 0 \tag{recip} $$
$$ \frac{ab}{cb} \Rightarrow \frac{a}{c} \quad \text{if } b \neq 0 \tag{cancel} $$
```

`recip` breaks both (dom(RHS) ⊊ dom(LHS)); `cancel` breaks only EqSat because
dom(LHS(cancel)) ⊊ dom(RHS(cancel)), so it is unsound only applied right-to-left
— which EqSat does since it *forgets rule direction*. This yields an EqSat proof
of `0 = 1`:

```
$$ 1 \Leftarrow \frac{x-x}{x-x} \Rightarrow \frac{0}{x-x} \Rightarrow 0 $$
```

Mitigations: EqSat checkpoints the e-graph each iteration (Herbie-style) and
rolls back on detected unsoundness; stochastic search does a hard restart.

## Results

- **Matrix chain multiplication** (2 associativity rules, n ∈ [10,1000], optimum
  via O(N³) DP). Stochastic search always within 0.3% of optimal. EqSat
  near-optimal for n ≤ ~300 then degrades (saturation takes n iterations;
  intractable as n grows). Note: stochastic-search random-walk mixing time is
  O(n³ log³ n) (state space = 1-skeleton of associahedron K_n), and EqSat space
  complexity is O(n³) — "same ballpark." Pulsing keeps EqSat within 1% for
  n ≤ 800 but then degrades (worst case 65% off).
- **Trigonometric simplification** (35 exercises). Both solve 26/35 but *not the
  same* 26; 3 EqSat-only, 3 stochastic-only, 6 neither. Proposal count and
  benchmarks solved scale with threads up to ~16.
- **Indefinite integration** (10 problems, no u-substitution). Both 6, EqSat-only
  1, stochastic-only 2, neither 1. Requires *different* cost functions per
  technique (EqSat weights integ/diff nodes ×100; that breaks stochastic search's
  linearity step, so stochastic uses a cost weighting integ/diff by the *square*
  of children costs so linearity is cost-decreasing).
- **Szalinski CAD decompilation** (Thingiverse, n=2127 normal + perturbed).
  Roughly even (EqSat wins 798, stochastic 732, tied 597 on normal). When
  stochastic wins it wins small; when EqSat wins it wins big — because some
  rules need *all* sub-terms in a certain form before a fold fires (the
  `f(a..a) → … → g(b..b)` example: EqSat in 2 iterations, stochastic O(2^N)).
- **Halide inequalities** (Caviar "hard", 5786 tests). Both 2298, EqSat-only 361,
  stochastic-only 184, neither 2943 (~50%, weak ruleset). Same pattern: neither
  set is a subset of the other.

## Assumptions & limitations

- Preliminary / workshop-scale; "neither dominates" is the strongest claim.
- Time-budget comparison is deliberately asymmetric (128× CPU time to stochastic
  search, justified by parallelism); wall-clock is matched, CPU-time is not.
- Stochastic search needs hyperparameter tuning (restart schedule, β); EqSat
  needs none here but real EqSat apps tune rule scheduling / top-k.
- Neither technique supports u-substitution or "double rewrites" out of the box;
  such problems were excluded.
- Cost functions had to be re-designed per technique on integration — results are
  sensitive to cost-function engineering, not purely to the search algorithm.

## Open questions / things to verify

- The proposed hybrid ("EqSat with stochasticity" or "stochastic search using an
  e-graph for local exploration") is speculation, not built.
- How much of Szalinski's EqSat advantage survives better stochastic rule
  engineering / cost functions (they flag this as future work).
- For the e-hyp engine: would directed saturation (not yet realised) avoid
  the `cancel` unsoundness that undirected EqSat suffers? The refinement-vs-
  equivalence framing suggests directedness is a feature to test, not just a cost.

## References to follow up

- Willsey et al. (2021), *egg: Fast and Extensible Equality Saturation* — [2004.03082]. The interface they mimic.
- Zhang et al. (2023), *Better Together: Unifying Datalog and Equality Saturation* (egglog) — doi:10.1145/3591239.
- Schkufza, Sharma, Aiken (2013), *Stochastic Superoptimization* (STOKE) — the non-semantics-preserving stochastic-search precedent.
- Nandi et al. (2020), *Synthesizing Structured CAD Models with Equality Saturation* (Szalinski) — the CAD benchmark's origin.
- Kourta et al. (2022), *Caviar: an e-graph based TRS for automatic code optimization* — the Halide benchmark.
- Soi et al. (2025), *Incremental Equality Saturation* — top-k e-nodes / large-e-graph handling.
- Eppstein & Frishberg (2023), *Improved Mixing for the Convex Polygon Triangulation Flip Walk* — the O(n³ log³ n) associahedron mixing bound.

## File map

- `alphaxiv.md` — readable full text (NOTES.md base)
- `src/main.tex` — exact math (equations copied verbatim)
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
