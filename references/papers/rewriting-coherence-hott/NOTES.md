---
type: paper
key: rewriting-coherence-hott-2023
title: "A Rewriting Coherence Theorem with Applications in Homotopy Type Theory"
authors: [Kraus, von Raumer]
year: 2022
venue: "MSCS 32(7):982-1014 (2022)"
arxiv: "2107.01594"
doi: "10.1017/S0960129523000026"
url: "https://arxiv.org/abs/2107.01594"
slug: rewriting-coherence-hott
summary: >
  Constructs a Squier/Newman-style homotopy basis for a terminating (Noetherian),
  locally-confluent higher rewriting system entirely by well-founded induction:
  local-confluence (Winkler-Buchberger) data ⇒ Church-Rosser data ⇒ a homotopy
  basis whose closed-zig-zag fillers make every diagram of rewrite paths commute.
  It then ports this internally into homotopy type theory, where the basis is the
  exact coherence data needed to define functions out of an untruncated set-quotient
  (coequaliser) into a groupoid/1-type, yielding new results on free higher groups
  and pushouts of 1-types.
consult_for: >
  Re-read when the engine wants Squier-style coherence: confirming that the 2-cells
  from confluent critical pairs form a homotopy basis (so any two equal-by-rewriting
  terms have their proof-of-equality paths identified), when implementing
  critical-pair coherence cells, well-founded "complete every closed zig-zag from
  local confluence" certificate generation, or relating rewrite-proof equality to
  HoTT path equality / quotient-elimination into higher types.
---

# A Rewriting Coherence Theorem with Applications in Homotopy Type Theory

**Cite as:** Nicolai Kraus and Jakob von Raumer, *A Rewriting Coherence Theorem
with Applications in Homotopy Type Theory*, Mathematical Structures in Computer
Science 32(7):982–1014, 2022. doi:10.1017/S0960129523000026; arXiv:2107.01594.
`[rewriting-coherence-hott-2023]`

> Equations below are copied from the ar5iv MathML `alttext` (LaTeX) and are
> verbatim.
> See SOURCE.md. Arrows: `↝` a single rewrite step, `↭*` a reduction zig-zag
> (symmetric-reflexive-transitive closure), `⇒`/`⇔*` rewrites *between* zig-zags
> (the 2-cells), `ε_x` the empty/identity zig-zag at x.

## TL;DR
Take a higher-dimensional rewriting system (a "generalised 2-polygraph"
`Σ = (Σ₀, Σ₁, Σ₂)`: objects, rewrite steps, and 2-cells/rewrites-between-rewrites).
If it is **terminating (Noetherian)** and you have **local-confluence data** (a
Winkler–Buchberger structure: a chosen filler 2-cell for every local peak
`y ↝ x ↝ z`), then you can **recursively build a homotopy basis** — a family of
2-cells `α_{u,v}` for *all* parallel zig-zags `u,v`, sufficient to deform any closed
zig-zag to the empty one. This is a constructive, well-founded re-proof of the
Newman/Squier coherence phenomenon. The point is that it works **internally in
homotopy type theory**, where a homotopy basis is precisely the coherence datum
needed to define a function out of an *untruncated* set-quotient (`A/↝` without the
`trunc` constructor) into a **groupoid / 1-type** — something the naive quotient
eliminator (which only targets sets) cannot do. Applications: the free higher group
`F(M) := Ω(hcolim(M ⇒ 1))` over a set has trivial fundamental groups, and an
analogous result for pushouts of 1-types.

## When to consult this paper
This is the Squier-coherence-of-critical-pairs reference in this collection, and the
bridge between *"two terms are equal because rewriting connects them"* and *HoTT
path equality*.
- **Coherence-cells design.** If the engine records proofs as 2-cells filling
  critical-pair confluence diagrams (DPO-style critical-pair rewriting, or the
  proof forest in `ehyp/core/proof.py`), this paper is the theorem that
  *those critical-pair 2-cells are enough*: from local confluence + termination you
  get a full homotopy basis, i.e. **any two parallel rewrite proofs are
  identifiable** (every diagram of rewrite paths commutes). That is exactly the
  guarantee you want when claiming an explanation/proof is canonical up to
  coherence.
- **The construction is the algorithm.** §2 is a recipe: Winkler–Buchberger
  structure `WB` (Def 7) → Church–Rosser structure `CR` (Def 9, Lemma 10) →
  homotopy basis (Def 11, Theorem 14), all by Noetherian induction over `>`. If you
  ever generate coherence certificates by "complete every local peak, then induct,"
  this is the shape and the correctness proof.
- **Quotient elimination into higher types.** §5's Theorem 38/40 is the practical
  payoff: to map `(A/↝) → X` with `X` a groupoid you supply `f`, a relation-respecter
  `h`, and a proof that closed zig-zags **in the basis** go to trivial loops. If the
  project ever eliminates from an e-graph/quotient of terms into a structured target
  that is not a set, this is the coherence obligation and how the basis discharges it.
- **HoTT framing of the whole "rewrite = path" intuition** (§1.2–1.4) is the
  cleanest statement of why proof-relevant equality (paths are *structure*, not
  property) forces coherence — directly motivates proof-carrying e-graphs.
- **Sibling/precursor of `coherent-tietze-polygraphs-hott`** (Mimram–Oleon FSCD
  2025): that paper's "transfer theorem" *moves* a homotopy basis
  across a Tietze equivalence; this paper *constructs* the basis from convergence in
  the first place. Read them together for the full "build then transport" story.

## Key contributions
1. **A purely rewriting-theoretic coherence theorem** (§2), formulated abstractly
   enough to hold in set theory and in type theory: terminating + local-confluence
   data ⇒ homotopy basis (Theorem 14). It reorganizes Newman's lemma and Squier's
   argument as an explicit well-founded recursion rather than a classical
   contradiction proof.
2. **Generalised 2-polygraphs** as the carrier (Def, §2.4): not just confluence of
   single peaks but choices of fillers indexed by zig-zags; intermediate notions
   Winkler–Buchberger (local) and Church–Rosser (global) structures, with Lemma 10
   converting one to the other under termination.
3. **An internal HoTT translation** (§3–4): the careful account of which steps need
   `h`-sets vs general types, propositional truncation, and a **Noetherian induction
   principle for closed zig-zags** (§4.4) — the technically hard part, since closed
   zig-zags are *not* inductively generated.
4. **Applications** (§5): characterising functions out of set-quotients into
   1-types (Thm 38, made usable by Thm 40); a new proof that **free higher groups
   `F(M)` over a set have trivial fundamental groups** (§5.3); an analogous result
   for **pushouts of 1-types** (§5.4); a common generalisation tying them together.
5. A full **Cubical/MLTT Agda formalization** of the type-theoretic development
   (§4), browsable online.

## Method
> Verbatim LaTeX from ar5iv `alttext`; prose paraphrased.

**Setup.** A relation `↝` on `M` is *terminating / Noetherian* if there is no
infinite chain
`x_{0}\leadsto x_{1}\leadsto x_{2}\leadsto\ldots`.
A **generalised 2-polygraph** is `\Sigma=(\Sigma_{0},\Sigma_{1},\Sigma_{2})`
(objects, rewrite steps `↝`, and 2-cells = rewrites between zig-zags). Write
`x ↭* y` for a reduction zig-zag (an element of the sym-refl-trans closure) and
`u ⇔* v` for a rewrite *between* two parallel zig-zags built from `Σ₂ ⊎ Σ₂⁻¹`.

**Local-confluence data (Def 7, Winkler–Buchberger).** For an order `>` on objects,
a *Winkler–Buchberger structure* assigns to **each local peak**
`u\in(y\mathrel{\reflectbox{$\leadsto$}}x\leadsto z)` a rewrite zig-zag
`\mathsf{WB}(u)\in(\Sigma_{2}\uplus\Sigma_{2}^{-1})^{*}` filling it (this is the
abstract "joinable critical pair" datum, decoupled from how peaks arise).

**Church–Rosser data (Def 9 / Lemma 10).** A *Church–Rosser structure* chooses a
filler `\mathsf{CR}(u)` for **every** zig-zag `u\in(y\leftrightsquigarrow^{*}z)`
(global, not just local). **Lemma 10:** for a terminating, congruence-closed
generalised 2-polygraph, a Winkler–Buchberger structure lets you **construct** a
Church–Rosser structure (this is the well-founded "Newman's lemma" step: induct
on `>` to globalise local fillers).

**Homotopy basis (Def 11).** For all `x,y\in\Sigma_{0}` and parallel zig-zags
`u,v\in(x\leftrightsquigarrow^{*}y)`, a 2-cell
`\alpha_{u,v}\in(u\mathop{\xLeftrightarrow{*}}v)`. (Remark 12: equivalently a subset
`\mathcal{B}\subseteq\Sigma_{2}` from which all `α_{u,v}` are derivable.) A polygraph
**cancels inverses** (Def 13) if every step `s : x ↝ y` has fillers
`\mathsf{RINV}(s)\in(s\cdot s^{-1}\mathop{\xLeftrightarrow{*}}\varepsilon_{x})` and
`\mathsf{LINV}(s)\in(s^{-1}\cdot s\mathop{\xLeftrightarrow{*}}\varepsilon_{y})`.

**Main rewriting theorem (Theorem 14, verbatim setup):**
> Let `(\Sigma_{0},\Sigma_{1},\Sigma_{2})` be a *terminating* generalised
> 2-polygraph which is *closed under congruence* and which *cancels inverses*. If it
> has a *Winkler–Buchberger structure* `\mathsf{WB}`, then it has a *homotopy basis*.

Proof idea: get `CR` from `WB` (Lemma 10); from inverse-cancellation + congruence,
induct on zig-zag length to build `\mathsf{INV}(u)\in(u\cdot u^{-1}\Rightarrow
\varepsilon_{y})`; then any parallel `u,v` reduce — via
`u\;\xLeftrightarrow{*}\;u\cdot v^{-1}\cdot v\;\xLeftrightarrow{*}\;v` — to the case
of a **closed** zig-zag `u : y ↭* y`, which `CR`/Noetherian induction deforms to
`ε_y`.

**Type-theoretic side (§4).** Reduction becomes a type family `R : A × A → U`;
`a ↝ b` is the type `R(a,b)` (in general undecidable — *no normal-form
computation*). The set-quotient is the HIT
`A/∼` with `ι`, `glue : (a∼b) → ι a = ι b`, and `trunc` (Eq. 3). §4.4 supplies a
**Noetherian induction principle for closed zig-zags** — the crux, because closed
zig-zags are not inductively generated (removing a segment breaks closedness).

**Quotient-elimination theorems (§5).**
- **Theorem 38:** a function `(A/↝) → X` into a **groupoid** `X` is given by
  `f : A → X` and `h : (a ↝ b) → f(a) = f(b)` **plus** the coherence condition that
  `h` sends every *closed* zig-zag to a commuting cycle (e.g. for the square (13),
  `h(s)·h(t)⁻¹·h(p)⁻¹·h(q)⁻¹ = refl_{f a}`).
- **Theorem 40** (= Thm 38 + Thm 31, the basis theorem): under the same data it
  **suffices to check closed zig-zags *in the homotopy basis*** map to trivial
  proofs — turning an impossible "all closed zig-zags" obligation into a finite,
  basis-sized one. This is the whole methodological move of the paper.

## Results
- Coherence theorem: termination + local confluence (Winkler–Buchberger) + congruence
  + inverse-cancellation ⇒ homotopy basis (Theorem 14), built by Noetherian
  recursion (no classical contradiction).
- HoTT: characterisation of functions from set-quotients/coequalisers into
  1-types/groupoids (Thm 38/40).
- **Free higher group `F(M) := Ω(hcolim(M ⇒ 1))`** over a *set* `M` has trivial
  fundamental groups (§5.3) — new proof, generalising `Ω(S¹) ≃ ℤ`. (The harder open
  problem — that `F(M)` is itself a set, equivalently the canonical
  `F(M) → List(M⊎M)/∼` is an equivalence — is *not* solved here; only one level of
  triviality is established, as before in the literature.)
- Pushouts of 1-types: an analogous coherence/triviality result (§5.4), unified with
  the free-group result (§5.5).

## Assumptions & limitations
- **Termination is required.** The construction is well-founded recursion over the
  Noetherian order; it does *not* apply to non-terminating systems. (Contrast
  `coherent-tietze-polygraphs-hott`, whose transfer theorem ports an *existing* basis across a Tietze
  equivalence precisely when no convergent presentation is available.)
- Needs **congruence-closure** and **inverse-cancellation** structure on the
  2-polygraph, and **local-confluence data must be supplied** (Winkler–Buchberger);
  the theorem coherence-completes it but does not discover critical pairs for you.
- Type-theoretically, results are stated for targets up to **1-types/groupoids**
  (truncation level 1); going higher is not covered.
- **No normal forms / decidability** in the intended applications: `↝` is a type
  family, reduction is generally undecidable; the value is the *coherence* output,
  not computation of canonical forms.
- The marquee open problem ("is the free higher group on a set a set?") remains
  open; the paper only trivialises the fundamental groups.

## Open questions / things to verify
- Whether the engine's congruence closure + critical-pair 2-cells literally
  instantiate a "generalised 2-polygraph with a Winkler–Buchberger structure," so
  that Theorem 14 would certify that such coherence cells form a homotopy basis.
- How the §4.4 Noetherian-induction-for-closed-zig-zags principle maps onto the
  proof-forest / spanning-tree LCA `explain()` (Flatt et al.) used by
  `ehyp/core/proof.py` — both are "complete every cycle from local data," potentially the
  same algorithm from two angles.
- Whether the constructive content gives executable coherence-certificate
  generation usable for Lean export (the Lean source export is experimental).

## References to follow up
- **Newman [35] (1942)** and **Squier (et al.) [38, 39, 40]** — the classical
  coherence/finiteness-condition origins this paper reconstructs.
- **Winkler & Buchberger [10]** — the local-confluence-as-property formulation
  (Def 7's namesake).
- **The HoTT Book [42]** — set-quotients (Ch 6.10/6.11), `isProp/isSet`,
  `Ω(S¹) ≃ ℤ` template (Ch 8).
- **Kraus & von Raumer, *Coherence via Wellfoundedness* (arXiv 2001.07655)** — the
  precursor conference paper this expands.
- **Mimram & Oleon, FSCD 2025** (`coherent-tietze-polygraphs-hott`; it
  cites this paper as [10]) — the Tietze-transfer complement.
- Neighbouring notes in `references/`: `guiraud-2023-polygraphs-book`,
  `mimram-2010-critical-pairs-2d`, `mimram-2014-3d-rewriting`,
  `cubical-coherent-confluence`, `critical-pair-enum-string-diagrams`,
  `small-proofs-congruence-closure`.

## File map
- `arxiv-id.txt` — `2107.01594`.
- `alphaxiv.md` — full plaintext (alphaXiv), ~106 KB. Primary reading base; lossy on
  sub/superscripts and rewriting arrows — defer to `paper.html` for exact symbols.
- `paper.html` — ar5iv rendered HTML, 2.4 MB, 1268 MathML equations; source of the
  verbatim `alttext` formulas above (full body through §6).
- `metadata.atom` — arXiv Atom API record.
- `SOURCE.md` — provenance + fidelity notes.
- `NOTES.md` — this file.
