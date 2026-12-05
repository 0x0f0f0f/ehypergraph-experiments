---
type: paper
key: olejniczak-2026-rewriting-categories
title: "What are the Right Symmetries for Formal Theorem Proving?"
authors: [Olejniczak, Dimitrov, Huang, Cuenca Grau, Kim]
year: 2026
venue: "arXiv preprint"
arxiv: "2605.22257"
url: "https://arxiv.org/abs/2605.22257"
slug: rewriting-categories-theorem-proving
summary: >
  LLM theorem provers are highly sensitive to surface-level reformulations of
  equivalent statements. The paper introduces rewriting categories (objects =
  Lean statements, arrows = non-invertible tactic sequences) and formalizes proof
  equivariance and success invariance; test-time aggregation over equivalent
  rewritings provably recovers success invariance and empirically improves
  robustness.
consult_for: >
  Categorical semantics of rule soundness/equivalence in the e-hyp engine (rules,
  proof steps, `verify_proof`), the DisCoPy-to-carrier functor as a
  rewriting-category morphism, and whether `explain()` satisfies proof equivariance.
---
# What are the Right Symmetries for Formal Theorem Proving?

**Cite as:** Olejniczak et al. (2026), *What are the Right Symmetries for Formal Theorem Proving?* · **arXiv:** [2605.22257](https://arxiv.org/abs/2605.22257) · **Source:** see `SOURCE.md`

## TL;DR

LLM-based theorem provers are highly sensitive to surface-level reformulations of mathematically equivalent statements (proof success can drop from 98% to 4.7% under simple argument reordering). The paper introduces **rewriting categories** — a categorical framework where objects are Lean statements and arrows are (non-invertible) tactic sequences — and formalizes two symmetry notions: **proof equivariance** and **success invariance**. Test-time aggregation over equivalent rewritings provably recovers success invariance in the sampling limit and empirically improves robustness.

## When to consult this paper

- When thinking about the **categorical semantics of rewrites** in the e-hyp engine: rewriting categories are a formal model of "what it means for a rewrite rule to be semantics-preserving", complementing the proof forest and `verify_proof` (`ehyp/core/proof.py`)
- When extending the DisCoPy bridge or SMC rewriting theory: the functoriality result (Appendix E.1) formalizes how proof structure transforms under rewriting morphisms, which is the role of the `functors/diagram_carrier.py` lowering functor
- When considering Lean proof export: the paper operates in Lean and models proof distributions, which pairs with the experimental Lean source export (`functors/carrier_as_proof_lean/`)
- When evaluating whether `explain()` / `verify_proof` satisfies proof equivariance (next-tactic predictors do by construction; an LLM wrapper over the engine's proofs might not)
- When looking for a categorical framing of rule soundness or rule equivalence

## Key contributions

1. **Rewriting categories** — category `ℛ_𝒯`: objects = Lean `Stmt`, arrows = tactic sequences. Composition = tactic concatenation. Non-invertible (information can be discarded). Subcategories `ℛ ⊆ ℛ_𝒯` for specific rewrite families.

2. **Proof equivariance** — a prover `p_θ` is proof-equivariant w.r.t. rewriting category `ℛ` if: for every arrow `t: T → T'` in `ℛ`, the proof distribution transforms consistently (there is a functor from proofs of `T` to proofs of `T'`). Next-tactic predictors satisfy this naturally by operating on proof states.

3. **Success invariance** — `s_θ(T) = s_θ(T')` for every arrow `T → T'` and `T' → T` in `ℛ` (i.e., equivalent statements). LLM whole-proof generators violate this: swapping `gcd a b` ↔ `gcd b a` changes success rate 98% → 69%.

4. **Test-time rewriting ensemble** — given a set of equivalent rewritings `{T, T'₁, ..., T'ₖ}`, sample `n/k` proofs per rewriting and union. Theorem: success probability converges to the oracle (invariant prover) as `n → ∞`.

5. **miniF2F-rw benchmark** — semantically equivalent reformulations of miniF2F problems; used to measure violation of success invariance empirically.

## Method / formal framework

### Rewriting category (Definition 6)

```
ℛ ⊆ ℛ_𝒯  (a subcategory of the full tactic rewriting category)

Objects: Lean statements Stmt
Arrows: t: T → T'  iff  ℒ(T') = t(ℒ(T))   (tactic sequence t transforms statement T to T')
Identity: empty tactic sequence
Composition: concatenation [t: t']
```

The **maximal semantic rewriting category** `ℛ*` has arrows for all logically valid arguments (not just Lean tactics). `ℛ_𝒯 ⊆ ℛ*`.

### Proof equivariance (as natural transformation — Appendix B.1)

```
Proof functor ℙ: ℛ → Set maps T ↦ {all valid proofs of T}
A prover p_θ satisfies proof equivariance w.r.t. ℛ if:
  p_θ(·|T) and p_θ(·|T') relate via the functorial action of ℛ on proofs
```

### Success invariance

```
s_θ(T) := Σ_t p_θ(t|T) · 1(t(ℒ(T)) = ∅)

Invariant prover: s_θ(T) = s_θ(T') for all T ⇆ T' in ℛ
```

### Test-time ensemble (§4.1)

```
Given: statement T, rewriting category ℛ, rewritings T'₁,...,T'ₖ ∈ ℛ(T)
Budget: n total samples

Ensemble success := 1 - Π_{i=0}^{k} (1 - s_θ(T'ᵢ))^{n/k}

Theorem (§4.2): as n → ∞, ensemble success → max_i s_θ(T'ᵢ)
Theorem (§4.3): ensemble success is monotone increasing in k (more rewritings = better)
```

## Results

- DeepSeek-Prover-V2 on miniF2F-rw: argument reordering drops `gcd 200000 20!` success from 98.4% to 68.9%; algebraic reformulation drops 50% to 4.7%
- Test-time ensemble with 4–8 rewritings improves robustness and overall pass@k under fixed token budget
- Reasoning models (e.g., o3) are more robust but still violate success invariance

## Relevance to e-hyp engine (categorical foundation + proof export)

### Direct connections

1. **Rewriting categories as a categorical semantics for rules**: a rule `lhs ⇒ rhs` defines an arrow `T → T'` in a rewriting category over the term/diagram algebra. A proof step of kind `APPLY` records a rule instance; checking that the instantiated LHS matches is a single-rule instance of the functoriality of the proof functor. The paper gives the abstract framework; the engine implements a special case.

2. **Proof equivariance**: `explain(a, b)` returns a proof assembled from recorded `APPLY` / `CONGRUENCE` / `DEFINITION` steps, and `verify_proof` replays it without the store. A deterministic proof checker is not sensitive to statement representation in the way the LLM provers studied here are. Caveats: the enrichment-label fold in `verify_proof` is currently vacuous (`ARCHITECTURE.md` §4.1), and soundness is established only for the cartesian, coarity-1 fragment with trivial enrichment.

3. **DisCoPy functor as rewriting-category morphism**: `functors/diagram_carrier.py` maps DisCoPy diagrams into the carrier. A DisCoPy `Functor` acts like a functor between rewriting categories (diagram rewrites → carrier rewrites); the paper's Appendix E.1 ("Functoriality of the proof functor") is the abstract version.

4. **Non-invertibility of tactics ↔ directional merges**: the paper's key insight is that tactic sequences are non-invertible (discarding information). A union-find merge is also non-invertible (union loses which class was "smaller"). The `explain()` spanning-tree algorithm recovers the path post hoc; the paper's analogous recovery mechanism is test-time ensembles.

5. **Conjunctive-LHS rules as rewriting-category morphisms**: multi-premise conjunctive rules would each be an arrow in a rewriting category over the relational algebra, and the functoriality condition would apply directly.

### Tension / non-connection

- The paper is about **LLM-based** provers; the e-hyp engine is a formal rule-based system. The empirical results (miniF2F-rw benchmark) are not directly applicable.
- "Success invariance" at the LLM level is a statistical property; engine proofs are deterministic traces with narrower scope (no natural-language interface).

## Open questions / things to verify

- Does the rewriting category `ℛ` for a doctrine's rule set coincide with the expected categorical structure? Specifically: is rule instantiation (substitution, `docs/SEMANTICS.md` §8.2) functorial in the sense of Definition 4?
- The paper's `miniF2F-rw` dataset could inspire a test suite of "equivalent formulations" (e.g., same theorem expressed via different rule orderings) to check that `explain()` output is stable.

## References to follow up

- 2605.07840 — "RelAgent" (same group, companion paper on relational learning)
- Flatt et al. 2022 — "Small Proofs from Congruence Closure" — proof-extraction baseline
- DisCoPy functor docs: `repos/discopy.md` — the concrete implementation of the proof-functor idea

## File map

- `paper.html` — primary content (HTML, 1.4MB, 676 math elements)
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
