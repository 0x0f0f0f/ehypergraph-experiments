---
type: paper
key: niu-spivak-2023-poly
title: "Polynomial Functors: A Mathematical Theory of Interaction"
authors: [Niu, Spivak]
year: 2023
venue: "book (arXiv:2312.00990, math.CT)"
arxiv: "2312.00990"
url: "https://arxiv.org/abs/2312.00990"
slug: poly-niu-spivak
summary: >
  A textbook on Poly, the category of single-variable polynomial functors Set→Set with dependent
  lenses as morphisms. Lenses model bidirectional *interaction* protocols and discrete dynamical
  systems (Moore machines); the substitution/composition product ◁ makes Poly a non-symmetric
  monoidal category whose *comonoids* are exactly small categories (Cat♯), with retrofunctors (not
  functors) as morphisms. A concrete, element-level "theory of interaction".
consult_for: >
  When framing the saturation loop as a dynamical system / interaction (a lens), or when looking for
  an algebraic, data-structure-friendly encoding of "a category as a comonoid" — relevant to
  representing theories/e-hypergraphs and to the self-representation (function-space, closure of ⊗) angle.
---

# Polynomial Functors: A Mathematical Theory of Interaction

**Cite as:** Niu & Spivak (2023), *Polynomial Functors: A Mathematical Theory of Interaction* `[niu-spivak-2023-poly]` · **arXiv:** [2312.00990](https://arxiv.org/abs/2312.00990) · **Repo:** github.com/ToposInstitute/poly · **Source:** see `SOURCE.md` (alphaXiv-only; math/diagrams lossy)

## TL;DR

A self-contained book on **Poly**, the category whose objects are **polynomial functors**
`p = Σ_{i∈p(1)} y^{p[i]} : Set → Set` (a set of *positions* `i`, each with a set of *directions*
`p[i]`) and whose morphisms are **dependent lenses**. The thesis: a lens is an **interaction
protocol** (forward on positions, backward on directions), so Poly is a mathematical theory of
interaction. Two monoidal structures matter: `⊗` (parallel interaction, Dirichlet-like) and the
**composition product `◁`** (substitution `p ◁ q`). The book's punchline (Part II): **comonoids in
`(Poly, ◁)` are precisely small categories** — the category `Cat♯` — and their morphisms are
**retrofunctors** (a "backward on morphisms" notion, *not* ordinary functors). It is deliberately
single-variable and element-first, to stay concrete.

## When to consult this paper

For the e-hyp engine project this is a *substrate/encoding* reference, not a rewriting one:

- **The saturation loop as a dynamical system.** Chapter 4 models discrete-time **Moore machines**
  and dependent dynamical systems as lenses `S y^S → p`. Equality saturation is exactly such a
  metered discrete dynamical system (state = e-graph, output = matches, input = applied rewrites);
  Poly is the natural categorical home if we ever want to compose/wire saturation processes
  (schedulers, incremental runs) algebraically.
- **"A category as a comonoid" = an algebraic, columnar encoding of a category.** Theories and
  e-hypergraphs *are* categories/presentations; the comonoid-in-Poly view (Ch. 7) gives a flat,
  element-level encoding (carrier polynomial = objects-with-outgoing-maps; counit = identities;
  comultiplication = composition) that is congenial to a struct-of-arrays substrate. Worth weighing
  against the polygraph/computad encoding when designing the meta-layer store.
- **Retrofunctors as "maps of theories that aren't functors."** The morphisms of `Cat♯` move data
  *backward* on morphisms — a candidate formal model for the open "composites of theories / theory
  morphisms" question that is *not* a plain functor.
- **Cartesian closure / closure of `⊗` (Ch. 5.3, 4.5).** Poly is Cartesian closed and `⊗` is closed;
  the internal-hom / function-space structure is the kind of reflexive/closed structure the
  self-representation angle (reflexive object `D ≅ Dᴰ`) needs — Poly is one concrete closed setting.

This is background/inspiration; it does **not** supply an algorithm to port. Use the rewriting
references for the engine; use this for the "interaction substrate" and "category-as-data" framing.

## Key contributions (structure)

**Part I — the category Poly.**
- **Ch. 1** Representable functors + Yoneda; sums/products of sets and of `Set→Set` functors
  (distributivity "expanding products of sums" — the source of the polynomial normal form).
- **Ch. 2** Polynomial functors `p = Σ_{i∈p(1)} y^{p[i]}`; **positions** `p(1)` and **directions**
  `p[i]`; pictures: **corolla forests** and **polyboxes**.
- **Ch. 3** `Poly` itself: morphisms are **dependent lenses** `φ : p → q` = (a forward map on
  positions `φ₁ : p(1) → q(1)`) + (a backward/dependent map on directions
  `φ^♯ : Σ_i q[φ₁ i] → p[i]`). Read as **interaction protocols**. Lens composition; the symmetric
  monoidal products. (Natural transformations `p ⇒ q` correspond to a special class of lenses.)
- **Ch. 4** **Dynamical systems as lenses:** Moore machines `Sy^S → p` (state set `S`, "do-output,
  read-input"), dependent dynamical systems, wiring/combining systems, **closure of `⊗`** (general
  interaction).
- **Ch. 5** More structure: special-polynomial adjunctions, epi-mono and vertical-cartesian
  factorizations of lenses, **Cartesian closure**, limits/colimits, the monoidal ∗-bifibration over
  Set.

**Part II — categories as comonoids.**
- **Ch. 6** The **composition product `◁`** (substitution `p ◁ q`), its lenses and categorical
  properties — a *non-symmetric* monoidal structure on Poly.
- **Ch. 7** **Comonoids in `(Poly, ◁)` ≅ small categories** (`Cat♯`): a `◁`-comonoid `(c, ε, δ)` is
  exactly a small category (positions = objects, directions = outgoing morphisms, counit `ε` =
  identities/codomains, comultiplication `δ` = composition). Morphisms of comonoids are
  **retrofunctors** (a backward action on morphisms), *not* functors.
- **Ch. 8** Structure of `Cat♯`: **cofree comonoids** (the cofree category on a polynomial = its tree
  of behaviours), further categorical properties, **comodules** over polynomial comonoids
  (bimodules/parametric data — the gateway to multi-variable poly).
- **Ch. 9** Open problems.

## Method (the central definitions, paraphrased — see SOURCE.md, math is lossy)

- **Polynomial functor:** `p ≅ Σ_{i ∈ p(1)} y^{p[i]}`. `p(1)` = positions; `p[i]` = directions at
  position `i`. Specials: `y` (identity), constants `A` (`= A·y^0`), linear `Ay`, representable
  `y^S`, "monomials" `A y^B`.
- **Dependent lens** `φ : p → q`: forward `φ₁ : p(1) → q(1)` on positions, and for each position a
  *backward* map on directions `q[φ₁ i] → p[i]`. (This is the optic/bidirectional-transformation
  data.)
- **Composition product** `(p ◁ q)(1) = Σ_{i∈p(1)} q(1)^{p[i]}` (substitute `q` into the directions
  of `p`); monoidal unit `y`. `◁` is **not symmetric**.
- **Comonoid `(c, ε:c→y, δ:c→c◁c)` in `(Poly,◁)` = a small category** (Ahman–Uustalu / this book):
  the equivalence `Comon(Poly,◁) ≃ Cat♯`.

## Results

A textbook — no benchmarks. Deliverables are the structure theory above, exercises with solutions,
and the picture calculus (corolla forests, polyboxes) for computing with lenses.

## Assumptions & limitations

- **Single-variable** polynomial functors on **Set** throughout (a deliberate concreteness choice).
  Multi-variable / enriched / non-Set bases need comonoids+comodules (Ch. 8) and Spivak's companion
  work — out of scope here.
- It is an *interaction/dynamical-systems* and *category-as-comonoid* theory; it has **no rewriting,
  congruence, or equality-saturation content**. Any tie to the project is via the substrate framing,
  not a direct method.

## Open questions / things to verify

- Whether a comonoid-in-Poly ("category as data") encoding is competitive with the polygraph/computad
  encoding for the project's columnar theory/e-hypergraph store, and whether retrofunctors are the
  right morphism notion for "composites of theories".
- Whether modelling the saturation scheduler as a lens (Moore machine) buys anything compositional
  over a hard-coded scheduling loop.

## References to follow up

- Spivak, *Functorial aggregation* / multi-variable poly (the comodule story, Ch. 8).
- Ahman & Uustalu — "Directed containers" / comonoids in Poly = categories (the origin of the Ch. 7
  equivalence).
- Spivak & collaborators — **wiring diagrams / operad of Poly** for composing dynamical systems.

## File map

- `alphaxiv.md` — readable full text (NOTES base; equations/pictures lossy)
- `SOURCE.md` — provenance (alphaXiv-only; canonical TeX at github.com/ToposInstitute/poly)
- `arxiv-id.txt` — for re-fetching
