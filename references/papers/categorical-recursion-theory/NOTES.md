---
type: paper
key: hofstra-scott-2020-categorical-recursion
title: "Aspects of Categorical Recursion Theory"
authors: [Hofstra, Scott]
year: 2020
venue: "Lambek memorial volume (survey)"
arxiv: "2001.05778"
doi: ""
url: "https://arxiv.org/abs/2001.05778"
slug: categorical-recursion-theory
summary: >
  A survey of category-theoretic approaches to computability, organised around
  three Lambek questions. Two complementary lines: (a) which numerical functions
  are *representable* in free structured categories with an NNO (cartesian /
  CCC / topos), and (b) the *synthetic* theory of Turing categories — cartesian
  restriction categories with a universal object carrying universal application —
  and their equivalence with partial combinatory algebras (PCAs), realizability
  toposes, and traced/typed variants.
consult_for: >
  Re-read for the modern, self-contained statement of Turing categories, PCAs,
  the recursion/fixed-point theorems, and the Lawvere diagonal argument when
  framing a self-representing eqsat engine as a categorical universal machine; it
  is the survey that situates `turing-categories` and `lawvere-fixed-point-survey`
  in one map and gives the PCA ⇔ Turing-category dictionary with examples.
---

# Aspects of Categorical Recursion Theory

**Cite as** Hofstra, P. & Scott, P. (2020). *Aspects of Categorical Recursion
Theory.* arXiv:2001.05778 [math.CT]. (Lambek memorial volume.)
`[hofstra-scott-2020-categorical-recursion]`

> Fidelity note: definitions below are close paraphrases of the paper's statements
> (from `alphaxiv.md`, cross-checked against the MathML in `paper.html`). Diagram
> art is rendered in prose. See SOURCE.md.

## TL;DR

A survey tying together two views of "computation as category theory", framed by
three questions Jim Lambek cared about:

- **Representability (Sections 3–4):** take the *free* category with an NNO over
  a given doctrine (cartesian-monoidal → primitive recursive; CCC → Gödel
  Dialectica functionals; free topos → provably-total functions of HAH; C-monoids
  / CCC with a reflexive object → untyped lambda calculus + partial recursive
  functions) and ask which numerical functions it *represents*. Different
  doctrines pin down different "natural recursion theories".
- **Synthetic computability (Sections 5–6):** **Turing categories** — cartesian
  restriction categories with a universal object `A` and universal application
  `τ` — axiomatise Kleene's enumeration + S^m_n theorems directly. A Turing
  object *is* a **partial combinatory algebra (PCA)**, and PCAs generate
  **realizability toposes**. This is the home of "a substrate that represents and
  runs its own programs".

The bridge to fixed-point theory: **Lawvere's diagonal argument**
([79]) is cited as the single source from which the first recursion theorem, the
untyped-lambda fixed-point theorem, and Gödel's diagonalization lemma all fall
out — and PCAs concretely contain a fixed-point combinator `y` (Lemma 5.10).

## When to consult this paper

- You want a **modern, self-contained restatement of Turing categories and PCAs**
  (Defs 5.5, 5.8, 5.9; Thms 5.6, 5.14) that is more readable than the 2008
  original (`turing-categories`) and adds the realizability-topos and
  traced/typed-PCA context.
- You are connecting the idea of an eqsat engine as a universal machine to **Lawvere fixed
  points / the recursion theorem**: §1.1 and §4 state exactly which categorical
  diagonal argument yields the recursion theorem, and Lemma 5.10(ii) gives the
  PCA fixed-point combinator `ya = a(ya)`.
- You want the **doctrine map** (Figure 1): which structured-category doctrine
  computes which class of functions. This is directly parallel to the doctrine
  ladder of `docs/SEMANTICS.md` §4 (monoidal / cartesian / closed / traced …).
- You need **examples and morphisms of PCAs**: Kleene's first (`K1`) and second
  (`K2`) models, simulations as the right notion of PCA morphism, numerals as a
  simulation `K1 → A`.

## Key contributions (survey, not new theorems — it organises and restates)

1. A **unified narrative** linking Lambek's proof-theoretic / categorical-logic
   work (cut-elimination, Curry–Howard–Lambek, C-monoids, the free topos) to
   modern synthetic computability (restriction categories, Turing categories,
   PCAs, realizability).
2. A clean modern presentation of the **representability programme** (Figure 1 /
   §4): the table of free-category-with-NNO ↦ definable function class.
3. A self-contained **Turing category / PCA** exposition (§5) with the recognition
   theorem and the PCA ⇔ Turing-category equivalence (Cockett–Hofstra), plus the
   `K1`, `K2` examples and **simulations** as PCA morphisms forming a 2-category.
4. **Realizability** (§6): Kleene realizability, realizability toposes, and the
   PCA-to-topos passage — the bridge from a "machine" to a "world of computable
   sets".
5. A survey of **other directions** (§7): traced categories, **typed PCAs**,
   higher-type computation, higher-order computation in toposes.

## Method (definitions paraphrased from the paper)

### Restriction & cartesian restriction categories (Defs 5.1, 5.3, 5.4)

> **Definition 5.1 (Restriction Category).** A restriction category is a category
> `C` together with an assignment [`f ↦ f̄`] satisfying the four restriction
> axioms. [`f̄` is the *domain of definition* idempotent of `f`.]

> **Definition 5.3 (Local Partial Order).** For `f, g : A → B`, define `f ≤ g`
> iff `g f̄ = f` (the partial order making partial maps comparable).

`1` is a restriction-terminal object and restriction products give the cartesian
restriction structure (Def 5.4) — the partial-map ambient for everything below.

### Turing category (Definition 5.5)

> A **Turing category** is a cartesian restriction category `C` with an object `A`
> (called a **Turing Object**), and a family of "universal application morphisms"
> `{ A × X --τ_{X,Y}--> Y | X, Y ∈ C }` with **weak Currying**: for every
> `Z × X --f--> Y` there exists a **total** map `Z --h--> A` factoring through
> `τ_{X,Y}` : i.e. `f = τ_{X,Y} ∘ (h × 1)`.

`A` acts as a weak exponential `Y^X` for *every* pair `X,Y`. Consequence: **every
object is a retract of `A`**, hence all finite restriction powers `A^n ◁ A`. The
class of Turing categories is **closed under idempotent splitting**
(`K_E(C)`). A Turing category can equally be described by a single **universal
self-application** `τ_{AA}`, written `• : A × A → A`.

### Recognition (Theorem 5.6, Cockett–Hofstra)

> A Turing Category is a cartesian restriction category with an object `A` such
> that **(i)** every object is a retract of `A` and **(ii)** there is a universal
> self-application map `• : A × A → A`.

### Partial Combinatory Logic axioms (Example 5.7(3))

PCL: a partial algebraic theory with constants `s, k`, binary application `•`
(write `xy` for `x•y`, left-associating), plus restricted terms `t|_{t'}`
("`t` restricted to `dom(t')`"). Equations imposed:

> `kxy = x|_y` ,  `sxyz = xz(yz)` ,  and  `sxy ↓`.

The **closed term model of PCL is the initial Turing category**; a total point
`t : 1 → A` is a *provably total closed term*. The global-sections functor is
**not faithful** (e.g. `k|_P` for the paradox combinator `P` is a non-provably-
total closed term).

### Applicative structure / computable maps / PCA (Defs 5.8, 5.9)

An **applicative structure** in cartesian restriction `C` is `A = (A, •)`,
`• : A × A → A`, *no axioms* (not even associativity). Iterate:
`•_{n+1} := A×A×A^n --(•×id)--> A×A^n --•_n--> A`.

> **Definition 5.8 (Computable maps).** A map `A^n --f--> A` is **A-computable**
> when it is "named" by a total point of `A`: there is a total `p : 1 → A` such
> that (identifying `A^n` with `1 × A^n`) `•_n ∘ (p × id) = f`. Intuitively
> `f(x⃗) = p • x⃗`. Moreover `f` is required total on its first `n − 1` arguments.
> `f : A^n → A^m` is A-computable if all components are.

When the `A`-computable maps form a subcategory, `A` is **combinatory complete**;
classically iff every polynomial in variables, elements of `A`, and `•` is
represented by an element of `A` — writing `λ*x.t` for the representing element,
`(λ*x.t)a = t[a/x]`. Equivalently `A` is then a **model of PCL**.

> **Definition 5.9.** A combinatory complete applicative structure `A` is called a
> **partial combinatory algebra (PCA)**. `Comp(A)` is the restriction category of
> finite powers of `A` and `A`-computable maps.

### What lives in any PCA (Lemma 5.10)

> (i) Booleans, pairs, numerals `n̂ = λ*a λ*f. f^n a`; every partial computable
> `f : N → N` is represented: `a_f n̂ = f(n)^`.
> (ii) **Fixed points:** there is `y ∈ A` with **`y a = a(y a)` for all `a ∈ A`**.
> (iii) Recursors: `r ∈ A` with `rab 0̂ = a`, `rab(n+1)^ = b(rab n̂) n̂`.

`K1` (Kleene's first model: `N` + partial recursive application), `K2` (Kleene's
second model: `N^N` with the `f ⋆ g` application capturing *computable operations
on continuous data*; sub-PCA `K2^eff` on computable data), and untyped
lambda-calculus models are the standard PCAs.

### Morphisms of PCAs (Definition 5.12, Longley)

> A **simulation** from `A` to `B` is a function `ϕ : A → B` for which there
> exists `b ∈ B` such that  `x•y ↓ ⟹ b•ϕ(x)•ϕ(y) = ϕ(x•y)`.

Simulations compose and form a 2-category. **Numerals** = a simulation
`K1 → A`; all non-constant such are isomorphic.

## Results

- **Theorem 5.14 (Cockett–Hofstra) — PCA ⇔ Turing category:**
  (i) if `A=(A,•)` is a PCA then `Comp(A)` is a Turing category with Turing
  object `A`; (ii) if `(C, A)` is a Turing category then `(A,•)` is a PCA and
  `C ≅ K_E(Comp(A))` for some class of idempotents `E`. So `Comp(A)` is the
  *minimal* environment; other Turing categories are "non-essential inflations".
- **Recursion theorems are derivable** from the Turing-category axioms (the
  restriction idempotents play the role of r.e. sets; pullback of idempotents =
  m-reducibility). But the bare axioms **admit total models**, so **halting
  undecidability / Rice's theorem do not follow in general** — they need extra
  structure (ranges, non-total models). [Same caveat as the 2008 paper.]
- **Representability table (Figure 1):** cartesian+monoidal w/ NNO → primitive
  recursive; CCC w/ NNO → Gödel Dialectica functionals; free topos w/ NNO →
  provably-total functions of HAH; C-monoids/CCC w/ reflexive object → untyped
  lambda + partial recursive.
- **Lawvere's diagonal argument** ([79]) yields the first recursion theorem, the
  lambda fixed-point theorem, and Gödel diagonalization uniformly (§1.1, §4) —
  the categorical fixed-point spine.
- **Realizability (§6):** PCAs generate realizability toposes; PCAs ↔ toposes
  passage gives a "world of computable predicates" over a machine.

## Assumptions & limitations

- **Survey, not a research paper** — restates others' theorems (Cockett–Hofstra,
  Longley, Lambek–Scott, Lawvere); cite the originals for proofs (Thm 5.6 / 5.14
  → `turing-categories`).
- Partial-map (restriction-category) discipline throughout; non-uniqueness of
  transposes / codes carries over from the 2008 paper.
- As above, **abstractly admits total models** → no free undecidability. Getting
  genuine incompleteness needs the extra structure surveyed elsewhere (cf.
  incompleteness-via-Turing-category, arXiv:2412.14084).
- alphaXiv/HTML diagram art is lossy; the *content* of each commuting square is
  preserved but a few exact arrow labels were reconstructed (flagged in SOURCE).

## Open questions / things to verify

- Map **Figure 1's doctrine→function-class table** onto the doctrine ladder of
  `docs/SEMANTICS.md` §4 — does the cartesian, coarity-1 fragment correspond
  to a known recursion theory (primitive recursive / partial recursive)?
- For a **metered** universal machine: the recursion theorem here is "derivable"
  but the metering (step counts) is not modelled — Turing categories track
  *enumeration*, not *cost/complexity* (see Cockett–Hofstra complexity sequel).
- Is the eqsat term universe a PCA (genuine self-application with non-unique
  codes) or an extensional/lambda-model? Lemma 5.10's `y` combinator is the
  concrete fixed-point operator to look for in any self-representation.
- Confirm Lawvere's exact fixed-point statement against
  `lawvere-fixed-point-survey` and the original `[79]`.

## References to follow up

- Cockett & Hofstra (2008), *Introduction to Turing categories* — the source of
  Defs 5.5/5.8/5.9 and Thms 5.6/5.14. In this library:
  `turing-categories` (`[cockett-hofstra-2008-turing-categories]`).
- Lawvere (1969), *Diagonal arguments and cartesian closed categories* `[79]` —
  the fixed-point/diagonal spine; in library: `lawvere-fixed-point-survey`.
- Lambek & Scott, *Introduction to Higher-Order Categorical Logic* (Part III) —
  the representability programme and C-monoids `[77]`.
- Di Paola & Heller — recursion categories (the precursor to Turing categories).
- Longley — simulations / the 2-category of PCAs `[82]`; Hofstra–van Oosten —
  ordered PCAs and relational simulations as Kleisli morphisms `[50]`.
- van Oosten, *Realizability: An Introduction to its Categorical Side* — for §6.
- Adjacent in library: `monoidal-computer-i` (another "category as computer"
  framing), `semantic-foundations-eqsat`.

## File map

- `arxiv-id.txt` — `2001.05778`.
- `alphaxiv.md` — full-text markdown (working source for these notes).
- `paper.html` — arXiv HTML render (657 MathML nodes; equation cross-check).
- `metadata.atom` — arXiv API metadata (title/authors/date verified).
- `SOURCE.md` — provenance, fetch commands, fidelity statement.
- `NOTES.md` — this note.
