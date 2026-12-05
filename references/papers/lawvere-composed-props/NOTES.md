---
type: paper
key: bonchi-2016-lawvere-composed-props
title: "Lawvere Categories as Composed PROPs"
authors: [Bonchi, Sobocinski, Zanasi]
year: 2016
venue: "CMCS 2016 (Coalgebraic Methods in Computer Science), Springer LNCS 9608, pp. 11-32"
doi: "10.1007/978-3-319-40370-0_3"
url: "https://inria.hal.science/hal-01446031v1/document"
slug: lawvere-composed-props
summary: >
  Shows that the Lawvere theory (cartesian category) L(Sigma,E) freely generated
  by a cartesian algebraic theory is exactly the composite PROP Cm ; T(Sigma,E),
  where Cm is the PROP of commutative comonoids (copy + discard) and T(Sigma,E) is
  the freely generated symmetric monoidal PROP. The composition is Lack's
  composing-PROPs construction (a Beck distributive law lambda: T;Cm -> Cm;T of
  PROPs-as-monads), and the distributive law is finitely presented by just two
  naturality axioms (Lw1)-(Lw2): "copier and discarder are natural over every
  generator". This makes precise the slogan "cartesian terms = linear terms +
  copying and discarding".
consult_for: >
  The categorical justification for the e-hyp engine's reading that the term
  e-graph (Cartesian, coarity-1, Lawvere-shaped) is the coarity-1 Cartesian
  collapse of the monoidal e-hypergraph (PROP): cartesian = a PROP
  composed with copy/discard (commutative-comonoid) structure via a distributive
  law. Read when designing copy/discard structure in a doctrine or
  reasoning about which structural laws separate the term and diagram fragments.
---

# Lawvere Categories as Composed PROPs

**Cite as:** Bonchi, Sobociński & Zanasi (2016), *Lawvere Categories as Composed
PROPs*, CMCS 2016, LNCS 9608. · **HAL:** [hal-01446031](https://inria.hal.science/hal-01446031v1/document)
· doi:10.1007/978-3-319-40370-0_3 · **No arXiv version.** · **Source/fidelity:**
see `SOURCE.md` (PDF-only — equations & diagrams are lossy; read `paper.pdf` for
the string diagrams).

> **Equation-fidelity warning.** There is no arXiv/LaTeX/ar5iv layer for this
> paper, so every axiom and equation below is a best-effort reconstruction from
> lossy PDF text extraction, not a verbatim LaTeX copy. The string diagrams
> (which carry most of the argument) did not survive extraction at all. Verify
> anything essential against `paper.pdf`.
>
> **Author list.** Filippo Bonchi, Paweł Sobociński & Fabio Zanasi (title page and
> HAL record). Not to be confused with Bonchi, Seeber & Sobociński's *Graphical
> Conjunctive Queries* (`papers/graphical-conjunctive-queries/`).

## TL;DR

A PROP is a symmetric monoidal category on the natural numbers (objects = wire
counts), used to present algebraic/diagrammatic theories where variables are
*linear* (cannot be copied or discarded). A Lawvere theory is the cartesian
analogue: coarity-1 operations, possibly *non-linear* equations, composition by
substitution. This paper proves the precise bridge: for a cartesian theory
(Sigma, E) that also happens to be an SMT, the free Lawvere category
**L(Sigma,E) is isomorphic to the composite PROP `Cm ; T(Sigma,E)`**, where `Cm`
is the PROP of commutative comonoids (a *copy* Δ: 1→2 and a *discard* !: 1→0) and
`T(Sigma,E)` is the freely generated PROP. The composition is Lack's
composing-PROPs operation — a Beck **distributive law** `λ: T ; Cm → Cm ; T` of
PROPs-seen-as-monads — and that law is **finitely presented by exactly two
naturality axioms** (Lw1)–(Lw2): copier and discarder are natural with respect to
every generator. So "cartesian = symmetric monoidal + a natural commutative
comonoid", with the copy/discard structure being the *whole* difference.

## When to consult this paper (in e-hyp engine)

This is the categorical statement of the e-hyp engine's unification reading: the
term equality-saturation fragment (Cartesian, coarity-1, Lawvere-theory-shaped;
in the predecessor prototype (not published) a separate term e-graph) is the
**coarity-1 Cartesian collapse** of the single monoidal e-hypergraph / PROP
carrier. Consult when:

- **Designing copy/discard structure in a doctrine.** This paper says
  precisely which extra structure upgrades a symmetric-monoidal PROP to a
  cartesian/Lawvere one: a commutative comonoid `Cm = (Δ, !)` on the generating
  object, glued in by a distributive law. Turning copy/discard "on" *is* the
  collapse `PROP ⟶ Lawvere`. That is the formal content behind "one substrate
  specialises to the term fragment by switching on copy/discard".
- **Reasoning about which structural laws stay silent.** The term e-graph can keep
  copy/discard implicit (variables are freely shared); the e-hypergraph must make
  them explicit Δ/! spiders. The naturality axioms (Lw1)–(Lw2) here are exactly
  the laws the term fragment gets implicitly and the diagram fragment must enforce —
  i.e. the seam between the two.
- **Distributive-law machinery generally.** This is the *same* Beck distributive
  law (monoidal structure distributing over a monad) used elsewhere in the
  references (interacting Hopf, Frobenius, signal-flow). The composing-PROPs
  recipe (Prop. 3.4) — "a unique-up-to-permutation factorisation system yields a
  distributive law" — is a reusable tool for *any* `Cm ; T` style split.
- **Term graphs vs. trees.** A side remark (below) maps directly onto the
  sharing story: `Cm + T` (the sum, gs-monoidal
  category) gives term *graphs* (explicit sharing, no copy-naturality); `Cm ; T`
  (the composite) gives Lawvere terms where copying *is* natural. The difference
  is exactly whether `Δ` is natural.

## Key contributions

1. **Main theorem (Thm 4.5):** for an SMT (Sigma,E) that is also cartesian,
   `L(Sigma,E) ≅ Cm ; T(Sigma,E)`, with the distributive law presented by the two
   naturality axioms (Lw1)–(Lw2).
2. **Finite presentation of the distributive law.** The graph of `λ` (a priori an
   infinite set of directed equations) is generated by just (Lw1)–(Lw2) plus the
   laws of `T + Cm`.
3. **A reusable "composing PROPs" recipe** (Prop. 3.4, from Lack): a
   factorisation that is unique up-to-permutation *is* a distributive law.
4. **Quotient compatibility (Prop. 3.5–3.6, Lemma 4.8):** distributive laws
   descend along monad quotients, so the result extends from `E = ∅` to any
   linear `E`, and non-linear `E` (e.g. abelian groups, probabilistic maps) is
   handled by further quotienting the composite.
5. **Worked dictionary:** commutative monoids → bialgebras (`Cm ; Mn ≅ B`),
   abelian groups → integer matrices / Hopf algebras, Fritz's probabilistic maps.

## Method

### Setup: SMTs / PROPs vs. cartesian theories / Lawvere categories (§2, §4.1)

- A **symmetric monoidal theory (SMT)** is `(Sigma, E)` with generators
  `o: n → m` (arbitrary arity/coarity) and equations between Σ-terms built from
  generators, `id: 1→1`, the symmetry `σ_{1,1}: 2→2`, sequential `;`, parallel
  `⊕`. The freely generated **PROP** `T` has arrows `n→m` = Σ-terms mod the SMC
  laws (Fig. 1) + the congruence generated by `E`. Variables are **linear**:
  Σ-terms cannot copy or discard.
- A **cartesian theory** `(Sigma, E)` (Def. 4.1) has only coarity-1 generators
  `o: n → 1`; cartesian Σ-terms are the usual tree terms (`x_i`, and
  `o(t_1,...,t_n)`); `E` may contain **non-linear** equations. The free **Lawvere
  category** `L(Sigma,E)` has arrows `n → m` = lists `⟨t_1,...,t_m⟩` of cartesian
  terms over `x_1,...,x_n`, quotiented by `E`. Composition is **by substitution**;
  product `×` is addition on objects, list concatenation + variable renaming on
  arrows.
- **Every Lawvere category is a PROP** (Prop. 4.2): `×` is the monoidal product,
  `0` the unit, symmetry `n+m→m+n = ⟨x_{n+1},...,x_{n+m}, x_1,...,x_n⟩`. The
  difference from a generic PROP is that this monoidal product is the *cartesian*
  product.
- **Cartesian ≠ sub-class of monoidal (Remark 4.3).** An SMT is cartesian iff all
  generators have coarity 1 and all equations are coarity-1 — and then there is a
  canonical reading of a Σ-term `n→m` as a list of `m` *linear* cartesian terms:
  `id: ⟨x_1⟩`, `σ: ⟨x_2, x_1⟩`, `o: n→1 ↦ ⟨o(x_1,...,x_n)⟩`. Conversely, a general
  cartesian theory's *non-linear* equations are not expressible by symmetric
  monoidal Σ-terms — you recover copy/discard only by adding the extra generators
  of `Cm`.

### The two building-block PROPs (§2)

- **`Mn`** = free PROP of commutative monoids: multiplication `: 2→1`, unit
  `: 0→1`, with associativity (A1), commutativity (A2), unitality (A3).
  `Mn ≅ F`, the PROP whose arrows `n→m` are *functions* `n→m`.
- **`Cm`** = free PROP of (co)commutative comonoids: comultiplication / **copier**
  `Δ: 1→2`, counit / **discarder** `!: 1→0`, with the dual axioms (A4)–(A6)
  (coassociativity, cocommutativity, counitality). `Cm ≅ Mn^op ≅ F^op`. **This is
  the copy+discard PROP — the whole subject of the paper.**
- For `n>1`, `cpy(n)` and `dsc(n)` are built from `cpy(1)=Δ` and `dsc(1)=!`, so Δ
  and ! are the only *fundamental* copy/discard operations; their equations are
  exactly "Δ, ! form a commutative comonoid on the object 1".
- **`B`** = commutative/cocommutative **bialgebras** = `(Sigma_M ⊎ Sigma_C, E_M ⊎
  E_C ⊎ B)` with the four bialgebra interaction laws (A7)–(A10).

### Composing PROPs = monads + distributive laws (§3, Lack 2004)

The conceptual switch (Lack `[25]`, Street `[36]`): a PROP is a **monad** in a
suitable bicategory (PROPs are monads on the object `P` of
`Bimod(Span(Mon))`; small categories are monads in `Span(Set)`), and *composing*
two PROPs is a **distributive law** between the two monads.

- **Distributive law (Def. 3.2):** a 2-cell `λ: F ; G → G ; F` satisfying the
  four Beck pentagon/unit coherence diagrams (6). It induces a monad structure on
  `G ; F` with multiplication `μ_{G;F}: G;F;G;F --GλF--> G;G;F;F --μ--> G;F;F
  --Gμ_F--> G;F`. Intuitively `λ` is **a recipe for moving arrows of `F` past
  arrows of `G`**.
- **Factorisation property.** Every arrow of `T2 ; T1` factors as
  `(∈T2 →)(∈T1 →)`. The graph of `λ` is a set of directed equations
  `E_λ := ( →T1 →T2 ) ≈ ( →T2 →T1 )`, and the composite PROP is presented by
  `(Sigma_1 ⊎ Sigma_2, E_1 ⊎ E_2 ⊎ E_λ)`. In fortunate cases `E_λ` is finite.
- **Recipe (Prop. 3.4 = Lack Thm 4.6).** If `T1, T2` are sub-PROPs of `S` and
  every arrow of `S` factors as `(∈T1 →)(∈T2 →)` *uniquely up-to permutation*,
  then there is a distributive law `λ: T2 ; T1 → T1 ; T2` with `S ≅ T1 ; T2`,
  defined by sending a composable pair to the factorisation of its composite.
  (Distributive laws of PROPs ↔ factorisation systems unique up-to-permutation;
  cf. Rosebrugh–Wood `[31]` for the strict/categories case.)
- **Quotients (Prop. 3.5–3.6).** Distributive laws descend along a monad quotient
  `θ: F → G` provided `λ` preserves the new equations (square (8) commutes). This
  is what lets the main theorem extend from `E=∅` to all linear `E`.
- **Examples (3.3):** `F ≅ Su ; In` (functions = surjections then injections, via
  epi-mono factorisation; syntactically `Mn ≅ Mu ; Un`, the law presented by the
  unit law (A3)). And `Cm ; Mn ≅ B`: the law `Mn;Cm → Cm;Mn` has type
  `F;F^op → F^op;F`, i.e. maps cospans to spans via **(chosen) pullback in F**;
  the four bialgebra laws (A7)–(A10) come from four pullback squares.

### The main construction: `L(Sigma,E) ≅ Cm ; T(Sigma,E)` (§4)

**Theorem 4.5.** Let `(Sigma,E)` be an SMT that is also cartesian, with free PROP
`T(Sigma,E)`. Then `L(Sigma,E) ≅ Cm ; T(Sigma,E)`, and the distributive law
`λ: T(Sigma,E) ; Cm → Cm ; T(Sigma,E)` is presented by, **for each generator
`o ∈ Sigma`** (reconstructed from p.14 PDF text — diagrams lost; read `paper.pdf`):

```
(Lw1)   o ; !  =  !  ⊕ ... ⊕ !     "discard after o  =  discard all inputs of o"
        i.e.  o : n→1  post-composed with discarder ! : 1→0   equals   the
        n-fold discard  n→0  (apply ! to each input wire).

(Lw2)   o ; Δ  =  ( Δ⊗...⊗Δ ) ; ( o ⊗ o )   "copy after o = copy inputs, then two o's"
        i.e.  o : n→1  post-composed with copier Δ : 1→2   equals   copying each of
        the n inputs (n→2n), then running o on each half  (2n→2).
```

These say exactly that **copier Δ and discarder ! are natural with respect to
every operation `o`** — push a copy/discard through `o` by copying/discarding its
arguments. (This is Fox's theorem in equational dress: an SMC is cartesian iff
every object carries a *natural* commutative-comonoid copy/discard; here it is
imposed generator-by-generator on the object 1.)

**Copy/discard extend to all diagrams (Lemma 4.11).** From (Lw1)–(Lw2), by
induction on diagram structure, one derives for ANY string diagram `d` of
`T(Sigma,E)`:

```
(Lw3)   d ; Δ  =  ( Δ ... Δ ) ; ( d ⊗ d )      copy a whole sub-diagram
(Lw4)   d ; !  =  ! ... !                        discard a whole sub-diagram
```

so the comonoid structure is natural over the *entire* PROP, not just generators.

**Factorisation (Lemma 4.12).** With `E=∅` (justified by the reduction Lemma
4.8), an arrow `f: n→m` of `L_Sigma` is a list `⟨t_1,...,t_m⟩` of cartesian
terms; it factors **uniquely up-to permutation** as
```
   n  --ĉ ∈ Cm-->  z  --d̂ ∈ T_Sigma-->  m
```
where `d̂` is the list of terms with all variables renamed to fresh `x_1..x_z`
(so `d̂` is *linear* — the pure syntactic-tree part, living in `T_Sigma`), and
`ĉ = ovar(t_1,...,t_m): n→z` is the comonoid arrow recording which original
variable sits in each slot — i.e. the *copying/discarding/permuting* of inputs
(the `Cm` part). **`Cm` models variable sharing; `T_Sigma` models the term
trees.** Plugging this factorisation into Prop. 3.4 yields the distributive law
and `L_Sigma ≅ Cm ; T_Sigma`.

**Inclusions (Lemma 4.9).** `Cm ↪ L_Sigma` is the sub-PROP of *lists of
variables* (`Δ ↦ ⟨x_1,x_1⟩`, `! ↦ ⟨⟩`), iso to `F^op`; `T_Sigma ↪ L_Sigma` is
the sub-PROP of *linear terms* (`o ↦ ⟨o(x_1,...,x_n)⟩`).

**Proof of Thm 4.5 (sketch, p.18–20).** Show the two factorisations `d;c` and
`c';d'` are equal modulo `T_Sigma + Cm` and (Lw1)–(Lw2): (1) push all symmetries
to the outside (naturality, Fig. 1), splitting `d;c` into `p ; d̄ ; c̄ ; p'` with
`p,p'` permutations; (2) since each `o` has coarity 1, `d̄ = d̄_1 ⊕...⊕ d̄_z` and
`c̄` is a `⊕`-product of copiers/discarders; distribute each `d̄_i` over its `c̄_i`
using (Lw3) (copy case) or (Lw1) (discard case) to reach the `Cm ; T_Sigma`
shape. Uniqueness-up-to-permutation closes the gap.

### The slogan, made precise

> **"cartesian terms = linear terms + copying and discarding."**

`Cm` (copy Δ + discard !) is the *exact* extra structure that upgrades a
linear symmetric-monoidal PROP `T_Sigma` to the cartesian Lawvere category, and
the upgrade is the composite `Cm ; T_Sigma` glued by a distributive law whose
only content is the naturality of Δ and ! over the generators.

## Results (the worked dictionary, Example 4.6)

- **Commutative monoids:** `L(Sigma_M, E_M) ≅ Cm ; Mn ≅ B`. (Lw1)–(Lw2)
  instantiate to the bialgebra laws (A7)–(A10) — so "the Lawvere category of
  commutative monoids = the PROP of bialgebras." Here the generating cartesian
  theory is *also* an SMT, so the Lawvere category is *exactly* a composite PROP.
- **Abelian groups:** the cartesian theory adds an inverse `(-)^{-1}: 1→1` and the
  **non-linear** law `x × x^{-1} = 1`, which is not expressible monoidally. So
  `L_Gr` is not itself a composite PROP — it is the quotient of `Cm ; T_{Sigma_G}`
  by that non-linear equation. The result is iso to the PROP of **integer
  matrices**, whose models are **Hopf algebras** (inverse = antipode). (Example
  4.6b; cf. Zanasi `[37]`.)
- **Probabilistic maps (Fritz `[21]`):** `L_Prob` decomposes as `Cm ;
  T_{(Sigma_P,E_P)}` (linear part = binary convex combinations `+_λ`) quotiented
  by two non-linear normalisation equations.
- **Models (Remark 4.7):** `LinMod(T(Sigma,E), C) ≃ CartMod(L(Sigma,E), C)` for
  `C` cartesian — models of the Lawvere category in a cartesian category are the
  same as models of the PROP in the same category seen as merely monoidal.

## Assumptions & limitations

- The clean result `L ≅ Cm ; T` (a genuine *composite PROP*) holds **only when the
  cartesian theory is also an SMT**, i.e. all equations are linear. Non-linear `E`
  (groups, probabilistic normalisation) forces a further **quotient** of the
  composite — the theorem still informs the structure but `L` is no longer a bare
  composition. **This matters for the e-hyp engine:** cartesian rewrite rules are often
  non-linear (e.g. `x + (-x) = 0`, `x * 0 = 0`), so they sit at the *quotient*
  layer, on top of the copy/discard collapse — not in the distributive law itself.
- Only **one-sorted** theories; coarity-1 generators only on the cartesian side.
- The categorical machinery (monads in `Bimod(Span(Mon))`, bimodules) is mostly
  black-boxed — the paper leans on Lack `[25]` and Zanasi `[37, §2.4]`. The
  `Cm ; T` perspective is also an instance of the **Kronecker/tensor product** of
  symmetric monoidal theories and of Baez's `RL(C) ≃ C ⊗ Cm` pseudo-adjunction
  `SMCat ⊣ FPCat` (`[2]`) — relevant if one wants the "add a natural comonoid"
  view rather than the distributive-law view.

## Open questions / things to verify

- **Diagram fidelity:** all the key string diagrams ((Lw1)–(Lw4), the
  factorisation pictures, the symmetry-pushing rewrites) were lost in PDF
  extraction. The (Lw1)/(Lw2) transcriptions above are reconstructions — confirm
  against `paper.pdf` pp. 14–15 before relying on the exact form.
- **Coarity-m joins:** would a "⊥ e-box / formal-join e-class for coarity-m" (a
  design idea, not shipped) correspond to dropping copy-naturality (i.e. the sum
  `Cm + T` / gs-monoidal / term-graph regime) rather than the composite
  (`Cm ; T` / Lawvere)? The side remark (§1: "term graphs = `Cm + T`, Lawvere
  terms = `Cm ; T`, difference = naturality of copier") is the cleanest available
  statement of the term-graph-vs-tree axis a single carrier must navigate.

## References to follow up

- **Lack (2004), *Composing PROPs*, TAC 13(9):147–163** `[25]`,
  `[lack-2004-composing-props]` — the composing-PROPs / distributive-law-of-PROPs
  machinery this paper builds on. Companion read.
- **Zanasi (2015), *Interacting Hopf Algebras: the theory of linear systems*,
  PhD thesis** `[37]` — the detailed bicategorical formalisation (`§2.4`) and the
  integer-matrix / `IH` story (`§3.5`).
- **Bonchi, Sobociński & Zanasi (2014), *Interacting bialgebras are Frobenius*,
  FOSSACS** `[6]` and the signal-flow papers `[5,7]` — the PROP-composition
  methodology in action (cf. `ehyp/theories/frobenius.py`).
- **Fox / Eilenberg–Kelly `[18]`, Burroni `[14]`, Corradini–Gadducci `[16]`** —
  "cartesian = SMC + natural copy/discard" (Fox's theorem) and the gs-monoidal /
  term-graph correspondence (`Cm + T`).
- **Street (2002), *The formal theory of monads*** `[36]`; **Rosebrugh–Wood
  (2002), *Distributive laws and factorization*** `[31]` — distributive laws ↔
  factorisation systems.
- **Baez (2006), *Universal algebra and diagrammatic reasoning*** `[2]` — the
  `SMCat ⊣ FPCat` adjunction and `RL(C) ≃ C ⊗ Cm` tensor view.

## File map

- `paper.pdf` — HAL PDF; the authority for the string diagrams (read directly).
- `paper.txt` — lossy text extraction (this NOTES.md's base). PDF page
  markers = paper page + 1.
- `source-id.txt` — the HAL handle `hal-01446031` (no arXiv id exists).
- `SOURCE.md` — provenance + fidelity caveats + the author list.
