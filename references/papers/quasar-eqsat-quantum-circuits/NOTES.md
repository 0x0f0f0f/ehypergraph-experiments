---
key: yang-2026-quasar-eqsat-quantum
authors: Ganxiang Yang, Paige Raun, Runzhou Tao, Ronghui Gu
year: 2026
title: "Equality Saturation for Quantum Circuit Optimization (Quasar)"
venue: "PLDI 2026, Proc. ACM Program. Lang. 10, Article 176"
doi: 10.1145/3808254
repo: https://github.com/VeriGu/Quasar
source: PDF-only (not on arXiv); see SOURCE.md — equations/diagrams lossy
---

# Equality Saturation for Quantum Circuit Optimization (Quasar)

**PLDI 2026 · Yang, Raun, Tao & Gu (Columbia + UMD + CertiK) · Source:** PDF-only, see SOURCE.md

## TL;DR

Quasar is a **term/graph e-graph** quantum circuit optimizer built on **egg**. It (1) distills 22,546
synthesized rewrite rules (Quartz + qeso) into **40 atomic rules** via an eqsat-based composability
check; (2) runs equality saturation on **two complementary e-graphs** — `Seq-EG` (gate-sequence term
e-graph, `then`-lists) and `Dag-EG` (circuit-DAG graph e-graph, egg `MultiPattern` graph rewrites);
(3) extracts a **step-limited optimal** circuit (greedy for Seq-EG, ILP for Dag-EG). It reports
geo-mean NISQ reductions of **20.2% 2-qubit gates, 33.5% total gates, 24.2% depth, +21.4% fidelity**,
beating/matching Qiskit-O3, tket, Quartz, qeso, guoq on 62–92% of 176 benchmarks. It is a **term/DAG
e-graph on the IBM gate set {CX, SX, X, Rz}** — deliberately **not** ZX and **not** the monoidal
e-graph (it *cites* Tiurin et al. as the "more principled basis" it did not use).

## When to consult this paper

- A strong **practical baseline** for eqsat on quantum circuits — the natural point of comparison if
  the e-hyp engine's ZX theory (`ehyp/theories/zx.py`) is ever applied to real-world circuit
  optimization. Read before any "is the engine competitive on quantum circuits?" discussion.
- **Atomic rule inference** (§4): an eqsat-based algorithm that shrinks a giant rule set to a
  non-redundant basis. Directly relevant to our rule-authoring / theory design and to
  `[schifferer-2026-augmenting-knuth-bendix]` (the inverse move: KB *completion* to add rules).
- **Two-representation portfolio** (Seq-EG term e-graph vs Dag-EG graph e-graph): the exact
  term-vs-hypergraph tradeoff our carrier is designed to *unify* (term = coarity-1 collapse). Quasar
  runs both engines side-by-side; the one-carrier design is meant to subsume both (a design
  hypothesis, untested on circuits).
- **Extraction**: greedy-optimal for additive+term (their Theorem 1) vs ILP-for-DAG (shared-CX
  double-counting, topological-order constraints). Maps onto our extraction functor
  (`ehyp/functors/carrier_diagram.py`) and
  `[sun-2024-egraphs-as-circuits]` / `[yang-2026-asp-egg-extraction]`.
- **Scalability tricks**: extract-then-rebuild "scheduled eqsat" (§7.1) and ILP **sequence reordering**
  (§7.2) to tame combinatorial commutation — both are candidate scheduler policies.
- The **why-not-ZX** and **why-not-monoidal-e-graphs** discussion (§9) — the clearest statement of the
  gap a practical monoidal e-graph engine would target.

## Key contributions

1. **Atomic rewrite rule inference** (Algorithm 1). Distill any unconditional rule set `R_I` into a
   small, orthogonal, *expressiveness-equivalent* atomic set `R` (every `r_I ∈ R_I` is composable from
   a sequence of atomic rules). 22,546 → **40 rules**; offline, <10 min.
2. **Dual e-graph portfolio.** `Seq-EG` (term e-graph over `then`-sequences) and `Dag-EG` (graph
   e-graph over the circuit DAG), run in parallel, best extraction wins.
3. **Soundness-preserving scaling.** Qubit-inference e-class analysis to prune semantically-invalid
   DAG matches; ILP extraction that enforces circuit validity; scheduled eqsat + ILP sequence
   reordering for scalability.
4. **Step-limited optimality.** Given a rewrite-iteration bound `N`, returns the lowest-cost circuit
   reachable by *any* ≤`N`-rewrite sequence (an anti-phase-ordering guarantee sequential optimizers lack).

## Method

### Motivation — why sequential optimizers are stuck (§1)
- **Phase-ordering:** rewrite `t2` must precede `t3`; apply `t3` first and the optimization is trapped.
  eqsat sidesteps this by applying *all* rewrites non-destructively.
- **Size-increasing rewrites** (e.g. temporarily adding a CX) are essential but sequential optimizers
  reject/avoid them. eqsat keeps every variant, so a temporary cost bump is free.

### Atomic rule inference (§4, Algorithm 1)
- **Expressiveness-equivalence:** `∀ r_I ∈ R_I, ∃ k≥0, r_1..r_k ∈ R : lhs(r_I) →_{r_1} … →_{r_k} rhs(r_I)`.
- Phase 1: enumerate all equivalent circuit pairs up to qubit bound `B_Q`, size bound `B_S`
  (gate params like the `Rz` angle θ are **symbolic**); add a pair only if not already `IsComposable`.
- Phase 2: fold in `R_I` sorted by increasing `|lhs|` (short→long is the only composition direction),
  skipping composable rules.
- **`IsComposable(Rules, C_L, C_R)`** = build an e-graph of `C_L`, saturate with `Rules`, test
  `E.Eqiv(C_L, C_R)` (does the top e-class extract both `C_L` and `C_R`?). eqsat *is* the composability
  oracle. Eval config: `B_Q=4, B_S=3`; distilled 13,812 Quartz + 8,734 qeso rules → 40 atomic (Table 2).

### Seq-EG (§6) — the term e-graph
Term language:
```
θ ::= a | θ + θ | −θ                              (angle constants, symbolic)
G ::= X q | SX q | Rz(θ,q) | CX(q,t) | …          (primitive gates)
C ::= ε | then(G, C)                              (circuits)
```
Gates are e-nodes; `then` chains them; `ε` = empty circuit. **Greedy extraction is optimal** under an
additive cost model (Theorem 1):
```
TermCost(then(L,R)) = min_{l∈L} TermCost(l) + min_{r∈R} TermCost(r)
                    = min_{l∈L, r∈R} Cost(then(l,r))   (additive ⇒ equality)
```
The additivity is what makes greedy linear-time AND optimal — this equality *fails* for Dag-EG
(shared CX nodes ⇒ the final step is only `≥`, so greedy over-counts).

### Dag-EG (§5) — the graph e-graph
Operators (Table 1): `in/out` (qubit endpoints), `CX/Rz/X/SX` gates, `fst/snd` (project the two qubits
of a CX tuple), `angle`, `noop` (single-root join of all outputs). Encoded in egg via **MultiPattern**
graph rewrites (multi-root LHS).
- **Spurious matches** are possible (a syntactically-valid graph rewrite that is semantically invalid,
  e.g. two "distinct" qubit variables aliasing the same wire). Fixed by a **qubit-inference e-class
  analysis** (Fig. 10 inference rules) + a lightweight pre-application check. Global semantic validation
  is **deferred to extraction** (syntax-semantic decoupling — "defer global validation to scale eqsat").
- **ILP extraction** (min `Σ_n Cost(n)·x_n`): one node from the root e-class; children-closure; input
  nodes forced; **extraction atomicity** `x_{CX} = x_{fst} = x_{snd}` (a 2-qubit gate + its projections
  chosen together); topological-order integers `t_m` to force a DAG. NP-hard in general; CBC solver,
  1-hour timeout. This is the runtime **bottleneck** (§10: 1M+ e-node graphs > 2h).

### Scalability (§7)
- **Scheduled eqsat (Algorithm 2):** extract-then-rebuild loop — saturate `S` steps, extract the best
  circuit, *restart* saturation from that compact circuit. Prunes size-increasing bloat; >40× faster to
  match vanilla's best on `multiply_10`, then keeps improving. Works for both Seq-EG and Dag-EG.
- **Sequence reordering (ILP):** Seq-EG suffers "combinatorial commutation" (N commutations to bring two
  DAG-adjacent CX together across N irrelevant wires). An ILP picks a topological order minimizing the
  sequence-distance of DAG-adjacent gate pairs *before* building Seq-EG.

## Results

- IBM gate set, 176 circuits, 10 suites (Adder, Heisenberg, HLF, QFT, QAOA, Multiplier, TFIM, VQE, XY,
  RevLib). 2-hour budget/circuit; initial `k=12` iterations both engines; scheduled `S=15`.
- Geo-mean: **20.2% 2q-gate, 33.5% total-gate (34.2% at full budget), 24.2% depth, +21.4% fidelity.**
- Beats/matches: 2q on 92% (vs Qiskit) … 62–92% across all metrics/tools; **PyZX underperforms on
  NISQ** (it minimizes T-count, which inflates 2-qubit gates).
- Dag-EG vs Seq-EG are **complementary**: Seq-EG wins ~71% of 2q cases (higher throughput, greedy
  extraction), Dag-EG wins ~10% (compact, shorter optimal paths) but is 1–2 orders slower (multi-root
  matching + ILP).
- Ablations: atomic rules ≫ raw (22,546 rules OOM 64GB) and ≫ pairwise-composed (redundant under
  eqsat); scheduling helps 58/80% (2q/total); reordering helps 58/79%.

## Assumptions & limitations

- **Additive-cost optimality only** (gate count, 2q count, log-fidelity). **Depth is non-additive** —
  Seq-EG greedy optimality (Theorem 1) breaks; would need ILP (the paper cites Vohra et al. 2025).
- **Exact, fixed-qubit, purely unitary, unconditional rewrites.** No conditional/ancilla/approximate/
  repeat-until-success rewrites; runs pre-qubit-mapping (logical stage only).
- **Extraction is the bottleneck** (Dag-EG ILP NP-hard on 1M+ e-node graphs).
- "Step-limited optimal" ≠ globally optimal: deep optimization paths beyond the iteration bound are
  missed, and there sequential heuristics can still win.

## Why not ZX, and why not monoidal e-graphs (§9)

- **PyZX** `[pyzx]` represents circuits as **ZX-diagrams** and rewrites via ZX-calculus, targeting
  **T-count reduction for fault-tolerant** computing. But T-count focus **often increases 2-qubit gate
  count**, so on **NISQ metrics PyZX typically underperforms** Quasar and other optimizers. → Quasar
  stays in the **directed circuit representation with a NISQ (2q-gate/fidelity) cost model** on purpose.
- **VyZX** `[verified with Coq]` uses eqsat only to *verify ZX-calculus rewrite soundness* — not to
  optimize. ZX graphs are **undirected + exploit global structure**, whereas Dag-EG is **directed with
  locally-applied rewrites**.
- **Tiurin et al. — Equivalence Hypergraphs** `[tiurin-2024-e-hypergraphs]` (a primary source for the e-hyp engine):
  Quasar explicitly says this "generalize[s] e-graphs to monoidal theories via equivalence hypergraphs
  and DPO rewriting" and "**provides a more principled basis for equality saturation over ZX-diagrams.**
  Unlike these works, which focus on verification or theoretical foundations, **Quasar targets practical
  circuit optimization.**" → Quasar chose engineering over the categorical foundation *on purpose*; our
  reading is that no practical monoidal-e-graph engine for ZX-native optimization was available to
  build on.

## Open questions / things to verify

- Can our **one carrier** (term = coarity-1 collapse of the monoidal e-computad) reproduce the
  Seq-EG **and** Dag-EG behavior without running two engines? (The one-carrier design hypothesises
  yes; untested on circuits.)
- Their **atomic-rule inference** vs our theory authoring + `[schifferer-2026-augmenting-knuth-bendix]`
  KB-completion: is "distill to a basis" and "complete to add shortcuts" the same knob at opposite ends?
- Quasar defers **all** semantic validation to ILP extraction and produces **no proofs**. The e-hyp
  engine records a proof forest (`ehyp/core/proof.py`; Lean export experimental) — what would proof
  recording cost in optimization quality and time? A head-to-head on their 176 benchmarks would tell.
- Depth (non-additive) needs ILP extraction — maps to `[hong-2026-scheduling-modulo-equality]` /
  `[yang-2026-asp-egg-extraction]`.

## References to follow up (already in our library)

- `[tiurin-2024-e-hypergraphs]` — the monoidal-e-graph foundation Quasar cites but did not use.
- `[pyzx]`, `[vandewetering-2020-zx-calculus]` — the ZX path Quasar rejected for NISQ.
- `[willsey-2021-egg]` — the engine Quasar is built on.
- `[sun-2024-egraphs-as-circuits]`, `[yang-2026-asp-egg-extraction]`, `[hong-2026-scheduling-modulo-equality]`
  — extraction (their ILP bottleneck; ASP/treewidth/scheduling alternatives).
- `[schifferer-2026-augmenting-knuth-bendix]` — the inverse of atomic-rule inference (add via KB completion).
- Not yet in library: Quartz (PLDI'22), qeso (PLDI'23), guoq (ASPLOS'25), Quarl (OOPSLA'24) — the
  synthesizers whose rules Quasar distills; VyZX (Lehmann et al. 2024).

## File map

- `paper.pdf` — ACM PDF (only ground truth; math/diagrams lossy on extraction)
- `SOURCE.md` — provenance (PDF-only, lossy)
- `NOTES.md` — this file
