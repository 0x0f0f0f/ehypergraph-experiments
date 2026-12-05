---
key: guiraud-2023-polygraphs-book
authors: Dimitri Ara, Albert Burroni, Yves Guiraud, Philippe Malbos, François Métayer, Samuel Mimram
year: 2023
title: "Polygraphs: From Rewriting to Higher Categories"
arxiv: 2312.00429
venue: "Cambridge University Press (preprint); doi:10.1017/9781009498968"
---

# Polygraphs: From Rewriting to Higher Categories

**arXiv:** 2312.00429 · **Authors:** Ara, Burroni, Guiraud, Malbos, Métayer, Mimram (2023/2025) · **Source:** see SOURCE.md

## TL;DR

The canonical monograph on polygraphs (= Burroni-Street computads). Part I develops rewriting theory from scratch (string/term/3D rewriting, critical branchings, Knuth-Bendix completion, Squier's theorem). Part II covers coherent presentations and finite derivation type. Part III gives diagram rewriting via 3-polygraphs (presentations of 2-categories, PROs, PROPs). Part IV and V cover general n-polygraphs and their homotopy theory (folk model structure on Catω, polygraphic resolutions). **The reference for: convergent ⟹ decidable word problem, Squier's theorem, coherence-by-convergence for PROs.**

## When to consult this book

- **The word problem for PROs / SMC signatures**: convergent 3-polygraph presentation ⟹ decidable word problem by normal-form algorithm (Chapters 10–13).
- **Squier's theorem** (Theorem 12.2.3): finite convergent 3-polygraph ⟹ finite derivation type; inverse: counterexample to universality (a monoid with decidable word problem but no finite convergent presentation).
- **Coherence-by-convergence** (Chapter 7, 12): a convergent 3-polygraph presentation of a 2-category gives a coherent presentation (Squier completion); all coherence diagrams are derivable.
- **Critical branchings for 3-polygraphs** (§10.2, §10.4): classification into inclusion/regular/indexed; Newman's lemma + local confluence ⟹ confluence (Lemma 10.2.4); indexed critical branchings may be infinite (§10.4 Theorem 10.4.2).
- **PROs and PROPs** (§10.3, §12.3, §13): 3-polygraph with `E₀={*}, E₁={1}` presents a PRO; with symmetry generator presents a PROP (= symmetric PRO). Consult for: canonical presentations of monoidal categories, commutative monoids, Frobenius algebras, ZX calculus generators (Appendix C).
- **Polygraph catalogue** (Appendices A–C): presentations of monoids (A.1), categories (A.2), coherent presentations of monoids (B), and 3-polygraph examples (C: braids, symmetries, bialgebras, Frobenius, ZX-type structures).

## Book structure

| Part | Chapters | Content |
|------|----------|---------|
| I. Fundamentals | 1–6 | 1-polygraphs (abstract rewriting), 2-polygraphs (string rewriting), Tietze/Knuth-Bendix, linear rewriting |
| II. Coherent Presentations | 7–9 | Coherence by convergence, finite derivation type, homological syzygies |
| III. Diagram Rewriting | 10–13 | 3-polygraphs, termination/confluence, coherent presentations of 2-categories, Squier completion, PROs/TRS |
| IV. Polygraphs | 14–18 | General n-polygraphs, catalogue, generalized polygraphs |
| V. Homotopy Theory | 19–23 | Polygraphic resolutions, folk model structure on Catω, homology |

## Key theorems

### Newman's lemma (abstract version, Chapter 1)
A terminating abstract rewriting system is confluent if and only if it is locally confluent.

Applies at every dimension: for terminating n-polygraphs, checking local confluence (critical branchings) suffices.

### Critical branching lemma for 2-polygraphs (§4.3, Proposition 4.3.6)
A 2-polygraph is locally confluent if and only if all its critical branchings are confluent.

For a **finite** 2-polygraph, the number of critical branchings is always finite. Combined with Newman's lemma: a finite, terminating 2-polygraph is confluent iff all critical branchings are joinable.

### Word problem theorem for 2-polygraphs (§4.2)
If a 2-polygraph `P` is finite and convergent (terminating + confluent), then the word problem for `P` is **decidable** by the normal-form algorithm: `u ≡ v` iff `nf(u) = nf(v)`.

Moreover, if leftmost reduction from `u` (length `n`) reaches normal form in at most `f(n)` steps, the word problem is decided in time `O(f(n))`.

### Critical branchings for 3-polygraphs (§10.2, §10.4)

A **3-polygraph** `P` has **critical branchings** whenever two 3-generators `r₁ : φ₁ ⇒ ψ₁` and `r₂ : φ₂ ⇒ ψ₂` can both apply to the same 2-cell `u`. Classification (§10.4):
1. **Inclusion critical branchings**: one redex contains the other.
2. **Regular critical branchings**: the redexes overlap but neither contains the other, with no indexed component.
3. **Left-indexed / right-indexed**: one redex occurs indexed along the left/right of the other.
4. **Multi-indexed**: more complex overlapping configurations.

A 3-polygraph is **non-indexed** if it has no indexed critical branchings, **finitely indexed** if each indexed critical branching has finitely many reduced instances.

**Theorem 10.4.2 (local confluence via critical branchings):**
A 3-polygraph is locally confluent if and only if all its inclusion and regular critical branchings, together with all reduced instances of its indexed critical branchings, are confluent.

**Finite non-indexed case (§12.2, Theorem 12.2.2):**
A finite, convergent, and non-indexed 3-polygraph has **finite derivation type**.

**Corollary:** A finite convergent 3-polygraph with finitely many critical branchings (e.g. non-indexed) presents a 2-category with decidable word problem.

### Squier's theorem for 3-polygraphs (§12.2, Theorem 12.2.3)
Given a convergent presentation of a 2-category `C` by a 3-polygraph `P`, any **Squier completion** of `P` (= the (3,1)-polygraph obtained by adding 4-generators filling each critical branching diagram) is a **coherent presentation** of `C`. In particular:
- A finite, convergent, and non-indexed 3-polygraph has finite derivation type.
- The set of critical branchings generates an acyclic extension of the (3,2)-category `Fr(P)`.

**Inverse (Squier's counterexample):** There exists a finitely presented monoid with decidable word problem that is *not* of finite derivation type — hence no finite convergent presentation exists. The universality problem for convergent rewriting has a negative answer.

### Coherence by convergence (Chapter 7, §12.1)
A **coherent presentation** of a 2-category `C` is a (3,1)-polygraph (a 3-polygraph extended with invertible 4-cells) such that every coherence diagram (any two parallel 3-cell composites) commutes. This is the categorical analogue of a "complete set of identities among relations."

**Theorem (§7.3):** If a 3-polygraph `P` is convergent, then the Squier completion of `P` gives a coherent presentation. Consequently:
- Mac Lane's coherence theorem (monoidal categories) follows from the convergence of the standard 3-polygraph presentation of monoidal categories.
- Symmetric and braided monoidal category coherence follows similarly (§12.5).

### PROs and the diagram rewriting connection (§10.3, §12.3, §13)

A **PRO** is a strict monoidal category with `(ℕ, +, 0)` as monoid of objects. It is presented by a 3-polygraph with `E₀ = {*}`, `E₁ = {1 : * → *}`, plus 2-generators (the "operations") and 3-generators (the "equations").

A **PROP** (= symmetric PRO) additionally has a symmetry 2-generator `γ : 2 → 2` satisfying Yang-Baxter + involution.

**Key examples in Appendix C:**
- Commutative monoids (C.2): generators `μ : 2 → 1`, `η : 0 → 1`; 5 critical branchings, all joinable; convergent presentation.
- Frobenius algebras (C.6): generators `μ, η, δ, ε`; explicit convergent presentation given.
- Bialgebras (C.4): convergent presentation derived via distributive law composition.
- ZX-type nets (C.14, C.12): quantum processes, nets — the families used in [tiurin-2024-e-hypergraphs] and [bonchi-2022-string-diagrams-i].
- Braids / Bij / symmetries (C.1): E₃ = {Yang-Baxter `y`, involution `s`}. Critical branchings: infinite if naive; using the indexed framework, the finitely-indexed condition applies.

### Infinite critical branchings and the indexed fix (§10.4)

For the symmetry presentation of Bij (`γ : 2 → 2`, rules `y` and `s`), naive critical branching enumeration gives infinitely many branchings (the rule `s : γ∘γ ⟹ 1⊗1` can be applied at any position in `γⁿ∘γⁿ`). The indexed classification separates:
- Finitely many **regular** branchings (independent of position).
- Families of **indexed** branchings parameterized by a position index.

The indexed critical branching lemma (Theorem 10.4.2) reduces confluence to checking: the finite regular branchings, plus verifying the indexed families are confluent by a uniform argument.

## Connections to e-hyp engine

- **`ehyp/theories/monoidal.py`, `ehyp/theories/symmetric.py`**: presentations of the corresponding PROs/PROPs. Appendix C is the reference for convergence of presentations of this kind.
- **Critical pairs for PROPs**: DPO rewriting of PROP presentations (SMC with symmetry) and its critical-pair enumeration is treated in [matsui-2025-critical-pair-enum], which implements the indexed-branching approach for open hypergraphs. The e-hyp engine has no critical-pair enumeration.
- **Knuth-Bendix completion** (§5.2, §10.3 §13): The completion procedure for 3-polygraphs is the algorithm that would turn a non-convergent PRO presentation into a convergent one by adding rules. Relevant if we want automated PRO normalization.
- **Squier completion** (§12.2): Produces the 4-cells ("homotopies") between parallel derivations. `ehyp/core/proof.py` records rewrite and congruence steps as an explanation forest; it does not compute Squier homotopies.

## Assumptions & limitations

- This is the canonical reference but also a book — very dense; consult specific chapters rather than reading linearly.
- The "infinite critical branchings" problem for 3-polygraphs is presented via indexed classification; this is equivalent to but more algebraic than Mimram's compact-context approach ([mimram-2010-critical-pairs-2d]).
- Braided monoidal categories (§12.5) are handled at the coherence-theorem level but the word problem complexity (which is unknot-hard, see [delpeuch-2022-braided-word-problem]) is not discussed.
- The book covers strict n-categories; weak n-categories (e.g. quasicategories) are mentioned but not developed.

## References to follow up

- [mimram-2010-critical-pairs-2d] (arXiv:1004.3135) — the compact-context unification approach to critical pairs (alternative to the indexed classification here).
- [mimram-2014-3d-rewriting] (arXiv:1403.4094) — survey/intro covering §10 and §12 material.
- [matsui-2025-critical-pair-enum] — concrete algorithm for SMC critical pairs (the DPO implementation of the indexed approach).
- [bonchi-2022-string-diagrams-iii] (arXiv:2109.06049) — confluence for DPO rewriting of string diagrams (the non-algebraic counterpart to §10.4).
- Squier (1987) — original homological/homotopical conditions (§8–9 background).
- Knuth & Bendix (1970) — original Knuth-Bendix completion (§5.2 reference).

## File map

- `alphaxiv.md` — readable full text (1.3MB, full book)
- `paper.html` — ar5iv HTML (partial math render; use src/ for equations)
- `src/book.tex` — root LaTeX (entry point)
- `src/2rewr.tex` — Ch. 4: String Rewriting (word problem, critical branchings, normal form algorithm)
- `src/2tietze.tex` — Ch. 5: Tietze / Knuth-Bendix completion
- `src/2coherent.tex` — Ch. 7: Coherence by Convergence
- `src/2fdt.tex` — Ch. 8: Finite Derivation Type + Squier's theorem
- `src/3pol.tex` — Ch. 10: 3-polygraphs, critical branchings, indexed classification
- `src/3coh.tex` — Ch. 12: Coherent presentations of 2-categories, Squier completion, PRO coherence
- `src/trs.tex` — Ch. 13: Term Rewriting Systems + PROs/PROPs
- `src/pol.tex` — Ch. 15: General n-polygraph definitions
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
