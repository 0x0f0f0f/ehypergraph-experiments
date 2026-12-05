---
type: paper
key: pavlovic-2013-monoidal-computer-i
title: "Monoidal Computer I: Basic Computability by String Diagrams"
authors: [Pavlovic]
year: 2013
venue: "Information and Computation 226 (2013); arXiv 1208.5205"
arxiv: "1208.5205"
url: "https://arxiv.org/abs/1208.5205"
slug: monoidal-computer-i
summary: >
  Defines a "monoidal computer": a symmetric monoidal category with Frobenius
  "data services" (copy/delete/compare) plus a universal evaluator u and partial
  evaluator s on a single universal type Ξ. The evaluator turns programs (basic,
  copyable data of type Ξ) into morphisms; from this one structure the paper
  derives — entirely by string-diagram rewriting — Kleene's Second Recursion
  Theorem, the fixed-point theorem, undecidability of the halting problem, and
  Rice's theorem.
consult_for: >
  The canonical "evaluator-as-a-diagram" axiomatization. Re-read when building a
  self-representing engine: it shows the minimal categorical structure under which
  programs are first-class copyable data (a reflexive/universal object Ξ with
  u : Ξ⊗L→M surjective onto C(L,M)), and how a Lawvere-style diagonal Φ (run a
  program on itself) yields every fixed point / quine / recursion theorem from one
  copy map. This is the diagrammatic template for "the e-graph contains its own
  rewriter."
---

# Monoidal Computer I: Basic Computability by String Diagrams

**Cite as:** Dusko Pavlovic (2013), *Monoidal Computer I: Basic Computability by
String Diagrams*, Information and Computation 226, arXiv:1208.5205
`[pavlovic-2013-monoidal-computer-i]`.

## TL;DR

A computer is modelled as a symmetric monoidal category in which **every morphism
is computable** because there is a single universal type `Ξ` and a *universal
evaluator* `u : Ξ⊗L → M` that is surjective onto `C(L,M)` when fed a program
`p ∈ C♭(Ξ)`. Programs are required to be **basic data** — comonoid homomorphisms
that the copy map δ can duplicate — and that single requirement is exactly what
makes Lawvere's diagonal argument go through diagrammatically: the box that "runs
a program on itself" gives fixed points, Kleene's recursion theorem, the halting
problem's undecidability, and Rice's theorem, all as short string-diagram proofs.

## When to consult this paper

- You want the **minimal axioms for a universal evaluator as a diagram** (an
  internal `apply`/`eval` that is universal). This is the categorical shape of "an
  e-graph / rewriter that can represent and run its own rules."
- You need the **diagrammatic recursion theorem / Lawvere fixed point**: how
  self-reference is built from (i) a universal evaluator and (ii) copyability of
  programs, with no domain theory.
- You want to know **why programs must be copyable/deletable** (basic data) and
  what breaks (the diagonal fails) if they are not.
- You are reasoning about **reflexive objects** (`Ξ^Ξ ≅ Ξ`) — Sec 4.1 gives the
  extensional model where Ξ is a reflexive domain object.

## Key contributions

1. **Data services** (Sec 3): a per-type Frobenius-style structure
   `(A, ⊤, δ, ϱ)` = commutative comonoid (copy δ, delete ⊤) + commutative
   semigroup (compare/filter ϱ), glued by the **Frobenius / data-distribution
   law**. Generalizes cartesian copy/delete to partial and quantum settings;
   "basic data" = comonoid homomorphisms `I → A` (the things that can be copied
   and deleted).
2. **Monoidal computer** (Def 4.1): one universal type Ξ generating all types as
   tensor powers, **universal evaluators** `u^M_L`, and **partial evaluators**
   `s_{MN}` (the categorical s-m-n). Equivalent (Prop 4.2) to a natural family of
   surjections `γ : C♭(X,Ξ) ↠ C(X⊗L,M)`.
3. **The diagonal lemma** (Lemma 6.2): a computable `Φ` with `Φ∘p = {p}∘p` —
   "execute each program on itself" — and its **dependence on copyability**.
4. **Fixed-point theorem** (Prop 6.1), **Kleene Second Recursion Theorem**
   (Prop 7.1), **halting undecidability** (Prop 8.3), **Rice's theorem**
   (Prop 9.2), each proved diagrammatically from Φ.

## Method

### Notation

Programs are written with Kleene brackets. The abbreviation `{p} := u^M_L ∘ (p⊗L)`
and `⌜f⌝` = a program for `f`. Exact (MathML alttext):

- Universal evaluator type: `u^{M}_{L}\in{\cal C}(\Xi\otimes L,M)`.
- Surjectivity onto computations: `u:{{\cal C}}^{\flat}(\Xi)\twoheadrightarrow{\cal C}(L,M)`.
- Program is basic data: `p\in{{\cal C}}^{\flat}(\Xi)`.
- Partial evaluator: `s_{MN}\in{{\cal C}}^{\flat}(\Xi\otimes M,\Xi)`.
- Universal type generates all types: `M=\Xi^{\otimes m}`.

**Universality (Eq 11):** for every `f ∈ C(L,M)` there is a program
`p ∈ C♭(Ξ)` with `f = u^M_L ∘ (p⊗L)`, i.e. in bracket form `{⌜f⌝} = f`.

**Partial evaluation / s-m-n (Eq 12):** relates `u^L_N ∘ (s_{MN} ⊗ N)` after
feeding `M` to `u^L_{M⊗N}`; the equivalent surjection form (Prop 4.2, Eq 13) is
`\gamma^{LM}_{X} : {{\cal C}}^{\flat}(X,\Xi)\twoheadrightarrow {\cal C}(X\otimes L,M)`,
**natural in X**, with `u^{M}_{L}=\gamma^{LM}_{\Xi}({\rm id}_{\Xi})` and
`\gamma^{LM}_{I}(p)=u^{M}_{L}\circ(p\otimes L)`.

### Data services (the structural laws)

A data service `(A,⊤,δ,ϱ)` (Def 3.1) is a commutative comonoid plus a
commutative semigroup satisfying the **Frobenius / data-distribution law**
(exact alttext, Eq 10):

```
(A\otimes\varrho)\circ(\delta\otimes A) = \delta\circ\varrho
                                        = (\varrho\otimes A)\circ(A\otimes\delta)
\varrho\circ\delta = \mathrm{id}
```

Comonoid laws (Eq 7–8):
`(\delta\otimes A)\circ\delta=(A\otimes\delta)\circ\delta` (coassoc),
`({\scriptstyle\top}\otimes A)\circ\delta=(A\otimes{\scriptstyle\top})\circ\delta={\rm id}_{A}` (counit).
**Basic data** = comonoid homs `a : I→A`: `\delta\circ a=a\otimes a` and
`⊤∘a = id_I`. The cartesian structure is the special case where *every* element
is basic and there is no nontrivial ϱ; adding a genuine ϱ destroys cartesianness
(forces A trivial) — hence Pfn (partial functions) is the leading model.

The axiom self-reference depends on: **programs are basic data** (Def 4.1), so
`\delta\circ p = p\otimes p` — a program can be copied. (Mixed, non-copyable data
also exist; in Pfn the non-total partial functions are not deletable.)

### The diagonal (self-application) — the heart of the paper

**Lemma 6.2.** There is a computable `Φ : Ξ→Ξ` with

```
\Phi\circ p = \{p\}\circ p
```

i.e. Φ feeds a program to *itself*. Diagrammatically Φ copies its input wire with
δ and feeds one copy as the program port and one as the data port of the universal
evaluator. The proof's second step **uses `δ∘p = p⊗p`** (programs are basic) — if
programs could not be copied, Φ would not exist. This is the Lawvere diagonal,
internalized.

**Prop 6.1 (Fixed point).** Every `p ∈ C(Ξ)` has a fixed point, built as
`{Φ}(Φ;p)` where `Φ;p` is any program with `{Φ;p} = {p}∘{Φ}` (program
composition, Sec 4.3). Diagrammatically: apply Φ to `Φ;p`; copyability unrolls it
to the fixed point.

**Corollary 6.3.** Every nontrivial numeric computer has partial (divergent)
computations: the fixed point of the successor σ is a `⊥ ∉ N`.

### Kleene's Second Recursion Theorem (Sec 7)

**Prop 7.1.** For any `t : Ξ→Ξ` inducing a total `t̂ : N→N`, there is a program
`p_t ∈ N` with `{p_t} = {t(p_t)}`, constructed as `p_t = {Υ}(Υ;t)` where Υ is a
variant of Φ built using the **partial evaluator** `s_{ΞL}`. Exact:
`p_{t}=\{\Upsilon\}(\Upsilon\,;t)`, fixed-point equation `\{p_{t}\}=\{t(p_{t})\}`.
Corollary 7.2 gives the "fixed program of a parametrized computation":
`{p_f} = λx. f(p_f, x)`.

### Undecidability (Sec 8) and Rice (Sec 9)

- **Halting predicate** `H` (Eq 20) built from `↓` (the "is a number" predicate,
  Def 5.6). **Prop 8.3:** `H` is undecidable — proof composes the diagonal Φ with
  a "swap" `∼` (Lemma 8.5, `↓∘∼ = ¬∘↓`) to force `K(∼Φ) = ¬K(∼Φ)`, a value
  outside B, contradiction.
- **Rice (Prop 9.2):** every nontrivial **predicate over computations** (an
  extensional `α` with `{p}={q} ⟹ α∘p=α∘q`) is undecidable; same diagonal +
  swap, via the fixed program of `u∘(∼ ⊗ Ξ)` from Cor 7.2.

### λ-calculus and numerals (Sec 5)

Every monoidal computer models **nonextensional untyped λ-calculus** (Prop 5.1):
abstraction = `s_{IΞ}`, application = `u^Ξ_Ξ`. Church numerals (Eq 15),
`⌜¬⌝=λxyz.xzy`, `⌜∧⌝=λxy.xyx` (Eq 16), successor/ifthenelse (Eq 17). Ξ is a
**weak natural numbers object** `I→Ξ←Ξ` (Prop 5.3). "Numeric" computers (Def 5.6)
have numeric programs + total numeric s + a decidable `↓_N`.

## Results

Pure theory; no experiments. The "results" are the four diagrammatic theorems
above (fixed point, Kleene SRT, halting, Rice) plus the models: **Pfn / Rel**
(standard), the **extensional computer** (a reflexive domain object `Ξ^Ξ ≅ Ξ` in
CLat/Cpo, Sec 4.1 — the unique-program / `u : Ξ ⇄ Ξ^Ξ` iso case), and the
**quantum computer** (Vec_C with the 2-dim cogenerator, classical/basic programs
over mixed data).

## Assumptions & limitations

- Monoidal structure is **strict & symmetric**; one **universal type Ξ**, all
  types are `Ξ^⊗m`. (Real types / equalizers deferred to "comprehensive" computers,
  Sec 10.)
- **Nonextensional** by default: `⌜{p}⌝ = p` fails in general (many programs per
  computation). Extensionality is the special reflexive-object model.
- Programs **must be basic data** (copyable/deletable) — the whole fixed-point
  apparatus rests on `δ∘p = p⊗p`.
- This is part I of a planned series; complexity measures, randomized
  computation (the `D` distribution monad lifting, Sec 10), and one-way functions
  are only sketched as future work.

## Open questions / things to verify

- The **partial evaluator s is not unique** (Prop 4.2) — only the universal
  evaluator u is determined by γ. For a proof-producing engine, pin down which s
  you intern.
- For our setting: is the e-graph's "apply a rule" an instance of a universal
  evaluator `u : RuleProgram ⊗ Term → Term`, and are rule-programs "basic data"
  (interned, copyable e-nodes)? If yes, Lemma 6.2 says the e-graph can host a
  diagonal/quine over its own rules.
- Diagrams (spiders, Φ-box, the SRT derivation chains) are images; the **exact
  proof figures must be read from `paper.html`/PDF**, not from alphaxiv.md (which
  linearizes them to token soup).

## References to follow up

- Lawvere fixed-point theorem (the abstract diagonal behind Φ) — connect to our
  reflexive-object design (not cited by id here; cf. Lawvere 1969).
- Coecke–Pavlovic–Vicary, *A new description of orthogonal bases* [13] — data
  services = Frobenius algebras = bases; ties to ZX (`ehyp/theories/zx.py`).
- Lambek & Scott, *Higher-Order Categorical Logic* [24] — NNO, polynomial
  categories (used for free variables / randomization).
- Pavlovic, *Categorical logic of names and abstraction in action calculus* [31]
  — polynomial extensions C[x:S] (free variables, indeterminates).
- **Sequel:** Pavlovic (2022), *Programs as Diagrams* (`programs-as-diagrams`,
  arXiv 2208.03817) — the book-length, modernized successor; read it next.

## File map

- `arxiv-id.txt` — `1208.5205`
- `alphaxiv.md` — full readable text (alphaXiv); NOTES base, read end to end
- `paper.html` — arXiv rendered HTML; **exact equations** via MathML alttext
- `SOURCE.md` — provenance + fidelity notes
- `NOTES.md` — this file
