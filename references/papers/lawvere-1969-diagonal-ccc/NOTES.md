# Diagonal arguments and cartesian closed categories

**Author:** F. William Lawvere · **Originally:** *Lecture Notes in Mathematics* 92 (1969), 134–145 · **Reprint:** TAC Reprints No. 15 (2006), with author commentary + appendix · **Source:** see `SOURCE.md` (PDF-only; equations are lossy).

## TL;DR

A single fixed-point theorem in any cartesian closed category (CCC) — "if there is a weakly point-surjective `g: A → Y^A`, then every endomorphism of `Y` has a fixed point" — uniformly subsumes Cantor's theorem, Russell's paradox, Tarski's undefinability of truth, and Gödel's incompleteness. The "diagonal argument" is just the contrapositive: if `Y` admits a fixed-point-free endo, then no such `g` exists. The 2006 author commentary places the result inside the broader programme of using CCC + Yoneda to make the "category of figures" (covariant) primary over the "algebra of opens" (contravariant), and is explicit that the original aim was to *demystify* the Gödel/Tarski results.

## When to consult this paper

In this project, three concrete situations:

1. **Coarity-1 / Cartesian tier of the carrier.** Classic e-graphs are the carrier's Cartesian-fragment tier — that fragment is *exactly* a CCC if exponentials exist, and even with only finite products the §2 form of the theorem applies. Any self-referential rewrite proposed inside this tier is bounded by Lawvere fixed-point: if a rule schema looks like a witness for "Y has no fixed point" *and* a witness for "weakly point-surjective `A → Y^A`", at least one of them must be unsound.
2. **Theory-as-cell soundness.** The matcher reads the theory as a homoiconic cell at grade ℓ+2. §3 of this paper builds the *Lindenbaum category* of a theory — objects `A`, `2`, morphisms = equivalence classes of formulas/terms modulo provable equivalence. That construction is the right intuition for "the theory is itself an object of the engine", and the §3.1–3.3 corollaries give the precise inconsistency conditions: if the engine permits internally definable satisfaction *and* a fixed-point-free endo of `2` (= consistency), it has just exhibited an inconsistency.
3. **Lean target = a category itself.** The experimental Lean export (`ehyp/functors/carrier_as_proof_lean/`) is meant to become a functor. §3 is the canonical reference for "syntax of a theory is a CCC-with-finite-products"; mathlib4 has its own version (`CategoryTheory.Closed.Cartesian` etc.) — when emitting Lean code modelling a Lindenbaum-like structure, this paper is the citable origin.

This paper is *also* useful as a clean self-contained source on **the Yoneda embedding preserves products and exponentials** (Remark 2.1) — an abstract template for the `ehyp/functors/diagram_carrier.py` ↔ `ehyp/functors/carrier_diagram.py` round-trip.

## Key contributions

- **§1 — Lawvere's fixed-point theorem.** In any CCC, the existence of a weakly point-surjective `g: A → Y^A` implies `Y` has the fixed point property.
- **§1 (Corollary 1.2) — the diagonal argument as contrapositive.** A fixed-point-free endo of `Y` rules out *even weakly* point-surjective `A → Y^A`.
- **§2 (Theorem 2.2) — only finite products needed.** Restate the theorem on `g: A × A → Y` directly, dispensing with exponentials. *Russell's paradox is the case where `g` is set-membership.*
- **§2 (Remark 2.1) — Yoneda embedding into a CCC.** Any small category embeds fully and faithfully into a CCC preserving any existing products/exponentials — so the CCC theorem implies the products-only theorem directly.
- **§3 — Lindenbaum-category formulation.** Build `C` from a theory: morphisms = equivalence classes of formulas/terms modulo provable equivalence; gives a unified categorical reading of Tarski (undefinability of truth — Thm 3.2) and Gödel (incompleteness — Thm 3.3) from §1's theorem.
- **Appendix (post-publication).** The auxiliary relation `Γ ⊆ C(1,A) × C(1,2)` between Gödel numbers and sentences is **superfluous**: the same content is captured by allowing the satisfaction equation to hold only on a specified subset `B ⊆ C(1,2)`. Provability is `B ⊇ {true,false}`; completeness is `B = C(1,2)`.

## Method

### The setting (§1 setup)

A **cartesian closed category** = category `C` with three right adjoints: terminal `1`, binary product `×`, and for each `A` an exponential `(−)^A` right adjoint to `A × (−)`. Adjunctions named `δ, π` (products) and `λ_A, ε_A` (exponentiation). For `f: A × X → Y` the **λ-transform** is

```
        Xλ_A           f^A
   X --------> (A × X)^A --------> Y^A
```

equivalently characterised by the **evaluation** `ε_A : A × Y^A → Y` and the universal property `(A × h) ; ε = f` iff `h` is the λ-transform of `f`.

### Surjectivity notions

For `g: X → Z`:
- **point-surjective**: `∀ z: 1 → Z. ∃ x: 1 → X. x ; g = z`.
- For `g: X → Y^A`, **weakly point-surjective**: `∀ f: A → Y. ∃ x: 1 → X. ∀ a: 1 → A. ⟨a, x⟩ ; ḡ = a ; f`, where `ḡ: A × X → Y` is the morphism whose λ-transform is `g`.

`Y` has the **fixed point property** iff every `t: Y → Y` has a `y: 1 → Y` with `y ; t = y`.

### Theorem 1.1 (the fixed-point theorem)

In any CCC, if there exists `A` and a weakly point-surjective `g: A → Y^A`, then `Y` has the fixed point property.

**Proof.** Given `t: Y → Y`, let `f = (A ; Aδ) ; ḡ ; t : A → Y` (i.e. `f(a) = (a ; ḡ(a)) ; t` using `a; Aδ = ⟨a,a⟩`). By weak point-surjectivity choose `x: 1 → A` with `⟨a, x⟩ ; ḡ = ⟨a, a⟩ ; ḡ ; t` for all `a`. Set `y = ⟨x, x⟩ ; ḡ`. Then `y ; t = ⟨x,x⟩ ; ḡ ; t = ⟨x, x⟩ ; ḡ = y` by instantiating `a := x`. ∎

The diagonal `a ↦ ⟨a, a⟩` is the *only* clever move; everything else is bookkeeping in the λ-transform.

### §2 — drop the exponential

**Theorem 2.2.** In any category with finite products, `g: A × A → Y` cannot satisfy both:
  (a) `∀ f: A → Y. ∃ x: 1 → A. ∀ a: 1 → A. ⟨a, x⟩ ; g = a ; f`, *and*
  (b) `∃ t: Y → Y. ∀ y: 1 → Y. y ; t ≠ y`.

**Russell's paradox** is `g: A × A → 2` = set-membership, `f = ¬(− ∈ −)|_diagonal`, `t = not`.
**Cantor's theorem** is `Y = 2`.

### §3 — Lindenbaum category and Tarski/Gödel

Build the **Lindenbaum category** `C` of a (first-order, single-sorted) theory:

- Objects: `A^n × 2^m` (here `A` is the universe of individuals, `2` the truth-value object).
- Morphisms `1 → A` = constant terms; `A^n → A` = `n`-ary terms; `A^n → 2` = formulas with `n` free variables; `1 → 2` = sentences modulo provable equivalence.
- `true, false: 1 → 2` come from provable / refutable sentences. **Consistency**: `∃ not: 2 → 2` with `ϕ ; not ≠ ϕ` for all `ϕ: 1 → 2` — i.e. `2` has a fixed-point-free endo.

**Definability of satisfaction.** A binary formula `sat: A × A → 2` such that for every unary `ϕ: A → 2` there is a constant `c: 1 → A` ("Gödel number") with

```
                a
       1 ---------> A
       |             \
   ⟨a,c⟩              \ ϕ
       v               v
     A × A  -------->  2
              sat
```

**Corollary 3.1.** If satisfaction is definable, the theory is inconsistent. *(Direct application of Thm 2.2: `sat` is point-surjective onto formulas, `not` is fixed-point-free.)*

**Theorem 3.2 (Tarski, in CCC form).** If the theory is consistent and substitution `subst: A × A → A` is definable relative to a binary relation `Γ ⊆ C(1,A) × C(1,2)`, then **Truth is not definable** relative to `Γ`. The proof composes `sat = subst ; Truth` and reduces to Cor 3.1.

**Theorem 3.3 (Gödel incompleteness, in CCC form).** If substitution is definable and Provability `Pr: A → 2` is *representable* (i.e. `dΓσ ⇒ (d ; Pr = true ⟺ σ = true)`), then a consistent theory is not complete. Completeness would let `Pr` serve as a Truth-definition, contradicting Thm 3.2.

### Appendix (1969+ commentary)

The relation `Γ` is technical scaffolding. The cleaner formulation: pick `B ⊆ C(1, 2)`, and define `c` to **B-represent** `ϕ` iff `a ; sat ; c = a ; ϕ` whenever both sides lie in `B`. Then:

- `B ⊇ {true, false}` ↔ usual *representability* of provability,
- `B = C(1, 2)` ↔ *completeness*.

(Note: the second incompleteness theorem still requires a specific Gödel-numbering relation between formulas and their numbers — this trick handles the first.)

## Results

Purely theoretical. The "numbers" here are the four classical theorems unified under one diagram chase.

## Assumptions & limitations

- The theorem is about CCCs (§1) or finite-products categories (§2). The e-hyp engine carrier's *full* polygraph fragment is **richer than Cartesian** — symmetric monoidal, possibly traced, possibly with Frobenius structure. Lawvere fixed-point applies to the **Cartesian-fragment tier** of the carrier, *not* to the general doctrine. Read the theorem as a constraint that bites whenever a doctrine specialises to Cartesian — not as a universal obstruction.
- "Weakly point-surjective" is weaker than "point-surjective", but still requires that `1` has enough constants `a: 1 → A` to test the property. In a category where `1` is *not* a generator, the theorem still holds but its bite is reduced — the constants `a` may not see "enough" of `A`.
- The Lindenbaum-category construction assumes provable-equivalence quotients are well-defined; for the `ehyp/theories/` modules built as **freely-presented** discopy categories, the quotient is `union/assert_eq` in the enriched UF — same structure, different vocabulary.
- The 2006 commentary acknowledges the **original aim was demystification**: the paper deliberately strips the Gödel/Tarski machinery to a one-page diagram chase. Treat the §3 corollaries as *templates* showing what a categorical proof of these results looks like, not as drop-in replacements for the metamathematical detail (Gödel's second incompleteness, in particular, still needs the numbering — see the appendix).

## Connection to this project

- **Cartesian-tier soundness obligation.** Whenever a doctrine in `ehyp/theories/` lives in (or specialises to) the Cartesian fragment and a soundness test ships an endomorphism `t: Y → Y` known to be fixed-point-free, the test is **also** asserting "no weakly point-surjective `A → Y^A` exists" — a check that could be mechanised in the doctrine tests.
- **Lindenbaum / theory-as-cell.** The matcher (`ehyp/functors/carrier_matcher/`) reads the theory as a homoiconic cell at grade ℓ+2; §3 of this paper is the categorical justification for the move "treat the theory as an internal object of the same category". If the theory-cell contains both a `sat`-like and a `not`-like configuration, REBUILD should surface an inconsistency via `assert_eq` collapses — an untested, small concrete test target.
- **Yoneda preservation = lower/extract round-trip.** Remark 2.1's proof that the Yoneda embedding preserves any existing products and exponentials is the abstract law the `ehyp/functors/diagram_carrier.py` ↔ `ehyp/functors/carrier_diagram.py` round-trip is supposed to instantiate; cite it when documenting that contract.
- **Counterpoint to the enriched union-find.** The enriched UF is a discrete groupoid on wires; Lawvere fixed-point lives one level up (on objects, not wires). The two analyses do not compete — they bound different fragments of the carrier.

Already-related notes in this library to cross-read:

- `papers/lawvere-fixed-point-survey/NOTES.md` — Higuchi (2025) `[lawvere-fixed-point-survey-2025]`, a survey of Lawvere fixed-point applications across logic, computability, and complexity. Read **after** this one for the modern panorama.
- `papers/universal-self-reference/NOTES.md` — Yanofsky (2003) `[yanofsky-2003-universal-self-reference]`, a parallel modern treatment.
- `papers/lawvere-composed-props/NOTES.md` — Bonchi, Sobociński & Zanasi `[bonchi-2016-lawvere-composed-props]`: Lawvere categories (the cartesian fragment) as composite PROPs.

## Open questions / things to verify

- **What is the *non-Cartesian* analogue?** The carrier is symmetric monoidal at minimum, often with Frobenius structure (ZX, hypergraphs). Does an analogue of Thm 1.1 hold when products are replaced by tensor + Frobenius? (Speculatively: a Frobenius "diagonal" `A → A ⊗ A` exists, so a version of the proof might run.) **Open** — empirically test against the ZX doctrine: construct candidate `g: A → Y^A` (if exponentials exist) and a fixed-point-free `t`, and see whether the saturator collapses them.
- **Is the `B`-relativised reading of representability (Appendix) implementable as a doctrine predicate?** If so it might give a clean test harness for partial-completeness claims about specific doctrines.
- **Concrete classes of fixed-point-free endos in `ehyp/theories/`.** §3 uses `not: 2 → 2`. For each doctrine, is there a "negation"-like generator? If yes, Lawvere's obstruction refutes candidate satisfaction maps cheaply.

## References to follow up (cited in the paper or in the commentary)

- **Eilenberg & Kelly (1965)** — introduced the notion of *closed category* (right adjoint hom-functor). The cartesian closure of this paper is the absolute special case. Useful when documenting the categorical setting for `ehyp/theories/`.
- **Lawvere — "Adjointness in Foundations"**, *Dialectica*; "Equality in Hyperdoctrines and the Comprehension Schema as an Adjoint Functor", AMS Symposium proceedings. Cited by Lawvere himself in this paper's introduction.
- **Boman (1967)** — adequacy of paths for smooth functions; relevant to the smooth-geometry track in the 2006 commentary but not core to this project.
- **Lawvere–Schanuel–Zame** — characterisation of natural functionals in smooth analysis as distributions of compact support. Cited in the 2006 commentary.
- **Schanuel (1982)** — non-commutative nilpotent infinitesimals for holomorphic functions.
- **Mulry (1982)** — topos containing both Banach-Mazur and Ersov higher recursive functionals. Concrete CCC example with both smooth and recursive flavour.
- **Froelicher & Kriegl (1988); Kriegl & Michor (1997)** — books on convenient calculus / smooth analysis in CCC settings.
- **Yanofsky (2003), *A universal approach to self-referential paradoxes, incompleteness, and fixed points*** — the modern panorama; in this library at `papers/universal-self-reference/` `[yanofsky-2003-universal-self-reference]`.

## File map

- `paper.pdf` — the 2006 TAC reprint (ground truth — 13 pages).
- `paper.txt` — layout-preserving plain-text extraction; readable base.
- `paper.dvi` — DVI alongside the PDF; same content, different format.
- `abstract.html` — TAC abstract page (metadata).
- `source-url.txt` — for re-fetching.
- `SOURCE.md` — provenance; **flags PDF-only equation fidelity**.
