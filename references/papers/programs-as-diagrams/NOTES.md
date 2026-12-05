---
type: paper
key: pavlovic-2022-programs-as-diagrams
title: "Programs as Diagrams: From Categorical Computability to Computable Categories"
authors: [Pavlovic]
year: 2023
venue: "Springer monograph (Theoretical CS and General Issues), 2023; arXiv 2208.03817"
arxiv: "2208.03817"
url: "https://arxiv.org/abs/2208.03817"
slug: programs-as-diagrams
summary: >
  The book-length successor to Monoidal Computer I. A monoidal computer is a
  symmetric monoidal category with data services plus a distinguished program type
  P and a universal "program evaluator" {} : P × A → B (a universal parametrized
  family of functions). From this single diagram the book derives the whole of
  basic computability — the Fundamental Theorem of Computation (Kleene's recursion
  theorem), quines, viruses, Υ-combinators, the undecidability results — and then
  promotes computability from extra *structure* to a *property*: a program-closed
  category is a monoidal computer whose P is well-ordered, in which any two
  programming languages are provably isomorphic.
consult_for: >
  The definitive diagrammatic axiomatization of a self-representing universal
  evaluator. Re-read when designing a reflexive, proof-producing eqsat engine: it
  shows (i) the program evaluator as an X-natural surjection run : C•(X,P) ↠
  C(X×A,B) — i.e. "running rules is a natural transformation"; (ii) the
  self-application diagonal [x]x and the Kleene fixpoint Γ = [G]G that yields
  quines, recursion, and Υ-combinators; (iii) program-closed categories, where
  being-a-computer is a property of the category (well-ordered P) rather than added
  data, and all languages/representations are canonically isomorphic.
---

# Programs as Diagrams: From Categorical Computability to Computable Categories

**Cite as:** Dusko Pavlovic (2023), *Programs as Diagrams: From Categorical
Computability to Computable Categories*, Springer monograph, arXiv:2208.03817
`[pavlovic-2022-programs-as-diagrams]`.

## TL;DR

A pedagogical, fully diagrammatic rebuild and extension of *Monoidal Computer I*.
The single primitive is the **program evaluator** `{} : P × A → B` — a *universal
parametrized family of functions* (every parametrized `g : X×A → B` factors as
`g(x,a) = {Gx} a` through a **cartesian** program map `G : X • P`). Everything in
basic computability falls out by string-diagram rewriting: the **Fundamental
Theorem of Computation** (= Kleene's Second Recursion Theorem) via the
self-application box `[x]x`; quines, viruses, and Υ-combinators as Kleene
fixpoints; halting/Rice undecidability. The closing move (Ch 8): **computability
is a property, not structure** — a *program-closed category* is a monoidal
computer whose program type `P` is well-ordered, and then any two programming
languages in it are isomorphic (a categorical Myhill isomorphism theorem).

## When to consult this paper

- You want the **most polished "evaluator as a diagram"** axiom and its
  equivalent **natural-surjection form** `run^{AB}_X : C(X×A,B) ↠ C•(X,P)` —
  "running programs / rules is a natural surjection." Directly relevant to
  modelling an e-graph's rule-application as a natural operation.
- You need the **Kleene fixpoint Γ = [G]G** construction and its corollaries
  (quine = fixpoint of a projection; virus; Υ-combinators = programmable
  fixpoint-makers). This is the template for a self-representing/self-rewriting
  system.
- You are deciding whether "self-representation" should be **extra structure or a
  property** of your category — Ch 8's program-closed categories answer this and
  give the **Isomorphism Theorem** (all representations canonically isomorphic),
  which is the right backdrop for "the canonical form is representation-independent."
- You want a gentle, picture-first re-derivation of *Monoidal Computer I*
  (read that paper's NOTES first for the terse version).

## Key contributions

1. **Program evaluator as universal parametrized family** (Sec 2.2, Def 2.5.1):
   replaces MCI's `u`/`s` pair with one operator `{} : P×A → B` plus the cartesian
   factorization property. Cleaner and the basis for the natural-surjection
   reformulation.
2. **Natural-surjection form** (Sec 2.5.3): `run^{AB}_X : C•(X,P) ↠ C(X×A,B)`,
   X-natural; program evaluation = a natural family of surjections. `{} =
   run^{AB}_P(id)`.
3. **The Fundamental Theorem of Computation** (Ch 3, Sec 3.3): every computation
   taking a program as input has a **Kleene fixpoint**; proved by the
   self-application box and `Γ = [G]G`. Identified as Kleene's SRT but noting
   recursion is inessential.
4. **Self-reference zoo** (Ch 3): polymorphic **quines** (fixpoint of `π_P`),
   **viruses**, and three flavours of **Υ-combinator** (fixpoint-maker,
   fixed-computation-maker, Kleene-fixpoint-maker) + Υ-combinator **classifiers**,
   all as Kleene fixpoints; "software systems as systems of program equations"
   (Smullyan fixpoints, Sec 3.5).
5. **Program-closed categories** (Ch 8): **computability-as-a-property** — a
   monoidal computer whose P is decidably **well-ordered**; the **Isomorphism
   Theorem** (any two programming languages in such a category are isomorphic).
6. **Stateful computing** (Ch 7) + **computable categories** as the destination:
   types are P-programmable idempotents (`C = C_P`), so the category of computable
   types is *generated by the programming language itself*.

## Method

> Equation fidelity here is **lossy** (alphaXiv-only; no MathML — see SOURCE.md).
> ASCII below is **reconstructed** from the linearized text; check the PDF for any
> exact subscript/diagram. Diagrams are described in prose because the figures did
> not survive the text extraction.

### The program evaluator (Sec 2.2, Def 2.5.1)

A **monoidal computer** is a (symmetric, strict) monoidal category `C` with:
- (a) a **data service** `A ×—∆→ A —⊸→ I` (copy ∆, delete ⊸) on every type, plus
  the compare/swap `ς` of Ch 1 (the same Frobenius copy/delete/compare as MCI);
- (b) a distinguished **program type P** with a *decidable equality predicate*
  `(?=) : P×P • B`;
- (c) a **program evaluator** `{} : P × A → B` for all `A,B`.

Parametrized evaluation (Eq 2.1):
```
{G}^B_A  =  ( X×A --G×A--> P×A --{}--> B )
```
**Universality (Eq 2.2):** for any `g : X×A → B` there is a **cartesian** program
`G : X • P` with `g(x,a) = {Gx} a`. ("Cartesian" = single-valued+total = comonoid
hom = "each parameter x determines a unique program Gx".) Parameters x:X are known
in advance; inputs a:A arrive at run time (the categorical s-m-n / partial-eval
split).

**Equivalent natural form (Eq 2.15–2.16):** an X-natural family of surjections
```
run^{AB}_X : C(X×A, B)  ↠  C•(X, P) ,    {} = run^{AB}_P(id)
```
Naturality: `{G}_X ∘ s = {G∘s}_Y` for `s : Y • X`. Reading: *running programs is a
natural surjection* — the family is determined by its value at X=P on the identity.

### The self-application diagonal and fixpoints (Ch 3)

Programmability `f(y) = {F} y` has two consequences:
- **(3.2) endofunctions have fixpoints:** every computable `e : A→A` has `a` with
  `e(a)=a`.
- **(3.3) the pivot:** for computable `g : P×A→B` there is a program `Γ:P` with
  `g(Γ,y) = {Γ} y` — the **Fundamental Theorem**.

**Fixpoint construction (Fig 3.1, Eq 3.4–3.5):** precompose `e` with the
**self-evaluation** box `{x} x` (run x as a program on itself) and take a program
`Ω_e` for it:
```
{Ω_e} x = e( {x} x )            (3.4)
{Ω_e} Ω_e = e( {Ω_e} Ω_e )      (3.5)   [substitute x := Ω_e]
ě := {Ω_e} Ω_e   is a fixpoint of e.
```
This `{x} x` is exactly MCI's `Φ` (run a program on itself); it again **requires
programs to be copyable** (the input wire is split by ∆). An eager evaluator may
unfold the fixpoint forever (Eq 3.6).

**Kleene fixpoint (Sec 3.3, Figs 3.4–3.6):** a Kleene fixpoint of `g : P×A→B` is a
program `Γ` with `g(Γ,y) = {Γ} y`. Construction: substitute the self-application
`[x]x` into g, let `G` be a program for `g([x]x, y)`, then
```
Γ := [G] G        (partial-evaluate G on itself)
g(Γ,y) = g([G]G, y) = {G}(G,y) = {[G]G} y = {Γ} y.
```
**Program-transformer form (Fig 3.7):** every cartesian `γ : P • P` has a fixpoint
`Γ` with `{γΓ} = {Γ}`. (Equivalent to the Fundamental Theorem.)

**Quine (Sec 3.3.1):** a program with `{Q} x = Q` — obtained as the Kleene
fixpoint of the projection `π_P : P×A → P`, `π_P(x,y)=x`. So
`{Q}y = π_P(Q,y) = Q`: **the quine is just the diagonal applied to a projection.**

**Υ-combinators (Sec 3.4)** — programmable fixpoint operators, each a Kleene
fixpoint:
- `Υ̇` (for fixpoints): `{p}( υ̇(p) ) = υ̇(p)`  (Eq 3.12–3.13)
- `Ϋ` (for fixed computations): `{p} ∘ {ϋ(p)} = {ϋ(p)}`  (Eq 3.14–3.15)
- `⃛Υ` (for Kleene fixpoints): outputs Kleene fixpoints of its input programs.
Plus **Υ-combinator classifiers** (programs that recognize all Υ-combinators),
themselves Kleene fixpoints. "Software systems as systems of program equations"
(Sec 3.5): simultaneous/Smullyan fixpoints solve systems of mutually recursive
program equations.

### Computing programs & stateful computing (Chs 6–7)

Ch 6: program transformations / partial evaluation (specializers, optimizing
compilers). Ch 7 — **stateful computing**: the *Fundamental Theorem of Stateful
Computation* says **any programming language is a universal state space** and its
evaluators are **universal simulators**, so any two languages simulate each other
(used by Ch 8). Execution form `{| |} : P×A → P×B` carries program state through.

### Program-closed categories — computability as a property (Ch 8)

A **program-closed category** (Sec 8.2) is a monoidal computer whose program type
`P` carries a **decidable well-order** `() : P×P • B` (total order, Fig 8.1). The
structure collapses to: (a) data services, (b') P with decidable well-order, (c'')
program executions `{| |} : P×A → P×B`. Any **Turing-complete + well-ordered** P
gives one (numerically-encoded languages are lexicographically well-ordered
automatically; only natively-diagrammatic languages need an explicit order).

**Isomorphism Theorem (Sec 8.3):** any two programming languages `P_0, P_1` in a
program-closed category are **isomorphic** — there are cartesian `κ : P_0•P_1`,
`χ : P_1•P_0` with `χκ=id`, `κχ=id`, preserving meaning
`{|x|}_0 = {|κx|}_1`, `{|y|}_0 = {|y|}_1` (Eq 8.19). Built from mutual simulations
`ϑ_0, ϑ_1` (Ch 7) made into a bijection by a Cantor–Schröder–Bernstein /
Myhill-style back-and-forth on well-ordered orbits (Eqs 8.31–8.32). **Upshot:**
the choice of programming language / representation is canonical up to iso —
computability is intrinsic to the category, not to a chosen encoding.

## Results

Theory/monograph; no experiments. "Results" = the diagrammatic theorems:
Fundamental Theorem of Computation (Kleene SRT), quine/virus/Υ-combinator
constructions, halting & Rice undecidability (Ch 5), the Fundamental Theorem of
Stateful Computation (Ch 7), and the Isomorphism Theorem (Ch 8). The destination
is **computable categories** `C = C_P`: types are P-programmable idempotents
(the type system splits idempotents — "absolutely complete"), so the category of
computable types is generated by its own programming language.

## Assumptions & limitations

- Symmetric, **strict** monoidal; data services on every type; P with **decidable
  equality** (monoidal computer) strengthened to a **decidable well-order**
  (program-closed category).
- **Nonextensional** by default (many programs per function); extensionality is a
  special case.
- Computers always contain **divergent/partial computations** and are strictly
  larger than their cartesian core `C•`, else the universe collapses to a point
  (Eq 3.7: `C•(I,B)={⊤,⊥}` but `C(I,B) ⊇ {⊤,⊥,¬̌,…}`).
- Manuscript has unresolved forward refs (`Sec ??`); for exact statements use the
  published Springer book. **No exact-math source** (alphaXiv-only) — equations are
  reconstructed; verify against the PDF before relying on a precise form.

## Open questions / things to verify

- **Map to our engine.** Is e-graph *rule application* a program evaluator
  `{} : Rule × Term → Term`, and is the matcher (`TheoryMatcher.run`) the natural
  surjection `run : C•(X, Rule) ↠ C(X×Term, Term)`? If so, the Kleene-fixpoint
  machinery (`Γ = [G]G`) describes a **self-rewriting rule set** — an e-graph that
  contains and rewrites its own rules.
- **Program-closed ⇒ representation-independence.** The Isomorphism Theorem
  suggests a canonical-form / extraction story: any two "rule languages" that are
  Turing-complete + well-ordered are isomorphic, so extracted normal forms are
  representation-independent up to that iso. Worth checking against the
  extraction cost semantics (`docs/SEMANTICS.md` §12).
- Confirm the **Springer publication** series/DOI/year for a print citation
  (v4 is the arXiv 2023 version; the book is Springer 2023).
- Diagrams are lost in text extraction — the **PDF is mandatory** to read the
  actual quine/Υ/Kleene-fixpoint string diagrams.

## References to follow up

- **Prequel (terse, exact-math):** Pavlovic (2013), *Monoidal Computer I*
  (`monoidal-computer-i`, arXiv 1208.5205) — read its NOTES for the compact
  `u`/`s` axioms and the verbatim equations.
- Kleene, *Second Recursion Theorem* [90]; Moschovakis, *Kleene's amazing second
  recursion theorem* — the classical recursion-theory ground.
- Jones et al., *partial evaluation / specializers* [82,127,130] — Ch 6/7 partial
  evaluators and the s-m-n correspondence.
- Frobenius algebras / data services (Coecke–Pavlovic–Vicary; Carboni–Walters) —
  same copy/delete/compare structure as `ehyp/theories/zx.py` & `frobenius.py`.
- Lawvere's fixed-point theorem — the abstract diagonal behind `[x]x`.

## File map

- `arxiv-id.txt` — `2208.03817`
- `alphaxiv.md` — full readable monograph text (alphaXiv); NOTES base
- `SOURCE.md` — provenance; records that the exact-math layer is alphaXiv-only
  (lossy) and no HTML/ar5iv body exists
- `NOTES.md` — this file
