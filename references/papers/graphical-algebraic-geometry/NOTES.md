---
type: paper
key: gao-2026-graphical-algebraic-geometry
title: "Graphical Algebraic Geometry: From Ideals and Varieties to Quantum Calculi"
authors: [Gao, Shaikh, Kissinger]
year: 2026
venue: "arXiv preprint"
arxiv: "2605.13993"
url: "https://arxiv.org/abs/2605.13993"
slug: graphical-algebraic-geometry
summary: >
  Introduces Graphical Algebraic Geometry (GAG), diagrammatic languages extending
  graphical linear algebra to nonlinear commutative algebra via structured (co)spans
  of commutative algebras and affine varieties. Closed finite-field GAG diagrams are
  exactly #CSP instances, and finite-field GAG is the classical backbone of qudit ZH.
consult_for: >
  Extending doctrine inference toward nonlinear polynomial constraints / ideals /
  varieties / finite-field CSPs, or connecting DisCoPy quantum diagram rewriting to
  ZH and #CSP semantics.
---

# Graphical Algebraic Geometry: From Ideals and Varieties to Quantum Calculi

**Cite as:** Gao et al. (2026), *Graphical Algebraic Geometry* · **arXiv:** [2605.13993](https://arxiv.org/abs/2605.13993) · **Source:** see `SOURCE.md`

## TL;DR

Gao, Shaikh, and Kissinger introduce Graphical Algebraic Geometry (GAG), a family
of diagrammatic languages extending graphical linear algebra from linear/affine
structure to nonlinear commutative algebra. The core construction first presents
structured cospans of finitely generated commutative algebras (GCA), then quotients
by reduced/q-reduced rules via the Nullstellensatz to present structured spans of
affine varieties or finite-field rational loci (GAG). Closed finite-field GAG
diagrams are exactly counting CSP instances, and finite-field GAG is the nonlinear
classical backbone of Galois-qudit ZH.

## When to consult this paper

- When extending doctrine inference beyond cartesian/CBoR/ZX toward nonlinear
  polynomial constraints, ideals, varieties, or finite-field CSPs.
- When adding a `Span(FinSet)` / `Mat_N` / provenance-counting execution semantics
  alongside the current `Rel` / CBoR query-containment story.
- When designing benchmark theories where structural absorption matters: commutative
  algebra laws, ideal basis redundancy, radical/q-radical reduction, and Toffoli/ZH.
- When connecting DisCoPy-style quantum diagram rewriting to algebraic geometry,
  ZH, #SAT/#CSP, or quantum algebraic-geometric codes.

## Key contributions

- Defines the polynomial fragment as the Lawvere theory of commutative algebras
  over a field `k`, with generators for copy/delete, addition/zero, multiplication/one,
  and scalar multiplication.
- Defines Graphical Commutative Algebra (GCA), `LangCsp`, as an amalgamation of
  that Lawvere theory with its opposite, plus distributive/compact/Frobenius-like
  interaction rules, and proves it presents structured cospans of finitely generated
  commutative algebras.
- Defines GAG over algebraically closed fields by adding a reduction rule
  corresponding to quotienting by nilpotents, and proves completeness for structured
  spans of affine varieties using Hilbert's Nullstellensatz.
- Defines finite-field GAG by adding a `q`-reduction rule, and proves completeness
  for structured spans of `F_q`-rational loci using the finite-field Nullstellensatz.
- Gives a matrix semantics for finite-field GAG as a full subcategory of `Mat_N`;
  entries count fibers of spans.
- Shows closed finite-field GAG diagrams encode #CSP, making arbitrary GAG
  rewritability #P-hard.
- Shows Galois-qudit ZH is obtained from finite-field GAG by adding one Fourier
  basis state and one scalar; ZH amplitudes can be computed with exactly `q`
  queries to a scalar finite-field GAG oracle.

## Method

### 1. Polynomial fragment

The base fragment is the Lawvere theory of commutative algebras over `k`. Its
Kleisli presentation uses polynomial tuples, with the usual contravariance between
polynomial maps and algebra morphisms:

```tex
S_k(n) = k[x_1, \dots, x_n]
```

For `f in (k[x_1, ..., x_n])^m`, the algebra morphism `f^# : S_k(m) -> S_k(n)`
substitutes each output variable by the corresponding polynomial:

```tex
f^\#(g(y_1, \dots, y_m)) = g(f_1(x), \dots, f_m(x))
```

The paper's Proposition 3.2 states that the displayed commutative-algebra
generators and rewrite rules present

```tex
\mathbb L_{CAlg_k} \simeq \mathsf{Poly}_k^{op}.
```

### 2. Algebraic-geometry background

Affine varieties are zero sets of ideals:

```tex
V(I) \coloneq \{\mathbf a \in \bar{k}^n \mid \forall f \in I, f(\mathbf a) = 0\}
```

The vanishing ideal of a set is:

```tex
I_k(S) \coloneq \{f \in k[x_1, \dots, x_n] \mid \forall \mathbf a \in S, f(\mathbf a) = 0\}
```

Hilbert's Nullstellensatz supplies the algebra-to-geometry quotient:

```tex
I_k(V(J)) = \sqrt{J}
```

For finite fields, the finite-field Nullstellensatz replaces radical reduction
with `q`-reduction:

```tex
I_{\mathbb F_q}(V^{(\mathbb F_q)}(J)) = J + \Gamma_q^n
```

where:

```tex
\Gamma_q^n \coloneq (x_1^q - x_1, \dots, x_n^q - x_n).
```

This gives categorical anti-equivalences:

```tex
k[-]: \mathsf{Aff}_k^{op} \simeq \mathsf{CAlg}^{fg,red}_k
```

and:

```tex
\mathbb F_q[-]: {\mathsf{Aff}_{q}^{q}}^{op} \simeq \mathsf{CAlg}^{fg,qred}_q.
```

### 3. Structured (co)span semantics

GCA semantics live in structured cospans of finitely generated commutative algebras:

```tex
k[x_1, \dots, x_n] \xrightarrow{f} A \xleftarrow{g} k[y_1, \dots, y_m]
```

Composition is pushout. For algebras
`A = k[x]/I_A`, `B = k[y]/I_B`, `C = k[z]/I_C`, the pushout is:

```tex
A \otimes_C B =
\frac{k[x_1, \dots, x_n, y_1, \dots, y_m]}
{I_A + I_B + \sum_{i = 1}^r(\phi(z_i) - \psi(z_i))}
```

GAG semantics live in structured spans of varieties:

```tex
k^n \xleftarrow{\varphi} V \xrightarrow{\psi} k^m
```

with composition by pullback.

The key bridge is functoriality of structured (co)spans plus the Nullstellensatz:

```tex
\mathsf{FrCsp} \xrightarrow{(-)_{red}}
\, _F\mathsf{Csp}(\mathsf{CAlg}^{fg,red}_k) \simeq \mathsf{FrSp}_k
```

and:

```tex
\mathsf{FrCsp}_q \xrightarrow{(-)_{qred}}
\, _{F_q}\mathsf{Csp}(\mathsf{CAlg}^{fg,qred}_q) \simeq \mathsf{FrSp}_q.
```

### 4. GCA presentation

The GCA language is:

```tex
\mathsf{LangCsp} = \mathbb L_{CAlg_k} +_E \mathbb L_{CAlg_k}^{op}
```

with intended semantics:

```tex
\sem: \mathsf{LangCsp} \to \mathsf{FrCsp}.
```

The paper proves:

```tex
\sem: \mathsf{LangCsp} \to \mathsf{FrCsp}
```

is an isomorphism of PROPs, so `LangCsp` is sound, universal, and complete for
structured cospans of commutative algebras.

The main normal form is a cospan form determined by an ideal `I` and two polynomial
tuples `f, g`. The ideal gadget denotes:

```tex
S_k(n) \twoheadrightarrow S_k(n)/I \twoheadleftarrow S_k(n)
```

This is directly relevant to an e-hypergraph backend: the ideal basis is a
structural/semantic quotient, not just another ordinary rewrite.

### 5. GAG presentations

For algebraically closed fields, `LangSp_k` adds one reducedness rule to `LangCsp`.
The derived consequence is:

```tex
S_k(n)/I \leadsto S_k(n)/\sqrt{I}
```

diagrammatically, every quotient gadget can be rewritten to its radical quotient.
Using Hilbert's Nullstellensatz, the semantics:

```tex
\sem_k: \mathsf{LangSp}_k \to \mathsf{FrSp}_k
```

is an isomorphism of PROPs.

For finite fields, `LangSp_q` adds `q`-reduction. The derived consequence is:

```tex
\Gamma_q(A) = (f^q - f : f \in A)
```

and quotienting by this makes the finite-field coordinate algebra `q`-reduced.
The semantics:

```tex
\sem_q: \mathsf{LangSp}_q \to \mathsf{FrSp}_q
```

is also an isomorphism of PROPs.

### 6. Matrix and CSP semantics

For finite-field spans:

```tex
\mathbb F_q^n \xleftarrow{\varphi} V \xrightarrow{\psi} \mathbb F_q^m
```

the matrix semantics is:

```tex
M_q(\xleftarrow{\varphi} \xrightarrow{\psi})_{\mathbf x \mathbf y}
= |\varphi^{-1}(\mathbf x) \cap \psi^{-1}(\mathbf y)|.
```

This is the `Span(FinSet) ~= Mat_N` story in polynomial clothing. For a CSP
instance with constraints `g_1, ..., g_m` and ideal `I = (g_1, ..., g_m)`, the
ideal gadget denotes:

```tex
\mathbb F_q^n \hookleftarrow V(I)^{\mathbb F_q} \hookrightarrow \mathbb F_q^n
```

and the closed scalar diagram evaluates to:

```tex
|V(I)^{(\mathbb F_q)}|.
```

Therefore closed finite-field GAG diagrams compute #CSP, and arbitrary GAG
rewritability is #P-hard.

### 7. ZH connection

Finite-field GAG embeds the nonlinear classical backbone of Galois-qudit ZH. The
extension `GagOne` adds:

- one Fourier-basis state;
- one scalar `q^{-1/2}`.

The ZH generators are interpreted inside this extension, and the semantics commutes:

```tex
\sem_{Z1} \circ \iota_{ZH} = \sem_{ZH}.
```

The amplitude theorem says:

```tex
\text{A scalar ZH diagram over } \mathbb F_q
\text{ can be computed with exactly } q
\text{ queries to a scalar } \mathsf{LangSp}_q \text{ oracle.}
```

## Fit With Doctrine Inference

This paper adds a missing branch to the doctrine catalogue: nonlinear
algebraic constraints. It is not just "CBoR plus multiplication." It has three
distinct layers that should be represented separately.

First, the forward polynomial fragment is cartesian/Lawvere:

```tex
\mathbb L_{CAlg_k} \simeq \mathsf{Poly}_k^{op}.
```

This belongs next to the cartesian / coarity-1 rung of the ladder (`docs/SEMANTICS.md` §4),
but its signature has commutative algebra operations (`+`, `0`, `*`, `1`, scalar
maps) rather than arbitrary uninterpreted function symbols. Doctrine inference
should see it as a cartesian doctrine with a supplied commutative `k`-algebra
structure.

Second, GCA is structured-cospan algebra:

```tex
\mathsf{LangCsp} \cong \mathsf{FrCsp}.
```

This is close to the project's Cicala/structured-cospan line. Composition is
pushout of commutative algebras, concretely tensoring over shared variables and
adding interface-identification equations. For the engine, this suggests an
"ideal quotient" substrate: composition accumulates equations into an ideal,
then normalization is Grobner/radical/q-radical aware.

Third, GAG is structured-span geometry:

```tex
\mathsf{LangSp}_k \cong \mathsf{FrSp}_k,
\qquad
\mathsf{LangSp}_q \cong \mathsf{FrSp}_q.
```

This is not plain `Rel`: spans retain witness multiplicity. Over finite fields,
the matrix semantics lands in `Mat_N`, not `Rel`, because entries count fibers.
Among the doctrines considered here this suggests an orthogonal "span/provenance" axis:

```tex
Rel / CBoR     : existence semantics, idempotent boolean join
Span(FinSet)  : witness-counting semantics, natural-number semiring join
Mat_N         : compiled scalar semantics for finite-field GAG
```

That is relevant to the conjunctive-query matcher (`docs/SEMANTICS.md` §11).
Existing relational e-matching answers "does a match exist?" GAG/#CSP needs
"how many witnesses/fibers?" This points to semiring-annotated query plans or
provenance semirings, not just set-valued joins.

The red/qred rules are also a clean example of doctrine absorption:

- `red` absorbs nilpotents by moving from commutative algebras to reduced algebras.
- `qred` absorbs finite-field equations `x^q = x`.
- The Nullstellensatz is the soundness certificate for the absorption.

That gives doctrine inference a useful pattern: a certified semantic reflection
or left adjoint can justify quotienting structural rules out of the residual
rewrite system, just as Fox/Fong-Spivak justify absorbing cartesian structure.

## Concrete Project Uses

- Study a `GCA/GAG` doctrine: Lawvere `CAlg_k`, structured
  cospans of `CAlg_fg,k`, structured spans of varieties/rational loci, and finite
  matrix semantics `Mat_N`.
- Use finite-field GAG as a stress test for doctrine absorption: after absorbing
  commutative-algebra structure and `qred`, the residual should be polynomial
  constraints rather than structural algebra bureaucracy.
- Add #CSP/#SAT scalar diagrams as benchmarks for the e-hypergraph matcher. They
  exercise joins with witness counting, ideal constraints, and closed scalar
  extraction.
- Treat ZH as a downstream validation: if finite-field GAG can be represented
  and evaluated, qudit ZH amplitudes become a small extension rather than a
  separate quantum-only backend.
- Explore `Mat_N`/semiring provenance as a sibling to CBoR containment. This may
  generalize the conjunctive-query join from boolean relations to weighted/counting
  relations.

## Assumptions & Limitations

- The main completeness theorems are for algebraically closed fields and finite
  fields. The authors explicitly leave real-closed fields and inequalities to a
  future Positivstellensatz-based theory.
- The finite-field semantics collapses `Aff_q^q` to finite sets/functions, so it
  is powerful but computationally hard: closed diagrams encode #CSP.
- The paper proves ZH expressivity via an extension of GAG, but notes that no
  complete rewrite system is known for the full qudit ZH calculus.
- Practical normalization of ideal/radical/q-radical gadgets likely needs computer
  algebra techniques (Grobner bases, radical membership, finite-field reduction),
  not just generic e-graph saturation.

## Open Questions / Things To Verify

- Can the doctrine classifier detect "commutative `k`-algebra object" as a supplied
  prop and distinguish ordinary cartesian structure from the richer algebraic
  operations?
- Can `red` and `qred` be represented as certified absorption steps backed by a
  recorded Nullstellensatz/finite-field certificate?
- Does the matcher need semiring/provenance annotations to support
  `Mat_N` semantics, or can witness counts be recovered as aggregation over matches?
- What is the smallest useful finite-field GAG benchmark: #SAT over `F_2`, small
  polynomial #CSP, or a toy qudit ZH amplitude?
- How should ideal normalization interact with e-class extraction: cost by AST size,
  Grobner basis size, number of constraints, or estimated fiber count?

## References To Follow Up

- Bonchi et al., Graphical Linear Algebra / interacting Hopf algebras.
- Baez and Courser, structured cospans.
- Comfort, ZX& calculus and qubit multirelations.
- Gao, Galois-qudit ZH calculus.
- Literature on provenance semirings for database queries, for the `Mat_N`/counting
  interpretation.
- Positivstellensatz-based diagrammatic languages, if real-closed fields become a
  target.

## File Map

- `LICS.tex` - LaTeX entry point.
- `sections/*.tex` - paper body and appendices.
- `figures/*.tikz` - diagram sources for the rules and constructions.
- `paper.html` - arXiv/ar5iv abstract fallback only, not primary paper body.
- `SOURCE.md` - provenance and fidelity notes.
- `arxiv-id.txt` - arXiv ID for re-fetching.
