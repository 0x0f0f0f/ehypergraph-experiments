# Functorial String Diagrams for Reverse-Mode Automatic Differentiation

**arXiv:** 2107.13433 · **Authors:** Alvarez-Picallo, Ghica, Sprunger & Zanasi (2021) · **Source:** see SOURCE.md

## TL;DR

Introduces hierarchical string diagrams (with labelled frames for functors) as a syntax for closed monoidal / cartesian closed categories, uses this syntax to formulate the Pearlmutter-Siskind reverse-mode AD algorithm on the simply-typed λ-calculus with explicit substitutions (Λes), and proves its soundness for the first time. Defines hypernets as a sound-and-complete combinatorial representation enabling DPO-based implementation of AD as graph rewriting.

## When to consult this paper

- When understanding the origin and motivation of the hierarchical string diagram calculus and hypernets (precursor to `[ghica-2023-string-diagrams-lambda-calculi]`)
- When verifying the AD algorithm's soundness argument (first proof)
- When relating e-hypergraph rewriting to AD/differentiation use cases
- For the Λes (explicit substitution) calculus notation used by the Ghica group

## Key contributions

- **Functorial frames** in string diagrams: labelled rectangular frames indicating functor application; natural transformations drawn as boxes at frame boundaries; adjunctions (ε/η) as cup/cap shapes
- **Hierarchical extension** for SCMC/CCC: frames for the `(- ⊗ X)` and `(X ⊸ -)` functors capture the closed structure; CCC adds cartesian product frames
- **Soundness of Pearlmutter-Siskind AD:** first formal proof; proceeds via (a) compatibility with β-reduction, (b) first-order base case
- **Hypernets** as sound+complete representation of hierarchical string diagrams: monogamous open hierarchical hypergraphs with well-typed abstraction bubbles

## Method

### Functorial string diagrams

String diagrams are extended with labelled frames. A frame labelled `F` around a diagram `f : A → B` represents the application of functor `F` to the morphism, producing `F(f) : F(A) → F(B)`. Frame properties (Fig 2):
- Uniformity on inputs/outputs: `Fᵢ(f) = F(A)`, `Fₒ(f) = F(B)`
- Respect identity: frame around id = id
- Respect composition: frame distributes over sequential composition

Adjunctions `F ⊣ G` are depicted with counit `ε : FG → 1` as a downward cup and unit `η : 1 → GF` as an upward cup.

### String diagrams for CCC / SCMC

A **monoidal closed category** has for each X the adjunction `(- ⊗ X) ⊣ (X ⊸ -)`. A **CCC** adds the cartesian adjunctions (weakening, contraction, diagonal). Hierarchical frames capture these: nesting a frame creates the "bubble" structure.

### Λes calculus (λ-calculus with explicit substitutions)

Syntax:
```
t ::= x | λx.t | t t | t[x/u]
```
where `t[x/u]` is an explicit substitution (not a term, bound in `x`). Rules include:
- **BR:** `(λx.t) u → t[x/u]`  (β with substitution held explicit)
- **Var:** `x[x/u] → u`
- **Gc:** `t[x/u] → t` if `x ∉ FV(t)` (garbage collect)
- **App:** `(t₁ t₂)[x/u] → t₁[x/u] t₂[x/u]`
- **Lamb:** `(λy.t)[x/u] → λy.(t[x/u])` for `y ≠ x`, `y ∉ FV(u)`
- **Comp:** `t[x/u][y/v] → t[x/u[y/v]][y/v]` (composition)

Hierarchical string diagrams are a sound graphical syntax for Λes: composition and substitution become natural diagrammatic operations.

### AD algorithm (three passes)

The algorithm is a source-to-source transformation on hierarchical string diagrams, structured as three colour-coded sets of rewrite rules:

1. **Preprocessing** (blue boxes): normalize the diagram
2. **Forward pass** (red boxes): compute outputs while recording intermediate values
3. **Reverse pass** (green boxes): propagate gradients backwards using the recorded intermediates

The algorithm is an adaptation of Pearlmutter-Siskind 2008 to the string-diagram setting. Key property: AD is not a first-class operation but a compile-time diagram transformation.

### Soundness proof structure

```
Theorem (Soundness): For all diagrams d, [[AD(d)]] = ∇[[d]]
```
Proof in two steps:
1. **Beta-soundness:** if `d ≡_β d'` then `AD(d) ≡_β AD(d')` (AD commutes with β)
2. **First-order soundness:** for diagrams using only first-order generators (no higher-order), AD produces the correct gradient by direct calculation

The combination covers all diagrams via the hierarchical induction principle.

### Hypernets

Hypernets extend monogamous open hypergraphs with:
- **Parent maps:** `pₙ : N → E ∪ {⊥}` (node parent), `pₑ : E → E ∪ {⊥}` (edge parent) tracking nesting structure
- **Well-typed abstraction bubbles:** each bubble (λ-frame) has a typed interface

Theorem (Sound + Complete): hypernets are in bijection with hierarchical string diagrams modulo the CCC/SCMC equations.

This enables AD to be implemented as DPO rewrite rules on hypernets.

## Results

- First soundness proof for the Pearlmutter-Siskind reverse-mode AD algorithm on higher-order programs
- Hypernets are sound+complete for SCMC / CCC string diagrams
- AD algorithm expressed as ~30 DPO-style rewrite rules on hierarchical string diagrams

## Assumptions & limitations

- AD soundness covers only simply-typed λ-calculus; effects (mutation, nondeterminism) not addressed
- Flat closure conversion and call-by-value evaluation assumed in the AD setting
- Hypernet completeness requires well-typedness + monogamicity + no parallel edges at bubble boundaries

## Open questions / things to verify

- How do hypernets here compare to the hypernets of `[ghica-2023-string-diagrams-lambda-calculi]` (which is the direct sequel)?
- Can the AD rewrite rules be lifted to e-hypergraphs for symbolic differentiation via equality saturation?

## References to follow up

- Pearlmutter & Siskind (2008), *Reverse-mode AD in the IR* — the algorithm being proved sound
- `[ghica-2023-string-diagrams-lambda-calculi]` — direct sequel with full syntactic trinitarianism
- Abadi et al. (1991), λσ explicit substitution calculus — the calculus this paper draws on
- Baydin et al. (2017), survey of AD methods — motivates reverse-mode focus

## File map

- `alphaxiv.md` — readable full text
- `paper.html` — ar5iv HTML (88 math elements, partial rendering)
- `src/arxiv.tex` — LaTeX source (1541 lines), math+diagram authority
- `src/compiled-figures/`, `src/pics/` — pre-rendered figures
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
