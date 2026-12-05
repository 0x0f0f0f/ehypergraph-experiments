---
type: web
key: nlab-categorical-semantics-dtt
title: "Categorical semantics of dependent type theory"
authors: [nLab authors]
year: 2025
venue: "nLab (wiki page; revision fetched 2026-06-05)"
url: "https://ncatlab.org/nlab/show/categorical+semantics+of+dependent+type+theory"
slug: nlab-categorical-semantics-dtt
summary: >
  The nLab survey of how dependent type theory is interpreted in category
  theory. The dictionary: a category B of *contexts*, a (Grothendieck) fibration
  p : E -> B whose *fibre* over a context Γ is the category of types-in-context
  Γ ⊢ A, and *reindexing* (base change) = *substitution*. Context extension Γ.A is
  modelled by a *comprehension* category — a fibration p plus a functor χ : E -> B^→
  into the arrow category sending cartesian maps to pullbacks (so χ(A) is the
  display projection Γ.A -> Γ and substitution is realised as pullback). Surveys
  the strictification/coherence problem (syntactic substitution is *strictly*
  fix it: split fibrations, display-map categories, categories-with-attributes,
  categories-with-families (CwF), contextual categories / C-systems, natural
  models (Awodey).
consult_for: >
  The standard reference for "a Grothendieck fibration is the categorical semantics
  of dependent type theory; reindexing = substitution; comprehension categories model
  context extension". A fibration reading of doctrines was considered during the
  design; `docs/SEMANTICS.md` §4 does not adopt it (a doctrine is defined as a coherent
  normal form of a presentation, not a fibration). Read this page to fix the
  vocabulary (contexts/fibres/reindexing/display map/CwF) before citing Jacobs or the
  comprehension paper.
---

# Categorical semantics of dependent type theory (nLab)

**Cite as:** nLab, *categorical semantics of dependent type theory*,
https://ncatlab.org/nlab/show/categorical+semantics+of+dependent+type+theory
(rev. fetched 2026-06-05) `[nlab-categorical-semantics-dtt]`.

> **Source caveat:** this is a wiki page, not a peer-reviewed PDF. NOTES are a
> faithful paraphrase of the page text (see `SOURCE.md`); formal statements
> below are reconstructed from the page + standard knowledge of the field, not
> guaranteed glyph-exact. Verify against the cited primary sources (Jacobs 1999;
> Lumsdaine–Warren; Awodey) before formalising.

## TL;DR — the dictionary

| Type theory | Category theory |
|---|---|
| context `Γ` | object of the base category `B` |
| substitution `f : Δ → Γ` | morphism in `B` |
| type-in-context `Γ ⊢ A` | object of the fibre `E_Γ` over `Γ` (equivalently a display map `A → Γ`, an object of `B/Γ`) |
| dependent type family | object of the total category `E` of a fibration `p : E → B` |
| substitution into a type `A[f]` | reindexing / base change `f^*(A)` — a **pullback** along `f` |
| context extension `Γ.A` | comprehension `χ(A)`: the display projection `π_A : Γ.A → Γ` |
| term `Γ ⊢ a : A` | section of the display map `π_A` |

The core slogan the page states: *if a type `A` interprets as an object in a
category `C`, then an `A`-dependent type `(x:A) ⊢ B(x)` interprets as a morphism
`B → A` in `C`* (i.e. an object of the slice `C/A`); and substitution along
`f : C → A` is the **pullback** of `B → A` along `f`.

## The fibration picture

A model is organised by a **Grothendieck fibration** `p : E → B`:

- `B` = category of **contexts and substitutions**.
- the **fibre** `E_Γ = p^{-1}(Γ)` = the category of **types in context `Γ`** (and
  their morphisms). See `[nlab-grothendieck-fibration]` for the fibration def.
- a morphism `f : Δ → Γ` in `B` induces a **reindexing functor**
  `f^* : E_Γ → E_Δ` (base change), via cartesian lifting — this **is**
  substitution. Reindexing is (pseudo)functorial: `(g f)^* ≅ f^* g^*`.

Because reindexing is only pseudofunctorial (composites agree up to canonical
iso), a *plain* fibration models substitution only up to iso — the coherence
problem below.

## Comprehension categories (context extension)

A **comprehension category** is the structure that adds *context extension* on
top of a fibration. It is a commuting triangle of functors

```
        χ
    E ─────→ B^→        (B^→ = the arrow category of B)
     \       /
    p \     / cod
       ↓   ↓
         B
```

subject to:

1. `p : E → B` is a **Grothendieck fibration**;
2. `χ : E → B^→` (the **comprehension functor**) sends **cartesian** morphisms of
   `E` to **pullback** squares in `B` (equivalently `cod ∘ χ = p`).

Reading: an object `A` of `E` over `Γ` (a type-in-context) is sent by `χ` to a
morphism `χ(A) = (π_A : Γ.A → Γ)` of `B` — the **display map / projection from
the extended context** `Γ.A`. Condition (2) makes every substitution in `E`
realise as a **pullback** in `B`:

```
   Δ.A[f] ──→ Γ.A
     │ π        │ π_A
     ↓          ↓
     Δ ───f───→ Γ        (a pullback square)
```

Variants:

- **full comprehension category** — `χ` is full and faithful.
- **split comprehension category** — the underlying fibration is split (strict
  reindexing), used to fix coherence (below).
- **category with attributes (CwA)** — a comprehension category whose `p` is a
  *discrete* fibration: each context carries only a set of types (not a category
  of types). CwAs are equivalent to CwFs.

## The coherence / strictification problem

Syntactic substitution is **strictly associative and unital**: `A[f][g]` and
`A[f∘g]` are the *same* type, on the nose. But in a fibration the reindexing
functors only satisfy `(g f)^* ≅ f^* g^*` up to canonical iso — pullbacks are
associative only **up to isomorphism**. So a raw fibration / comprehension
category does not directly interpret the strict syntax.

The fix ("strictification"): replace the model by an equivalent one with
**strictly** associative substitution, then transport. The structures that
provide strict substitution:

- **split fibrations** — a chosen cleavage closed under composition, so
  `(g f)^* = f^* g^*` strictly (see `[nlab-grothendieck-fibration]`,
  `[streicher-fibered-categories-benabou]` Def 3.1).
- **contextual categories / C-systems** (Cartmell, Voevodsky) — an algebraic
  axiomatisation of the very structure carried by the raw syntax (a length
  function on contexts, strict context extension); the page recommends
  interpreting via this intermediary "algebraic object abstracting the key
  structure carried by the syntax" (cf. Kapulkin–Lumsdaine).
- **local universes** (Lumsdaine–Warren) — a general splitting construction that
  coherently strictifies any comprehension category / type-theoretic fibration
  category.

## Display-map categories

A **display map category** is a category `C` with a class `D` of distinguished
morphisms (the **display maps**) such that all pullbacks of display maps along
arbitrary maps exist and are again display maps. These are exactly the **full
comprehension categories** for which `χ : E → B^→` is the inclusion of the full
subcategory on the display maps. (Up to equivalence they coincide with full
comprehension categories; once strictness/splitting is demanded the variants
separate.) The display maps = the legal "type projections" `Γ.A → Γ`.

## Categories with families (CwF) and natural models

- **CwF** (Dybjer): a functor `Ty : C^op → Set` of types-in-context, plus for
  each `Γ` and `A ∈ Ty(Γ)` a set `Tm(Γ, A)` of terms (assembled into
  `(Ty,Tm) : C^op → Fam`), AND for each `(Γ, A)` a **representing object**: a
  context extension `Γ.A` with projection and a universal generic term, so that
  `C(Δ, Γ.A) ≅ Σ_{f : Δ→Γ} Tm(Δ, f^*A)`. CwAs ≃ CwFs.
- **Natural model** (Awodey 2016): relax CwF — ask only that the map of
  presheaves `tm → ty` (over `C^op`) be a **representable natural
  transformation**. Representability of `(Δ → Γ) ↦ Tm(Δ, f^*A)` *is* context
  extension with a fresh typed variable. Equivalent to CwF.

So the family of equivalent semantic frameworks is:

> fibration (+ comprehension) ⟷ display-map category ⟷ category with attributes
> ⟷ category with families ⟷ contextual category / C-system ⟷ natural model,

all expressing the same `contexts / types-in-context / substitution-as-reindexing
/ context-extension-as-comprehension` data, differing in how strictly they
model substitution.

## Relation to the doctrine layer

A fibration / comprehension-category reading of the doctrine layer was considered
as a design option: the **base** = the doctrine "contexts" (objects/wire-types the
diagrams live over), the **fibres** = the diagrams/types available in a context,
**reindexing** = substituting a context (renaming/whiskering wires), and
**context extension** = a comprehension χ adding a wire/type. `docs/SEMANTICS.md` §4
does not take this route: a doctrine there is the coherent normal form of a
presentation of structural generators and laws. This page remains the canonical
statement of the comprehension-category definition (fibration + χ into `B^→`
sending cartesian → pullback) should the fibration reading be revisited.

## References to follow up (cited on / around the page)

- Bart Jacobs (1999), *Categorical Logic and Type Theory*
  `[jacobs-1999-categorical-logic-type-theory]` — the comprehension-category
  bible (Thm 9.3.4).
- Lumsdaine & Warren, *The local universes model* — the coherence theorem.
- Awodey (2016), *Natural models of homotopy type theory*.
- Kapulkin & Lumsdaine — contextual categories as the syntactic intermediary.
- Cartmell (contextual categories), Voevodsky (C-systems), Dybjer (CwF).
- For the fibration machinery: `[nlab-grothendieck-fibration]`,
  `[streicher-fibered-categories-benabou]`.

## File map

- `page.md` — the fetched page content (paraphrased capture; see SOURCE.md)
- `SOURCE.md` — provenance + fidelity caveats
- `NOTES.md` — this file
