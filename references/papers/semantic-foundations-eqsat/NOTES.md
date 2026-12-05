---
type: paper
key: suciu-2025-semantic-foundations-eqsat
title: "Semantic foundations of equality saturation"
authors: [Suciu, Wang, Zhang]
year: 2025
venue: "ICDT 2025"
arxiv: "2501.02413"
url: "https://arxiv.org/abs/2501.02413"
slug: semantic-foundations-eqsat
summary: >
  Gives equality saturation a fixpoint semantics: e-graphs are reachable
  deterministic tree automata and saturation is the least fixpoint of an immediate
  consequence operator, corresponding to the database chase on TGDs/EGDs with
  EGD-fair chase sequences mirroring saturation. Characterizes termination
  complexity across single/all-term/all-E-graph instances and gives weak term
  acyclicity as a sufficient termination criterion.
consult_for: >
  Reasoning about whether `Carrier.saturate()` must terminate for a rule set and
  connecting saturation rounds to chase / Datalog / egglog semantics.
---
# Semantic foundations of equality saturation

**Cite as:** Suciu et al. (2025), *Semantic foundations of equality saturation* · **arXiv:** [2501.02413](https://arxiv.org/abs/2501.02413) · **Source:** see `SOURCE.md`

## TL;DR

Equality saturation (EqSat) gets a proper fixpoint semantics: e-graphs are reachable deterministic tree automata; saturation is the least fixpoint of an immediate consequence operator (ICO). EqSat corresponds to database **chase** procedures on TGDs/EGDs, with **EGD-fair** chase sequences mirroring saturation. Termination: single-instance is R.E.-complete; all-term-instance is Π₂-complete; **weak term acyclicity** is a sufficient syntactic criterion for termination on all inputs.

## When to consult this paper

- Reasoning about whether `Carrier.saturate()` **must** terminate for a rule set
- Connecting e-hyp engine saturation rounds to chase / Datalog / egglog semantics
- Explaining e-graphs formally (automaton view) in docs or proofs
- Designing termination checks or static analysis for user theories
- Understanding “universal model” vs procedural `match → insert → rebuild` loop

## Key contributions

- E-graph = reachable, deterministic bottom-up tree automaton (possibly infinite states)
- EqSat = least fixpoint `⊔_i ICO_R^(i)(G)`; coincides with procedural loop when finite
- Reductions: `SklCh ⇒ EqSat` and `EqSat ⇒ StdCh` (with EGD-fair chase characterization)
- Termination complexity classification (three problems)
- **Weak term acyclicity** — stronger than chasing translated rules

## Method

### Tree automata ↔ e-graphs

Automaton `A = ⟨Q, Σ, Q_final, Δ⟩` (paper drops `Q_final` for e-graphs):

- Transition: `f(q_1,…,q_k) → q`
- `t →*_A q` means ground term `t` is accepted at state `q`

**E-graph** `G = ⟨Q, Σ, Δ⟩`: deterministic + reachable (every state accepts some ground term).

| Classic e-graph | Automaton |
|-----------------|-----------|
| E-class | State `c ∈ Q` |
| E-node `f(args) → c` | Transition |
| Term represented by class | `t →*_G c` |

**Program congruence relation (PCR):** `t_1 ≈_G t_2` iff ∃c. `t_1 →*_G c` and `t_2 →*_G c`.

### Operations (Section 3)

**E-matching** rule `lhs → rhs` on `G` returns `{ (σ, c) | lhs[σ] →*_G c }`.

**Insertion** `FL(t →* c)`: add transitions needed so `t →*_A c`; yields reachable but possibly non-deterministic automaton.

**Rebuild / CC:** `CC(A)` = smallest e-graph `⊒ A`. Algorithm: repeatedly merge states with same signature `f(c_1,…,c_k)` until fixpoint (Tarjan-style in finite case).

**e-hyp engine:** REBUILD (`ehyp/core/_rebuild.py`) is this congruence closure: bucket live cells by signature, merge, and iterate with the canonizers to a fixpoint (`docs/SEMANTICS.md` §10.1).

### ICO and fixpoint semantics

```
ICO_R  ≜  CC ∘ T_R

T_R(G)  ≜  G ∪ ⋃ { FL(rhs[σ] →* c) | (lhs→rhs) ∈ R,
                              σ : Var(lhs)→Q, lhs[σ] →*_G c }
```

**Theorems:** `ICO_R` inflationary and monotone on e-graphs `⊒ G`.

**EqSat semantics:**

```
EqSat(R, G)  ≜  ⊔_{i≥0} ICO_R^(i)(G)
```

Least fixpoint always exists (even if iteration never stabilizes — infinite e-graph). When finite, equals standard procedural saturation.

**Universal model (Theorem 9):** `EqSat(R,G)` is the unique model of `(G,R)` under e-graph homomorphisms; represents exactly identities implied by `R` over terms represented in `G`.

**e-hyp engine:** `Carrier.saturate(fuel=…, until=…)` runs READ / WRITE / REBUILD rounds — iterations in the spirit of ICO, stopping at a fixpoint, when fuel runs out, or when the `until` goal holds. That the carrier's loop computes this least fixpoint is not proved (`docs/SEMANTICS.md` §10.2, §15).

### Chase connection (Section 4)

**TGD:** `λ(x⃗,y⃗) → ∃z⃗. ρ(x⃗,z⃗)`  
**EGD:** `λ(x⃗) → x_i = x_j`

**Chase step:** `I ──d,h──► J` applies dependency `d` via homomorphism trigger `h`.

**Standard chase:** fair sequence of steps; result `⋂_{j≥i} I_j` along infinite fair runs.

**Skolem chase:** Skolemize existentials to functions; result = least fixpoint of Skolemized ICO.

#### SklCh ⇒ EqSat (Theorem 16)

Encode DB + dependencies as TRS + initial e-graph; ξ maps chase states to term sets in e-graph. **Skolem chase terminates iff EqSat terminates.**

Construction sketch: relational atom `R(t_1,…,t_n)` → function symbol + rule `R(…) → ⊤`; Skolem symbols become term constructors.

#### EqSat ⇒ StdCh (Theorem 17)

Encode e-graph as database; match/insert/CC as TGDs + EGDs.

**EGD-fair chase:** infinitely often apply EGDs (merges) unless already a model. Then:

```
EqSat terminates on (R,G)
  ⇔  ∃ terminating chase sequence
  ⇔  all EGD-fair chase sequences terminate
```

Isomorphic encodings of final DB and saturated e-graph.

**egglog link:** fixpoint / Datalog semantics is the closest industrial cousin; this paper makes EqSat ↔ chase reductions explicit.

### Termination (Section 5)

| Problem | Meaning | Complexity |
|---------|---------|------------|
| `T^EqSat_G` | Given rules `R`, initial e-graph `G`, does EqSat terminate? | **R.E.-complete** |
| `T^EqSat_{∀t}` | Given `R`, does EqSat terminate on **every** single-term initial G = FL(t)? | **Π₂-complete** |
| `T^EqSat_{∀G}` | Given `R`, all initial e-graphs? | Undecidable (open upper bound) |

Proof ideas: Turing machine → TRS (Narendran et al. style) for R.E.; universal halting → Π₂ for all-term-instance.

Compare: Skolem chase single-instance also R.E.-complete; `T^SklCh_∀` is R.E.-complete — **easier** than `T^EqSat_{∀t}`.

**Practical reading:** non-termination is the norm in expressive theories; use a fuel bound, acyclicity checks, or domain-specific schedules.

### Weak term acyclicity (Section 6)

Adaptation of database **weak acyclicity** (Fagin et al.) to term rewrite rules.

**Weak term dependency graph:** nodes = **positions** `(f, i)` (argument slot `i` of symbol `f`). For rule `lhs → rhs`:

- **Special edge:** from each lhs position to root of each rhs subpattern not already in lhs (existential-like flow)
- **Normal edge:** from lhs position to lhs position when rhs subterm (re)uses that argument

**Weakly term acyclic:** no cycle contains a special edge.

**Theorem 20:** If `R` weakly term acyclic, EqSat converges in steps **polynomial in |G|** for any initial e-graph `G`.

Examples:

- `{ f(f(x,y),z) → g(f(z,x)) }` — weakly term acyclic; translated TGDs are **not** weakly acyclic
- Two-rule example in Figure 4(b) — acyclic term graph but nontrivial sharing

**e-hyp engine:** No static checker shipped yet; consult before adding recursive rules that reintroduce subterms into deeper contexts. Ring / AC rules need separate theory (not covered by this criterion).

## Results

- Foundational: formal semantics even when saturation does not terminate
- Chase reductions enable porting database tools (termination, containment, fairness)
- Weak term acyclicity strictly more powerful than naive rule→dependency translation

## Assumptions & limitations

- Allows **infinite** e-graphs for semantics; the e-hyp engine is finite (fuel-bounded) in practice
- Variable-preserving / non-degenerate rules in wta definition; degenerate cases need care
- Encoding blowup in chase reductions — theory tools, not direct implementation recipe
- Does not cover extraction costs, e-matching algorithms, or rebuild implementation correctness
- HTML has LaTeX macro errors (`\declaretheorem`) — theorems readable in prose

## Open questions / things to verify

- Implement a weak-term-acyclicity checker on a theory's rules before `saturate()`
- Does a fuel-bounded `saturate()` compute exactly `ICO^k` for `k` rounds, or can batching within a round differ?
- Relationship between seminaive matching and fair chase / EGD-fair schedules
- `T^EqSat_{∀G}` upper bound — still open in paper

## References to follow up

- **Relational E-Matching** — 2108.02290 (operational dual to semantics here)
- **egglog** — fixpoint equality saturation
- **Weak acyclicity** — Fagin et al. (chase termination)
- **Flatt et al. 2022** — small proofs (`ehyp/core/proof.py`)
- **Narendran & Otto** — undecidability of term rewriting (termination proofs)

## File map

- `paper.html` — Sections 3–6 + appendices C–E (proofs, wta definition)
- `SOURCE.md`, `arxiv-id.txt`
- **Code:** `ehyp/core/carrier.py` (`saturate`), `ehyp/core/_rebuild.py` (REBUILD), `ehyp/core/proof.py`

## e-hyp engine alignment cheat sheet

```
Paper concept              Implementation
──────────────────────────────────────────────────
ICO_R round                one saturate() round:
                           READ (match) → WRITE → REBUILD
Least fixpoint             run until no merges (or fuel exhausted)
E-matching                 TheoryMatcher.run (carrier_matcher/_ematch.py)
Insertion + CC             WRITE + REBUILD
Proof of merge             ProofForest edge (APPLY / CONGRUENCE)
Termination guarantee      not enforced — caller supplies fuel
```

**Proof certificates:** `verify_proof` replays recorded steps without the store — aligns with the "model-theoretic" reading: proofs check local rewrite steps, not the full `EqSat(R,G)` structure.
