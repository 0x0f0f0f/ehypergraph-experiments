---
type: paper
key: gratzer-2024-directed-univalence
title: "Directed univalence in simplicial homotopy type theory"
authors: [Gratzer, Weinberger, Buchholtz]
year: 2024
venue: "arXiv preprint (v1 2024; v2 Jan 2026)"
arxiv: "2407.09146"
url: "https://arxiv.org/abs/2407.09146"
slug: directed-univalence
summary: >
  Extends Riehl–Shulman simplicial type theory (STT) with MTT-style modalities
  into "triangulated type theory" and constructs a Rezk type S — a universe of
  groupoids — that is directed univalent: homomorphisms a→b in S correspond
  exactly to ordinary functions A→B of types (the directed analogue of HoTT's
  univalence, where I→S ≃ Σ_{A,B:S} (A→B)). Uses this to prove the structure
  homomorphism principle (SHP), the directed structure-identity principle.
consult_for: >
  When you want directed univalence as the rule that "directed paths between
  types are the maps/rewrites between them" — i.e. the type-theoretic justification
  for treating a 1-cell/rewrite as a genuine non-invertible morphism, and a
  universe whose hom is function-space. Re-read for the "S must be used
  covariantly" / functoriality discipline (every construction respects directed
  cells), the analogue of demanding rewrites be congruence-respecting.
---

# Directed univalence in simplicial homotopy type theory

**Cite as:** Daniel Gratzer, Jonathan Weinberger & Ulrik Buchholtz (2024),
*Directed univalence in simplicial homotopy type theory*, arXiv:2407.09146
`[gratzer-2024-directed-univalence]`.

## TL;DR

Riehl–Shulman's STT `[riehl-shulman-2017-synthetic-infinity-cats]` gives every type a hidden notion of *homomorphism*
(maps `I → A`) but provides no internal "category of groupoids" — analogous to
HoTT having no internal *set* of sets without univalence; it was even open how to
build a single non-trivial closed Rezk type. This paper supplies one. It augments
STT with **modalities** (Gratzer's MTT) and extra reasoning principles to form
**triangulated type theory (TT◁)**, then constructs a Rezk type **S** whose
objects are groupoids and which is **directed univalent**: the type of arrows
`a ⟶ b` in S is the function type `A → B`. Formally (Def 1.2) a universe S is
directed univalent iff `I → S` is isomorphic to `Σ_{A,B : S} (A → B)` over `S × S`.
Main theorem (6.5): **S is a directed-univalent category.** Consequences: the
**structure homomorphism principle** (algebraic structures' directed paths = their
classical homomorphisms), and parametricity-from-naturality (e.g. `f : (A:S) → A →
A` is forced to be the identity).

## When to consult this paper

The design stores rewrite rules as **directed higher cells**. Directed univalence
is the conceptual keystone:

- It is the precise statement that **a directed path between two objects is a
  morphism/rewrite between them** — and, at the universe level, that a directed
  path between two *types* is a *function* (not an equivalence). This is the
  directed counterpart of "equal types are interchangeable"; here it is "a type
  rewrites-to another type exactly via a function".
- The slogan **"S is a type which must be used covariantly"** (Lemma 7.2, 7.12)
  means every construction over S is automatically *functorial* in directed cells.
  That is the type-theoretic shadow of the congruence/monotonicity obligation a
  rewrite engine must enforce: operations respect rewrites.
- **SHP** says: define an algebraic theory (Monoid, Ring, …) over the
  directed-univalent universe and its directed paths automatically become the
  *homomorphisms* of that theory. Relevant if a "theory" object in the e-hypergraph
  backend should carry its morphisms (rewrites) automatically rather than by hand.

Read after Riehl–Shulman (which defines Segal/Rezk/hom and the directed interval
`I`) and alongside `[dean-finster-2024-computads-inductive-type]` (a concrete
inductive data structure for the cells these universes quantify over).

## Key contributions

1. **Directed univalence, defined (Def 1.2)** and **proved for a concrete universe
   S** (Thm 6.5) — the first such universe inside (an extension of) STT.
2. **Triangulated type theory (TT◁):** STT + MTT modalities (notably a ♭/flat-style
   modality) + new axioms (incl. a **Duality axiom**, Axiom 10) needed to construct
   and reason about S; the central technical device is **"amazingly covariant"
   families** — type families covariant in their argument *and in the whole
   context*.
3. **Construction & closure of S:** S is Segal, Rezk, directed univalent, and
   closed under limits, colimits, Σ, and certain Π.
4. **Structure Homomorphism Principle (SHP)** — directed structure-identity:
   homomorphisms of an algebraic structure defined over `S_{≤0}` coincide with its
   classical morphisms (first complete examples).
5. **Internal parametricity from naturality** (Lemma 7.2: `(A:S)→A→A ⇒ id`;
   Lemma 7.12: any family transformation over Monoid is natural ⇒ recovers
   `sum ∘ List f = f ∘ sum`).
6. A **model** in cubical/simplicial presheaves `PSh_{sSet}(□)` (Thm 4.16): types
   are injective fibrations, modalities interpreted appropriately.

## Method

### Directed univalence (Definition 1.2, verbatim content)

> A universe S is **directed univalent** if `I → S` is isomorphic to
> `Σ_{A,B : S} (A → B)` over `S × S`.

Reading: a map out of the directed interval into the universe (a directed *path of
types*) is the same as a *pair of objects together with a function between them*.
Compare HoTT univalence `(A = B) ≃ (A ≃ B)`: here the directed path corresponds to
a (not-necessarily-invertible) **function**, not an equivalence — that asymmetry
is the whole point.

### Background STT recap (from §2)

- Directed interval **I** with bounded-linear-order structure `(∧, ∨, 0, 1)`
  (Riehl–Shulman's `2`). A morphism `a → b` in `A` is `f : I → A` with `f 0 = a`,
  `f 1 = b`; the hom-type is `hom(a,b)`.
- `ε : hom(0,1)` is the tautological/identity homomorphism in I (Notation 2.3).
- **Segal** type ⇒ composites exist uniquely up to contractible choice: for
  `f : hom(a,b)`, `g : hom(b,c)`, `g ∘ f := λt. (i⁻¹(f,g))(t,t)` — the long edge of
  the unique filler of the (2,1)-horn `Λ²₁ → A` extended to `Δ² → A` (Notation 2.6).
  Composition is automatically associative; constant maps are units.
- **Isomorphism** (Def 2.7): `f : hom(a,b)` is iso iff
  `isIso(f) := Σ_{g,h : hom(b,a)} (g ∘ f = id_a) × (f ∘ h = id_b)` is inhabited
  (a proposition); induced subtype written `a ≅_A b`.
- **Category / Rezk-complete** (Def 2.8): `A` Segal is a category iff
  `IdToIso : (a=b) → (a ≅_A b)` is an equivalence.

### Constructing S

The hard part is not *postulating* a Segal+Rezk type — one could axiomatise it —
but giving a complete, *usable* internal API. The authors build S as a universe of
**groupoids** (Rezk types where every hom is invertible) via amazingly-covariant
families and the modal apparatus of TT◁, then verify all axioms. A map `X → S` then
corresponds to a type family over `X` covariant in `X` *and* the context — "amazingly
covariant" `[Ril24]`.

### Duality axiom (Axiom 10, for building concrete categories)

> Given an fp I-algebra `f : I → A`, the [stated] map is an equivalence.

Used (§3.2, "Duality and Δⁿ") to construct the first non-trivial categories inside
TT◁ (the simplex category Δ, finite posets, etc.) — these are not specific to
directed-univalent universes but unlock S's applications.

## Results

- **Thm 6.5:** S is a directed-univalent category (objects = groupoids, homs =
  functions).
- S is closed under (co)limits, Σ, and certain Π; subtypes `S_{≤0}` (sets),
  `S_{≤−1}` (props) recover e.g. `Monoid = Σ_{A:S_{≤0}} …`.
- **SHP** holds for a wide class of structures; first complete worked examples
  (List/sum naturality; Ring parity argument).
- Parametricity-from-naturality lemmas (7.2, 7.12).
- A presheaf model establishing consistency of TT◁ (Thm 4.16).

## Assumptions & limitations

- Requires going beyond plain STT: MTT modalities + extra axioms (Duality,
  amazing covariance) ⇒ the heavier **triangulated type theory**. Not a definitional
  extension.
- **S can only be used covariantly**: common operations on the universe such as
  `X ↦ (X → Bool)` are not covariant, and `X ↦ (X → X)` is neither co- nor
  contravariant, so they are simply *inexpressible* over S as it stands — a real
  expressivity limit acknowledged by the authors.
- Modal bookkeeping (the ♭/flat-style modalities) adds substantial syntactic
  overhead.

## Open questions / things to verify

- Extending S to support contra-/mixed-variant operations on the universe.
- Whether SHP can be pushed to all structures of interest (only a wide class shown).
- Glyph-exact statements of Def 1.2, Axiom 10, and Thm 6.5 — alphaXiv math is lossy
  (see SOURCE.md); confirm against the v2 PDF before formalising.
- The exact MTT modal context (which modalities, which mode theory) — read §2–§4 of
  the PDF for the precise rules.

## Relevance to this project
The synthetic home of the **rewriting (directed) tower**. Read as a dictionary: transport along a rewrite,
functorial in directed cells = **directed univalence**; "used covariantly" = the structure-homomorphism
principle. **Segal** types ≈ convergence (contractible composites ⇒ finite canonical proofs); **Rezk** ≈ the
symmetric-core collapse `≲∧≳ ⟹ =`. The e-hyp engine does not *model* this internally; the relation is
explanatory only.

## References to follow up

- Riehl–Shulman `[riehl-shulman-2017-synthetic-infinity-cats]` (`[RS17]`) — the base simplicial type theory.
- Gratzer, *Multimodal Type Theory (MTT)* — the modal substrate of TT◁.
- Shulman (2019), *All (∞,1)-toposes have strict univalent universes* `[Shu19]`
  — model-side justification.
- Riehl (2023/2025) `[Rie23; Rie25]`, Weinberger `[Wei24a–c]`, Buchholtz–Weinberger
  `[BW23]` — STT development this builds on.
- Kudasov, *Rzk* proof assistant `[Kud23]` — machine-checked STT.
- Cherubini–Coquand–Hutzler `[CCH23]`, Kock `[Koc14]` — duality axiom lineage.

## File map

- `arxiv-id.txt` — `2407.09146`
- `alphaxiv.md` — full readable text (the NOTES base)
- `metadata.atom` — arXiv Atom metadata
- `SOURCE.md` — provenance + fidelity caveats + authorship
- `NOTES.md` — this file
- (no `paper.html`: no rendered arXiv/ar5iv HTML exists for this id — alphaXiv only)
