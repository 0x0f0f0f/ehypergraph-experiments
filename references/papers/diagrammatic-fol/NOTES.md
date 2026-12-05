---
type: paper
key: bonchi-2024-diagrammatic-fol
title: "Diagrammatic Algebra of First Order Logic"
authors: [Bonchi, Di Giorgio, Haydon, Sobocinski]
year: 2024
venue: "arXiv preprint"
arxiv: "2401.07055"
url: "https://arxiv.org/abs/2401.07055"
slug: diagrammatic-fol
summary: >
  Recasts first-order logic as neo-Peircean relations: typed string diagrams with
  two relational compositions (white existential-conjunctive and black
  universal-disjunctive) glued by linear bicategory laws. The combined first-order
  bicategory axioms are complete for FOL, with quantifier- and variable-free
  syntax where proof is substituting equals for equals on diagrams.
consult_for: >
  Designing relational/logical theories beyond plain SMC that need two
  compositions or De Morgan dual connectives, and understanding cartesian vs
  linear vs cocartesian bicategories as algebraic sources of FOL connectives.
---

# Diagrammatic Algebra of First Order Logic

**Cite as:** Bonchi et al. (2024), *Diagrammatic Algebra of First Order Logic* · **arXiv:** [2401.07055](https://arxiv.org/abs/2401.07055) · **Source:** see `SOURCE.md`

## TL;DR

First-order logic is recast as **neo-Peircean relations (NPR)**: typed string diagrams with **two** relational compositions — white `,◦` (existential-conjunctive, cartesian bicategory) and black `,•` (universal-disjunctive, cocartesian bicategory) — glued by **linear bicategory** laws. The combined **first-order bicategory** axioms are **complete for FOL** (Henkin-style proof, allowing empty models). Syntax is quantifier- and variable-free; proof = substituting equals for equals on diagrams.

## When to consult this paper

- Designing **relational / logical theories** in e-hyp engine beyond plain SMC — especially when you need **two compositions** or De Morgan dual connectives, not just `⊗` and sequential composition
- Understanding **cartesian vs linear vs cocartesian bicategories** as algebraic sources of FOL connectives (contrast with the doctrines in `ehyp/theories/`, none of which has a poset-enriched bicategory layer)
- Encoding **FOL-like queries** as string diagrams without binders — relevant if extending DisCoPy or diagram IR toward database / logic semantics
- **Not** the reference for e-graph matching, hypergraph DPO, or convex sub-hypergraph search (`bonchi-string-diagrams-*`, `e-hypergraphs/`) — this paper is **equational proof theory**, not combinatorial rewriting infrastructure
- When empty-domain / propositional corner cases matter for completeness claims

## Key contributions

- **NPRΣ** — calculus of neo-Peircean relations: monoidal signature with arity **and coarity**; 8 primitive relations per object (copier, discard, cocopier, codiscard × white/black)
- **CBΣ / CBΣ** — free cartesian / cocartesian bicategories; complete for Rel◦ / Rel• respectively
- **Linear + first-order bicategories** — `,◦` linearly distributes over `,•`; linear adjoints (Peirce's `(·)⊥`); Frobenius laws in linear form
- **Theorem 3.2** — syntactic inclusion `≲` (axioms of first-order bicategories) coincides with semantic `≦` on all interpretations
- Translations: CR, FOL, predicate functor logic into NPR; connection to **deep inference** (Calculus of Structures)
- **Empty models** permitted → propositional theories as a degenerate case

## Method

### Peirce's binary calculus (CRΣ) — baseline

Two compositions on relations `R ⊆ X×Y`, `S ⊆ Y×Z`:

```
R ◦, S = { (x,z) | ∃y∈Y. (x,y)∈R ∧ (y,z)∈S }
R •, S = { (x,z) | ∀y∈Y. (x,y)∈R ∨ (y,z)∈S }
```

Units: `id◦` = equality, `id•` = difference. CR is **not** FOL-complete and **not** finitely axiomatisable (Tarski). NPR generalises to **typed** relations `Xⁿ × Xᵐ`.

### Two relational algebras (white vs black)

| Fragment | Composition | Models in | FOL fragment |
|----------|-------------|-----------|--------------|
| White (CBΣ) | `,◦`, `⊗` | Rel◦ (inclusion, `◦,`) | ∃∧-fragment |
| Black (CBΣ) | `,•`, `×` | Rel• (inclusion, `•,`) | ∀∨-fragment |

**Rel◦** uses cartesian product on objects; **Rel•** is the same objects but **cocartesian** bicategory (De Morgan dual composition). Diagrams are "photographic negatives" (colour flip).

**Linear distributivity** (Peirce's Note B):

```
R ◦, (S •, T) ≤CR (R ◦, S) •, T
(R •, S) ◦, T ≤CR R •, (S ◦, T)
```

### NPRΣ syntax (typed string diagrams)

Grammar (NPRΣ): white row — `◀◦`, `!◦`, `R◦`, `¡◦`, `▶◦`, `id◦`, `,◦`, `⊗`; black row — dual generators with `,•`, `×`. Typing `n → m` via Table 1 (inductive sugar for `◀ₙ`, `!ₙ`, symmetries, etc.).

**Semantics** I♯ maps generators to set-theoretic relations (8); e.g.

```
I♯(◀₁◦) = ◀ₓ◦ = {(x,(y,z)) | x=y ∧ x=z}
I♯(!◦₁ ◦, ¡◦₁) = X×X = ⊤          (top relation)
I♯(◀₁◦ ◦, ((R◦ ⊗ S◦) ◦, ▶₁◦)) = ρ(R) ∩ ρ(S)
```

Derived connectives: `∪`, `∩`, `⊤`, `⊥`, opposite `†`, complement — **not** primitive.

**Main theorem (3.2):** `c ≲ d` iff `c ≦ d` for all well-typed `c,d : n→m`.

Proof: diagrammatic Henkin completeness; models = morphisms `FOBT → Rel` (first-order bicategory of sets and relations).

### Cartesian bicategories (Fig. 2)

White `(co)monoid` + Frobenius + **lax naturality** (`◀◦-nat`, `!◦-nat`) — unlike Fox's strict cartesian SMC, copying is **order-enriched** (poset-enriched bicategory). Key laws: comonoid `(◀◦, !◦)`, monoid `(▶◦, ¡◦)`, special Frobenius `(S◦)`, `(F◦)`, adjunctions `(ε◀◦)`, `(η◀◦)`.

Archetype: `(Rel◦, ⊆, ◦,, ⊗)`.

### First-order bicategories (§6)

Combine cartesian + cocartesian + linear structure:

1. White and black (co)monoids are **linear adjoints**
2. Linear Frobenius law links them

**Functorial semantics:** theory T → free first order bicategory **FOBT**; models `M : FOBT → C` into any first order bicategory C. Taking `C = Rel` gives FOL models (with empty-domain generalisation).

### Proofs as diagram surgery

Only inference: precongruence closure of axiom instances (10). Example: `∃x.∀y.R(x,y) ≦ ∀y.∃x.R(x,y)` is a **single diagram inequality** provable from `(η¡•)` and linear laws — no quantifier rules.

## Results

- **Expressivity:** NPRΣ ≡ FOL (Remark 1); simpler compositional semantics than Tarskian truth definitions
- **Completeness:** first-order bicategory laws complete for FOL (strictly: Henkin / empty-model aware)
- **Encodings:** CR, FOL formulas, PFL (Appendix B); dictionary §9
- **Deep inference link:** purely equational proofs, no sequent cut rule

## Assumptions & limitations

- **Poset-enriched** bicategories — proofs are **inclusions** `≲`, not only equalities; this is essential for adjunction-based quantifier encodings
- Axiom system in Fig. 9 is **redundant by design** (pedagogical staging across Figs 2–5)
- **PDF text is lossy** — diagram axioms must be read from `paper.pdf`
- No algorithmic rewriting / matching story — contrast Bonchi hypergraph trilogy
- e-hyp engine has **no** Rel◦/Rel• or bicategory layer; this paper informs **theory design**, not the matcher

## Open questions / things to verify

- Can NPR encodings be exposed as an e-hyp engine theory (rules on typed diagrams) without full bicategory infrastructure?
- Relationship to **egglog** / Datalog: Peirce `,◦` / `,•` as two different join semantics on the same hypergraph?
- Empty-model completeness vs standard Gödel — when importing FOL benchmarks, check domain non-emptiness assumptions

## References to follow up

- **Cartesian bicategories** — Carboni, Walters, Freyd, Scedrov (Carboni–Walters 1987; FSA 1990)
- **Linear bicategories** — Cockett, Seely, Blute, Cockett, Seely (1997–2000)
- **Deep inference / CoS** — Brünnler, Tiu (Calculus of Structures)
- **String diagrams for CR** — Bonchi–Sobociński–Zanasi (quantales, different setting)
- **Hypergraph rewriting** — `bonchi-string-diagrams-i/` (Frobenius), `bonchi-string-diagrams-ii/` (SMC) — complementary rewrite technology

## File map

- `paper.pdf` — Figs 1–9, complete axiom sheets, completeness proof
- `paper.txt` — searchable prose (lossy)
- `SOURCE.md` — provenance
- `arxiv-id.txt` — `2401.07055`

## e-hyp engine alignment cheat sheet

Mapping notes written against the predecessor prototype; names below are historical.

```
NPR concept              predecessor prototype
────────────────────────────────────────────
Typed diagram n→m        (not implemented)
White ,◦ / black ,•      single e-graph congruence
Rel◦ models              relational e-matching tuples (Zhang)
Quantifier-free syntax   TermLike + patterns (no FOL)
Proof = diagram rewrite  saturate() + verify_proof()
Bicategory completeness  not in scope (no proof export)
```

Use this paper when **designing logical/monoidal theories** or explaining why **two compositions** need **linear bicategories** — not when implementing e-matching.
