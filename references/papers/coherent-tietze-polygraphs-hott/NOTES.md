---
type: paper
key: fscd-2025-coherent-tietze-polygraphs-hott
title: "Coherent Tietze Transformations of 1-Polygraphs in Homotopy Type Theory"
authors: [Mimram, Oleon]
year: 2025
venue: "FSCD 2025 (LIPIcs vol. 337, Art. 30)"
doi: "10.4230/LIPIcs.FSCD.2025.30"
url: "https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.FSCD.2025.30"
slug: coherent-tietze-polygraphs-hott
summary: >
  Develops 1-polygraphs in homotopy type theory as presentations of SETS (one
  dimension down from group presentations), and gives the matching Tietze
  transformations — add a definable generator (T0) / add a derivable relation (T1)
  — proving them correct AND complete (two 1-polygraphs are Tietze-equivalent iff
  they present the same set). Adds a coherence/homotopy transfer theorem that ports
  a coherence structure across a Tietze equivalence even when the target has no
  convergent presentation.
consult_for: >
  Re-read when modelling a rewrite theory as a polygraph/presentation and wanting
  principled META-OPERATIONS on it: Tietze T0/T1 are exactly "introduce a derived
  rule / definable symbol" and their inverses are "absorb/dedup a redundant
  rule or generator" — the soundness contract for deduplicating, normalising, and
  transferring rules between equivalent theories, with the transfer theorem as the
  pattern for carrying coherence (critical-pair) cells across a non-convergent
  presentation.
---

# Coherent Tietze Transformations of 1-Polygraphs in Homotopy Type Theory

**Cite as:** Samuel Mimram and Émile Oleon, *Coherent Tietze Transformations of
1-Polygraphs in Homotopy Type Theory*, FSCD 2025, LIPIcs vol. 337, Art. 30,
pp. 30:1–30:17. doi:10.4230/LIPIcs.FSCD.2025.30.
`[fscd-2025-coherent-tietze-polygraphs-hott]`

> **Fidelity warning.** PDF-only source, plain text extraction (no LaTeX/MathML).
> All formulas below are paraphrased / hand-normalized, not verbatim. Diagrams
> (critical-pair 2-cells, pushout squares, Tietze pasting chains) did not survive
> extraction — see SOURCE.md. Page refs are to `paper.txt`.

## TL;DR
A *polygraph* generalizes a group presentation (generators + relations + relations
between relations + …) to all dimensions; computer-scientifically, n-polygraphs
generalize rewriting systems (1-polygraphs ≈ abstract rewriting systems,
2-polygraphs ≈ string rewriting systems). Kraus–von Raumer brought 2-polygraphs
into HoTT (`rewriting-coherence-hott`). This paper handles the foundational **1-polygraph**
case: a 1-polygraph presents a **set** (`‖P‖₀`, the set of connected components of
its geometric realization), the generators being 0-cells and the relations being
1-cells. The contributions: (i) a HoTT notion of **Tietze transformations** (T0)
add-definable-generator and (T1) add-derivable-relation; (ii) **correctness**
(Tietze-equivalent ⇒ same presented set, Thm 13) and **completeness** (same
presented set ⇒ merely Tietze-equivalent, Thm 22, using choice); (iii) three
equivalence notions (Tietze / functorial / same-presented-set) shown to coincide;
(iv) a **coherence transfer theorem** (Thm 28) moving a coherence structure across
a Tietze equivalence. Most results formalized in Cubical Agda.

## When to consult this paper
This is the *meta-theory of presentations* reference for treating rewrite
theories as polygraphs and transforming them (a design direction, not
implemented). Specifically:
- **Tietze T0/T1 = the legal edit moves on a theory.** (T1) "add a derivable
  relation" is exactly *add a rule that is already a consequence of the existing
  rules* (a derived/lemma rule); (T0) "add a definable generator" is *introduce a
  fresh symbol pinned by a defining equation* (a let-binding / extraction node).
  Their **inverses** (remove a redundant relation / eliminate a definable
  generator) are the soundness license for **deduplicating and absorbing rules**
  and for **let-floating / common-subexpression naming** inside a theory without
  changing what it proves. Read §2.1 (the precise T0/T1 attach operators) before
  implementing any "simplify/normalize the rule set" pass.
- **Completeness (§2.3, Thm 22) tells you the moves are enough**: any two
  presentations of the same equational theory are connected by a finite chain of
  T0/T1 (and inverses). That is the theoretical guarantee that a Tietze/Knuth–
  Bendix-style completion loop can in principle reach any equivalent presentation.
- **Transfer theorem (§4)** is the pattern for *carrying coherence (critical-pair)
  cells across an equivalence* when the target theory is not convergent — relevant
  if the engine wants Squier-style coherence proofs but the chosen rule
  orientation does not give a convergent system.
- Dimension caveat: this paper is the **1-polygraph** (presented-set / abstract-
  rewriting) base case. String-diagram / term rewriting lives at dimension ≥2
  (2-polygraphs = `rewriting-coherence-hott` and Mimram's [14]); the authors claim the
  constructions lift, but only dim-1 is proved here. For string-diagram
  e-hypergraphs, treat this as the *conceptual template*, not a
  drop-in algorithm.

## Key contributions
1. **1-polygraphs in HoTT and what they present** (§1). A 0-polygraph is just a
   type (its elements are 0-generators) and presents the proposition `‖P‖₋₁`. A
   1-polygraph adds, for each sphere (pair) `(x,y)` of 0-generators, a type
   `P(x,y)` of 1-generators — i.e. a type-theoretic directed graph. Its
   **geometric realization** `P̄` is the HIT with constructors `ι : UP → P̄` and
   `γ : P(x,y) → (ι x = ι y)` (a graph-shaped pushout / coequalizer, p.5). The
   **presented set** is `‖P̄‖₀`, the set-truncation = set of connected components
   (p.5). Compared to group presentations everything is shifted down one
   dimension: 0-cells are the "generators", 1-cells are the "relations".
2. **Coherent vs. raw 1-cells** (§1.1, p.4). 1-cells `P*(x,y)` are inductively
   generated undirected paths (`id`, `a :: u` forward, `a ::′ u` backward).
   **Coherent 1-cells** `P∼(x,y)` quotient these by `a ::′ a :: u = u` and
   `a :: a ::′ u = u` (forward/backward really inverse) — this is the free
   groupoid on the graph. **Theorem 5:** `γ∼ : P∼(x,y) ≃ (ι x = ι y)` — coherent
   1-cells exactly characterize the path space of the geometric realization. This
   is the relevant slogan: *equivalence proofs in the presented structure
   are (coherent) rewrite paths in the polygraph.*
3. **Tietze transformations** (§2, p.6) — see Method. Correctness Thm 13,
   completeness Thm 22.
4. **Functors and three coinciding equivalences** (§3). Beyond strict morphisms
   (1-gen → 1-gen) there are **functors** (1-gen → 1-*cell*), needed to express
   derived/expanded rules; a **functorial equivalence** is an adjoint-equivalence
   pair `(F,G,η,ε)`. Thm: Tietze-equivalence ⇒ functorial-equivalence (Prop 25) ⇒
   equal presented sets (Prop 23), and completeness closes the loop — all three
   notions agree (p.13).
5. **Coherence transfer theorem** (§4, Thm 28) — see Method. Plus a clean
   condition for *coherence*: a 1-polygraph is **coherent** iff `‖P̄‖₀ = ‖UP‖₋₁`
   (presented set collapses to presented proposition), iff it admits a *coherence
   structure*: a chosen 1-cell `x ∗→ y` for every 0-sphere `(x,y)` (p.13).

## Method
> Notation reconstructed by hand (PDF extraction flattened sub/superscripts).
> `‖-‖₋₁` = propositional truncation, `‖-‖₀` = set truncation; `S₀P` = 0-spheres
> (pairs) of P; `x ∗→ y` = a 1-cell; `↑₀`,`↑₁` = the T0/T1 attach operators.

**The two Tietze transformations (§2.1, paraphrased from p.6):**

- **(T0) Add a definable 0-generator.** Given a type `X` and a map `∂ : X → UP`,
  build `P ↑₀ ∂` with 0-generators `UP ⊔ X` and, for each new `x : X`, a fresh
  1-generator `τ_x : ∂x → x` (`τ_x` is literally `refl`). Reading: *introduce a
  new symbol `x` together with the equation pinning it to its definition `∂x`.*
- **(T1) Add a derivable relation.** Given `∂ : S₀P → U` and a witness
  family `∂_{x,y} : ∂(x,y) → (x ∗→ y)` (each "new relation" must come with an
  existing 1-cell proving it derivable), build `P ↑₁ ∂` with
  `(P ↑₁ ∂)(x,y) := P(x,y) ⊔ ∂(x,y)`. Reading: *add a rule that the current theory
  already proves.* The paper stresses the witness `∂_{x,y}` is what stops you
  trivially making any polygraph "coherent" by adding `⊤` everywhere (p.6).
  Equivalent reformulation (T1', Prop 11, via the Grothendieck/fibration duality):
  give `∂ : X → Σ(x,y).P*(x,y)` directly as a family of derivations.

**Tietze equivalence** = the equivalence relation generated by (T0) and (T1).

**Correctness (Thm 13, §2.2):** Tietze-equivalent P, Q ⇒ `‖P̄‖₀ = ‖Q̄‖₀`. Proved
by checking each elementary move: (T0) preserves even the *geometric realization*
(Prop 14, coequalizer collapse); (T1) yields a section–retraction pair on
realizations that becomes an equivalence after 0-truncation (Prop 15). Sequential
colimits of Tietze moves preserve correctness (Prop 16). *Example 17* uses this to
re-derive `Ω(S¹ ∨ S¹) ≃ F₂` (loop space of a wedge of two circles = free group on
two generators) by exhibiting the universal cover as a colimit of (T0) moves —
a worked instance of "build the equivalence by a chain of presentation edits."

**Completeness (Thm 22, §2.3):** if `‖P̄‖₀ = ‖Q̄‖₀` then P and Q are *merely*
Tietze-equivalent, **assuming the axiom of choice** (Axiom 18; consistent with
HoTT). Constructive skeleton (p.10–11): lift the set-level equivalence `f,g` to
maps `f̂,ĝ` on 0-generators (Prop 19, via choice), then build a single polygraph
`P₃ ⊇ P, Q` in three Tietze steps — (1) add Q's 0-generators by (T0) along `ĝ`;
(2) add the relations of P by (T1') using cells `w_x : f̂(x) ∗→ x`; (3) add Q's
1-generators by (T1'). By symmetry Q is Tietze-equivalent to the same `P₃`, so
P ≈ Q. (This direction is *not yet fully formalized* in Agda.)

**Transfer of coherence (Thm 28, §4):** Given a 1-polygraph P, a 0-polygraph Q′,
and a Tietze equivalence of 0-polygraphs between `UP` and `Q′`, define a
*transferred* 1-polygraph Q on `Q′` by induction on that equivalence (rules
E+/E−/E∗ on p.14: an added-generator step pushes forward by `↑₀`; a removed-
generator step pulls the relations back along the dropped map). **If P is
coherent, then P and Q are Tietze-equivalent** — so a coherence structure
(equivalently a homotopy basis) transports to the new presentation *without
needing the target to be convergent*. The proof (p.15–16) factors the hard
(E−) case through an intermediate polygraph `S` carrying the union of P's and Q's
relations: `P ⇝(T1) S ≃ S̃ ⇝(T1) R ⇝(T0) Q`, where the (T1) into `S` uses exactly
P's coherence cells. **Remark 27** shows coherence is necessary: drop a 1-generator
so P is not coherent and the transfer fails (`‖P̄‖₀ = 2 ≠ 1 = ‖Q̄‖₀`).

## Results
- Three equivalences on 1-polygraphs (Tietze, functorial, equal-presented-set) all
  coincide (Thms 13, 22; Props 23, 25).
- Coherence transfer across Tietze equivalence under a coherence hypothesis
  (Thm 28); finiteness is preserved (the transferred polygraph is finite when P's
  coherence data is).
- Worked HoTT payoff: `Ω(S¹ ∨ S¹) ≃ F₂` re-proved via presentation edits
  (Example 17, "fractal snowflakes").
- Cubical-Agda formalization of essentially everything except the completeness
  direction (`agda-polygraphs`, file `1Polygraph.agda`).

## Assumptions & limitations
- **Dimension 1 only.** Presents *sets* / abstract rewriting, not string rewriting
  or term/diagram rewriting (those need 2-polygraphs+, claimed to generalize but
  unproved here). String diagrams are strictly higher-dimensional.
- **Completeness needs the axiom of choice** and is only *mere* (propositional)
  Tietze-equivalence; it is the one major result not yet Agda-formalized.
- **Convergence is sidestepped, not provided.** The transfer theorem moves
  coherence you already have; it does not manufacture a homotopy basis from a
  non-convergent system. To *get* the basis in the first place you still need
  Squier/Newman convergence (`rewriting-coherence-hott`) or a completion procedure.
- Several constructions are *propositional* ("there merely exists"), so they give
  existence, not canonical/computable witnesses — watch this if you wanted an
  algorithm rather than a soundness theorem.

## Open questions / things to verify
- **Lift to 2-polygraphs.** The authors sketch (Conclusion, p.16) that an
  (n−1)-sphere in an (n+1)-polygraph induces a 1-polygraph, so the dim-1 results
  should bootstrap upward; this is the route to coherent *group/diagram*
  presentations relevant to string-diagram rewriting. Unproved.
- Whether the choice-dependence of completeness can be removed for the
  *discrete* (set-level) sub-case the engine actually uses.
- Exact correspondence between "Tietze (T1) add-derivable-relation" and the
  engine's notion of a *derived rule*: is absorbing a
  duplicate rule literally an inverse-(T1) move? (Plausibly yes; verify the
  witness-`∂_{x,y}` requirement maps to "the rule is provable from the rest.")
- Recover the destroyed diagrams (S₃ critical-pair 2-cells; Examples 10/17/26
  Tietze chains) from the PDF or Agda source if any becomes needed.

## References to follow up
- **[1] Ara, Burroni, Guiraud, Malbos, Métayer, Mimram — *Polygraphs: from
  rewriting to higher categories*, CUP 2025.** The monograph; Ch. 5 is Tietze
  transformations & completion (in this library as `guiraud-2023-polygraphs-book`).
- **[10] Kraus & von Raumer — *A rewriting coherence theorem…* MSCS 2022.**
  = sibling reference `rewriting-coherence-hott` (arXiv 2107.01594). The Squier
  homotopy-basis construction this paper's transfer theorem complements.
- **[14] Mimram — *Categorical coherence from term rewriting systems*, FSCD 2023.**
  The (n+1)→1 polygraph reduction used to claim the higher-dimensional lift.
- **[5] Guiraud & Malbos — *Polygraphs of finite derivation type*, MSCS 2018** and
  **[7] Henry & Mimram — *Tietze equivalences as weak equivalences*, ACS 2022.**
- [17/11] Squier (et al.) and Lafont — the finiteness-condition / coherence
  origin. [15] Newman 1942. [8] Knuth–Bendix 1970 (completion).
- [19] The HoTT Book; [20] Cubical Agda (the formalization substrate).

## File map
- `paper.pdf` — Dagstuhl open-access LIPIcs PDF, 17 pp (authoritative for math &
  diagrams; the extraction is lossy).
- `paper.txt` — text extraction, 17 pages, ~47 KB. Page markers
  `===== PAGE N =====`. Lossy; see SOURCE.md.
- `SOURCE.md` — provenance + the fidelity caveat; documents the absence of
  any arXiv version.
- `NOTES.md` — this file.
