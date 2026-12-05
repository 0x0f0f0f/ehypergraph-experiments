---
type: paper
key: rossel-2026-pen-paper-eqsat-lean
title: "Towards Pen-and-Paper-Style Equational Reasoning in ITPs by Equality Saturation"
authors: [Rossel, Schneider, Koehler, Steuwer, Goens]
year: 2026
venue: "POPL 2026"
doi: "10.1145/3776667"
url: "https://doi.org/10.1145/3776667"
slug: pen-paper-eqsat-lean
summary: >
  Encodes Lean theorems as conditional rewrite rules in egg and decodes egg
  explanations back into Lean proof terms, enabling pen-and-paper-style equational
  reasoning inside an interactive theorem prover. Key machinery: an encoding with
  proof/type-class erasure, theorem classification conditions, a facts gadget, and
  explanation decoding with hole propagation.
consult_for: >
  Lean/Coq proof export from `ProofForest`, conditional rewrite rule design,
  ITP-term encoding into e-graphs, and guided saturation as a human-in-the-loop
  strategy.
---

# Towards Pen-and-Paper-Style Equational Reasoning in ITPs by Equality Saturation

**Cite as:** Rossel et al. (2026), *Pen-and-Paper-Style Equational Reasoning in ITPs* · **DOI:** 10.1145/3776667 · **Source:** see `SOURCE.md`

## TL;DR

Encodes Lean theorems as **conditional rewrite rules** in egg (the Rust EqSat engine), runs
equality saturation, then decodes egg's proof explanation back into a Lean proof term.  The key
contribution is a systematic treatment of **propositional conditions** (e.g. `h : x ≠ 0`) and
**type class conditions** (e.g. `[AddCommMonoid M]`) as first-class parts of the rewrite rules,
so that rewrites are guarded by condition checks performed during saturation.  Four use-cases
show this enables textbook pen-and-paper proofs that existing `simp` and `grind` tactics cannot
handle.

---

## When to consult

- Designing Lean/Coq/Rocq **proof export** from the e-hyp engine's `ProofForest` / `verify_proof` (`ehyp/core/proof.py`).
- Understanding how to **encode ITP terms into e-graph terms** (proof erasure, type-class
  instance erasure, `let`/`proj` normalization, de Bruijn indices in e-graphs).
- Designing **conditional rewrite rules** in the egg/egglog sense (guard predicates, multipattern
  alternatives, propositional facts encoded as e-class membership).
- Understanding **guided equality saturation** (`egg calc` / `egg … using t`) as a human-in-the-loop
  strategy to keep saturation tractable.
- The **binomial theorem case study** is the concrete worked example of how implicit preconditions
  become surfaced proof obligations.

---

## Key contributions

1. **Encoding function J·K** mapping Lean expressions (λ-calculus over CoIC) into e-graph terms:
   - Eliminates `let` (ζ-reduction) and `proj` (unfold) in normalization `‖·‖`.
   - Erases proof terms: any proof `p : P` becomes `proof JP K` — implements proof irrelevance.
   - Erases type-class instances: any instance `c : C` becomes `inst JC K` — heuristic that
     instances of the same class are definitionally equal (safe because Lean's checker validates the
     final proof term).
   - Reflects equalities `e₁ = e₂` / `e₁ ↔ e₂` as an explicit `eq t₁ t₂` node.
   - Extended normalization `‖·‖⇝` also applies β/η-reduction and literal arithmetic before encoding.

2. **Theorem classification into rewrite rules.** For a theorem `T : ∀x̄, L ~ R`:
   - **Requirements ℜ1–ℜ4** characterize when T can be encoded soundly:
     - ℜ1: `vars(JRK) ⊆ vars(JLK) ∪ vars(Jtype(𝒫(T))K)` — no free RHS variables.
     - ℜ2: `({L} ∪ type(𝒫(T))) \ x̄ ≠ ∅` — LHS is not a bare pattern variable.
     - ℜ3: `x̄ ⊆ ω(vars(JLK) ∪ 𝒫(T)) ∪ 𝒫̃(T) ∪ 𝒞(T) ∪ 𝒞̃(T)` — all variables recoverable.
     - ℜ4: `vars(Jtype(𝒞(T))K) ⊆ vars(JLK) ∪ vars(Jtype(𝒫(T))K)` — type-class types matched.
   - **Propositional conditions** `𝒫(T)`: proof variables whose types are not directly matched
     (nested inside other proof terms in L, or absent from L entirely). Satisfaction checked via
     the facts gadget during saturation.
   - **Type-class conditions** `𝒞(T)`: instance variables erased during encoding; synthesizability
     checked by calling Lean's type-class synthesis on a decoded representative during saturation.
   - **Type closure** `ω(X)` (Def. 4.6): smallest fixed point with
     `ω(X) = X ∪ {x | ∃y ∈ ω(X), x ∈ vars(type(y))}` — captures variables recoverable by
     type inference from a seed set X.

3. **Facts gadget.** Proven propositions are represented as terms in an e-class ⊤ containing
   `const True`:
   - `P` is a fact ↔ `eq JP K JTrueK ∈ ⊤`.
   - For any e-class c, `eq c c ∈ ⊤` (reflexivity of equality in ⊤).
   - Conjunction: `And ⊤ ⊤ ∈ ⊤`, so if `P₁` and `P₂` are facts, `P₁ ∧ P₂` is too.
   - A special `fact` e-node wraps ⊤: `fact ⊤` is a term so conditions can appear as
     patterns in rewrite LHSs.

4. **Conditional rewrite rule** (Def. 4.9): `M if G ⇒ JLK = JRK` where:
   - `M := fact JL = L ∧ ⋀_{P ∈ type(𝒫(T))} PK` — single pattern (not a multipattern) that
     simultaneously matches L (via `L = L` reflected into ⊤) and all propositional conditions.
   - `G(σ) := ∀C ∈ type(𝒞(T)), synthesizable(repr(σ(JCK)))` — guard calling Lean's
     type-class synthesis on the representative of each matched type-class condition.

5. **Decoding** (Section 5). Egg's *explanation* is a sequence `t₁, j₁, t₂, j₂, …, tₙ` where each
   justification `jᵢ = (rᵢ, dᵢ, pᵢ)` records rule id, direction, and position:
   - **Term decoding** `L·M`: `inst C` → fresh mvar of type `LC M`; `proof P` → fresh mvar of
     type `LP M`; `eq t₁ t₂` → `↔` or `=` depending on whether type(t₁) : Prop.
   - **Theorem instantiation**: variables assigned in priority order — (1) vars(JLK) by unification,
     (2) 𝒫(T) via e-matching record + sub-explanation for `JP K = JTrueK`, (3) type-closure
     variables by inference, (4) 𝒫̃(T) by unification, (5) 𝒞(T) by synthesis, (6) 𝒞̃(T) by
     unification.
   - **Proof composition**: individual step proofs `s = s'` extended to full-term proofs `ε(s) = ε(s')`
     via `congr` + `funext` (for under-binder cases); connected by transitivity. Holes filled
     inductively: start term unified with goal ℒ, subsequent holes filled from RHS of applied theorem.

6. **Three extensions**:
   - **Definitional equalities**: natural-number literal rewrites (`lit 0 ⟺ const Nat.zero`,
     succ/pred), β-reduction via shifting operator `↓`, η-reduction with binder collision check,
     type-class projection unfolding (δ-reduction), structure projection ι-reduction.
   - **Theorem specialization**: (a) *Goal type specialization* — unify theorem's LHS/RHS type
     with goal type to eliminate type-variable pattern variables and pre-synthesize instances;
     (b) *Explosion* — instantiate missing variables with all matching local-context terms,
     yielding ground equations (useful for the Equational Theories Project).
   - **Guided equality saturation**: `egg calc` syntax for intermediate goal sequence `t₁ → t₂ → … → tₙ`;
     *guide terms* via `egg … using t` seed the e-graph with creative terms without requiring
     full explicit steps; *derived guide terms* added automatically from closed subterms of goal
     and rules to improve seeding.

---

## Key algorithms

### Conditional rewrite check during saturation

```
For theorem T with 𝒫(T) and 𝒞(T):
  Match: M := fact JL = L ∧ ⋀_{P ∈ type(𝒫(T))} PK
  Guard: for each C ∈ type(𝒞(T)):
           decode repr(σ(JCK)) into Lean expr
           run Lean type-class synthesis on it
           fail if synthesis fails
  Apply: merge JLK and JRK under σ
```

### Proof reconstruction (outline)

```
explanation = egg.explain(JgoalLK, JgoalRK)
for each step (tᵢ, (r, d, p), tᵢ₊₁) in explanation:
    eᵢ  = decode(tᵢ)    # L·M, produces holes
    eᵢ₊₁ = decode(tᵢ₊₁)
    theorem T = rule_table[r]
    sᵢ  = subterm(eᵢ,  p)   # lhs subterm at rewrite position
    sᵢ₊₁ = subterm(eᵢ₊₁, p)
    assignments = assign_variables(T, sᵢ, sᵢ₊₁, e-matching record)
    step_proof = T(assignments)            # : sᵢ ~ sᵢ₊₁
    full_step  = congr+funext(step_proof)  # : eᵢ = eᵢ₊₁
    fill holes inductively
chain all full_steps by transitivity
```

---

## Results / evaluation

| Use case | Key observation |
|---|---|
| Boolean algebra | `egg +bool` closes multi-step AC proofs where `simp` loops; `grind` misses 2 steps in Fig. 5 |
| Lie algebra | `neg_lie` (`[-x,m] = -[x,m]`) proved by `egg +lie` with no extra steps; Mathlib needs explicit `rw` + `simp` |
| Functional array programs (Rise) | All 17 theorems: induction/cases + `egg +rise [*]`; equational steps fully automated |
| Binomial theorem | 15 proof obligations surfaced (all dischargeable in 1–2 tactic lines); Koehler et al. 2024 could not handle this |

Comparison on boolean/Lie/Rise use cases:
- `simp` fails on all non-trivial steps (loops on AC).
- `grind` proves some but not all steps; cannot discover preconditions automatically.

---

## Assumptions and limitations

- Handles < 100 theorems per invocation; premise selection not yet integrated.
- Explanation length capped at 200 steps; tree-structured explanations (Flatt et al. 2022) would
  reduce this significantly.
- β/η-reduction with binder shifting can cause e-graph explosion on binder-heavy goals.
- Type-class instance erasure is a heuristic (unsound in principle but caught by Lean's checker).
- Proof reconstruction assumes flattened (not tree) explanations from egg; Flatt 2022 small-proof
  algorithm not yet applied here.
- Completeness: EqSat is not complete for equational reasoning without seeding all terms; guide
  terms are necessary for creative steps.
- Slow (seconds) for hard proofs; `simp`/`grind` typically sub-second.

---

## Open questions / connections to e-hyp engine

- **Lean proof export from `ProofForest`:** The decoding procedure (Section 5) is a
  direct blueprint. `ProofForest.explain()` (`ehyp/core/proof.py`) produces a `ProofTree` of
  TRANS / APPLY / CONGRUENCE / REFL / DEFINITION nodes; mapping it to the explanation-step sequence
  is the missing bridge to a `lean-egg`-style proof term. APPLY nodes carry the rule's leaf binding
  (`subst`) and CONGRUENCE nodes the two congruent cells (`cong_cells`) — analogous to the
  e-matching record queried in Case (2) of theorem instantiation.
- **Conditional rewriting in e-hyp engine:** rules accept an optional `when=` guard predicate
  (`ehyp/rewrite/`). This paper's alternative — propositional conditions as facts in ⊤, matched as
  part of the LHS (facts gadget as an extra relation) — would let conditions be discharged by
  saturation itself rather than by an opaque predicate.
- **Multipattern vs facts gadget:** This paper avoids multipatterns (egg doesn't support
  proof-producing multipatterns) by encoding `L = L ∧ P₁ ∧ … ∧ Pₖ` as a single pattern against ⊤.
  The e-hyp engine's matcher already treats a rule LHS as a conjunction of pattern cells
  (`ehyp/functors/carrier_matcher/_ematch.py`), so a direct multipattern encoding is possible.
- **Proof obligations / subgoals:** The `set_option egg.subgoals true` mechanism (Section 7.4) is a
  proof-obligation surfacing pattern applicable to `Carrier.saturate()`: conditions that cannot be
  proven during saturation could be returned to the caller as open goals.

---

## References to follow up

- **Koehler et al. 2024** (guided equality saturation, POPL 2024) — direct predecessor; doi:10.1145/3632900
- **Flatt et al. 2022** (small proofs from congruence closure) — tree-structured explanations; the
  proof forest in `ehyp/core/proof.py` follows it. doi:10.34727/2022/ISBN.978-3-85448-053-2_13
- **Schneider et al. 2025** (slotted e-graphs, PLDI 2025) — proper first-class bound variables in e-graphs,
  solves the de Bruijn shifting issue. doi:10.1145/3729326
- **Zakhour et al. 2025** (Dis/Equality Graphs, POPL 2025) — disequality conditions; `references/papers/proof-primitives-versioned-egraphs/`
- **Willsey et al. 2021** (egg) — `references/repos/egg.md`

---

## File map

```
pen-paper-eqsat-lean/
  SOURCE.md    — provenance (PDF only, equations lossy, DOI 10.1145/3776667)
  NOTES.md     — this file
  paper.pdf    — original ACM PDF
  paper.txt    — plain-text extraction of the PDF (equations partially garbled)
```
