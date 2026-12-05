---
type: paper
key: lyon-2023-proof-theory-chase
title: "Connecting Proof Theory and Knowledge Representation: Sequent Calculi and the Chase with Existential Rules"
authors: [Lyon, Ostropolski-Nalewaja]
year: 2023
venue: "KR 2023 (20th Int. Conf. on Principles of Knowledge Representation and Reasoning)"
arxiv: "2306.02521"
url: "https://arxiv.org/abs/2306.02521"
slug: proof-theory-chase-existential
summary: >
  Shows the chase for existential rules (TGDs) is, in essence, bottom-up
  proof-search in Gentzen's sequent calculus G3 extended with one sequent rule
  s(rho) per existential rule. Chase derivations and proofs in the extended
  calculus are mutually transformable; failed proof-search yields a universal
  counter-model homomorphically equivalent to the chase. Formally bridges a
  central proof-theoretic decidability tool with the central KR decidability tool.
consult_for: >
  The proof-theoretic backbone for the "fresh RHS hole = existential rule = chase
  step" reading in `docs/SEMANTICS.md` §6: grounds the chase / existential-rule
  reading of fresh-RHS rewrites and the termination boundary, and pins down which
  proof-theoretic operation the chase actually is (proof-search with s(rho), not
  Gentzen cut-elimination).
---

# Connecting Proof Theory and Knowledge Representation: Sequent Calculi and the Chase with Existential Rules

**Cite as:** Lyon & Ostropolski-Nalewaja (2023), *Connecting Proof Theory and Knowledge Representation* · **arXiv:** [2306.02521](https://arxiv.org/abs/2306.02521) · **Venue:** KR 2023 · **Source:** see `SOURCE.md`

## TL;DR

Existential rules (a.k.a. tuple-generating dependencies / Datalog±) are first-order
geometric implications, and the **chase** is the algorithm that saturates a
database under them to build a universal model. This paper extends Gentzen's
sequent calculus G3 for first-order logic with one sequent rule `s(ρ)` per
existential rule `ρ`, and shows that **the chase is bottom-up proof-search** in
that extended calculus: chase derivations and proofs in `𝒞 = G3 ∪ {s(ρ)}` are
mutually transformable (Thm. 5), and the proof-search algorithm `Prove` agrees
with the chase on BCQ entailment (Thm. 8). A *failed* proof-search yields a
universal counter-model that is homomorphically equivalent to the chase — a
previously unrecognised property of sequent systems.

## When to consult this paper

This is the primary source for the chase reading of fresh-RHS rules in
`docs/SEMANTICS.md` §6 ("fresh RHS hole = existential rule; firing it = a chase
step; sound but semi-decidable, needs a step budget"). Consult it:

- when justifying that **a rewrite rule whose RHS introduces a fresh variable is
  a TGD / existential rule** and that **firing it is a chase step** — this paper
  gives the exact TGD syntax and chase definition (§Method).
- when arguing the **termination / decidability boundary** for fresh-minting
  rewrites: see *Assumptions & limitations* — the paper itself does not prove a
  terminating subclass; it inherits semi-decidability and points to the
  existential-rule literature for the terminating fragments (weak-acyclicity
  etc.). Use those references, not this paper, for termination certificates.
- **to keep the framing precise** (see *Open questions*): the paper maps the chase
  to *proof-search* (bottom-up application of `s(ρ)`), not to Gentzen
  **cut-elimination**. The cut / cut-elimination reading of introducing and then
  grounding a fresh hole is a *different* correspondence, which `docs/SEMANTICS.md`
  §6 marks as a conjectural analogy; this paper does not support equating chase
  steps with cut-elimination.

## Key contributions

1. A strong transformation between existential-rule reasoning and sequent proofs:
   chase derivations ⇄ `𝒞`-proofs (Lemma 4, Thm. 5).
2. A correspondence between the **chase** and **sequent-based proof-search**: the
   `Prove` algorithm decides BCQ entailment exactly when the chase does (Thm. 8).
3. The novel observation that proof-search, like the chase, **generates universal
   models**: counter-models from failed proof-search are homomorphically
   equivalent to the chase.

## Method

Notation follows the LaTeX source (`src/ers-chase.tex`, `src/sequents-ps.tex`).

### Existential rules (= TGDs) and the chase

Formulae are built from atoms `p(\vec t)` with `¬`, `∧`, `∃` (`∨, →, ∀` defined).
Terms `T = const ∪ var`; an **instance** `I` is a (possibly infinite) set of atoms;
a **database** `D` is a finite set of *ground* atoms. An **existential rule** is
```
ρ = ∀\vec x \vec y. β(\vec x, \vec y) → ∃\vec z. α(\vec y, \vec z)
```
with body `β` and head `α` conjunctions of atoms; a finite set `R` of these is a
**rule set**. (Also called *tuple-generating dependencies*, *conceptual graph
rules*, *Datalog±*, *∀∃-rules*.)

**Trigger & application** (the chase step): `ρ` is *applicable* to `I` iff some
`I`-assignment `σ` has `σ(β) ⊆ I`; the trigger `trig = (ρ, σ)` gives
`trig(I) = I ∪ α(σ(\vec y), \vec z)` with `\vec z` a tuple of fresh variables —
the fresh `\vec z` is the essential piece (minting brand-new labelled nulls).

**Chase.** `Ch_1(I,R)` applies every trigger in `I` at once; `Ch_0 = I`,
`Ch_{n+1} = Ch_1(Ch_n)`, and `Ch_∞` is the union over all `n`. `Ch_∞(I,R)` is a
**universal model** of `I ∪ R`. The paper uses the *restricted* (a.k.a. standard)
chase variant.

**Universal model:** instance `I` is a universal model of `Γ` iff for any model
`J` of `Γ` there is a homomorphism `I → J`. **BCQ:** `∃\vec x. q(\vec x)` with `q`
a conjunction of atoms. A **KB** is `K = (D, R)`; `K ⊨ ∃\vec x q(\vec x)` is the
entailment problem the chase decides.

### The sequent calculus G3 and the rule s(ρ)

A **sequent** is `Γ ⇒ Δ` with `Γ`, `Δ` finite sets of formulae, interpreted as
`⋀Γ → ⋁Δ`. `G3` is Gentzen/Kleene's calculus (Fig. 1: `id`, `¬L/R`, `∧L/R`, and
`∃L` with an eigenvariable condition, `∃R` with a witness term).

**Geometric implications → inference rules.** Every existential rule is a
geometric implication, which converts to an inference rule (Simpson 1994). For
`ρ` as above the **corresponding sequent rule** `s(ρ)` (`sequents-ps.tex`) is:
```
   Γ, β(\vec x,\vec y), α(\vec y,\vec z) ⇒ Δ
   ───────────────────────────────────────── s(ρ)   (\vec z fresh)
   Γ, β(\vec x,\vec y) ⇒ Δ
```
Define `𝒞 = G3 ∪ {s(ρ) | ρ ∈ R}`. An **R-derivation** applies only `s(ρ)` rules;
a **proof** starts from `id`.

> **The pivot:** read `s(ρ)` *bottom-up* and it is a chase step — the body is
> already in the antecedent, applying the rule **adds the head with fresh `\vec z`
> to the antecedent**. That `\vec z fresh` side-condition in `s(ρ)` is literally
> the `\vec z` tuple of fresh variables in `trig(I)`.

**Soundness & completeness (Thm. 2):** `Fint(Γ ⇒ Δ)` is `R`-valid iff `Γ ⇒ Δ` has
a proof in `𝒞`.

### Proof-search `Prove` and saturation

`Prove(Γ ⇒ Δ)` (Fig. 2) takes `D ⇒ ∃\vec x q(\vec x)` and bottom-up applies the
only applicable rules (`id`, `∧R`, `∃R`, `s(ρ)`) under a **fair** cyclic order `≺`
over `R` (so no `s(ρ)` is delayed indefinitely). The `s(ρ)` branch is exactly the
chase trigger: *if a `Γ`-assignment `σ` has `σ(body(ρ)) ⊆ Γ` but no terms
`\vec t ∈ T(Γ)` give `σ[\vec t/\vec z](head(ρ)) ⊆ Γ`, then set
`Γ := α(σ(\vec y), \vec z), Γ` with `\vec z` fresh.* A sequent is **saturated**
(Def. 6) when no rule adds anything new — for `s`: for each `ρ`, if
`σ(body(ρ)) ⊆ Γ` then some `\vec t ∈ T(Γ)` already gives
`σ[\vec t/\vec z](head(ρ)) ⊆ Γ` (the *restricted*-chase applicability check that
suppresses redundant fresh-null minting).

**Correctness (Thm. 7):** if `Prove(D ⇒ ∃\vec x q) = true`, a `𝒞`-proof witnesses
`(D,R) ⊨ ∃\vec x q`; if `≠ true`, a **universal counter-model** ("witnessing
counter-model") is constructed.

### The correspondence theorems (the main results)

- **Obs. B:** `(I, trig),(I', ∅)` is a chase derivation **iff**
  `I' ⇒ ∅ / I ⇒ ∅` is a correct application of `s(ρ)`.
- **Lemma 4 (mutual transformation):** there is a chase derivation
  `(I_i, trig_i)_{i∈[n−1]}` **iff** there is an R-derivation of `I_1 ⇒ ∅` from
  `I_n ⇒ ∅`.
- **Thm. 5 (simulation):** a chase derivation witnessing `(D,R) ⊨ ∃\vec x q`
  exists **iff** a `𝒞`-proof of `D ⇒ ∃\vec x q` exists.
- **Thm. 8 (chase ≡ Prove):** `Prove(D ⇒ ∃\vec x q) = true` **iff**
  `∃n. Ch_n(D,R) ⊨ ∃\vec x q` **iff** `Ch_∞(D,R) ⊨ ∃\vec x q`; and if
  `Prove ≠ true` the witnessing counter-model `I ≡ Ch_∞(D,R)`.

Worked example (Fig. 2, ancestor/mother KB): the proof tree's `s(ρ_1), s(ρ_2)`
steps reading bottom-up reconstruct the chase graph, and the BCQ maps
homomorphically into `Ch_∞` via the assignment shown as dotted arrows.

## Results

Purely theoretical (no benchmarks). The deliverables are Thms. 2, 5, 7, 8 above:
the chase = proof-search equivalence and the universality of proof-search
counter-models. The headline conceptual result: **bottom-up application of the
`s(ρ)` sequent rule is the chase trigger, fresh `\vec z` and all**.

## Assumptions & limitations

- **Classical FOL, sets not multisets** in sequents (legitimate for classical
  logic). Uses the **restricted** (standard) chase, not oblivious/core.
- **No terminating subclass is proved here.** The correspondence is with the full
  chase, which is only **semi-decidable** in general: `Prove` terminates returning
  `true` exactly when entailment holds, but may run forever otherwise (the chase
  may be infinite). The termination certificates a "finite by default" guarantee
  would need (weak-acyclicity and the other restricted existential-rule classes)
  live in the cited existential-rule literature, **not** in this paper — the paper
  only inherits decidability where those classes already provide it.
- Conjunctive heads / single disjunct only in the rule fragment used; the
  disjunctive chase ↔ disjunctive sequent rules is future work.
- The `s(ρ)`/`Prove` story is about **entailment of BCQs over a KB**, i.e. a
  ground database `D` plus a rule set `R`. Mapping this onto our e-hypergraph
  setting (where "database" = the current e-graph/e-hypergraph and "rules" =
  rewrite rules) is *our* analogy, sound in spirit but not literally their setup.

## Open questions / things to verify

- **Precision of the cut reading.** The paper equates the chase with
  **proof-search** (bottom-up `s(ρ)`), and explicitly leaves "proof-theoretic
  operations on the chase such as cut-elimination and structural-rule
  admissibility" as **future work** (conclusion notes). Reading "grounding a hole
  = cut-elimination" is a *different* proof-theoretic operation:
  - **This paper:** fresh-minting rewrite = bottom-up `s(ρ)` application =
    chase step = (forward) **proof-search / saturation**.
  - **The cut analogy:** introduce-then-ground a fresh hole = **cut /
    cut-elimination**.
  So this paper **supports** "RHS-fresh variable = existential rule = chase, sound
  but semi-decidable, needs a budget", and **neither supports nor refutes**
  "grounding = Gentzen cut-elimination". `docs/SEMANTICS.md` §6 already cites this
  paper only for the chase/proof-search half and marks the cut identification as
  conjecture.
- The "unify with an existing e-class vs mint a fresh null" dichotomy maps onto the
  paper's **saturation condition** for `s`: the restricted-chase check "does some
  existing `\vec t ∈ T(Γ)` already satisfy the head?" is exactly the "fill only
  from terms already present" discipline that keeps things finite. Def. 6
  (saturation) is the formal statement of an "existing-class-only" hole-filling
  policy.
- Whether "existing-class-only filling is complete" holds: the paper's universality
  result says proof-search *counter-models* are homomorphically equivalent to the
  full chase — i.e. the restricted check does not lose certain answers — which is
  evidence *for* such completeness in the BCQ setting.

## References to follow up

- **Deutsch, Nash, Remmel (2008)** [DeuNasRem08] — the chase and universal models
  (the source for `Ch_∞` being a universal model).
- **Fagin, Kolaitis, Miller, Popa (2005)** [FagKolMilPop05] — data exchange; the
  restricted-chase variant.
- **Baget, Leclère, Mugnier, Salvat (2011)** [BagLecMugSal11] — existential rules
  / ∀∃-rules, ontology-based query answering.
- **Simpson (1994)**, *Proof Theory and Semantics of Intuitionistic Modal Logic*,
  p. 24 [Sim94] — geometric implications → inference rules (the conversion `s(ρ)`
  relies on).
- **Feller, Lyon, Ostropolski-Nalewaja, Rudolph (2023)** [FelLyoOstRud23] —
  generic decidability criteria for existential rules (the terminating-class
  literature a "finite-by-default" guarantee would need).
- **Bourhis, Manna, Morak, Pieris (2016)** [BouManMorPie16] — the disjunctive
  chase (the disjunctive-sequent-rule extension flagged as future work).
- Gentzen (1935) [Gen35a, Gen35b]; Kleene (1952) [Kle52] — the base sequent
  calculus G3.

## File map

- `alphaxiv.md` — readable full text (NOTES.md base)
- `ar5iv.html` — exact equations (MathML alttext)
- `src/ers-chase.tex` — existential-rule/chase definitions
- `src/sequents-ps.tex` — `s(ρ)`, calculus `𝒞`, `Prove`, saturation (Def. 6)
- `src/simul.tex` — Lemma 4, Thms. 5 & 8 (the correspondence)
- `src/figures/figure_1.tex` — G3 inference rules; `figure_2.tex` — worked example + chase TikZ
- `src/main.tex` — authoritative title/authors; `intro.tex`, `conclusion.tex`
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
