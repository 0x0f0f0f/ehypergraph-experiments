---
type: paper
key: yang-2026-asp-egg-extraction
title: "Answer Set Programming for Egg Extraction and More"
authors: [Yang, Sergey]
year: 2026
venue: "EGRAPHS 2026"
arxiv: "2606.10644"
url: "https://arxiv.org/abs/2606.10644"
slug: asp-egg-extraction
summary: >
  Revisits Philip Zucker's answer-set-programming (ASP) encoding of DAG-cost
  extraction from e-graphs and makes it competitive: a single-thread UNSAT-core
  (usc) optimisation config in Clingo matches the tuned ILP exact extractor in
  extraction-gym and finds extra optima, and a Clingo custom propagator
  (`#edge`, "ASP modulo acyclicity") repairs the otherwise-unsound top-down
  encoding without an O(n^3) transitive-closure. Sketches a broader
  "ASP as a more powerful Datalog" agenda for cost-aware saturation+extraction.
consult_for: >
  Optimal / globally-constrained min-cost DAG extraction — how to encode it
  declaratively (ASP choice rules + weak constraints + acyclicity propagator),
  and how ASP vs ILP vs greedy trade off. Maps to functors/carrier_diagram
  extraction and to a fused saturate-then-extract pipeline.
---

# Answer Set Programming for Egg Extraction and More

**Cite as:** Yang & Sergey (2026), *Answer Set Programming for Egg Extraction and More* · **arXiv:** [2606.10644](https://arxiv.org/abs/2606.10644) · **Source:** see `SOURCE.md`

## TL;DR

Exact minimum-DAG-cost extraction from an e-graph is NP-hard; sharing makes
tree-cost intuition wrong. Zucker's 2023 ASP encoding modelled the problem
elegantly (stable-model foundedness rules out cyclic self-support without extra constraints)
but was slow. This extended abstract shows the encoding was "almost there": run
Clingo single-thread with **UNSAT-core (usc) optimisation** and it becomes
competitive with the state-of-the-art ILP exact extractor in `extraction-gym`,
even finding a few extra optimal extractions. It also fixes the naturally-unsound
**top-down** encoding by delegating acyclicity to a (barely-documented) Clingo
**custom propagator** via one `#edge` directive ("ASP modulo acyclicity"),
avoiding the heavy transitive-closure encoding. Section 5 sketches using ASP as
"a more powerful Datalog" for a unified cost-aware saturation+extraction loop.

## When to consult this paper

- **Building/tuning min-cost DAG extraction** in `functors/carrier_diagram/`
  (the extract functor). This is the reference for *declarative optimal*
  extraction under global structural constraints that greedy tree-cost misses.
- Deciding **ASP vs ILP vs greedy** for the extraction path: the paper is a
  direct head-to-head on real e-graph suites (babble/herbie/rover) and reports
  where each wins.
- Thinking about a **fused saturate-then-extract** pipeline: §5 argues an ASP
  CDCL engine can prune saturation (short-circuit rule firing once a good enough
  `M` is reachable) and guide which rewrites are worth exploring via weak
  constraints — relevant if the carrier ever grows a cost-aware scheduler.
- The **acyclicity/foundedness** discussion is directly analogous to the
  convexity / topological-soundness filter the matcher applies
  (`ehyp/core/_convex.py`) — same "avoid a cyclic/unsound
  selected subgraph" concern, solved here by stable-model semantics + propagator.

## Key contributions

- **Diagnosis + fix for Zucker's slow ASP extractor:** the bottleneck was solver
  configuration, not the encoding. Single-thread **usc** optimisation in Clingo
  makes the 3-year-old encoding competitive with tuned ILP.
- **Sound top-down encoding via a custom propagator:** the naïve top-down search
  from roots cannot skip cycles (unsound DAG extraction); a one-line `#edge`
  directive offloads acyclicity to Clingo's propagator ("ASP modulo acyclicity"),
  beating the O(n^3) transitive-closure alternative that chokes on large SCCs.
- **Empirical study** against `extraction-gym` baselines (ILP, faster-ILP,
  faster-greedy-dag) on three suites; asp-td gives the best quality/runtime balance.
- **Agenda ("More than Extraction?")**: ASP as a richer Datalog — combining
  congruence-closed search space with combinatorial optimisation, incremental
  equivalence checking as bounded model checking, and "ASP modulo equivalence."

## Method

**E-graph as ASP facts.** Three relations (Figure 1): `root(E)`,
`enode(E,I,Op,C)` (enode `I` in eclass `E`, operator, local cost),
`child(E,I,Ec)` (enode's child link to eclass). Example facts:

```
root(1).
enode(1,0,"add",1). enode(1,1,"add",1). enode(2,0,"x",1). enode(3,0,"y",1).
child(1,0,2). child(1,0,3). child(1,1,3). child(1,1,2).
```

**Bottom-up encoding (Zucker [10], Figure 2 left)** — the rules, comments omitted:

```
{sel(E,I)} :- enode(E,I,_,_), selclass(Ec): child(E,I,Ec).
selclass(E) :- sel(E,_).
:- enode(E,_,_,_), #count { I : sel(E,I) } > 1.
#minimize { C,E,I : sel(E,I), enode(E,I,_,C) }.
:- root(E), not selclass(E).
```

The support-style choice rule (an enode is selectable only if all its child
classes are selected) plus stable-model foundedness rules out cyclic
self-supporting selections **without** any explicit reachability/transitive
closure — this is the encoding's key elegance.

**Top-down encoding (Figure 2 right)** — demand-driven: root classes are
`need`ed; each needed class chooses exactly one node; selecting a node makes its
children's classes needed; a `#minimize` over selected nodes gives the cost.

**Problem:** top-down search from roots does not skip cycles → unsound DAG
extraction. The direct fix is an explicit acyclicity constraint: derive the
selected class-to-class edges, take their transitive closure (`sel_reach`), and
forbid `sel_reach(E,E)`. This O(n^3) closure is too heavy on real e-graphs with
large SCCs.

**Pragmatic solutions.**
1. *Bottom-up scalability* — enable Clingo's **UNSAT-core (usc)** optimisation
   [Andres et al. 2012]; single-thread usc makes the old encoding competitive.
   (Parallel solving [Gebser et al. 2012] with even 2 threads also helps; usc is
   what the 2nd thread enables.)
2. *Top-down soundness* — replace the whole transitive-closure block with one
   Clingo **custom propagator** directive (acyclicity handled outside the ASP
   solver, like an SMT theory solver — "ASP modulo acyclicity"):

```
#edge (E,Ec): selnode(I), enode(E,I,_), echild(I,Ec).
```

**Framing (§5).** ASP is generate-and-test search for
$$\exists M.\ M\in G \land T(M)$$
with `G` the encoded search space and `T` the constraint/test. For egglog-style
integration, the e-graph is the Datalog least fixpoint
$$G_{\mathit{egraph}} = \mathit{lfp}(\mathit{Datalog}_E)(\mathit{facts}(t_0))$$
and extraction is ASP navigating it with optimisation:
$$\exists M \in G_{\mathit{egraph}}.\; T(M) \quad [\,\text{minimise}\ \mathit{cost}(M)\,]$$
Incremental **equivalence checking** (does `[s]=[t]` after some rule firings) is
cast as bounded-model-checking over congruence-closed states `G_k`:
$$\exists k.\; [s]_{G_k} = [t]_{G_k}$$
terminating on the merge, or at fixpoint `G_k = G_{k-1}` (certifying `s ≠_E t`).

## Results

Baselines from `extraction-gym` on suites babble (173 instances), herbie (18),
rover (9); 10 s timeout per exact method; `faster-greedy-dag` as quality baseline.

- **Solution quality (Figure 3, # instances strictly better DAG cost than greedy):**
  babble — asp-td 23, asp-bu 23, faster-ilp-cbc 23, ilp-cbc 17; herbie — 7/9/7/0;
  rover — 2/2/3(?)/0. asp-td ties the best exact methods and beats naïve ILP; the
  quality gap between asp-td and asp-bu is 3 outlier instances, 2 of which are
  extra optima found by asp-bu (root-heavy, ~400 and ~1400 roots).
- **Runtime (Figure 4, geo-mean ratio vs asp-td; <1 = faster than asp-td):**
  asp-bu/asp-td = 1.51 (babble), 0.96 (herbie), 1.12 (rover);
  faster-ilp-cbc/asp-td = 0.78, 1.94, 3.32; ilp-cbc/asp-td = 0.49, 3.26, 1.67.
  asp-td is the best-balanced; asp-bu is generally slower overall; the optimised
  ILP is very fast on rover mostly from non-solver engineering (zero-cost
  simplifications), which Clingo's API could also exploit.
- Search direction is strongly **case-sensitive**; a portfolio approach is suggested.

## Assumptions & limitations

- Clingo **weak constraints only handle integer costs** → these encodings do not
  directly apply to **non-integer / real-valued cost** e-graphs. (Relevant: if
  the carrier's cost model is fractional, ASP-as-is won't do exact extraction.)
- Limited solver-config exploration; 4-thread parallel gave better *suboptimal*
  but not better *optimal* results.
- Extended abstract — small suites, 10 s timeout; no proofs, no full ablation.
- The acyclicity `#edge` propagator is undocumented in Clingo (works, but fragile
  provenance).

## Open questions / things to verify

- Whether usc + propagator ASP beats our intended ILP/greedy extraction on the
  carrier's actual doctrine e-graphs — the paper's win is instance-dependent.
- How to expose congruence-closure information *inside* ASP solving ("ASP modulo
  equivalence") for propagation/pruning — explicitly open.
- Can the CDCL short-circuit idea (prune saturation once a good `M` is reachable)
  be reconciled with our matcher's fixed match→merge→rebuild loop? Would fuse the
  extract functor with the saturation loop rather than run strictly two-phase.
- Non-integer costs: does the carrier need integer-scaled costs to use ASP at all?

## References to follow up

- [10] Zucker, *Answer Set Programming for E-Graph DAG Extraction* (blog) — the
  original encoding this paper repairs.
- [9] Zhang, Wang, Flatt, Cao, Zucker, Rosenthal, Tatlock, Willsey (2023),
  *Better Together: Unifying Datalog and Equality Saturation* (egglog), PLDI —
  the Datalog-lfp view of the e-graph search space.
- [7] Sun, Zhang, Ni (2024), *E-Graphs as Circuits, and Optimal Extraction via
  Treewidth*, arXiv:2408.17042 — alternative optimal extraction.
- [3] Goharshady, Lam, Parreaux (2024), *Fast and Optimal Extraction for Sparse
  Equality Graphs*, OOPSLA2, doi:10.1145/3689801.
- [8] Yin et al. (2025), *e-boost: Boosted E-Graph Extraction with Adaptive
  Heuristics and Exact Solving*, ICCAD.
- [4] He, Dong, Malik, Gupta (2023), *Improving term extraction with acyclic
  constraints* — the ILP-with-acyclicity baseline.
- [6] Stepp (2011) PhD thesis — NP-hardness of exact extraction.
- [5] Kaminski, Romero, Schaub, Wanko (2023), *How to Build Your Own ASP-based
  System?!* — Clingo custom propagators.
- [1] Andres et al. (2012), *Unsatisfiability-based optimization in clasp* — usc.

## File map

- `alphaxiv.md` — readable full text (NOTES.md base)
- `src/sample-sigplan.tex` — LaTeX source: exact ASP encodings, equations, TikZ
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
