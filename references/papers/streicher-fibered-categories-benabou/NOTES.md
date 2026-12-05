---
type: notes
key: streicher-fibered-categories-benabou
title: "Fibred Categories à la Jean Bénabou"
authors: [Streicher]
year: 2022
venue: "Lecture notes (TU Darmstadt; April 1999 – April 2022; PDF, 106 pp.)"
url: "https://www2.mathematik.tu-darmstadt.de/~streicher/FIBR/FiBo.pdf"
slug: streicher-fibered-categories-benabou
summary: >
  Thomas Streicher's lecture notes on Bénabou's approach to fibred categories —
  the canonical worked treatment of the fibration machinery. Gives: the
  cartesian-arrow definition (Def 2.1, via unique factorisation), the Grothendieck
  fibration definition (Def 2.2, cartesian liftings exist), cartesian/fibred
  functors and Fib(B) (Def 2.3), cleavage → reindexing functors u^* with the
  canonical iso c_{u,v} : v^* u^* ≅ (uv)^* (so reindexing is only pseudofunctorial),
  split fibrations (Def 3.1, strictly functorial reindexing) — incl. the fact that
  not every fibration is splittable — and the Fibered Yoneda Lemma (Thm 3.1)
  relating fibrations to split fibrations / B-indexed categories. The fundamental
  fibration cod : B^→ → B (PB) is the running example: cartesian = pullback square.
consult_for: >
  The standard reading "a Grothendieck fibration is the categorical semantics of
  dependent type theory; reindexing = substitution; comprehension categories model
  context extension". Definitions source for the fibration vocabulary: cartesian
  arrow, cartesian lifting, cleavage, reindexing/base-change u^*, the c_{u,v}
  coherence iso (= the strict-vs-up-to-iso substitution problem), split fibration,
  and the fibrations ⇄ indexed-categories (Grothendieck/Fibered-Yoneda) bridge.
  Lecture notes (PDF) — full text extracted to streicher-fibred-categories.txt.
---

# Fibred Categories à la Jean Bénabou (Streicher) — lecture notes

**Cite as:** Thomas Streicher, *Fibred Categories à la Jean Bénabou*, lecture
notes, TU Darmstadt, April 1999 – April 2022, 106 pp.
`[streicher-fibered-categories-benabou]`.

> **Lecture notes (PDF).** Full text was extracted from the PDF to
> `streicher-fibred-categories.txt` (106 pp., ~160 KB; see `SOURCE.md` for the
> extraction method and caveats). Definitions quoted below are transcribed from
> that extraction.

## TL;DR

Bénabou's thesis (per the notes): replace **pseudofunctors** `H : B^op → Cat`
(presheaves of categories — bureaucratic "canonical isomorphisms" everywhere) by
**fibrations** `P : X → B`, which "hide" that bureaucracy. The motivating example
is **Fam(X) : Set^op → Cat** (categories over Set as fibrations over Set) and the
**fundamental fibration** `P_B = cod = ∂₁ : B^→ → B` letting `B` be "fibred over
itself" — there a cartesian morphism is exactly a **pullback square**.

## Definitions (from the notes, paraphrased)

**Cartesian morphism (Def 2.1).** For a functor `P : X → B`, a morphism `ϕ : Y → X`
over `u := P(ϕ)` is **cartesian** iff every `θ : Z → X` with `P(θ) = u ∘ v` factors
uniquely as `θ = ϕ ∘ ψ` with `P(ψ) = v`. A morphism is **vertical** iff `P` sends it
to an identity; the **fibre** `X_I` (or `P(I)`) is the subcategory of morphisms over `id_I`.

Cartesian arrows are closed under composition; `α` is an iso in `X` iff it is
cartesian over an iso. (Cartesian liftings are unique up to vertical iso.)

**(Grothendieck) fibration (Def 2.2).** `P : X → B` is a fibration (a *category
fibred over B*) iff every `X ∈ P(I)` has a cartesian arrow `ϕ : Y → X` over every
`u : J → I` — a **cartesian lifting** of `X` along `u`.

The fundamental fibration `P_B = ∂₁ = cod : B^→ → B` and the Grothendieck
construction `∫H` are the paradigm fibrations; there "cartesian" = "pullback
square" / "the α component is an iso", matching Def 2.2.

> **Remark (cartesian vs hypercartesian).** What Def 2.1 calls "cartesian" is
> usually called **hypercartesian**; the "liberal" cartesian asks only that every
> `ψ : Z → X` with `P(ψ) = P(ϕ)` factor uniquely through `ϕ` by a vertical arrow,
> with cartesian arrows then *required closed under composition*. Both yield the
> same notion of fibred category. (Bénabou's later "generalised fibrations" make
> the distinction essential.)

**Cartesian / fibred functors and Fib(B) (Def 2.3).** A **cartesian (fibred)
functor** `F : X → Y` over `B` satisfies `Q ∘ F = P` and sends cartesian arrows
to cartesian arrows; with cartesian natural transformations (components vertical)
they form the 2-category **Fib(B)**. For `B` terminal, `Fib(B) ≅ Cat`.

## Cleavage and reindexing (§3)

Choosing (AC for classes) a cartesian lift `Cart(u, X) : u^*X → X` for every
`u : J → I` and `X ∈ P(I)` is a **cleavage**; it induces the **reindexing
functor** `u^* : P(I) → P(J)` (`= base change = substitution`). In general

> `v^* ∘ u^* ≠ (u v)^*` — they are only **canonically isomorphic** via
> `c_{u,v} : v^* u^* ≅ (uv)^*` (the unique vertical iso making the cartesian
> triangle commute).

This `c_{u,v}` *is* the coherence/strictification gap: reindexing is only
**pseudofunctorial**. For the fundamental fibration the obstruction is concrete —
one cannot in general choose pullbacks closed under composition.

## Split fibrations (Def 3.1)

A cleavage `Cart` of `P : X → B` is **split** iff `Cart(id, X) = id_X` and
`Cart(uv, X) = Cart(u, X) ∘ Cart(v, u^*X)`. A **split fibration** has a split
cleavage; a **split cartesian functor** also preserves the chosen liftings.
`Sp(B)` = the category of split fibrations and split cartesian functors over `B`.

Split ⟹ **strictly functorial** reindexing `(uv)^* = v^* u^*` (no `c_{u,v}`).
**Warning (from the notes):** not every fibration is splittable (counterexample:
`P : (ℤ,+) → (ℤ₂,+₂)`, `a ↦ a mod 2` — a splitting would force a nonexistent group
hom `ℤ₂ → ℤ`); and different splittings can induce the same presheaf of categories.

## Fibrations ⇄ indexed categories (Fibered Yoneda, §3)

Split fibrations over `B` ≃ functors `B^op → Cat` (= internal categories in
`B̂ = Set^{B^op}`); `Sp(B)` and `cat(B)` are strongly 2-equivalent. The **Fibered
Yoneda Lemma (Thm 3.1):** the forgetful 2-functor `U : Sp(B) → Fib(B)` has a right
2-adjoint `Sp : Fib(B) → Sp(B)` with `Sp(P)(I) = Fib(B)(I, P)`, whose counit
`E_P : U(Sp(P)) → P` is an **equivalence** in `Fib(B)` for every `P` — so every
fibration is equivalent to a (canonical) **split** one, even though it need not be
*isomorphic* to a splittable one. This is the bridge that lets the
"indexed-category / pseudofunctor of fibres" view and the fibration view be used
interchangeably (cf. `[nlab-grothendieck-fibration]`'s `Fib(B) ≃ [B^op,Cat]`).

## Fibred view of logic & type theory

The notes develop "category theory over a base `B`": internal sums/products as
fibred left/right adjoints to reindexing (§6–7), complete/finite-limit fibrations
(§8), elementary fibrations & representability (§9), definability (§12), change of
base and its adjoints (§13–14), and finite-limit-preserving / geometric morphisms
as fibrations (§15–18). These are the fibrational tools that underlie the
DTT/comprehension reading: `Σ_u ⊣ u^* ⊣ Π_u` (sum/quantifier ⊣ substitution ⊣
product/quantifier), Beck–Chevalley, and definability/comprehension.

## Relation to the e-hyp engine

This is the definitions backbone for the fibrational reading of dependent type
theory: cartesian arrow, cartesian lifting, cleavage, reindexing/base-change `u^*`
(= substitution), the `c_{u,v}` coherence iso (the strict-vs-up-to-iso substitution
problem that DTT models must strictify), split fibrations (the strict fix), and the
fibrations ⇄ indexed-categories bridge — all proved. The e-hyp engine spec does
*not* model doctrines as a fibration (a doctrine is the coherent normal form of a
structural presentation, `docs/SEMANTICS.md` §4); these notes are background, not a
foundation of the current design.

## References to follow up

- Bénabou, *Des Catégories Fibrées* `[Ben2]` (the unpublished course these notes
  reconstruct); Moens's thèse `[Moe]` (last sections).
- `[nlab-grothendieck-fibration]`, `[nlab-categorical-semantics-dtt]` — the maps.
- `[jacobs-1999-categorical-logic-type-theory]` — fibrations for logic/type theory.

## File map

- `streicher-fibred-categories.txt` — full extracted text (106 pp.; NOTES base)
- `SOURCE.md` — provenance + extraction method + fidelity caveats
- `NOTES.md` — this file
