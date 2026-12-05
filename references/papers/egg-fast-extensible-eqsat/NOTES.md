---
type: paper
key: willsey-2021-egg
title: "egg: Fast and Extensible Equality Saturation"
authors: [Willsey, Nandi, Wang, Flatt, Tatlock, Panchekha]
year: 2021
venue: "POPL 2021 (PACMPL 5)"
arxiv: "2004.03082"
doi: "10.1145/3434304"
url: "https://arxiv.org/abs/2004.03082"
slug: egg-fast-extensible-eqsat
summary: >
  The canonical egg paper. Two contributions: (1) **rebuilding** —
  defer congruence-invariant restoration to phase boundaries instead
  of after every merge, exploiting equality saturation's read/write
  phase structure for an asymptotic speedup; (2) **e-class analyses**
  — a semilattice-valued annotation on each e-class with
  `make`/`join`/`modify`, the general mechanism that subsumes the ad
  hoc constant-folding / freevar / cost passes earlier eqsat
  implementations bolted on by hand.
consult_for: >
  docs/SEMANTICS.md §3 and §10 (UF + REBUILD): rebuilding is the read/write
  phase split that the carrier's READ/WRITE/REBUILD loop follows. E-class
  analysis = the semilattice that lives on the canonical e-class — our
  enriched-UF `(σ, v)` annotation is e-class analysis on the *pointer*
  rather than as a column. Case studies (Herbie / Spores / Szalinski) are
  reference workloads. Companion to `[zhang-2023-egglog]` (Datalog
  generalization), `[wang-2023-free-join]` (join algorithms for matching),
  `[wilson-2023-data-parallel-string-diagrams]` (the dual: cospans not
  e-graphs).
---

# egg: Fast and Extensible Equality Saturation

**arXiv:** 2004.03082 · **Authors:** Willsey, Nandi, Wang, Flatt, Tatlock, Panchekha (POPL 2021) · **Source:** see SOURCE.md

## TL;DR

Two ideas turn the 1970s e-graph into a competitive optimization engine:
**rebuilding** defers congruence-invariant repair to once-per-iteration
(asymptotic speedup on saturation workloads), and **e-class analyses**
attach a join-semilattice value to each e-class so domain knowledge
(constant folding, free vars, cost, schemas) plugs in declaratively
instead of as an ad hoc pass. Both are realized in ~5kLoC of generic Rust;
three case studies (Herbie 3000×, Spores, Szalinski 1000×) show the
implementation moves a half-dozen prior eqsat systems from research
prototypes to production speed.

## When to consult this paper for *this* project

- **REBUILD (`docs/SEMANTICS.md` §10).** Section 3 is the conceptual root
  of our REBUILD — phase-separated equality saturation (search then write,
  rebuild at the boundary). The proof in §3.2 ("rebuilding restores
  congruence and terminates") is what licenses the deferral; the
  $(|I|, |W|)$ lexicographic argument would need re-checking if upward
  merging were replaced by the additive ⊥-box join over rows (a design
  hypothesis, not shipped).
- **Enriched UF (`docs/SEMANTICS.md` §3).** E-class analyses (§4) are
  the right abstraction to point at when justifying why we put
  σ∈G and v∈Q on the UF *pointer*. The "analysis invariant"
  $d_c = \bigwedge_{n \in c} \mathsf{make}(n)$ is the semilattice law the
  doctrine value must satisfy. Our enrichment is a `make`/`join`/`modify`
  triple where `join` is the group multiplication and `modify` is
  trivial. **Difference:** their analysis sits in the e-class object;
  ours sits on the pointer (and so survives core redesigns).
- **Reference workloads.** Herbie 3000×, Szalinski 1000×, TASO 47× over
  Z3, Spores end-to-end 1.2–5× are the published egg numbers — a
  baseline for comparison on the syntactic fragment of these workloads.
- **What we do not inherit.** No per-rule pattern compilation (one
  interpreted `TheoryMatcher` per theory, rules selected by an `int64`
  mask), no Rust generics over the e-node type (our `op` is a
  SymbolTable id), no separate Runner.

## Key contributions

1. **Rebuilding** (§3): separate `merge` (just records the union and
   adds to a worklist) from `rebuild` (drains the worklist, deduplicates,
   re-canonicalizes one layer at a time). Calling rebuild *after every
   merge* recovers the classic upward-merge algorithm; deferring it to a
   phase boundary is the new option. Proven sound by a lexicographic
   $(|I|, |W|)$ decrease where $I = ({\cong^*}) \setminus ({\equiv_n})$
   is the set of "should-be-but-isn't-yet" congruent enode pairs.
2. **E-class analyses** (§4): attach a join-semilattice value
   $d_c \in D$ to each e-class via `make(enode) → d_c`,
   `join(d_1, d_2) → d`, and an optional idempotent
   `modify(c) → c'`. The analysis invariant ties them together; the
   rebuild loop is extended to propagate analysis changes through
   parents until fixpoint.
3. **Equality-saturation algorithm** (§3.3): split each iteration into a
   read phase (collect all matches against the current e-graph), a
   write phase (`add`/`merge` for each match), then a single `rebuild`.
   Side effect: rewrites become order-invariant.
4. **egg, the library** (§5): ~5kLoC Rust, generic over language /
   analysis / cost function, with `Runner` (orchestrates the
   read-write-rebuild loop, records metrics, schedules expansive
   rewrites via a backoff scheduler) and `Extractor` (greedy
   minimum-cost recursion). Pattern compilation reuses the de Moura
   e-matching VM `[ematching]`.
5. **Three case studies** (§6): Herbie (3000× simplification),
   Spores (linear→relational algebra optimizer, novel
   composed-analysis pattern for schemas + cost + constants),
   Szalinski (CAD decompilation; 1000× over the OCaml prototype,
   enabled "inverse transformations" as a dynamic rewrite).

## Method

### Definitions (§2.1)

An e-graph is a tuple $(U, M, H)$:
- $U$ is a union-find over e-class ids, equivalence denoted
  $a \equiv_{\text{id}} b \iff \mathsf{find}(a) = \mathsf{find}(b)$.
- $M$ maps e-class ids to e-classes (sets of e-nodes); all equivalent
  ids map to the same e-class.
- $H$ is the **hashcons**: a map from canonical e-nodes to e-class ids.

E-nodes have no identity of their own — only e-classes do. An e-node
$f(a_1, \ldots, a_m)$ is canonical iff every child id $a_i$ is canonical:
$\mathsf{canonicalize}(f(a_1, \ldots)) = f(\mathsf{find}(a_1), \ldots)$.

Three equivalences (§2.1, Def. Equivalence):
- ids: $a \equiv_{\text{id}} b \iff \mathsf{find}(a) = \mathsf{find}(b)$;
- enodes: $n_1 \equiv_n n_2 \iff \exists a.\ n_1, n_2 \in M[a]$;
- terms: $t_1 \equiv_t t_2 \iff$ both represented in the same e-class.

**Congruence invariant** (Def. cong-inv):
$(\equiv_n) = (\cong^*)$ — the e-node equivalence is closed under one-step
congruence $\cong$.

**Hashcons invariant** (Def. hash-inv):
$$ \text{e-node } n \in M[a] \iff H[\mathsf{canonicalize}(n)] = \mathsf{find}(a). $$

### Rebuilding (§3.2, `src/03-rebuilding.tex`)

`merge` *only* unions the UF and appends the new root to a worklist (a
traditional e-graph would repair congruence right there). `rebuild`
drains the worklist *in chunks*: it takes the current worklist,
canonicalizes and deduplicates it up to $\equiv_{\text{id}}$, and repairs
each remaining e-class, so that merges produced inside one chunk get
coalesced in the next (paper Fig. `rebuild-code`).
`repair` does **one layer of upward merging** for one e-class:
re-canonicalize the hashcons entries that have this e-class as a child,
then deduplicate the parents (parents that became congruent get merged,
which re-adds to the worklist).

### Rebuilding terminates and restores congruence (§3.2, theorem)

Proof idea: let $I = ({\cong^*}) \setminus ({\equiv_n})$ and $W$ the
current worklist. Each `repair` either merges a congruent parent pair
(decreasing $|I|$) or finds none (decreasing $|W|$), so $(|I|, |W|)$
decreases lexicographically to $(0, 0)$, where $\equiv_n = \cong^*$.

### Equality-saturation loop, phase-split (§3.3, `fig:eq-sat-code2`)

Each iteration has a read phase (e-match every rule LHS against the
current e-graph and collect `(rule, subst, eclass)` triples, invariants
intact), a write phase (`add` each instantiated RHS and `merge` it with
the matched e-class, invariants temporarily broken), and one `rebuild`.
The loop runs until saturation or timeout, then extracts the best term.

### E-class analyses (§4.1)

A domain $D$ with three operations:

| op | signature | role |
|---|---|---|
| `make` | $n \to d_c$ | abstraction of one enode; runs when an enode is added to a fresh singleton e-class |
| `join` | $(d_{c_1}, d_{c_2}) \to d_c$ | semilattice meet; runs when two e-classes merge |
| `modify` | $c \to c'$ | idempotent rewrite of the e-class given its analysis fact (e.g. inject a constant-folded enode); runs once per repair |

**Analysis invariant.** For all e-classes $c \in G$:
$$ d_c = \bigwedge_{n \in c} \mathsf{make}(n) \quad \text{and} \quad \mathsf{modify}(c) = c. $$

Concretely, constant folding becomes:
$D = \texttt{Option<Constant>}$; `join = match (a, b) { (None, None) → None; (Some(x), None) → Some(x); (None, Some(y)) → Some(y); (Some(x), Some(y)) ⇒ { assert!(x == y); Some(x) } }`;
`make` computes the constant if all children carry one; `modify` adds a
nullary enode for the constant to the e-class. (Spores composes three
such analyses — schema, cost, constant — as a product semilattice.)

The full repair extension is in `src/04-tricks.tex` Fig. `rebuild-analysis`:
lines `add1..add2`, `merge1..merge2`, `repair1..repair2` are the only
additions over Fig. `rebuild-code`.

### Conditional and dynamic rewrites (§4.2)

The RHS of a rewrite is generalized to a function `apply(subst, eclass) → term`
that can inspect analysis data. Conditional = same syntactic RHS, gated
on an analysis predicate (e.g. $x/x \to 1$ requires $x \neq 0$).
Dynamic = the RHS itself is computed from analysis data (e.g.
capture-avoiding substitution in the lambda example, or "is this list
solvable as a `Tabulate`?" in Szalinski).

### Extraction (§4.3)

Local cost functions can be expressed as an e-class analysis whose data
is the pair $(n^\star, k(n^\star))$ — the cheapest enode and its cost.
Then `make` computes $k$ from children, `join` keeps the lower-cost
pair, and `extract(c)` recurses on the children of $n^\star$. egg also
ships a separate `Extractor` for ergonomic / performance reasons but
mathematically the two are the same.

## Results

- **Rebuilding microbenchmark** (§3.4): geometric-mean speedup on egg's
  internal test suite, congruence-maintenance time `\CongrSpeedup`
  ($\sim$ stated in `src/results.tex` macros — see Fig. `eval`),
  total eqsat `\TotalSpeedup`. **Asymptotic, not constant** — Fig.
  `eval-iter` shows multiplicative speedup grows with the cumulative
  number of rewrites applied. Empirically driven by reduction in
  `repair` calls (Fig. `repair-plot`, Spearman $r$ = `\RepairsR`).
- **TASO equality verification** (§2.4): Z3 24.65 s → egg 1.56 s
  (15×); 0.52 s (47×) with batch simplification.
- **Herbie** (§6.1): 3000× over the original Racket simplifier, ≥98%
  → ≤5% of total run time. Backporting batched-simplification and
  rebuilding alone gave Herbie's native impl ≈2.2× speedup —
  evidence that the technique is portable, not Rust-specific.
- **Spores** (§6.2): derives all 84 hand-written SystemML
  sum-product rules + finds novel rewrites; 1.2–5× end-to-end speedup;
  all compilations < 1 s with greedy extraction.
- **Szalinski** (§6.3): ~1000× over the OCaml prototype, enabling a
  full evaluation on 2000+ real-world CAD models instead of
  hand-picked examples; "inverse transformations" worked without
  any change to egg.

## Assumptions & limitations

- **The phase split is what makes deferred rebuilding safe.** Deferring
  rebuild *inside* the classic single-phase loop would let later
  rewrites see an e-graph with broken congruence ⇒ missed matches.
  Anything that re-introduces interleaved read/write (transactional
  e-graphs, backtracking for SMT, etc.) loses the speedup.
- **Analysis domain must actually be a semilattice and `modify` must
  actually be idempotent.** Otherwise `rebuild` may not terminate.
  egg does not check this; it is a soundness obligation on the user.
- **No native binding.** The lambda example uses explicit substitution
  with a free-variable analysis — slow, and acknowledged future work.
  This is the door that `[tiurin-2025-e-graphs-bindings]` and slotted
  e-graphs `[steuwer-2025-slotted-egraphs]` walk through later.
- **Local cost functions only.** The `Extractor` greedy fixpoint
  requires $k(f(a_1, \ldots, a_n))$ to be a function of $f$ and the
  child costs. Non-local cost (sharing, register pressure) needs
  ILP or e-class-analysis tricks (Spores does this).
- **Rule scheduling.** The default backoff scheduler temporarily bans
  rewrites that match in exponentially many e-classes. Useful default,
  but it changes saturation detection — the "no new matches" check
  uses observed match counts.

## Open questions / things to verify for the e-hyp engine port

- **Does the lexicographic termination proof transfer when REBUILD is
  the additive ⊥-box join over rows?** Conjecture: yes, because the
  ⊥-box join only adds rows (never removes), so $\equiv_n$ is still
  monotone and $I$ is still non-increasing. Open; the ⊥-box join is a
  design hypothesis and is not shipped.
- **What is the egg "rebuild" step in the discopy/diagrammatic dual?**
  Hadzihasanovic's alifib does subdiagram matching + DPO pushout
  rewriting; rebuild's worklist is the analogue of the pushout's
  generated equalities. Specifically: does the chunked-dedup trick
  carry over to the (n+1)-cell witness?
- **Is the e-class analysis invariant preserved by our enriched UF?**
  Our $(\sigma, v)$ lives on the *pointer*, not on the e-class. The
  semilattice law in §4.1 ($d_c = \bigwedge_n \mathsf{make}(n)$) needs
  to be re-stated for pointer-side state — likely the group action
  pulls back through `find`, so the invariant becomes
  $\sigma_c = \bigwedge_n \mathsf{make}(n)$ in the *quotient*
  $G / \mathrm{stab}$. Worth a lemma in `docs/SEMANTICS.md` §3.
- **Backoff scheduler vs. carrier-matcher mask.** egg's scheduler
  decides per-rule. The one interpreted `TheoryMatcher` per theory, with
  an `int64` rule mask, exposes a comparable control plane
  (`docs/SEMANTICS.md` §12). Open: whether the backoff strategy
  (exponential window, ban duration) maps onto bitmask reweighting per
  iteration.

## Reference graph (for follow-up)

Bracketed keys below are from the paper's own `src/references.bib`.

- `[nelson]` — Nelson's thesis; source of classic upward merging and
  the proof rebuilding inherits ("By Nelson Ch. 7, $|I| = 0$").
- `[downey-cse]` — Downey-Sethi-Tarjan congruence closure; rebuilding's
  worklist trick is from here, adapted online.
- `[ematching]` — de Moura & Bjørner pattern-VM; egg compiles patterns
  to this.
- `[denali]`, `[eqsat]`, `[eqsat-llvm]` — earlier equality-saturation
  papers (Joshi-Nelson, Tate et al., Premtoon et al.). PEGs come from
  here.
- `[herbie]`, `[spores]`, `[szalinski]` — the three case studies.
- `[z3]`, `[simplify]` — the SMT-side congruence-closure prior art.
- `[wu_siga19]`, `[yogo-pldi20]` — additional ad-hoc eqsat clients
  that motivated the library.

## File map

- `arxiv-id.txt` — `2004.03082`, for re-fetching.
- `metadata.atom` — arXiv API metadata.
- `alphaxiv.md` — readable full text (base of this NOTES).
- `paper.html` — ar5iv HTML with MathML `alttext` (secondary math).
- `src/` — **LaTeX e-print source, the canonical text.** Entry point
  `egg.tex`; sections in `0X-…tex`; figures (PDF) in `fig/`.
- `SOURCE.md` — provenance.
