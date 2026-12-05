---
type: paper
key: bonchi-2019-bialgebraic-semantics
title: "Bialgebraic Semantics for String Diagrams"
authors: [Bonchi, Piedeleu, Sobocinski, Zanasi]
year: 2019
venue: "CONCUR 2019"
arxiv: "1906.01519"
url: "https://arxiv.org/abs/1906.01519"
slug: bialgebraic-semantics-string-diagrams
summary: >
  Adapts Turi-Plotkin bialgebraic semantics (abstract GSOS) to string diagrams
  by encoding props and Carboni-Walters props as monads on a category of
  signatures, so a GSOS specification yields compositional operational semantics
  via a prop-morphism denotational map. As a payoff, the two Frobenius structures
  (black/white) correspond exactly to Hoare (CSP) and Milner (CCS) synchronisation.
consult_for: >
  Adding operational/bisimulation semantics to monoidal diagrams by lifting
  SOS rules from generators to all composite diagrams, and connecting
  Frobenius equations to synchronisation.
---

# Bialgebraic Semantics for String Diagrams

**Cite as:** Bonchi et al. (2019), *Bialgebraic Semantics for String Diagrams* · **arXiv:** [1906.01519](https://arxiv.org/abs/1906.01519) · **Source:** see `SOURCE.md`

## TL;DR

Turi-Plotkin bialgebraic semantics (abstract GSOS) is adapted to string diagrams by encoding the two-dimensional algebraic structure of symmetric monoidal categories (props) and Carboni-Walters props as monads on a category of signatures. A GSOS specification gives compositional operational semantics — the denotational map is a prop morphism, so behaviour of composite diagrams is determined by components. As a payoff, the two Frobenius structures (black/white) in the running calculus `Circ_R` correspond exactly to Hoare (CSP) and Milner (CCS) synchronisation mechanisms.

## When to consult this paper

- Adding operational (bisimulation) semantics to monoidal diagrams: this paper shows how to lift SOS rules for generators to all composite diagrams via distributive laws.
- Understanding why props (not Lawvere theories) are the right setting for compositional string-diagram semantics.
- Connecting the Frobenius equations (already present in `theories/`) to synchronisation: Frobenius = broadcast/copy (Hoare) vs. sum/split (Milner).
- Any work on e-hypergraph rewriting that needs to verify compositionality of a bisimulation equivalence.

## Key contributions

1. A monad `S_PROP` on `Sig = Span(Set)(N, N)` whose Eilenberg-Moore algebras are exactly props. Props as algebras for a monad — enabling the standard bialgebraic machinery.
2. A monad `S_CW` for Carboni-Walters props (props with special Frobenius bimonoid structure).
3. A GSOS specification for props built from five component natural transformations (one per prop operation), combined via coproduct, yielding a distributive law `S_PROP * F_beh => F_beh * S_PROP`. The denotational map is then automatically a prop morphism.
4. Two extensions of this GSOS to CW props (black Frobenius vs. white Frobenius), recovering Hoare and Milner synchronisation respectively (Theorem in §5).
5. Proof that classical process calculus syntax (parallel, restriction, permutation) embeds faithfully into CW props, and that the bialgebraic semantics matches the classical SOS rules.

## Setting: the category Sig

String diagrams live in `Sig = Span(Set)(N, N)`: objects are spans `N <-a- Sigma -c-> N` (sets of operations with arity and coarity in N). Equivalently `Sig ≅ Set^{N×N}`. This is the "typed" setting needed because operations in a monoidal category have both input and output arities (unlike cartesian/Lawvere where coarity is always 1).

Operations of props are encoded as a `Sig`-endofunctor:

```
S_SM  :=  (Id ∘ Id) + ι + (Id ⊗ Id) + ε + σ  :  Sig → Sig
```

- `Id ∘ Id` = sequential composition
- `ι` = identity arrow (constant at `{id_1}`)
- `Id ⊗ Id` = monoidal product
- `ε` = monoidal unit
- `σ` = symmetry `σ_{1,1}`

The free monad `S_SM^†` on `S_SM` gives all terms over a signature modulo nothing. Quotienting by the SMC equations (encoded as T-equations `(A_Eq, l, r)`) gives `S_PROP`, whose EM-category is exactly `PROP`.

For CW props, extend with four more generators (the Frobenius bimonoid operations) to get `S_FR`, then quotient by the Frobenius equations to get `S_CW`.

## Behaviour functor and coalgebras

The behaviour functor is:

```
F_beh  :=  Pow_κ(L ∘ Id ∘ L)  :  Sig → Sig
```

where `L` is the label functor `L = (A*)` (words over an alphabet `A`, with `|·| : A* → N` giving length as the sort). An `F_beh`-coalgebra is a transition relation: `Sigma -> Pow(A^n × Sigma(n,m) × A^m)` — each operation has a set of labelled transitions with continuations of the same sort.

## GSOS specifications for prop operations

Five component natural transformations (corresponding to Fig. 2 of the paper — structural SOS rules):

| Rule | Type | Meaning |
|------|------|---------|
| `λ_∘` (seqcomp) | `F(Id) ∘ F(Id) => F((Id ∘ Id)^†)` | `c -a-> c'`, `d -b-> d'` with shared middle label: `c ; d -a-> c' ; d'` |
| `λ_id` | `ι => F(ι^†)` | `id_n -u-> id_n` for any label `u` of length `n` |
| `λ_⊗` (parcomp) | `F(Id) ⊗ F(Id) => F((Id ⊗ Id)^†)` | `c ⊗ d -a₁a₂-> c' ⊗ d'` (concatenate labels) |
| `λ_ε` | `ε => F(ε^†)` | empty unit has empty transition set |
| `λ_σ` | `σ => F(σ^†)` | `σ -kl-> lk σ` (swap labels) |

These match exactly the SOS rules in Fig. 2 of the paper.

The coproduct of these five gives `λ : S_SM * F_beh => F_beh * S_SM^†`. By Prop. 5.3 (Lenisa-Power-Watanabe), this extends to a distributive law `λ^† : S_SM^† * F_beh => F_beh * S_SM^†`. One then checks that `λ^†` preserves the SMC equations to obtain `λ_{SM} : S_PROP * F_beh => F_beh * S_PROP`.

## The main theorem: compositionality

Given any coalgebra `β : Σ → F_beh(S_PROP(Σ))` (transitions for generators, with continuations that may be arbitrary diagrams):

1. The distributive law `λ_SM` lifts `β` to `β^# : S_PROP(Σ) → F_beh(S_PROP(Σ))` — all composite diagrams get transitions.
2. The final `F_beh`-coalgebra `Ω` exists (shown in appendix, requires bounding `Pow` by the cardinality of `R`).
3. The unique coalgebra morphism `⟦·⟧_β : S_PROP(Σ) → Ω` is **a prop morphism**, hence:
   ```
   ⟦ s ; t ⟧ = ⟦s⟧ ; ⟦t⟧    and    ⟦ s ⊗ t ⟧ = ⟦s⟧ ⊗ ⟦t⟧
   ```
   i.e., bisimilarity is a congruence for sequential and parallel composition.

The commuting square lives in `PROP`:
```
    S_PROP(Σ)  --⟦·⟧_β-->  Ω
        |                    |
        | β^#                | (final structure)
        |                    |
    F(S_PROP(Σ)) --F(⟦·⟧)--> F(Ω)
```

## Frobenius = synchronisation (§5)

The main example is `Circ_R` with a semiring `R`. It has black generators `(Δ, !, ∇, o)` and white generators `(Δ_w, !_w, ∇_w, o_w)`. Both form special Frobenius bimonoids when the appropriate equations hold.

**Black Frobenius (Hoare / CSP-style).** Actions are subsets `α : Names → 2`. Parallel synchronises by intersection of alphabets:
```
derivationRule:
  P -α-> P',  Q -β-> Q',  α ∩ Alphabet(Q) = β ∩ Alphabet(P)
  ⟹  P|Q -(α∪β)-> P'|Q'
```
Restriction: `ν a_i(P) -(α \ {a_i})-> ν a_i(P')`.
The black Frobenius distributive law `λ_•` recovers exactly this (Theorem 1: "Hoare is black").

**White Frobenius (Milner / CCS-style).** Actions are integer-valued `α : Names → Z`. Parallel adds actions pointwise:
```
derivationRule:
  P -α-> P',  Q -β-> Q'
  ⟹  P|Q -(α+β)-> P'|Q'
```
Restriction: `ν a_i(P) -α-> ν a_i(P')` only when `α(a_i) = 0`.
The white Frobenius distributive law `λ_∘` recovers exactly this (Theorem 1: "Milner is white").

Both are instances of the same framework; the Frobenius structure determines the synchronisation policy.

## Process calculus encoding into CW props

A process `n ⊢ P` maps to a string diagram `⟦P⟧ ∈ S_CW(Σ)(n, 0)` (coarity 0 = all wires hidden into the diagram):

| Process | Diagram |
|---------|---------|
| `P \| Q` | `comult_n` composed with `P ⊗ Q` (using black copy) |
| `ν a_{n+1}(P)` | `P` composed with `id_n ⊗ counit_1` |
| `f ∈ Var` | generator node `f` |
| `P π` (permutation) | `P` composed with the permutation arrow `π̄` |
| `n+1 ⊢ P` (weakening) | `P` composed with `id_n ⊗ unit_1` |

## Notation in the LaTeX source

`src/main.tex` gives the sorting discipline for `Circ_R` as type judgments (black counit `1 → 0`,
black comult `1 → 2`, register and scalar `1 → 1`, white mult `2 → 1`, white unit `0 → 1`), the
usual typing rules for `;` and `⊗`, and the GSOS component for sequential composition
(`c -a-> c'` and `d -b-> d'` with shared middle word `b` gives `c ; d -a-> c' ; d'`). Macro names
(`\Fbeh`, `\SCOMPSYM`, …) are defined in `src/macro.tex`.

## Limitations & assumptions

- Behaviour functor `F_beh` requires labels and continuation sorts to match the initial sort — no scope extrusion (bigraph-like mobility is out of scope).
- The `Pow` must be bounded by a cardinal (typically `|R|`) for the final coalgebra to exist.
- The step semantics (concurrent actions on multiple wires simultaneously) differs from classical CCS/CSP interleaving — this is intentional and more general.
- Lawvere theories (cartesian setting) are explicitly shown to fail compositionality (Remark 4.8, Appendix C): the interchange law breaks when you quotient by Lawvere equations. CW props are the correct structure.

## Open questions / things to verify

- The CW monad `S_CW` is constructed (§3.3) by adding four Frobenius generators to `S_SM` and quotienting. The paper shows this works when `A` is an abelian group for the white distributive law (Pavlovic 2009 citation). Check whether the Frobenius structure in `theories/frobenius.py` / `theories/interacting_s_hopf.py` matches the black or white pattern.
- The paper does not treat arbitrary (non-special) Frobenius — only special Frobenius bimonoids. Verify this matches the `ssfa` rung (`theories/ssfa.py`), which adds specialness on top of `theories/frobenius.py`.
- No cost-based semantics or extraction is discussed — the paper is purely about operational semantics and bisimulation.

## References to follow up

- Turi & Plotkin 1997 "Towards a Mathematical Operational Semantics" — the original abstract GSOS paper (the foundation this paper lifts to string diagrams).
- Rot PhD thesis (2015) — the source for monad/distributive-law quotient machinery (Propositions 3 and 4 here); also BHKR13.
- Bonchi et al. 2019 "Graphical Conjunctive Queries" (arXiv:1806.05765) — `S_CW(Σ)` has arrows = open hypergraphs; this paper is already in the reference library.
- BonchiHPSZ19 (Petri nets as string diagrams) — the companion paper for `Circ_N` (natural number semiring); shows the Hoare synchronisation side.
- BonchiSZ17 / Bonchi2015 (signal flow graphs) — the companion paper for `Circ_R` (real semiring).
- Pavlovic 2009 "Quantum and classical structures in nondeterministic computation" — required for the white distributive law to preserve Frobenius equations.
- Gadducci & Montanari 2000 (tile systems) — closely related; the SOS rules in Fig. 2 are those of tile systems, but tiles force identity transitions whereas this paper allows empty transition sets.
- SHR (Synchronised Hyperedge Replacement): Degano-Montanari 1987, Lanese-Montanari 2006 — Hoare/Milner naming comes from there.

## File map

- `alphaxiv.md` — readable full text (NOTES.md base)
- `src/main.tex` — LaTeX source, 1444 lines; all equations and proof rules verbatim
- `src/macro.tex` — all `\newcommand` definitions (e.g. `\SPROP`, `\SCW`, `\Fbeh`, `\Circ`, `\SIG`, `\dtrans`)
- `tikz/` — 102 TikZ files: generator nodes (`copy.tikz`, `delete.tikz`, `white.tikz`, `black.tikz`), Frobenius axioms (`ax/`), process encodings (`ex-process.tikz`, `ex-encoding.tikz`, `ex-encoding-black.tikz`), Hopf law (`Hopf.tikz`), spider diagrams
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
