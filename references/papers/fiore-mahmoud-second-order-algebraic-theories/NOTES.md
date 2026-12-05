---
type: paper
key: fiore-mahmoud-2010-second-order-algebraic-theories
title: "Second-Order Algebraic Theories"
authors: [Fiore, Mahmoud]
year: 2010
venue: "MFCS 2010 (LNCS 6281, pp. 368–380)"
arxiv: "1308.5409"
url: "https://arxiv.org/abs/1308.5409"
slug: fiore-mahmoud-second-order-algebraic-theories
summary: >
  Extends Lawvere's algebraic theories from first to second order, i.e. to
  languages with variable binding and parameterised metavariables. A second-order
  algebraic theory is a cartesian category T with a strict-cartesian identity-on-objects
  functor M -> T that preserves a distinguished exponentiable object, where M is the
  free strict cartesian category on an exponentiable object. Establishes a categorical
  equivalence SOAT ~ SOEP (theories ~ equational presentations) and a functorial-semantics
  equivalence Mod(T) ~ E(T)-Mod, plus a notion of syntactic translation between presentations.
consult_for: >
  Grounding the "holes scale to every dimension" claim: a box hole = an unknown
  operation = a second-order metavariable with a binding arity (m_1,...,m_k); the
  two-level (variable + metavariable) substitution calculus a box-hole matcher must
  implement; and the rigour of the "one dimension up = first-order theory of a metavariable's
  arity" story (second-order theories ARE Lawvere-style cartesian theories over M).
---

# Second-Order Algebraic Theories

**Cite as:** Fiore & Mahmoud (2010), *Second-Order Algebraic Theories*, MFCS 2010 · **arXiv:** [1308.5409](https://arxiv.org/abs/1308.5409) · **Source:** see `SOURCE.md`

## TL;DR

Lawvere theories are the presentation-independent categorical syntax of (first-order)
equational presentations. This paper does the same one level up: it defines a
**second-order algebraic theory** — a cartesian category `T` with a strict-cartesian
identity-on-objects functor `M -> T` preserving a distinguished exponentiable object —
where `M` is the *free strict cartesian category on an exponentiable object*. The
"second-order" content (variable binding + **parameterised metavariables**) is exactly
captured by that exponentiable object. The paper proves the two correctness theorems:
syntax (`SOAT ≃ SOEP`, theories ≃ equational presentations) and semantics
(`Mod(T) ≃ E(T)-Mod`, functorial models ≃ second-order algebras of Fiore–Hur).

## When to consult this paper

This is the reference for the reading that **"box holes = second-order algebraic
theories"** (the wire/box holes of `docs/SEMANTICS.md` §5) — i.e. that holes scale up a
dimension:

- a **wire hole** = a first-order value metavariable (an unknown *term*);
- a **box hole** = an unknown *operation* = a **second-order metavariable** of a given
  binding arity/coarity;
- a **functorial / n-cell hole** = an unknown *rule*.

Re-read it when (i) defining precisely what a box hole *is* (a metavariable standing
for an operation), (ii) designing a higher-order matching algorithm for box holes
(it has to implement this paper's two-level substitution calculus — open work),
and (iii) justifying that "one dimension up" is rigorous (second-order theories
are themselves cartesian/clone theories over `M`).

## Key contributions

- **Definition 4.1**: second-order algebraic theory as `M -> T` (cartesian,
  identity-on-objects, exponentiable-object-preserving). The first-order Lawvere theory
  is recovered as the underlying theory `L -> T_0` (the identity-on-objects/full-faithful
  factorisation of `L -> M -> T`), with `L = F^op`.
- **Lemma 4.1**: a universal-property characterisation — `M` is the **free strict
  cartesian category on an exponentiable object**. This is the precise sense in which
  the construction is "one dimension up" from Lawvere's `L` (free cartesian on an *object*).
- **Theorem 5.2**: `SOAT ≃ SOEP` — the categories of second-order algebraic theories
  (+ algebraic translations) and of second-order equational presentations (+ syntactic
  translations) are equivalent. Distils a notion of **syntactic translation** between
  presentations (formalising CPS-style encodings/transforms — Example 5.1).
- **Theorem 6.1 / Corollary 6.1**: second-order **functorial semantics** = second-order
  universal algebra: `Mod(M(E)) ≃ E-Mod`, and `Mod(T) ≃ E(T)-Mod`.
- **Theorem 6.2**: every algebraic translation induces an algebraic functor on model
  categories that **has a left adjoint** (free-model construction along a translation).

## Method

### Second-order signatures and binding arities (what a box hole is)

A (unityped second-order) **signature** `Σ = (O, |−|)` is a set of operators `O` with
an arity function `|−| : O -> N*` (finite sequences of naturals). For `o ∈ O`, write
`o : (n_1, ..., n_k)`:

> the operator `o` takes `k` arguments, with the `i`-th argument **binding** `n_i`
> variables.

Example: the λ-calculus signature has `abs : (1)` and `app : (0,0)`.

A **metavariable** `m` carries a natural-number arity, written `m : [m]`, and is
parameterised by `m` terms. Contexts have two zones — metavariables `Θ` and variables
`Γ` — written `m_1:[m_1], ..., m_k:[m_k]  ▷  x_1, ..., x_n`.

> **For the project:** a box hole of arity/coarity is exactly a second-order
> **metavariable** `m : [m]` (resp. an operator `o : (n_1,...,n_k)`): an *unknown
> operation* of declared binding arity. A wire hole is the degenerate first-order case
> `m : [0]` (a metavariable parameterised by zero terms = an unknown value/term). The
> binding arity `(n_1,...,n_k)` is precisely the extra data a box hole carries that a
> wire hole does not.

**Term formation** (`Θ ▷ Γ ⊢ −`), three rules:
- (Variables) for `x ∈ Γ`:  `Θ ▷ Γ ⊢ x`.
- (Metavariables) for `(m:[m]) ∈ Θ` and `Θ ▷ Γ ⊢ t_i` (`1≤i≤m`):  `Θ ▷ Γ ⊢ m[t_1,...,t_m]`.
- (Operators) for `o : (n_1,...,n_k)` and `Θ ▷ Γ, ~x_i ⊢ t_i` (`1≤i≤k`):
  `Θ ▷ Γ ⊢ o((~x_1)t_1, ..., (~x_k)t_k)`, where `~x_i = x_{i,1},...,x_{i,n_i}` are
  **bound** in `t_i`. Terms are taken up to α-equivalence.

### The two-level substitution calculus (what a box-hole matcher must implement)

The second-order syntax needs **two** substitution operations (Aczel/Fiore):

1. **Variable substitution** (capture-avoiding, simultaneous), `t[t_i/x_i]_{1≤i≤n}`:
   - `x_j[t_i/x_i] = t_j`
   - `(m[...,s,...])[t_i/x_i] = m[..., s[t_i/x_i], ...]` (goes *under* the metavariable)
   - `(o(...,(y_1,...,y_k)s,...))[t_i/x_i] = o(...,(z_1,...,z_k) s[t_i/x_i, z_j/y_j],...)`
     with fresh `z_j ∉ dom(Γ)` (capture avoidance).

2. **Metasubstitution** of *abstracted terms* for metavariables,
   `t{m_i := (~x_i)t_i}_{1≤i≤k}`. Maps `m_1:[m_1],...,m_k:[m_k] ▷ Γ ⊢ t` and
   `Θ ▷ Γ,~x_i ⊢ t_i` to `Θ ▷ Γ ⊢ t{m_i := (~x_i)t_i}`:
   - `x{...} = x`
   - `(m_ℓ[s_1,...,s_m]){m_i:=(~x_i)t_i} = t_ℓ[s'_j / x_{i,j}]_{1≤j≤m}` where
     `s'_j = s_j{m_i:=(~x_i)t_i}` — i.e. **instantiate the metavariable's body, then
     variable-substitute its actual parameters**; metasubstitution *depends on* variable
     substitution. (This nesting is the higher-order-matching difficulty.)
   - `(o(...,(~x)s,...)){...} = o(...,(~x) s{...},...)`.

> **For the project (open work):** matching a box hole against a subdiagram is the
> *inverse* of metasubstitution — given a target `t` and a metavariable `m:[m]`, find
> `(~x)u` with `t = ...{m := (~x)u}...`. That is **second/higher-order matching**, with
> the parameter-substitution `s'_j = s_j{...}` nesting making it strictly harder than
> first-order (wire-hole) matching. The paper *defines* the calculus matching must
> implement but does *not* give a matching/unification algorithm — confirming this is our
> open work, not solved here.

### Second-order Equational Logic (Figure 1)

An **equational presentation** `(Σ, E)` is a signature plus axioms, each a pair of
terms in context `Θ ▷ Γ ⊢ s ≡ t`. The logic is the axiom rule + equivalence
(refl/sym/trans) + ONE structural rule, **(Extended metasubstitution)**: from
`m_1:[m_1],...,m_k:[m_k] ▷ Γ ⊢ s ≡ t` and `Θ ▷ Δ,~x_i ⊢ s_i ≡ t_i` derive
`Θ ▷ Γ,Δ ⊢ s{m_i:=(~x_i)s_i} ≡ t{m_i:=(~x_i)t_i}` — i.e. metasubstitution is a
congruence. It is a **conservative extension** of first-order equational logic (Fiore–Hur).

### The category M and the exponentiable object (the "free cartesian on an exponentiable object")

`M` has objects `N*` (finite sequences of naturals) and morphisms
`(m_1,...,m_k) -> (n_1,...,n_ℓ)` given by tuples `⟨ m_1:[m_1],...,m_k:[m_k] ▷ x_1,...,x_{n_i} ⊢ t_i ⟩_{i∈‖ℓ‖}`
of terms **over the empty signature** (only variables + metavariables). Identity uses
`m_i[x_1,...,x_{m_i}]`; composition is by **metasubstitution**. `M` is strict cartesian
(terminal = empty sequence, products = concatenation). The object `(0)` is
**exponentiable**, with (transcribed from `src/FioreMFCS2010.tex`):

```
The exponential object  ⟨0⟩ ⇒ ⟨m_1,...,m_k⟩  is  ⟨m_1+1,...,m_k+1⟩,
with evaluation map  ⟨m_1+1,...,m_k+1, 0⟩ → ⟨m_1,...,m_k⟩  given by
  ⟨ m_1:[m_1+1],...,m_k:[m_k+1], m_{k+1}:[0]  ▷  x_1,...,x_{m_i}
        ⊢  m_i[ x_1,...,x_{m_i}, m_{k+1}[] ] ⟩_{i∈‖k‖}
```

> "`(0) ⇒ ‑` adds one to every binding arity" is the categorical shadow of "abstract a
> variable" — this is what makes binding first-class. **Lemma 4.1**: `(M, (0))` is
> *initial* among cartesian categories equipped with an exponentiable object (w.r.t.
> exponentiable-object-preserving cartesian functors); loosely, `M` is the **free strict
> cartesian category on an exponentiable object**. Compare first-order: `L = F^op` is the
> free strict cartesian category on an *object*. Hence "second order = first order + an
> exponentiable object" is made precise.

### Definition 4.1

> A **second-order algebraic theory** consists of a cartesian category `T` and a strict
> cartesian identity-on-objects functor `M -> T` that preserves the exponentiable
> object `(0)`.

The basic example is the **theory of equality** = `M` with the identity functor. The
classifying category `M(E)` of a presentation `E` has the same objects `N*` and
morphisms = tuples of `≡_E`-equivalence classes of terms (Lemma 4.2: `M -> M(E)` is a
second-order algebraic theory, "the theory of `E`"). `E(T)` (internal language) turns
each `T`-morphism `f:(m_1,...,m_k) -> (n)` into an operator `o_f` of arity
`(m_1,...,m_k, 0,...,0)` (`n` zeros) plus equations making `M(E(T)) ≅ T`.

### Clones and functorial semantics (the "presentation-independent" / Lawvere line)

For an exponentiable `C` in a cartesian category, the family `⟨C⟩ = {C^n ⇒ C}_{n∈N}`
carries a canonical **clone** structure (projections `ι^{(n)}_i : 1 -> ⟨C⟩_n` and a
composition/substitution `ς_{m,n} : ⟨C⟩_m × (⟨C⟩_n)^m -> ⟨C⟩_n`), the *clone of
operations on `C`*, and extends to a functor `F -> C`. A second-order algebra (a
`Σ`-monoid in `Set^F`, Fiore–Plotkin–Turi) is an `F_Σ`-algebra
`F_Σ X = ∐_{o:(n_1,...,n_k)} ∏_{1≤i≤k} X^{y n_i} -> X` equipped with a compatible
substitution-monoid structure `y1 -ν-> A <-ς- A•A` (tensor `X•Y = ∫^{k∈F} X(k)×Y^k`).
Functorial models `Mod(T)` are cartesian functors `T -> Set`; the equivalences
(Thm 6.1 / Cor 6.1) identify these with second-order algebras via the clone of the
exponentiable object `(0)`.

> **For the project — does this support "box hole = second-order metavariable" cleanly?**
> Largely yes, with one caveat. The paper makes "a box hole is an
> unknown operation/metavariable of a binding arity" exact (signatures, term-formation,
> Def 4.1), and makes the "one dimension up" story rigorous and presentation-independent
> (M = free cartesian on an *exponentiable object*; Lawvere/clone functorial semantics
> carries over — Thm 6.1). So the slogan "box holes = second-order algebraic theories"
> is well-grounded at the level of *what the objects are*. Caveats: (a) the
> framework is **cartesian** (variables can be copied/discarded) — our e-hypergraph
> doctrines include symmetric-monoidal/non-cartesian settings, so the literal transfer
> needs the linear/monoidal analogue (this paper is the cartesian reference point, not
> the SMC one). (b) The paper gives the substitution calculus but **no matching
> algorithm**, so "box holes participate in e-matching" remains our open engineering
> problem — second-order matching is the missing piece, defined-but-not-solved here.

## Results

Purely theoretical (no benchmarks). The deliverables are Lemma 4.1 (universal property
of `M`), Theorem 4.1 (`T ≅ M(E(T))`), Theorem 5.1 (`E ≅ E(M(E))`), Theorem 5.2
(`SOAT ≃ SOEP`), Theorem 6.1 / Corollary 6.1 (`Mod ≃ algebraic models`), Theorem 6.2
(algebraic functors have left adjoints).

## Assumptions & limitations

- **Cartesian setting throughout** — `M`/`T` are cartesian categories; variables may be
  duplicated and discarded. Not the linear/SMC story directly.
- **Unityped exposition** here; the multi-typed (multi-sorted) framework is in Fiore–Hur
  (the companion "Second-order equational logic", CSL 2010) and Fiore (LICS'08).
- This is an **extended abstract** (MFCS 2010): proofs are sketched/omitted; full detail
  is in the journal version "Functorial Semantics of Second-Order Algebraic Theories"
  ([arXiv:1401.4697](https://arxiv.org/abs/1401.4697)) and Mahmoud's thesis.
- Relies on Fiore–Hur for the model theory (second-order algebras = `Σ`-monoids) and the
  soundness/completeness of second-order equational logic.

## Open questions / things to verify

- **Second-order matching/unification** (open work for the project) is *not* in this
  paper — it defines the substitution calculus that matching must invert, nothing more.
  We need a matching algorithm for box holes (likely a restricted, decidable fragment of
  higher-order pattern matching à la Miller, on these binding-arity terms).
- The **non-cartesian / monoidal** analogue: does the `M`-as-free-cartesian-on-an-
  exponentiable-object story have an SMC counterpart matching our e-hypergraph doctrines?
  Check the companion journal paper and the higher-order-algebraic-theories literature
  (Arkor & McDermott) before claiming the slogan in non-cartesian settings.
- Confirm the mapping from our "coarity" to the paper's operator coarity: here operators
  have coarity 1 (target `(n)`); `T`-morphisms can have target `(n_1,...,n_ℓ)`. Our
  coarity-m e-boxes should correspond to ℓ>1 targets.

## References to follow up

- Fiore & Hur (2010), *Second-order equational logic* (CSL 2010) — the model theory and
  the conservative-extension result this paper recalls. [ref 10]
- Fiore (2008), *Second-order and dependently-sorted abstract syntax* (LICS'08) — the
  substitution-monoid / pointed-strength machinery. [ref 8]
- Fiore, Plotkin & Turi (1999), *Abstract syntax and variable binding* (LICS'99) — `Set^F`,
  the substitution monoidal structure, `Σ`-monoids. [ref 11]
- Lawvere (1963/2004), *Functorial Semantics of Algebraic Theories* — the first-order
  template being lifted. [ref 18]
- Fiore & Mahmoud, *Functorial Semantics of Second-Order Algebraic Theories*
  ([arXiv:1401.4697](https://arxiv.org/abs/1401.4697)) — the full journal version.
- (Follow-up, not cited) Arkor & McDermott, *Higher-order algebraic theories* — the
  n-th-order generalisation, relevant to "functorial/n-cell holes = unknown rules".

## File map

- `alphaxiv.md` — readable full text (NOTES.md base; math is mangled — do not trust for equations)
- `paper.html` — ar5iv HTML render (exact equations via MathML alttext)
- `src/FioreMFCS2010.tex` — LaTeX source (authoritative math + diagram code; single self-contained file)
- `metadata.atom` — arXiv API metadata
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
