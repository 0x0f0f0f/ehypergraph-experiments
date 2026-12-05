---
type: paper
key: chu-north-2026-twisted-type-theory
title: "Directed type theory, with a twist"
authors: [Chu, North]
year: 2026
venue: "arXiv preprint (v1, Feb 2026; LIPIcs-formatted)"
arxiv: "2602.17480"
url: "https://arxiv.org/abs/2602.17480"
slug: twisted-type-theory
summary: >
  A new directed type theory (Twisted Type Theory, TTT) whose closed types are
  categories and whose Hom-type Hom_A(a,b) (with a:A^op, b:A) is the directed,
  non-symmetric "directed equality" hom-set — the directed counterpart of HoTT's
  symmetric Id-type. Its novelty is a "twist" operation turning a type that
  depends contra- and covariantly into one that depends only covariantly (the
  twist of Hom_A is the arrow category A^→), which licenses a HoTT-style
  Hom-elimination rule; the paper closes by giving a syntactic proof of Yoneda's
  lemma, observing Hom-elimination is essentially a generalisation of Yoneda.
consult_for: >
  directed hom-types up to Yoneda; comparing the directed-vs-symmetric (≲ vs =)
  enrichment of `docs/SEMANTICS.md` §2.1 against e-graphs/Ghica and Bonchi DAFOL;
  ideas for eqsat over directed string-diagram categories.
---

# Directed type theory, with a twist

**Cite as:** Fernando Chu & Paige Randall North (2026), *Directed type theory,
with a twist*, arXiv:2602.17480 `[chu-north-2026-twisted-type-theory]` · **Source:**
see `SOURCE.md`.

> **Scope.** This is the paper on "modelling categories with 'directed' hom types up
> to Yoneda"; its title is *"Directed type theory, with a twist"* and the system is
> **Twisted Type Theory (TTT)**. Both authors are at Utrecht University.
> This is type theory / categorical semantics, not a rewriting/e-graph paper —
> there is no string-diagram, DPO, or equality-saturation content. Its value here is
> conceptual: the cleanest statement of what a *directed* (≲, non-invertible)
> equality is and how it differs from a *symmetric* (=) one. See "When to consult".

## TL;DR

HoTT's Id-type makes every type a **∞-groupoid** — equality is symmetric and
invertible. But in much of maths/CS the objects of interest are **categories**, not
groupoids, so one wants a *directed* equality that need not be invertible. TTT is a
directed type theory designed so that (1) a closed type semantically **is** a
category, (2) there is a **Hom-type** `Hom_A(a,b)` playing the role of "directed
equality" with formation/intro/elim/computation rules, and (3) the Hom-intro rule
arises from a factorisation of the diagonal through the **arrow category** `A^→`
(the directed analogue of a path object). The technical engine is a new **twist**
operation on types and its semantics via **dependent 2-sided fibrations
(D2SFibs)**; the payoff is a synthetic, HoTT-style proof of the **Yoneda lemma**.

## When to consult this paper

This is the **type-theoretic reference for the "≲ vs =" distinction** drawn in
`docs/SEMANTICS.md` §2.1 (directed entailment vs symmetric equality; in the shipped
engine the relation is symmetric — directed `≲` is intended, not realised). Re-read when:

- **Comparing directed-vs-symmetric enrichment against e-graphs.** A term
  e-graph quotients by a *symmetric, transitive* congruence (`=`): the e-class is a
  groupoid-like equivalence. The e-hypergraph / Ghica–Tiurin line and Bonchi DAFOL
  instead want a *directed* `≲` (entailment / one-way rewrite, semilattice-`+`
  enriched). TTT gives the crisp semantic slogan for that asymmetry: an **Id-type is
  symmetric ⇒ groupoid** (the `=`/e-class); a **Hom-type is directed ⇒ category**
  (the `≲`/rewrite). The directedness comes *purely from variance*: `Hom_A(a,b)`
  takes `a` in `A^op` and `b` in `A`, so it is contravariant in the source and
  covariant in the target — exactly the source/target asymmetry of a rewrite arrow.
- **Asking "what is a directed hom-type, precisely?"** §2's `Hom-Form` rule + its
  interpretation `⟦Hom_A⟧(γ,x,y) := hom_{A(γ)}(x,y)` is the answer (see Method (a)).
- **Looking for the directed analogue of "path induction" for a rewrite calculus.**
  The **Hom-elimination** rule (the twist's payoff) is the directed counterpart of
  HoTT's `J`; the paper shows it *is* essentially Yoneda. If we ever want a
  "directed J"/induction principle over rewrite cells, this is the model to compare.
- **Sanity-checking "directed univalence" claims.** TTT's Def 41 (`A → B ≡
  Hom_Set(A,B)` for sets) is a different, judgemental flavour of directed univalence
  from Gratzer–Weinberger–Buchholtz `[gratzer-2024-directed-univalence]`;
  cross-read the two.

Not relevant to: the matcher, the numba rebuild, DPO mechanics — there is no
algorithmic content to port.

## Key contributions

1. **Twisted Type Theory (TTT)** — MLTT extended with Σ-, Π-, **Hom-**, **twist**,
   opposite, displayed types, universes and opposite contexts, with a **category
   model** as semantics: closed types ↦ categories, contexts ↦ categories, a type
   `Γ ⊢ A` ↦ an indexed category `⟦A⟧ : ⟦Γ⟧ → Cat`.
2. **The twist operation** `A ↦ Ā`: given a type depending **contra- and
   covariantly** on some variables, its twist depends **only covariantly** on the
   same variables. In particular `twist(Hom_A) = A^→` (the arrow category). This is what
   lets the Hom-intro rule be stated *syntactically analogous to Id-intro*.
3. **Dependent 2-sided fibrations (D2SFibs)** — generalise Street's 2-sided
   fibrations to the dependent setting; the twist is the *unstraightening* half of a
   **straightening–unstraightening** characterisation of D2SFibs.
4. **A new Hom-elimination rule** for the Hom-type, in HoTT style — and the
   observation that this rule "is essentially a generalisation of the Yoneda lemma".
5. **Synthetic Yoneda lemma** (Lemma 50): for closed `A`, the functors
   `Y(F,a) := Nat(Hom_A(a,−), F)` and `Ȳ(F,a) := F a` on `(A → Set) × A` are
   naturally isomorphic — proved syntactically inside TTT, the natural-transformation
   half by a single Hom-elimination.
6. **Satisfies all three desiderata** (types-as-categories; emergent Hom-type
   structure; trivial directed equalities via directed path objects) where prior
   directed type theories (Licata–Harper; North; Riehl–Shulman; Neumann–Altenkirch;
   Gratzer et al.) each miss at least one (their Table 1).

## Method

### (a) What a "directed hom type" is — category vs preorder vs groupoid

A **Hom-type** is the directed-equality type. Formation rule (`Hom-Form`, §2,
Prop 5):

```
   Γ ⊢ A Type
-----------------------------------   Hom-Form
   Γ Ż a : A^op Ż b : A ⊢ Hom_A(a, b) Type
```

The two arguments enter with **opposite variance**: the source `a` lives in `A^op`,
the target `b` in `A`. Its interpretation in the category model is literally the
hom-set of the fibre category:

```
   ⟦Hom_A⟧(γ, x, y) := hom_{A(γ)}(x, y)
```

So `Hom_A(a,b)` is **inhabited by the morphisms a→b** of the category `⟦A⟧`. This is
the precise sense of "directed equality":

- **vs groupoid (HoTT Id-type `=`):** HoTT's `Id_A(a,b)` is *symmetric and
  invertible* (`sym : a=b → b=a`), which is exactly what forces a type to be an
  **∞-groupoid**. `Hom_A(a,b)` has **no symmetry rule**: a morphism `a→b` need not
  invert, so a type is a **category**, not a groupoid. (The paper notes `Hom` is
  *not* `Hom^op` in general; `Hom_A(a,b)^op ≡ Hom_A(a,b)` holds only for **discrete**
  / Set-like types — see below.)
- **vs preorder (`≲`):** a preorder is the *0-truncated, proposition-valued* case —
  at most one morphism `a→b`, i.e. `Hom_A(a,b)` is a proposition. A general category
  is the **proof-relevant** directed equality: `Hom_A(a,b)` can have *many distinct*
  inhabitants (parallel morphisms), and those inhabitants themselves have higher
  Hom-cells (the `n`-cells are the `n`-th iterate of `Hom`). So `Hom_A` is to `≲` as
  a category is to a preorder: same directedness, but proof-relevant.
- **the variance is the directedness:** the asymmetry comes entirely from
  `a : A^op`, `b : A`. This is the cleanest available statement that a directed
  relation = a relation contravariant in its source and covariant in its target —
  exactly the shape of a rewrite/entailment arrow.

**Discrete types collapse to symmetric equality.** For `Γ ⊢ A : Set` (discrete /
0-truncated), the model validates `A^op ≡ A` and `Hom_A(a,b) : Set` with
`Hom_A(a,b)^op ≡ Hom_A(a,b)` — i.e. on sets the directed Hom degenerates to an
ordinary (symmetric, groupoid-like) equality. This is the exact place where `≲`
collapses back to `=`: **directedness is invisible precisely on discrete/groupoid
data and only bites once the type has genuine non-invertible morphisms.**

### (b) The twist, and the role of Yoneda

The **twist** `A ↦ Ā` converts a contra-and-covariant dependency into a purely
covariant one. The headline instance: the type `Γ Ż B:U Ż A^op:U ⊢ (A → B)`
depends contravariantly on `A`; twisting gives `Γ Ż B:U Ż A:U ⊢ (Ā → B)`, and
`twist(Hom_A) = A^→` (the arrow category, with `⟨dom,cod⟩ : A^→ → A × A`). This is
the **directed path object**: just as a path object `A^I` factorises the diagonal
`δ : A → A×A` in a model category and gives Id-intro, the arrow category factorises
`A → A^→ → A×A` and gives **Hom-intro** with the same syntactic shape as Id-intro
(desideratum 3). Semantically the twist is the *unstraightening* half of a
**straightening–unstraightening** theorem for **dependent 2-sided fibrations**
(D2SFibs, generalising Street's 2-sided fibrations).

**Yoneda is the whole point of Hom-elimination.** The new **Hom-elimination** rule
(directed analogue of `J`) is what lets you "induct on a directed equality". The
paper's closing result (Lemma 50, **Yoneda**) is proved by one application of it,
and the authors observe: *Hom-elimination is essentially a generalisation of the
Yoneda lemma* — "the first step in the derivation of Ψ already carries all the
information of the Yoneda lemma; the remaining steps are invertible reorganisation."
The Yoneda statement: for closed `A`, with `Y(F,a) := Nat(Hom_A(a,−), F)` and
`Ȳ(F,a) := F a` on `(A → Set) × A`, `Y ≅ Ȳ` naturally; `Φ` is "evaluate at
`refl_a`", `Ψ` is `λ(x,f). j(f, r, r)` (a Hom-elim). So **"directed hom-types up to
Yoneda"** = the Hom-type quotiented/characterised by exactly this representability,
which is precisely the structure Yoneda governs.

### (c) Equality vs entailment vs rewriting

- **Equality (`=`, symmetric):** the MLTT/HoTT **Id-type**, kept as `refl_a :
  Hom_A(a,a)` (identities are reflexivity), invertible ⇒ groupoid. On `Set`-types
  the Hom-type degenerates to this.
- **Entailment / directed equality (`≲`, the genuinely new thing):** the **Hom-type**
  `Hom_A(a,b)` = morphisms `a→b`, *not* assumed invertible. This is the formal home
  of a one-directional "`a` rewrites/entails `b`" relation, proof-relevant.
- **Rewriting:** there is **no operational rewriting / equality-saturation** in this
  paper — it is a *denotational/syntactic* type theory. The closest analogue is the
  **computation rule** for Hom-types (`Φ∘Ψ = id` follows from it) and Hom-elimination
  reducing on `refl`, i.e. β-style reduction of the directed induction principle, not
  term rewriting modulo a theory.

### (d) Completeness / soundness of the directed calculus

The paper provides **soundness** in the form of a **category model**: TTT's rules are
all *validated* by the construction (each Σ/Π/Hom/twist/opposite/universe rule is
shown to hold in the category model — Props 5, 35, 37–39, 42, Def 40). It does **not**
claim a completeness / canonicity / normalisation theorem; correctness is
"the model validates the rules", and the worked Yoneda proof is offered as evidence
the calculus is *usable*. Limitations the authors flag: the Π-formation rule must be
**restricted** (not all Π-types exist, because closed types must stay categories);
some context-permutation rules for twisted types have only a "quite technical" proof
of correctness (Lemma 60); a richer theory of D2SFibs (a WFS-like structure) is
future work that would "clarify and refine" the Hom-elimination principle.

### (e) Connection to string diagrams / rewriting / e-graphs

**None directly.** No string diagrams, no DPO, no e-graph, no equality saturation.
The relevance is by analogy only: the variance-driven directedness of `Hom_A` is the
type-theoretic mirror of the `≲`/semilattice-`+` enrichment that Ghica/Tiurin
e-hypergraphs and Bonchi DAFOL put on *string-diagram* categories. Use this paper to
articulate why directed rewriting wants `≲` (directed, category) where the term
e-graph has `=` (symmetric, groupoid/equivalence) — not for any importable construction.

## Related directed type theories (their Table 1)

| Line | Works | desiderata (1) types-as-cats / (2) Hom-type / (3) directed path obj |
|------|-------|------|
| 2-dim. context categories | Licata–Harper; Ahrens et al. | Yes / No / No |
| operations via groupoids | North; Neumann–Altenkirch | Yes / Yes / No |
| directed intervals | Riehl–Shulman; Gratzer et al. | No / No / Yes |
| **this paper (TTT)** | Chu–North | **Yes / Yes / Yes** |

A separate line (Laretto et al. (co)end calculus; New–Licata virtual equipments;
Nasu virtual double categories) is *simply typed*, so not directly comparable.

## Assumptions & limitations

- **Restricted Π-types** — the price of "closed types are categories" (Prop 37).
- Universes need a countable hierarchy of inaccessibles; the validated universes are
  really **Coquand universes** (Russell-style used for convenience, Remark 6).
- **1-dimensional only**: built on the *category* (1-truncated) model, not the
  ∞-version; higher-dimensional models are explicit future work.
- Context-permutation rules for twisted types are technically delicate (Lemma 60).
- **No completeness/canonicity/normalisation** result; soundness = "model validates
  the rules".
- Yoneda is stated for **closed `A`** only (needs core-types, dropped here, to relax).

## Open questions / things to verify

- Glyph-exact rule statements (Hom-Form/Intro/Elim/Comp, the twist rules) — transcribe
  from `paper.html` MathML `alttext` / `src/main.tex` before quoting in code/specs.
- The precise **Hom-elimination + computation** rules (the directed `J`) — Appendix A;
  worth a careful read if we ever want a "directed induction" analogue for rewrite cells.
- How TTT's judgemental directed univalence (`A → B ≡ Hom_Set(A,B)`) relates to the
  equivalence-style directed univalence of `[gratzer-2024-directed-univalence]`.

## References to follow up

- North (2019/2023), *Towards a directed homotopy type theory* — `[28]`, the base
  category model TTT extends.
- Riehl & Shulman (2017), *A type theory for synthetic ∞-categories* —
  `[riehl-shulman-2017-synthetic-infinity-cats]` (the directed-interval line).
- Gratzer, Weinberger & Buchholtz (2024), *Directed univalence in simplicial HoTT* —
  `[gratzer-2024-directed-univalence]` (compare directed-univalence flavours).
- Licata & Harper, *2-dimensional directed type theory* — `[22]`.
- Neumann & Altenkirch — `[26]` (groupoid-core Hom-rules).
- Laretto et al., (co)end calculus for profunctors — `[20]`; New & Licata `[27]`;
  Nasu `[25]` (simply-typed directed theories).
- Street, *Fibrations and Yoneda's lemma in a 2-category* — `[32]` (2-sided fibrations).

## File map

- `arxiv-id.txt` — `2602.17480`
- `alphaxiv.md` — full readable text (alphaXiv) — NOTES base
- `paper.html` — arXiv-HTML, exact equations/rules via MathML `alttext`
- `abs.html` — arXiv /abs page (metadata fallback)
- `src/main.tex` (+ `newmacros.sty`, `preamble.sty`, `quiver.sty`, `references.bib`)
  — LaTeX e-print: diagram code (arrow category / fibration squares) + math backstop
- `SOURCE.md` — provenance + fidelity flags
- `NOTES.md` — this file
