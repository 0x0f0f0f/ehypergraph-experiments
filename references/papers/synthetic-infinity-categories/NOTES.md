---
type: paper
key: riehl-shulman-2017-synthetic-infinity-cats
title: "A type theory for synthetic ∞-categories"
authors: [Riehl, Shulman]
year: 2017
venue: "Higher Structures 1(1):116–193 (2017); arXiv v5 2023"
arxiv: "1705.07442"
url: "https://arxiv.org/abs/1705.07442"
slug: synthetic-infinity-categories
summary: >
  Founds a synthetic theory of (∞,1)-categories inside homotopy type theory by
  axiomatizing a directed interval type 2 (a strict interval), defining the
  simplices Δⁿ from it, and carving out "Segal types" (binary composites unique
  up to homotopy) and "Rezk types" (categorical isos = type-theoretic identities,
  a local univalence). Uses a three-layer "type theory with shapes" + extension
  types to keep boundary/coherence bookkeeping manageable, and proves a directed
  (dependent) Yoneda lemma.
consult_for: >
  When you want the type-theoretic home for directed higher cells — a hom-type
  hom_A(x,y) of arrows that do not have to be invertible, with associative/unital
  composition arising automatically — to model rewrite rules as directed 2-/3-cells
  (a hom_A is exactly "a map out of the directed interval"), and to understand why
  rewriting wants a directed (asymmetric) interval rather than the symmetric Path
  type of Book HoTT.
---

# A type theory for synthetic ∞-categories

**Cite as:** Emily Riehl & Michael Shulman (2017), *A type theory for synthetic
∞-categories*, Higher Structures 1(1):116–193, arXiv:1705.07442
`[riehl-shulman-2017-synthetic-infinity-cats]`.

## TL;DR

Homotopy type theory is a synthetic language for ∞-**groupoids** (every type's
identity type is symmetric/invertible). To get ∞-**categories** you need
*direction*. RS add one new structure to HoTT — a **directed interval type 2**
(notation `2`, semantically the categorical Δ¹), made into a *strict interval*
(totally ordered, distinct 0,1). From `2` you build the simplices Δⁿ as
*shapes* (sub-polytopes of cubes), probe any type's hidden categorical structure
via maps `Δⁿ → A`, and single out **Segal types** (every composable pair of
arrows has a contractible type of composites ⇒ coherent associativity/unitality
automatically) and **Rezk types** (Segal + completeness: isomorphisms = identities, a
*local univalence*) as the synthetic (∞,1)-categories. A three-layer "type
theory with shapes" plus **extension types** `⟨ Φ → A | φ ↦ a ⟩` (generalising
cubical path-types) keeps boundary conditions silent. Headline theorem: a
**dependent/directed Yoneda lemma**, a directed analogue of identity-elimination.

## When to consult this paper

In the e-hyp engine design, rewrite rules are cells one grade above the cells they
relate (`docs/SEMANTICS.md` §6.3; directed saturation itself is not yet realised).
RS is the canonical reference for *why and how* a cell is directed:

- A morphism `x → y` is literally a function `f : 2 → A` (equivalently an element
  of `hom_A(x,y)`) — an arrow out of the directed interval, NOT a symmetric path.
  This is the type-theoretic shape of a 1-cell / a rewrite step.
- A rewrite *between rewrites* (a 2-cell witnessing one composite equals another)
  is a `Δ² → A`, i.e. an element of the 2-dimensional hom-type `hom²_A(f,g;h)`.
  Higher rewrites are `Δⁿ`. The boundary (source/target) machinery here mirrors
  the cell-boundary structure a polygraph data structure must store.
- Composition is forced to be associative/unital up to all higher homotopy by a
  *single* low-dimensional contractibility axiom (Segal) — the directed analogue
  of "identity-elim generates all groupoid structure". Relevant if you ever want
  coherence laws to be *derived* rather than stored.

Re-read alongside `directed-univalence` (Gratzer–Weinberger–Buchholtz), which
extends this theory, and `computads-inductive-type`, which gives the
concrete *data structure* for the free cells these types describe.

## Key contributions

1. **Directed interval axiom.** A type `2` with strict-interval structure (total
   order ≤, distinct ⊥=0, ⊤=1) added to HoTT; `2 → A` is "the type of arrows in A".
2. **Type theory with shapes (three layers):** *cubes* (built from the directed
   interval), *topes* (a logic of cofibrations / sub-polytopes), and ordinary
   types. Simplices Δⁿ are topes inside cubes.
3. **Extension types** `⟨ ∏_{t:Φ} A | φ ↦ a ⟩`: terms are maps `Φ → A` that on the
   subshape `φ ⊆ Φ` restrict definitionally to a given `a`. Generalises cubical
   path-types; the workhorse for stating hom-types and the Segal condition.
4. **Segal types** and **Rezk types** as definable predicates picking out
   (∞,1)-categories / flagged-(∞,1)-categories inside the model.
5. **Covariant fibrations** (functorial type families) + a **dependent Yoneda
   lemma** — a directed generalisation of identity-elimination.
6. Application: a developed theory of **adjunctions** between Segal/Rezk types;
   "having an adjoint" is a mere proposition for functors of Rezk types.
7. Appendix: semantics in the Reedy model structure on **bisimplicial sets**;
   Segal types ↔ Segal spaces, Rezk types ↔ complete Segal spaces.

## Method

### The directed interval (normalised from the lossy alphaXiv text)

`2` is a **strict interval**: a bounded total order with `0 ≠ 1`. The simplices
are carved out as topes; e.g. the 2-simplex (alphaXiv p.3):

    Δ² = { (s, t) : 2 × 2 | t ≤ s }.

A map `α : Δ² → A` is a "commutative triangle" witnessing that the composite of
`λt. α(t,0)` and `λt. α(1,t)` is `λt. α(t,t)`.

### Hom-types (Definitions 5.1–5.2)

Given `x, y : A` (a term `[x,y] : A` in context `∂Δ¹`):

    hom_A(x, y) := ⟨ Δ¹ → A | ∂Δ¹ ↦ [x,y] ⟩          (Def 5.1)

i.e. functions `Δ¹ → A` whose two endpoints are definitionally `x` and `y`. Every
`f : hom_A(x,y)` is "a function `2 → A` with `f(0) ≡ x`, `f(1) ≡ y`" — this is the
directed 1-cell.

For `x,y,z`, `f : hom_A(x,y)`, `g : hom_A(y,z)`, `h : hom_A(x,z)` (boundary term
`[x,y,z,f,g,h]` in context `∂Δ²`), the 2-dimensional hom-type (Def 5.2):

    hom²_A( x,y,z ; f,g,h )  :=  ⟨ Δ² → A | ∂Δ² ↦ [x,y,z,f,g,h] ⟩
    (abbreviated  hom²_A(f, g; h) ).

These are the directed **2-cells**: fillers of a triangle with prescribed
boundary. (RS use 3-simplices with specified boundaries occasionally but never
need n > 3.)

### Segal condition (Definition 5.3, eq. 5.4)

`A` is a **Segal type** iff for all `x,y,z` and `f : hom_A(x,y)`, `g : hom_A(y,z)`
the type

    ∑_{h : hom_A(x,z)}  hom²_A( x,y,z ; f,g,h )                 (5.4)

is **contractible**. Its centre's first component is the composite `g ∘ f`, the
second is the witnessing 2-simplex `comp_{g,f} : hom²_A(f,g; g∘f)`. Contractibility
forces *uniqueness*: any `(h, p)` with `p : hom²_A(f,g;h)` satisfies `h = g∘f`.
Equivalently (5.4) is "a single extension type of functions `Δ² → A` that restrict
to `f` and `g` on the (2,1)-horn". Associativity/unitality and all higher
coherence then follow as theorems — this is the paper's striking economy.

### Rezk types

A Segal type is **Rezk** when it additionally satisfies a completeness condition:
the type of *isomorphisms* `x ≅ y` is equivalent to the identity type `x = y`
("local univalence"). Rezk types model genuine (∞,1)-categories; un-complete Segal
types model *flagged* (∞,1)-categories (an (∞,1)-cat with a chosen ∞-groupoid
`G → A`).

### Extension-type calculus

§4 proves extension types commute with Π/Σ and with each other, satisfy a relative
function-extensionality axiom (Axiom 4.6, assumed thereafter), and behave like
ordinary (dependent) function types when the boundary tope φ is ⊥. The cubical
path-type `Path_A(x,y) = ⟨ ∏_{t:I} A | t≡0∨t≡1 ↦ rec_∨(x,y) ⟩` is noted as the
analogue in cubical type theory — but RS's directed `2` deliberately has **no
negation / path-reversal and no Kan/composition operation**, precisely so that its
arrows move in a directed "orthogonal" direction rather than representing the
internal (symmetric) homotopy of types.

## Results

- A single contractibility axiom (Segal) yields coherently associative/unital
  composition at all dimensions.
- Discrete types, covariant/contravariant functorial families, and the
  **dependent Yoneda lemma** (directed identity-elimination).
- A 2-category of Segal types; theory of adjunctions; "has a left adjoint" is a
  mere proposition between Rezk types.
- Appendix A: sound semantics in bisimplicial sets (Reedy model structure); proves
  Joyal's conjecture that the internal Segal condition matches the classical one,
  justifying "Segal type" ↔ Segal space, "Rezk type" ↔ complete Segal space.

## Assumptions & limitations

- Needs the extra **shape** layer (cubes + topes + extension types) — not plain
  HoTT; a genuinely new type theory, not a definitional extension.
- The basic objects (types) are NOT the (∞,1)-categories; those are *carved out*
  by the Segal/Rezk predicates. (`directed-univalence` shows constructing a *non-trivial closed Rezk
  type* — e.g. a universe of groupoids — was still open in plain STT.)
- No analogue of van den Berg–Garner / Lumsdaine "types are ∞-groupoids" proved
  for Segal types (only conjectured): in practice you "define structure as you go".
- The directed interval is *strict* and *non-invertible by design* — there is no
  symmetry, so this is exactly NOT Book-HoTT's interval.

## Open questions / things to verify

- Whether a "Segal type ⇒ has all the structure of an (∞,1)-category" metatheorem
  holds (conjectured, unproven here).
- Glyph-exact equations: alphaXiv math is lossy (see SOURCE.md) — confirm Δ², the
  extension-type brackets, and (5.4) against the published PDF before formalising.
- How the hom²/Δ² boundary data maps onto a cell's source/target columns in the
  carrier (the natural bridge to `computads-inductive-type`).

## References to follow up

- Shulman (2015), *Univalence for inverse diagrams / Reedy fibrant diagrams*
  `[Shu15]` — the model-categorical interpretation enabling bisimplicial sets.
- Rezk (2001), *A model for the homotopy theory of homotopy theory* `[Rez01]` —
  complete Segal spaces.
- Riehl–Verity, *∞-cosmoi* `[RV17]` — the (∞,1)-category theory matched.
- Cohen–Coquand–Huber–Mörtberg (2016), *Cubical type theory* `[CCHM16]` — the
  path-type / face-lattice analogy for extension types.
- Licata–Harper, 2-dimensional directed type theory `[LH11]` — the "structure by
  hand" approach RS improve on.
- Gratzer–Weinberger–Buchholtz (`directed-univalence`) — directed univalence extending this STT.

## File map

- `arxiv-id.txt` — `1705.07442`
- `alphaxiv.md` — full readable text (the NOTES base)
- `metadata.atom` — arXiv Atom metadata
- `SOURCE.md` — provenance + fidelity caveats
- `NOTES.md` — this file
- (no `paper.html`: no rendered arXiv/ar5iv HTML exists for this id — alphaXiv only)
