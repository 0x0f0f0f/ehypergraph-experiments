---
type: paper
key: najmaei-2025-comprehension-type-theory
title: "From Semantics to Syntax: A Type Theory for Comprehension Categories"
authors: [Najmaei, "van der Weide", Ahrens, North]
year: 2025
venue: "arXiv preprint (v1 13 Mar 2025; v2 17 Nov 2025; cs.PL/cs.LO/math.CT)"
arxiv: "2503.10868"
url: "https://arxiv.org/abs/2503.10868"
slug: comprehension-category-type-theory
summary: >
  Synthesises a dependent type theory directly from the semantic notion of a
  comprehension category, going "from semantics to syntax". Models of intensional
  type theory built in algebraic weak factorisation systems (AWFSs) give rise to
  comprehension categories with non-trivial morphisms between types — morphisms
  the standard Martin-Löf interpretation ignores. The authors build a type theory
  that internalises those morphisms between types (reflecting the semantic feature
  back into syntax), equipped with Π-, Σ- and identity types; it can be viewed as
  Martin-Löf type theory extended with coercive subtyping (à la Coraglia &
  Emmenegger). They define the interpreting semantic structure and prove a
  soundness result, with many example interpretations.
consult_for: >
  Background for the standard claim that "a Grothendieck fibration is the
  categorical semantics of dependent type theory; reindexing = substitution;
  comprehension categories model context extension". This is a modern primary
  source for the comprehension-category ⇄ DTT-syntax correspondence: it gives the
  comprehension-category definition (fibration + comprehension functor into the
  codomain fibration sending cartesian → pullback), shows how to read off a type
  theory from it, and internalises morphisms between types (coercive subtyping),
  an analogue of non-invertible rewrites/coercions living in the fibres over a
  context.
---

# From Semantics to Syntax: A Type Theory for Comprehension Categories (2025)

**Cite as:** Niyousha Najmaei, Niels van der Weide, Benedikt Ahrens & Paige
Randall North (2025), *From Semantics to Syntax: A Type Theory for Comprehension
Categories*, arXiv:2503.10868 `[najmaei-2025-comprehension-type-theory]`.

## TL;DR

Recent models of **intensional** Martin-Löf type theory live in **algebraic weak
factorisation systems (AWFSs)**. An AWFS yields a **comprehension category**
whose fibres have **non-trivial morphisms between types** — structure the
*standard* MLTT-in-a-comprehension-category interpretation throws away (it only
uses the objects = types and the cartesian/substitution maps). This paper runs
the dictionary **backwards** — *from semantics to syntax* — and designs a type
theory that **internalises those type-morphisms**, so the syntax can name a map
`A → B` between types and coerce along it. The result has full **Π, Σ, and
identity types**, is **sound** for an explicitly defined class of semantic
structures, and reads (per the abstract) as **MLTT + coercive subtyping** in the
sense sketched by **Coraglia & Emmenegger**. (The arXiv abstract is in
`metadata.atom`.)

## Comprehension category (definition, as used here)

The paper's semantic substrate is the standard **comprehension category**
(Jacobs `[jacobs-1999-categorical-logic-type-theory]`): a **Grothendieck
fibration** `p : E → B` equipped with a **comprehension functor**
`χ : E → B^→` into the arrow/codomain fibration such that

- `cod ∘ χ = p` (so `χ(A)` over `Γ` is a display map `π_A : Γ.A → Γ`), and
- `χ` sends **cartesian** morphisms of `E` to **pullback** squares in `B`
  (so substitution into types is realised as pullback / base change).

The novelty is to **keep the vertical (type-to-type) morphisms of the fibres `E_Γ`
as genuine data** — `f : A → B` over `Γ` is a *coercion* — rather than
discarding them as the standard MLTT interpretation does.

## The synthesised type theory

- **Internalised type-morphisms / coercive subtyping.** Syntax can form a
  coercion from a semantic vertical morphism `A → B`; terms of `A` coerce to
  terms of `B`. This is the "reflect the semantic feature back into syntax" move,
  matching **Coraglia–Emmenegger**'s coercive-subtyping reading of comprehension
  structure.
- **Type formers:** **Π** (dependent function), **Σ** (dependent pair), and
  **identity** types, each with the usual formation/intro/elim/computation rules,
  set up so they interact correctly with the type-morphisms.
- **Semantic structure + soundness.** The paper defines the categorical
  structure (comprehension category with the requisite type-former support and
  the morphism data) that **interprets** the type theory, and proves a
  **soundness** theorem: every derivable judgement is validated by the
  interpretation. Many concrete instances (incl. AWFS-derived comprehension
  categories) are exhibited as models.

## Relation to the e-hyp engine

This is the cleanest modern statement that **a comprehension category (= a
fibration with a comprehension functor) is the semantics of dependent type
theory, and conversely determines a type-theoretic syntax**. The e-hyp engine
does *not* model doctrines as fibrations (`docs/SEMANTICS.md` §4 defines a
doctrine otherwise); the paper is background for any fibrational reading. Its
distinctive contribution — **internalising the vertical morphisms between types
as coercions** — is the shape a story would need in which the *fibres over a
context carry non-invertible rewrites/coercions between diagrams/types*, not
just the substitution (cartesian) maps.

## References to follow up

- `[jacobs-1999-categorical-logic-type-theory]` — comprehension categories.
- `[nlab-categorical-semantics-dtt]`, `[nlab-grothendieck-fibration]` — the maps.
- Coraglia & Emmenegger — comprehension structure as coercive subtyping (the
  syntactic reading this paper realises).
- AWFS literature (Bourke–Garner; Garner) — where the non-trivial type-morphisms
  come from.

## File map

- `arxiv-id.txt` — `2503.10868`
- `metadata.atom` — arXiv API metadata incl. the abstract (the NOTES base)
- `SOURCE.md` — provenance + fidelity caveats
- `NOTES.md` — this file
- (no full-text body: alphaXiv markdown was HTTP 403 at fetch time; abstract +
  arXiv abs/pdf only — see SOURCE.md)
