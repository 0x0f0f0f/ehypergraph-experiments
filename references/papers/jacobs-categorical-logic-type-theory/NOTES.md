---
type: book
key: jacobs-1999-categorical-logic-type-theory
title: "Categorical Logic and Type Theory"
authors: [Jacobs]
year: 1999
venue: "Studies in Logic and the Foundations of Mathematics, Vol. 141, Elsevier (ISBN 0-444-50170-3)"
url: "https://www.math.mcgill.ca/rags/jacobs.html"
slug: jacobs-categorical-logic-type-theory
summary: >
  Bart Jacobs' monograph — the standard reference making fibrations the unifying
  tool for predicate logic, dependent type theory, and polymorphic type theory.
  Guiding slogan: "a logic is always a logic over a type theory" (a fibration
  p : E -> B whose base B is the type theory of contexts and whose fibres carry
  the logic/types). Introduces comprehension categories (commonly cited as
  Thm 9.3.4: a comprehension category = a fibration
  p : E -> B together with a functor P : E -> B^→ over cod (a natural
  transformation to the codomain/arrow functor) sending cartesian morphisms to
  pullbacks) — read dually as "domains of quantification" or "models of dependent
  type theory", enabling a modular semantics. Covers fibred (co)products,
  equality, quantifiers, lambda-2/lambda-omega, and the simple/split fibration
  coherence machinery.
consult_for: >
  The claim that "a Grothendieck fibration is the categorical semantics of
  dependent type theory; reindexing = substitution; comprehension categories
  model context extension", and a possible fibrational reading of the doctrine
  layer (a design hypothesis). The primary textbook source for the
  comprehension-category definition (fibration + functor to the arrow category
  preserving cartesian→pullback) and the "logic over a type theory" fibrational
  organising principle. A book — no full text online; notes are from the McGill
  review page + standard knowledge of the book's structure.
---

# Categorical Logic and Type Theory (Jacobs 1999) — book

**Cite as:** Bart Jacobs (1999), *Categorical Logic and Type Theory*, Studies in
Logic and the Foundations of Mathematics **141**, North-Holland / Elsevier,
ISBN 0-444-50170-3 `[jacobs-1999-categorical-logic-type-theory]`.

> **This is a book.** No full text is freely online. The McGill page at the cited
> URL is a **book review** (R. A. G. Seely's notice). NOTES below combine (a) the
> review text we fetched, and (b) standard, widely-cited knowledge of the book's
> structure and its central definitions. Where a theorem number is given (e.g.
> "Thm 9.3.4" / "Def 4.x") it follows the common citation of the book; **verify
> the exact numbering against a physical copy before relying on it in a proof.**

## TL;DR — the thesis

The book's organising idea is that **fibrations** (`p : E → B`, a category `E`
of "predicates / types" fibred over a category `B` of "types / contexts") are the
single tool that unifies:

- **predicate logic** — fibres = posets/categories of predicates over a type;
- **dependent type theory** — fibres = types-in-context, reindexing =
  substitution, context extension via comprehension;
- **polymorphic / higher-order type theory** (λ2, λω, the calculus of
  constructions) — quantifiers as fibred adjoints.

Guiding slogan (Jacobs): **"a logic is always a logic *over* a type theory."**
The base `B` is the type theory; the fibration carries the logic (or the
dependent types) on top of it. Reviewer (Seely): *"Jacobs develops a strikingly
wide amount of material with this unifying notion,"* and the book *"will be the
standard reference in its field for some time to come."*

## Comprehension categories (the part we cite)

Jacobs' **comprehension category** is the structure that turns a logic-fibration
into a model of **dependent type theory with context extension**. As commonly
cited (the book's Chapter 4; the characterisation often referenced as **Theorem
9.3.4** in the dependent-type / full-split development):

> A **comprehension category** is a fibration `p : E → B` together with a functor
> `P : E → B^→` (into the **arrow category** `B^→`, equivalently a natural
> transformation to `B`'s codomain functor `cod`) such that
> (i) `cod ∘ P = p`, and
> (ii) `P` sends **cartesian** morphisms of `E` to **pullback** squares in `B`.

Reading: each object `A` of `E` over `Γ` (a type-in-context `Γ ⊢ A`) is sent to a
display map `P(A) = (π_A : Γ.A → Γ)` — the **projection from the extended
context**; condition (ii) makes **substitution = pullback**. Jacobs stresses the
**dual reading** of this same structure (per the reviewer): comprehension
categories *"may be interpreted as 'domains of quantification', or as 'models of
dependent type theory', and this dual view allows a modular (or incremental)
approach to the semantics."* That duality — quantification on one side, context
extension on the other — runs through the whole book.

Variants developed in the book: **full** comprehension categories (the
comprehension functor full & faithful = display-map categories), **closed**
comprehension categories (closed under the type formers Σ, Π, Id), and the
**split** versions used to resolve the coherence/strictification problem (chosen
strictly-associative reindexing).

## What the book covers (standard structure)

- **Ch. 1** Introduction — logic and type theory, the fibrational programme.
- **Ch. 0/1** Preliminaries — categories, the simple/codomain fibrations.
- **Fibrations & indexed categories** — cartesian morphisms, cleavages,
  split vs cloven, the Grothendieck construction, change-of-base.
- **Simple type theory & predicate logic fibred over it** — fibred (co)products,
  fibred CCCs, the propositions-as-types reading.
- **Equality & quantification as adjoints to reindexing** — `Σ_f ⊣ f^* ⊣ Π_f`
  (left/right adjoints to substitution = existential/universal quantifiers and
  dependent sum/product), Frobenius & Beck–Chevalley conditions.
- **Comprehension categories & dependent type theory (Ch. 9–10)** — the
  comprehension-category definition above, closed comprehension categories,
  Σ/Π/Id type formers, the interpretation of full dependent type theory; the
  coherence treatment via split structures.
- **Higher-order & polymorphic type theory** — λ2, λω, the calculus of
  constructions as fibrations; PERs, realizability, internal models.

## A possible fibrational reading of the doctrine layer (design hypothesis)

Jacobs is the canonical *textbook* authority for the claim that fibrations give the
semantics of dependent type theory. It supplies (1) the comprehension-category
definition — fibration + functor to the arrow category sending cartesian→pullback —
and (2) the "logic/types over a base type theory of contexts" organising principle.
A fibrational reading of the doctrine layer would take the doctrine as the **base**
type theory of contexts, the diagrams/types over it as the **fibres**, reindexing =
substitution, and the comprehension functor = context extension by a wire/type. This
is not how `docs/SEMANTICS.md` §4 defines a doctrine (there it is the coherent normal
form of a presentation, explicitly not a fibration).

## References to follow up

- `[nlab-categorical-semantics-dtt]`, `[nlab-grothendieck-fibration]` — the
  one-page maps of the same material.
- `[streicher-fibered-categories-benabou]` — Bénabou/Streicher fibration theory
  (the fibration machinery Jacobs Ch. 1 develops).
- `[najmaei-2025-comprehension-type-theory]` (Najmaei–van der Weide–Ahrens–North
  2025) — modern synthesis of a *type theory* from a comprehension category,
  citing this lineage.

## File map

- `review.md` — the fetched McGill review-page content (the only online text)
- `SOURCE.md` — provenance + the book / no-full-text caveat
- `NOTES.md` — this file
