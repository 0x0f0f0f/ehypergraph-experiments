---
type: paper
key: cockett-hofstra-2008-turing-categories
title: "Introduction to Turing categories"
authors: [Cockett, Hofstra]
year: 2008
venue: "Annals of Pure and Applied Logic 156(2-3):183-209, 2008"
doi: "10.1016/j.apal.2008.04.005"
url: "https://doi.org/10.1016/j.apal.2008.04.005"
slug: turing-categories
summary: >
  Turing categories are cartesian restriction (partial-map) categories with a
  universal object A carrying a "universal application" τ that weakly classifies
  every partial map — the abstract categorical home of computability. Every
  Turing object is an internal partial combinatory algebra (PCA), and every PCA's
  category of computable maps Comp(A) is, up to idempotent splitting, the
  generic Turing category, so PCAs and Turing categories are two views of the
  same data.
consult_for: >
  Re-read when framing a self-representing eqsat engine as a categorical
  universal machine: gives the exact axioms for a "substrate with a universal
  object that runs its own programs" (Turing object, universal application τ,
  PCA combinatory completeness, the s/k combinators, codes as total points).
---

# Introduction to Turing categories

**Cite as** Cockett, J.R.B. & Hofstra, P.J.W. (2008). *Introduction to Turing
categories.* Annals of Pure and Applied Logic 156(2–3):183–209.
doi:10.1016/j.apal.2008.04.005. `[cockett-hofstra-2008-turing-categories]`

> Fidelity note: written from the published version (doi:10.1016/j.apal.2008.04.005)
> via a plain-text extraction. Definitions below are paraphrased with short
> quotations; commutative-diagram *art* is rendered in prose. See SOURCE.md.

## TL;DR

A **Turing category** is a cartesian restriction category (a category of partial
maps) that has a **universal object** `A` together with **universal application**
maps `τ_{X,Y} : A × X → Y` such that *every* partial map `f : Z × X → Y` factors
as `f = τ_{X,Y} ∘ (h × X)` for some **total** `h : Z → A` (the "index"/code of
`f`). This single weak-exponential gadget axiomatises "there is an object whose
points encode all the morphisms, and an evaluator that runs them" — i.e. Kleene's
enumeration + S^m_n theorems, abstractly. Such an `A` is exactly an internal
**partial combinatory algebra** (PCA), and `Comp(A)` (computable maps of a PCA)
recovers the generic Turing category up to splitting idempotents.

## When to consult this paper

- You are framing the e-hyp engine's eqsat substrate as a **universal machine that
  represents and runs its own programs**: a Turing object is precisely "an object
  of which every object is a retract, carrying a universal self-application
  `• : A × A → A`" (Recognition Theorem 3.4). That is the categorical shape of a
  reflexive/self-applicative term universe.
- You want the **PCA / combinator** layer: the `s`,`k` axioms, combinatory
  completeness, codes-as-total-points — the minimal algebra behind a metered
  universal evaluator.
- You need the bridge to **Lawvere fixed points / the recursion theorem**: this
  paper sets up the universal object; the companion `categorical-recursion-theory`
  (Hofstra–Scott 2020) shows the recursion/fixed-point theorems fall out, and
  `lawvere-fixed-point-survey` gives the diagonal-argument backbone.
- **Partiality matters here.** Equality saturation / rewriting is total-ish, but
  a self-representing evaluator with non-termination needs the partial-map
  (restriction-category) discipline this paper builds on.

## Key contributions

1. A clean, presentation-independent definition of **Turing category** as a
   cartesian restriction category with a Turing object (Def 3.1), distilling
   Longo–Moggi's and Di Paola–Heller's earlier "recursion categories".
2. A **normalization / Recognition Theorem** (Thm 3.4): a Turing category is
   exactly a cartesian restriction category with an object `A` that is universal
   (every object a retract of it) and carries a universal self-application
   `• : A × A → A`. So the whole structure is generated from one binary map.
3. The **PCA correspondence** (Section 4): every Turing object is an internal
   PCA; combinatory completeness (Def 4.3) ⇔ the computable maps form a cartesian
   restriction category (Thm 4.5) ⇔ the two combinators `k0`, `s0` are computable
   (Thm 4.4). `Comp(A)` is the minimal Turing category for a PCA `A`.
4. A web of **examples**: the classical recursion category (`N`, Kleene
   application, the Universality + Parameter theorems), models of the (partial)
   lambda calculus via reflexive objects, and the **classifying category of
   Partial Combinatory Logic** as the *initial* / generic Turing category.

## Method

Working category is a **restriction category** — partiality is tracked by an
idempotent `f̄` (the domain of definition of `f`), not by total functions on
subsets.

### Restriction category (Definition 2.1, paraphrased)

A *restriction category* is a category `C` with a combinator sending each
`f : A → B` to `f̄ : A → A` subject to four restriction axioms (`f f̄ = f`,
commutation of restriction idempotents on a common domain, and two further laws;
see the paper for the exact list). If `f = f̄`, then `f` is a *restriction
idempotent*, or a *domain of definition*.

`f(x)↓` means `x` is in the domain of definition of `f`; `f(x)↑` the negation.

**Cartesian restriction category** (Def 2.2): a restriction category with a
restriction-terminal object `1` and restriction products `×` (the partial-map
analogue of finite products).

### Turing category (Definition 3.1, paraphrased)

Let `C` be a cartesian restriction category. A map `f : Z × X → Y` *admits a
`τ_{X,Y}`-index* when there is a **total** `h : Z → A` with `τ_{X,Y} ∘ (h × X) = f`;
`τ_{X,Y} : A × X → Y` is a **universal application** when every such `f` admits
an index. A **Turing object** is an `A` with a universal application `τ_{X,Y}` for
every `X, Y`, and `C` is a **Turing category** if it has a Turing object.

Reading: `A` plays the role of a *weak exponential* `Y^X` for **every** pair
`X,Y` simultaneously, and `τ_{X,Y}` is its evaluation map. The transpose `h`
("exponential transpose") need **not** be unique — when it is, `τ_{X,Y}` is
called **extensional** (the extensional case is the special, lambda-model-like
one). When `Z = 1` the index `a : 1 → A` is a total point, and is then called a
**code** for `f` — "codes are total points of the universal object".

**Turing structure (Def 3.2):** an *applicative family* `τ = {τ_{X,Y}}`; it is
*universal for A* when each `τ_{X,Y}` is universal; `(A, τ)` is then a Turing
structure. The family `τ` is **not part of the data** — being a Turing
object is a *property*, and a category may have many non-isomorphic Turing
objects and many Turing structures on one object.

**Every object is a retract of a Turing object** (Lemma 3.3): so all finite
powers `1, A, A², A³, …` are retracts of `A` — `A` is genuinely universal and
carries an internal pairing.

### Turing morphism / self-application

A **Turing morphism** is a universal self-application map `• : A × A → A` (i.e.
`τ_{A,A}`). Given embedding-retraction pairs `(m_X, r_X) : X ◁ A` and
`(m_Y, r_Y) : Y ◁ A`, one *constructs* `τ_{X,Y}` as the composite
`A × X --(A×m_X)--> A × A --•--> A --r_Y--> Y` (this is the normalization that
reduces everything to one binary map; the construction is **not** canonical).

### Recognition Criterion (Theorem 3.4)

> For a cartesian category `C`, the following are equivalent:
> (i) `C` is a Turing category;
> (ii) There is an object `A` of which every object is a retract, and for which
> there exists a Turing morphism `• : A × A → A`.

This is the central characterisation: **universal object + universal
self-application = abstract computability.**

### Partial Combinatory Logic (PCL) — the s/k axioms (Section 3.2.5)

PCL is a unityped partial algebraic theory with constants `k`, `s`, a binary
application `•`, and a *term restriction* former `t|r`. Its axioms are
**`kxy = x`, `sxyz = xz(yz)` and `x|sxy = x`** (application written as invisible,
left-associating juxtaposition); the third axiom says "`sxy` is total".

The **classifying category of PCL is a Turing category**, and by initiality is a
*generic model of computation*.

### Applicative systems, computability, combinatory completeness (Section 4)

**Applicative system (Def 4.1):** `A = (A, •)` with `• : A × A → A`. *No axioms.*

**Computable morphism (Def 4.2, absolute version):** `f : A^n → A` is
`A`-computable when there is a **total** point `p : 1 → A` (a *code*) with
`•_n ∘ (p × 1) = f` (where `•_n : A × A^n → A` is iterated application), plus a
totality side-condition on the first `n−1` arguments. (Relaxing `=` to `≤` gives
**realizability** instead of computability.) `Comp(A)` = formal powers of `A` as
objects, `A`-computable maps as morphisms.

**Combinatory completeness (Def 4.3):** an applicative system is *combinatory
complete* when every *polynomial* morphism (built from points of `A`, the
projections and `•`) is computable.

**Two-combinator reduction (Theorem 4.4):** Define `k0 := π0 : A×A→A`
(first projection) and
`s0 := A×A×A --⟨π13,π23⟩--> (A×A)×(A×A) --•×•--> A×A --•--> A`. Then for an
applicative system `A = (A,•)`, TFAE: (i) `A` is combinatory complete; (ii) the
polynomial morphisms `k0, s0` are `A`-computable. *Their codes are the usual
`k` and `s` combinators* (not unique).

**A PCA is a combinatory-complete applicative system** (Def, end of §4.1).

**Categorical characterization (Theorem 4.5):** TFAE: (i) `A` is combinatory
complete; (ii) the `A`-computable morphisms form a cartesian restriction category
over `C`. (Extends Longo–Moggi's total result.)

## Results

- **Recognition Theorem 3.4:** Turing category ⇔ universal object + universal
  self-application. (The single most reusable statement.)
- **Lemma 3.5:** in a Turing category, `B` is a Turing object iff `A` (a known
  Turing object) is a retract of `B`. So `A², A³, …` are all Turing objects.
- **Theorems 4.4 / 4.5:** combinatory completeness ⇔ `{k0,s0}` computable ⇔
  computable maps form a category — the PCA ⇔ Turing-object dictionary.
- **Classical recursion category** is the motivating model: `N` with Kleene
  application is a Turing object; the **Universality Theorem**
  (`Φ^{(n)}(e, x⃗) = φ_e(x⃗)` is partial recursive) gives universality and the
  **Parameter (S^m_n) Theorem** gives the indices. The universal functions are
  literally Turing morphisms.
- **Kleene vs Turing categories (§3.2.6):** relaxing `f = •(h×1)` to `f ≤ •(h×1)`
  gives "Kleene categories" (realizers, not codes) — many results survive but
  some recursion-theoretic ones (m-completeness) break.

## Assumptions & limitations

- **Partial maps throughout** — everything lives in cartesian *restriction*
  categories; do not expect ordinary-category intuitions about uniqueness of
  transposes (transposes are non-unique unless `τ` is extensional).
- The construction of `τ_{X,Y}` from `•` is **non-canonical**: many Turing
  structures can extend one self-application. So "the" universal evaluator is not
  unique — relevant if you want a canonical metered machine.
- Turing categories **do not preclude total models**, so undecidability of
  halting / Rice's theorem do **not** follow from the axioms alone — you need
  extra structure (this is spelled out in the Hofstra–Scott survey). The axioms
  capture *enumeration*, not *incompleteness*.
- This is the *introduction* paper: it sets up structure and examples; the deeper
  computability development (ranges, m-reducibility, recursion theorems as
  theorems) is deferred to companion papers.

## Open questions / things to verify

- For a metered eqsat universal machine: which **extra** axioms (beyond the bare
  Turing structure) force genuine undecidability / a non-trivial halting object?
  (Cross-check Yanofsky, *Computability and Complexity of Categorical
  Structures*, arXiv:1507.05305, and *Incompleteness theorems via Turing category*,
  arXiv:2412.14084.)
- Is the eqsat term universe better modelled as **extensional** (unique
  transpose, lambda-model-like) or non-extensional (genuine PCA, multiple codes)?
  The latter matches "many programs compute the same function".
- The **recursion theorem** is not stated here as a theorem of the abstract
  theory — confirm its abstract form via the companion survey and Lawvere's
  fixed-point lemma (`lawvere-fixed-point-survey`, `[lawvere-fixed-point-survey-2025]`).
- Verify the exact restriction-category axiom list (Def 2.1) against a primary
  restriction-category source — text extraction mangled the diagram art; the four
  axioms here are paraphrased, not all four glyph-perfect.

## References to follow up

- Longo & Moggi — total combinatory algebra ⇒ category; the precursor this paper
  generalises to the partial case (the `Comp(A)` construction extends theirs).
- Di Paola & Heller — *recursion categories* (the closely related earlier
  notion).
- Birkedal — "weakly closed partial cartesian categories with universal object"
  are "essentially the same as Turing categories" (near the end of §3).
- Lietz & Streicher / "Impredicativity entails untypedness" — the universal
  object ⇔ untypedness result the abstract sits inside `[26]`.
- Yanofsky, *Computability and Complexity of Categorical Structures*
  (arXiv:1507.05305) — a related computability-theoretic treatment.
- Companion in this library: `categorical-recursion-theory`
  (`[hofstra-scott-2020-categorical-recursion]`) restates Defs 5.5/5.8/5.9 and
  derives the recursion theorems; `lawvere-fixed-point-survey` for the diagonal
  /fixed-point spine; `monoidal-computer-i` for an adjacent "category as a model
  of computation" framing.

## File map

- `SOURCE.md` — provenance, extraction method, fidelity statement.
- `NOTES.md` — this note.
