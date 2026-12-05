---
type: paper
key: gupta-2026-e-stitch
title: "E-Stitch: Top-Down Library Learning for E-Graphs"
authors: [Gupta, Bowers, Solar-Lezama]
year: 2026
venue: "EGRAPHS 2026"
url: "https://pldi26.sigplan.org/details/egraphs-2026-papers/7/E-Stitch-Top-Down-Library-Learning-for-E-Graphs"
slug: e-stitch-library-learning
summary: >
  Library learning — extracting a reusable library of functions by finding common structure in a
  corpus — recast as top-down pattern search over an e-graph. E-Stitch ports Stitch's corpus-guided
  branch-and-bound to the e-graph (modulo-theory) setting of Babble, using incremental e-matching plus
  a best-first / Sequential-Monte-Carlo search that guides (rather than prunes) on abstraction Cost.
  Beats Babble on both compression and speed on Babble's benchmarks.
consult_for: >
  If e-hyp engine ever learns reusable sub-diagram abstractions: framing abstraction discovery as
  compressive rewrite-rule learning over the e-graph, incremental e-matching under pattern expansion,
  and top-down (Stitch) vs bottom-up anti-unification (Babble) corpus search.
---

# E-Stitch: Top-Down Library Learning for E-Graphs

**Cite as:** Gupta, Bowers & Solar-Lezama (2026), *E-Stitch: Top-Down Library Learning for E-Graphs*
(EGRAPHS 2026) · **Source:** see `SOURCE.md` (PDF-only — math is lossy)

> **Lossy-extraction caveat.** This NOTES.md is written from `paper.txt`, text extracted from the
> PDF. Displayed math, subscripts, and algorithm pseudocode are degraded; equations below are
> best-effort and flagged where uncertain. Verify anything important against `paper.pdf`.

## TL;DR

Library learning takes a corpus of programs and discovers a high-quality library of reusable
abstractions (functions), compressing the corpus. Two prior lines: **Stitch** frames it as top-down
program synthesis with tight branch-and-bound bounds (fast, but purely syntactic — cannot exploit
program equivalences); **Babble** does anti-unification over e-graphs (handles equivalence "modulo
theory" but is quadratic in corpus size and uses an expensive beam search). **E-Stitch** ports
Stitch's corpus-guided *top-down* search onto Babble's e-graph corpus, getting both efficiency and
modulo-theory expressivity. On Babble's benchmarks it Pareto-dominates Babble (higher compression,
~10× less time).

## When to consult this paper

Relevant only if e-hyp engine grows a **library-learning / abstraction-discovery** capability — i.e.
mining a corpus of diagrams for a common reusable sub-diagram and adding it as a new generator. The
transferable ideas:

- **Abstraction learning = compressive rewrite-rule learning.** Adding library function `f_i` with
  body pattern `p_i` is exactly adding one rewrite rule `R_i := p_i ⇒ (f_i X_1 ... X_k)` to the rule
  set, saturating, and extracting the min-Size term. This maps onto the e-hyp engine directly: a
  learned abstraction is a new theory rule; "using" it is just more saturation + min-cost extraction.
- **Top-down vs bottom-up corpus search.** Stitch's top-down pattern expansion vs Babble's pairwise
  anti-unification — a design axis if e-hyp engine ever does sub-diagram mining. Top-down avoids the
  O(n²) anti-unification blowup.
- **Incremental e-matching under pattern growth.** Match locations of an expanded pattern are always a
  *subset* of the parent's — cheap incremental maintenance. Echoes the e-hyp engine's matcher concerns
  (`ehyp/functors/carrier_matcher/`), though the mechanism differs (an interpreted conjunctive-query
  join there).
- **Guiding, not pruning.** Stitch's tight upper bounds do not transfer to e-graphs (many corpus
  versions, each with its own Cost); E-Stitch replaces branch-and-bound with heuristic/stochastic
  search over Cost. A caution for anyone hoping to port branch-and-bound bounds into an EqSat setting.

## Key contributions

- **E-Stitch:** extends Stitch's top-down, corpus-guided search to operate over a corpus stored in an
  e-graph (Babble's modulo-theory setting), built on egg.
- Reframes learning an abstraction `(p_i, f_i)` as learning a **compressive rewrite rule** `R_i` of a
  fixed form; valid by β-reduction/substitution.
- **Incremental e-matching**: e-graph generalization of Stitch's match-location optimization —
  expansions only shrink the match set.
- Two approximate search strategies over the abstraction space: **best-first enumerative** search
  (exact in the limit, anytime in practice) and a **Sequential Monte Carlo (SMC) particle filter**
  (escapes local minima).
- Unifies Stitch's separate "hole" and "pattern variable" notions into a single variable; every
  pattern is *complete*, giving a well-defined Cost at every search node and **removing Stitch's arity
  limit**.
- Preliminary evaluation: Pareto-improves Babble on compression *and* time.

## Method

### Setup: library learning modulo theory

Given a corpus of programs (e.g. `P1, P2, P3`), find a pattern `p_0` capturing shared structure. Example:

```
p_0 := (+ X (* Y Y))
f_0  = λ x y. (+ x (* y y))
```

Quality is a **compression** metric: a good abstraction minimizes the sum of the abstraction size and
the rewritten-corpus size:

```
Cost(f_0) = Size(f_0) + Size(P1 | f_0) + Size(P2 | f_0) + Size(P3 | f_0)
```

*(extracted from PDF — verify against paper.pdf)*

**Modulo theory (Babble's idea).** A program `P'_3` semantically equal to `P_3` may fail to *syntactically*
match `p_0`. So the corpus is loaded into a single e-graph and domain-specific rewrite rules (e.g.
`(+ 0 X) ⇔ X`, `(* X Y) ⇔ (* Y X)`) are run to saturation, producing many equivalent rewritten
versions. Then **using the abstraction is just one more rewrite rule**:

```
R_0 := (+ X (* Y Y)) ⇒ (f_0 X Y)
R_i := p_i ⇒ (f_i X_1 ... X_k)
```

Saturating with `R_i` and extracting the min-Size term yields the compressed corpus. Goal: find
`(p_i, f_i, R_i)` minimizing the min-Size term in the e-graph.

### Exploring the space of patterns (top-down)

A pattern is built incrementally from the identity pattern `X` by two expansion types:

```
X  →_l  (+ X Y)  →_l  (+ X (* Y Z))  →_r  (+ X (* Y Y))
```

1. **Literal expansion `→_l`**: replace *all* uses of a pattern variable `X` with a production (e.g.
   `+`) applied to fresh variables. (If `X` occurs in several places, the identical literal expansion
   is applied at every use.)
2. **Variable-reuse expansion `→_r`**: replace all uses of one pattern variable with a different
   existing pattern variable (lets a pattern use a variable more than once).

Patterns are canonicalized by naming variables in order of first appearance (X, Y, ...) to avoid
alpha-renaming issues. Unlike Stitch, hole and pattern-variable are unified and all patterns are
*complete*, so Cost is defined everywhere and there is no arity cap.

### Incremental e-matching

For each pattern (treated as a rule LHS) E-Stitch maintains the set of matching e-classes and, per
e-class, **all substitutions** (maps from pattern args to e-classes) — a pattern can match an e-class
via more than one substitution. Key property: expanding `p_i → p_{i+1}` only ever *shrinks* the
match-location set (subset), so matching is maintained incrementally. Largely reuses egg's data
structures.

### Guiding the search (no branch-and-bound)

Stitch's tight Cost upper bounds do **not** transfer: in the e-graph there are many corpus versions
with distinct Costs and each substitution exists only in some versions. So E-Stitch abandons
branch-and-bound pruning and instead **computes the Cost of every abstraction it encounters and favors
refining highly compressive ones**. Cost is computed *without* actually applying `R_i` (no rollback):
a **postorder traversal over the e-graph updates each e-class's minimal term size** given the extra
rule, using the match state — fast.

**Algorithm 1 — Best-first enumeration.** Keep a heap of candidate abstractions ordered by Cost,
seeded with the identity pattern; repeatedly pop the cheapest, push all its expansions, and update the
best-so-far, for a fixed step budget (paper Alg. 1).

**Algorithm 2 — Particle filter (SMC).** Maintain a population of particles (abstractions); each step
expands every particle once at random, updates the best-so-far, drops particles with no variables left,
weights the rest by `exp(-Cost(f)/τ)` and resamples. This escapes local minima that trap best-first
(paper Alg. 2).

**Expansion distribution (Algorithm 4).** Sample a random match location (e-class) and a substitution
`x_1 ... x_k`; with probability 1/2 attempt a variable-reuse expansion (needs `x_i = x_j`, same
e-class), else fall back to a literal expansion on a random e-node of a random `x_i`. Reweighting uses
`P(f) ∝ exp(-Cost(f)/τ)`, τ the search temperature.

## Results

Benchmarks: Babble's non–De-Bruijn benchmarks (the larger/harder ones): Nuts & Bolts, Dials, Wheels,
Furniture. Arity artificially capped at 2 to match Babble/Stitch. 20 abstractions found serially;
best-first uses 500 steps, SMC uses 1000 particles and τ = 1000. Numbers are geometric means over 10
runs. Compression ratio reported as `Size(p|R) / (Size(p|R ∪ L) + Size(L))`.

**With rewrites (Table 1, vs Babble; higher compression / lower time is better):**

| Domain | Babble compr. | SMC compr. | Babble time (s) | SMC time (s) |
|---|---|---|---|---|
| Nuts & Bolts | 10.43 | 17.14 | 22.44 | 15.93 |
| Dials | 7.09 | 9.84 | 44.10 | 9.57 |
| Wheels | 6.44 | 8.46 | 43.25 | 11.42 |
| Furniture | 4.56 | 6.77 | 61.80 | 14.31 |
| **Geo. mean** | **6.82** | **9.92** | **40.32** | **12.56** |

Enum best-first is even faster (geo-mean 2.51 s) but lower compression (4.17). **SMC Pareto-dominates
Babble** — higher compression and lower time in every domain.

**Without rewrites (Table 2, vs Stitch).** Stitch is fastest (geo-mean 0.30 s) and generally most
compressive (9.14) — as expected, since it is purpose-built for the rewrite-free case. But SMC (8.21)
*beats* Stitch on one benchmark, because Stitch greedily adds locally-optimal abstractions one at a
time and can be beaten by a jointly-better sequence.

## Assumptions & limitations

- **No De Bruijn variables** yet — a stated implementation limitation (not fundamental); it excludes
  some Babble benchmarks (the ones kept are the larger/harder ones).
- **No branch-and-bound**: without tight bounds the search is heuristic/anytime, not provably
  exhaustive within a budget; best-first can miss a high-utility abstraction if an intermediate
  expansion on the path to it is lower-utility than a neighbor.
- **One abstraction at a time**, iterated (like Stitch); no joint multi-abstraction optimization yet.
- Learned abstractions are treated as **opaque** (no associated equivalence rules, no unrollable
  definition in the e-graph) — following Babble.
- Preliminary evaluation; arity artificially capped at 2 for comparability.
- Cost-metric caveat: Stitch charges a per-App cost that Babble/E-Stitch do not; they set the App cost
  α = 1e-5 to neutralize the difference when recomputing compression.

## Open questions / things to verify

- Exact form of the incremental match-update rules for literal vs variable-reuse expansions (paper
  says they generalize Stitch's; details not fully given in the extracted text).
- The postorder min-size update using match state — the precise recurrence (verify against `paper.pdf`).
- Whether "guide-don't-prune" is the right stance for a diagrammatic/EqSat abstraction learner, or
  whether a bound recoverable in e-hyp engine's graded setting could restore pruning.
- Future work flagged: De Bruijn support, recursion / loop-rolling (Szalinski-style), joint
  optimization (SMC seen as more adaptable), rewrite rules *involving* learned abstractions
  (opaque ↔ fully-unfolded spectrum), applications to low-level programs, circuit logic/decompilation,
  and graph (e.g. molecule) abstractions where symmetries become rewrite rules.

## References to follow up

- **Stitch** — Bowers et al. 2023, "Top-down synthesis for library learning", POPL. The top-down
  branch-and-bound this builds on.
- **Babble** — Cao, Kunkel, Nandi, Willsey, Tatlock, Polikarpova 2023, "babble: Learning better
  abstractions with e-graphs and anti-unification", POPL. The modulo-theory e-graph anti-unification
  baseline.
- **egg** — Willsey et al. 2021, "egg: Fast and extensible equality saturation", POPL
  (`willsey-2021-egg`). The e-graph library both build on.
- **DreamCoder** — Ellis et al. 2021, PLDI. Wake-sleep library learning; source of the iterate-one-
  abstraction-at-a-time scheme.
- **Szalinski** — Nandi et al. 2020, PLDI, "Synthesizing structured CAD models with equality
  saturation and inverse transformations". Loop-rolling for recursion.
- Regehr et al. 2026, "Numerical Superoptimization for Library Learning" (arXiv 2603.24812).
- Xiao et al. 2026, "Finding Reusable Instructions via E-Graph Anti-Unification", ASPLOS
  (Babble for low-level assembly).

## File map

- `paper.pdf` — the paper (authority for all math/figures)
- `paper.txt` — text extracted from the PDF (NOTES.md base; lossy on math)
- `source-url.txt` — canonical URL
- `SOURCE.md` — provenance (PDF-only, lossy)
