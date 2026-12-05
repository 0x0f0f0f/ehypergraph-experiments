---
type: paper
key: lack-2004-composing-props
title: "Composing PROPs"
authors: [Lack]
year: 2004
venue: "Theory and Applications of Categories 13(9):147-163"
doi: ""
url: "http://www.tac.mta.ca/tac/volumes/13/9/13-09.pdf"
slug: lack-2004-composing-props
summary: >
  Introduces distributive laws between PROPs (one-sorted symmetric monoidal
  theories), generalising Beck's distributive laws for monads. A distributive
  law λ: T⊗S → S⊗T composes two PROPs into a single PROP S⊗_P T whose algebras
  are objects carrying both an S- and a T-structure subject to compatibility
  conditions read off from λ; equivalently (Thm 4.6) R = S⊗_P T iff every map of
  R factors as an S-map after a T-map, uniquely up to a permutation. PROPs are
  realised as monads in the bicategory Prof(Mon) of profunctors between monoids
  (PROs as monads in Span(Mon)). The motivating example: the PROP for bialgebras
  is the composite of the PROP for comonoids and the PROP for monoids.
consult_for: >
  The foundational source for "composing PROPs via a distributive law" — the Beck
  distributive law and the factorisation-unique-up-to-permutation recipe (Lack
  Thm 4.6 = Bonchi-Sobocinski-Zanasi 2016 Prop 3.4) on which the "Cartesian
  collapse" reading L(Σ,E) ≅ C_m ; T(Σ,E) rests. Grounds composed-PROP /
  distributive-law claims and the E_λ presentation of composite-PROP equations
  that composite doctrines instantiate.
---

# Composing PROPs

**Cite as:** Lack (2004), *Composing PROPs*, Theory and Applications of Categories 13(9):147–163 · **Source:** TAC PDF (corrected 2021 re-typeset), see `SOURCE.md` · **Key:** `[lack-2004-composing-props]`

> Equation fidelity: lossy. Everything below is transcribed from text extracted
> from the PDF (no LaTeX/MathML source exists). 2D commuting diagrams were
> reconstructed by hand and the subscripts may be noisy. Verify any key
> formula against `paper.pdf`. See `SOURCE.md`.

## TL;DR

A **PROP** ("one-sorted symmetric monoidal theory") encodes structure on a single
object of a symmetric monoidal category: it is a strict symmetric monoidal category
with objects the natural numbers and tensor = addition, so a map `m → n` is an
operation `A⊗m → A⊗n`. Lack lifts **Beck's distributive law for monads** to PROPs:
a distributive law `λ: T⊗S → S⊗T` lets two PROPs be **composed** into a single PROP
`S⊗_P T`. An algebra for the composite is one object carrying both an S-algebra and a
T-algebra structure, subject to compatibility conditions encoded by λ. Dually
(factorisation view, Thm 4.6) a PROP `R` *is* such a composite iff S and T are
sub-PROPs and every map factors as an S-map after a T-map, **uniquely up to a
permutation** (the symmetry can sit on either side). Worked examples build the PROPs
for (co)commutative monoids, bialgebras, and separable algebras as composites.

## When to consult this paper

The project reads the **term e-graph as the "Cartesian collapse" of the monoidal
e-hypergraph** via the composed PROP `L(Σ,E) ≅ C_m ; T(Σ,E)`
(`[bonchi-2016-lawvere-composed-props]`), and that result is built directly on
**this paper's composing-PROPs machinery**. Re-read Lack when:

- Touching any **composed-PROP / distributive-law claim**.
  The "Cartesian collapse" and "copy/discard distributes over the linear PROP" /
  "⊗,; distributes over the semilattice +" statements are *Beck distributive laws of
  PROPs* in Lack's exact sense (§4.4). The factorisation recipe BSZ-2016 call
  "Prop 3.4 (factorisation unique up to permutation)" **is Lack's Theorem 4.6**.
- Justifying that a composite doctrine's **equations are `E_S ⊎ E_T ⊎ E_λ`** — the
  base presentations of each factor plus the distributive-law generators E_λ (the
  oriented `λ: T⊗S → S⊗T` rewrites that move T-structure left past S-structure).
  Composite doctrines (copy/discard, Frobenius spider, (co)commutative monoid) each
  *instantiate* a particular Lack distributive law; E_λ is where their interaction
  equations come from.
- Reasoning about why the **symmetry can stay silent** at the proof level. Lack's
  "unique up to permutation" is precisely why the
  SMC structural laws (symmetry naturality) need not be tracked as proof steps in a
  composite PROP — the permutation ambiguity is the only non-uniqueness.

## Key contributions

1. **Distributive law of PROPs** (Def §4.4): a morphism `T⊗_P S → S⊗_P T` of
   `P,P`-bimodules satisfying Beck's distributive-law equations. Generalises Beck
   (1969) from monads on a category to monads in a bicategory (Street's formal theory
   of monads).
2. **PROPs as monads in a bicategory** (§4.3–4.4): PROs are monads in `Span(Mon)`
   on the object N; **PROPs are monads in `Prof(Mon)` on the object P** — concretely,
   monoids in the monoidal category `P` of `P,P`-bimodules that are *symmetric* (the
   subcategory of `Ñ` closed under the symmetry condition). (This is the
   **corrected** characterisation; the original false "PROP = PRO-morphism `P→T`"
   was fixed after Zanasi flagged it.)
3. **Composite-as-factorisation theorem** (Thm 3.8 for PROs, **Thm 4.6 for PROPs**):
   `R` is the composite iff its maps factor through sub-PROPs S, T uniquely up to the
   action of the permutations P.
4. **Algebra/morphism descriptions of the composite** (Prop 4.7 / 4.8): an
   `S⊗_P T`-algebra = an S-algebra + a T-algebra satisfying one commuting square per
   `(σ,τ)`; an algebra morphism = a map that is simultaneously an S- and a T-morphism.
5. **A library of worked composite PROPs** (§5): F (commutative monoids), F^op
   (cocommutative comonoids), `F⊗_P F^op` (commutative-cocommutative **bialgebras**),
   `F^op⊗_P F` (separable algebras), `D⊗P` (monoids), `D⊗P⊗D^op` (**bialgebras**).

## Method

### PROs and PROPs (§2)

- A **PRO** is a strict monoidal category `T` whose objects are N with `⊗ = +`.
  Equivalently: an internal category in **Mon** (monoids) whose monoid-of-objects is
  N. A map `ξ: m → n` interprets as an operation `A⊗m → A⊗n`. An algebra of `T` in a
  monoidal `V` is a strict monoidal functor `T → V`.
- Key auxiliary PROs: `⟨A,A⟩(m,n) = V(A⊗m, A⊗n)` (so a `T`-algebra on A = a PRO map
  `T → ⟨A,A⟩`); and `{f,f}` defined by the pullback (lossy transcription):
  ```
  {f,f}(m,n) ----> V(B⊗m, B⊗n)
      |                 | V(f⊗m, B⊗n)
      v                 v
  V(A⊗m,A⊗n) -------> V(A⊗m, B⊗n)
              V(A⊗m, f⊗n)
  ```
  with projections `D: {f,f} → ⟨A,A⟩`, `C: {f,f} → ⟨B,B⟩`; a `T`-algebra morphism
  `f: A → B` = a PRO map `F: T → {f,f}` with `DF = P`, `CF = Q`.
- A **PROP** is a PRO equipped with a symmetry — formally a PRO map `J: P → T` from
  the PRO `P` (skeletal symmetric monoidal category of finite sets and **bijections**;
  `P(n,n) = S_n`) whose induced `c: m+n → n+m` are **natural**. `PROP` is a full
  subcategory of the slice `P/PRO`. Write `T_0` for the underlying PRO; every
  T-algebra is a `T_0`-algebra but not conversely (algebra morphisms agree).

### Distributive laws for monoids in a bicategory (§3.1–3.2)

For monoids `T = (T,µ,η)`, `S = (S,µ,η)` in a monoidal category with a distributive
law `λ: T⊗S → S⊗T`, `S⊗T` inherits a monoid structure with multiplication and unit
```
S⊗T⊗S⊗T --SλT--> S⊗S⊗T⊗T --SSµ--> S⊗S⊗T --µT--> S⊗T          (mult)
1 --η--> S --Sη--> S⊗T                                          (unit)
```
**Beck's bijection (Prop 3.2):** monoid maps `S⊗T → R` correspond to pairs of monoid
maps `f: S → R`, `g: T → R` with `m(g⊗f)·λ = m(f⊗g): T⊗S → R` (the square through
`R⊗R --m--> R`). The pair `(f,g)` ↦ `m(f⊗g)`.

### PROs as monads in Span(Mon) (§3.3–3.8)

A monad in `Span` is exactly a category; in `Span(C)` exactly an internal category
in C. Taking `C = Mon`, a PRO = a monad in `Span(Mon)` on N, equivalently a monoid in
`N := Span(Mon)(N,N)`. A **distributive law of PROs** = a distributive law of the
corresponding monoids in `N`. Its content (Thm 3.7): a distributive law
`L: T⊗S → S⊗T` of the underlying categories whose induced operations are
**compatible with the tensor**:
```
(σ⊗σ')L(τ⊗τ') = (σLτ) ⊗ (σ'Lτ')
(σ⊗σ')S(τ⊗τ') = (σSτ) ⊗ (σ'Sτ')
(σ⊗σ')T(τ⊗τ') = (σTτ) ⊗ (σ'Tτ')
```
where, for `σ: m→n` in S and `τ: n→p` in T, `σTτ: m → σLτ` and `σSτ: σLτ → p` are
the factors. **Strict-factorisation view (Thm 3.8):** a PRO `R` is the composite
`S⊗T` iff S, T are tensor-closed subcategories and every map of R has a **unique**
factorisation as a T-map then an S-map.

**Composite algebras (Prop 3.10):** an `S⊗T`-algebra on A = an S-algebra + a
T-algebra such that, for all `σ: m→n` in S, `τ: n→p` in T (with `q = σLτ`):
```
A⊗m --σ--> A⊗n
 |           |
σTτ          τ
 v           v
A⊗q --σSτ--> A⊗p     commutes
```
**Composite morphisms (Prop 3.12):** `f` is an `S⊗T`-morphism iff it is both an
S-morphism and a T-morphism.

### Distributive laws for PROPs (§4 — the corrected core)

The naive attempt (compose underlying PROs `S_0 ⊗ T_0`) produces **two** maps out of
P (one from each factor's symmetry) that should be identified; one wants their
coequaliser in PRO (§4.1). Worse, many real cases (bialgebras) only have a *relaxed*
distributive law of the underlying PROs (§4.2). Lack's fix:

- Work in the monoidal category `P̃` of **left-P, right-P bimodules** in `N`, with
  tensor `⊗_P` = "tensoring over P" via the coequaliser
  ```
  A⊗P⊗B  ==(ρ⊗B, A⊗λ)==>  A⊗B  -->  A⊗_P B
  ```
  Then `Mon(P̃) ≃ P/PRO`. An object `A ∈ P̃` has sets `A(m,n)`, permutation actions,
  and `⊕: A(m1,n1)×A(m2,n2) → A(m1+m2, n1+n2)` with unit `1∈A(0,0)`, equivariant:
  `(π1⊕π2)(a1⊕a2)(σ1⊕σ2) = π1a1σ1 ⊕ π2a2σ2`.
- The full tensor-closed subcategory `P ⊂ P̃` of those A for which acting on `a1⊕a2`
  by the swaps `m1+m2→m2+m1`, `n1+n2→n2+n1` gives `a2⊕a1`. **The monoids in `P` are
  exactly the PROPs.** Equivalently: a PROP is a monad in `Prof(Mon)` on the object
  P whose underlying bimodule lies in `P` (§4.4).
- **Definition (§4.4):** a *distributive law of PROPs* is a distributive law of the
  corresponding monoids of `P` — a morphism `T⊗_P S → S⊗_P T` of `P,P`-bimodules
  satisfying Beck's equations. Since `P` is tensor-closed, `S⊗_P T` is again a PROP.

**Main theorem (Thm 4.6) — factorisation unique up to permutation:**
> Let `R` be a PROP, and `S`, `T` subcategories of `R` containing **all objects and
> all symmetry isomorphisms** and closed under tensoring. Suppose every map `ρ` of R
> factors as `ρ = στ` with `σ ∈ S`, `τ ∈ T`, and that any second such `ρ = σ'τ'`
> differs by a **permutation π**: `τ = τ'π` and `πσ = σ'`. Then `R` is the composite
> of S and T via a distributive law `L: T⊗_P S → S⊗_P T`.

Proof idea: factorise `τσ` in R as `τTσ` (in T) then `τSσ` (in S); the object `τLσ`
is uniquely determined and the pair `(τSσ, τTσ)` is determined *as a morphism of*
`S⊗_P T` — the up-to-P uniqueness is exactly what makes `L` well-defined on `⊗_P`.
The distributive-law equations follow from associativity in R; the induced
`S⊗_P T → R` is full (factorisations exist), faithful (unique mod P), identity on
objects, hence iso.

This "**unique up to a permutation**" is the essential relaxation versus the PRO
case (Thm 3.8's *strict* unique factorisation): the symmetry can be attributed to
either factor, so factorisations are unique only modulo the P-action. Composite
algebras / morphisms carry over verbatim (Prop 4.7 / 4.8, same square as Prop 3.10).

### The composite presentation `E_S ⊎ E_T ⊎ E_λ`

Lack states the composite at the categorical level (a composite PROP), not as a term
rewriting presentation, but the project reading is direct: if `S = T(Σ_S, E_S)` and
`T = T(Σ_T, E_T)` are presented PROPs, the composite `S⊗_P T` is presented by the
**disjoint union of generators and equations**, plus the **distributive-law
equations E_λ** that orient/define `λ: T⊗S → S⊗T` (one equation per generator pair,
turning a T-then-S redex into the canonical S-then-T normal form). The §5 examples
read exactly this way — e.g. for `F⊗_P F^op` (bialgebras) the E_λ equations are the
four span/pullback-induced squares, including
```
A⊗4 --A⊗c⊗A--> A⊗4        (built from the q=1 pullbacks of §5.3)
  ^             | µ⊗µ
  | δ⊗δ         v
A⊗2          A⊗2
  ^ δ          | µ
  ----- A -----   :  δ preserves multiplication
```

### Key worked composites (§5)

- **F** (skeletal finite sets + bijections, ⊗ = disjoint union) = PROP for
  *commutative monoids*; itself `F_m ⊗_P F_e` (injections after surjections), with
  `F_e`-algebras = commutative semigroups, `F_m`-algebras = I-pointed objects.
- **F^op** = PROP for *cocommutative comonoids* = `F^op_e ⊗_P F^op_m`.
- **`F ⊗_P F^op`** (spans in F, mod iso) = PROP for *commutative & cocommutative
  bialgebras*; ≅ category of f.g. free commutative monoids (a span = a matrix
  `m×n → N`).
- **`F^op ⊗_P F`** (cospans in F, via pushout) = PROP for *commutative separable
  algebras* (Carboni's axioms (U),(D)).
- **`D⊗P`** = PROP for monoids (`D` = finite ordinals = PRO for monoids; `D = D_m⊗D_e`
  surj/inj). Example 3.14 builds the PRO distributive law `P⊗D → D⊗P`.
- **`D⊗P⊗D^op`** (= `(D⊗P) ⊗_P (P⊗D^op)`) = PROP for **bialgebras** (not nec.
  commutative): a distributive law between the monoid PROP `D⊗P` and the comonoid
  PROP `P⊗D^op`. The compatibility square (q=1 case) is the bialgebra law
  `δ_n ∘ µ_m = (µ-block) ∘ π ∘ (δ-block)`.

## Results

Purely theoretical (no measurements). The deliverables are: the definition of a
PROP distributive law (§4.4), the characterisation of PROPs as monads in `Prof(Mon)`
(§4.4), the factorisation theorems (3.8, 4.6), the composite algebra/morphism
descriptions (3.10/3.12, 4.7/4.8), and the §5 catalogue identifying bialgebra/
separable-algebra PROPs as composites.

## Assumptions & limitations

- **Strictness.** Works with strict (symmetric) monoidal structure; legitimised by
  the coherence theorem (Mac Lane VII.2). Diagrams written as if strict.
- **Injectivity assumption (§4.5).** The clean factorisation reading needs the maps
  `S → S⊗_P T` and `T → S⊗_P T` to be **injective** so S, T are genuine
  subcategories. In general they need not be (extreme case: `P ⊗_P N_ch ≅ N_ch`
  collapses all permutations). Lack restricts to the injective case "which seems to
  cover the examples of interest." Composite doctrines must satisfy this.
- **Relaxed laws.** Many natural composites only have a *relaxed* distributive law of
  the underlying PROs; the `⊗_P` / profunctor approach is precisely what avoids
  needing the strict PRO-level law (§4.2).
- **Errata.** Use the corrected 2021 version (this PDF). The PROP-as-PRO-morphism
  identification in the original is **false**.
- **One-sorted only.** PROPs bear structure on a *single* object; multi-sorted
  theories (a ring with a module) are out of scope.

## Open questions / things to verify

- **The `E_λ` presentation is the project's reading, not Lack's wording.** Lack gives
  the composite as a PROP; the claim that a *presented* composite has equations
  `E_S ⊎ E_T ⊎ E_λ` is BSZ-2016's specialisation. Confirm the exact E_λ generator set
  for each composite doctrine against BSZ-2016 Prop 3.4 (their statement of Lack
  Thm 4.6) before relying on it.
- **Check the injectivity hypothesis (§4.5)** holds for the `C_m ; T(Σ,E)` collapse —
  i.e. that the copy/discard PROP and the linear PROP inject into the composite.
- All transcribed diagrams/equations are **lossy** (PDF text extraction). Re-derive the bialgebra
  compatibility square (§5.9) and the Beck multiplication (§3.1) from `paper.pdf`
  before quoting them in code/comments.

## References to follow up

- **Beck (1969), "Distributive laws"** — the original monad distributive law.
- **Street (1972), "The formal theory of monads"** + **Lack & Street (2002), "...II"**
  — monads/distributive laws in a bicategory; the formal backbone of §3–4.
- **Rosebrugh & Wood (2002), "Distributive laws and factorization"** — monads in Span,
  strict factorisation systems; Lack adapts their `eλm / eεm / eµm` notation.
- **Pirashvili (2002), "On the PROP corresponding to bialgebras"** — the Q-construction
  the §5 composites are compared against.
- **Carboni (1991), "Matrices, relations, and group representations"** — separable
  algebras, axioms (U),(D) recovered as `F^op ⊗_P F`.
- **Mac Lane (1965), "Categorical algebra"** — origin of PROP/PRO.
- **Zanasi (2015), "Interacting Hopf algebras" (thesis)** — flagged the erratum;
  the direct bridge to the string-diagram / signal-flow setting (related journal
  paper: `[bonchi-2017-interacting-hopf]`).
- **Bonchi, Sobociński, Zanasi (2016)** `[bonchi-2016-lawvere-composed-props]` — uses
  Lack Thm 4.6 (their Prop 3.4) to compose PROPs; the *immediate* upstream of the
  Cartesian-collapse claim.

## File map

- `paper.pdf` — TAC PDF, canonical source (corrected 2021 re-typeset)
- `paper.txt` — text extracted from the PDF (NOTES base; lossy on math/diagrams)
- `source-id.txt` — `TAC-vol13-no9-2004` (no arXiv id)
- `SOURCE.md` — provenance + fidelity caveat
