---
key: hass-1999-knot-link-complexity
authors: Joel Hass, Jeffrey C. Lagarias, Nicholas Pippenger
year: 1999
title: "The Computational Complexity of Knot and Link Problems"
arxiv: math/9807016
venue: "Journal of the ACM 46(2):185–211, 1999 (announced FOCS 1997)"
---

# The Computational Complexity of Knot and Link Problems

**arXiv:** math/9807016 · **Authors:** Hass, Lagarias & Pippenger (1999) · **Source:** see SOURCE.md

## TL;DR

Establishes the first explicit complexity upper bounds for knot/link decision problems via Haken's normal-surface theory: UNKNOT ∈ NP (main result), SPLITTING ∈ NP, and GENUS ∈ PSPACE. The NP certificate is a polynomial-length normal-coordinate vector encoding a vertex essential disk; all three algorithms also run in at most single-exponential time.

## When to consult this paper

- Building the complexity ladder for doctrine word problems: this establishes UNKNOT ∈ NP, which [delpeuch-2022-braided-word-problem] then reduces TO the word problem for braided monoidal categories (so the braided word problem is at least as hard as UNKNOT, and if UNKNOT is NP-hard then the braided word problem is NP-hard).
- Any question about "why does naïve Reidemeister search diverge?" — Section 11 notes no non-trivial lower bounds were known, but the paper motivates why exponential time is expected.
- Understanding normal-surface based decision procedures (the Haken algorithm family) that underlie all subsequent knot-complexity results.

## Key contributions

1. **UNKNOT ∈ NP** (Theorem 1.1): polynomial-length nondeterministic certificate for unknottedness.
2. **SPLITTING ∈ NP** (Theorem 1.2): a link is splittable iff an O(n)-length normal-coordinate vector witnesses a separating 2-sphere.
3. **GENUS ∈ PSPACE** (Theorem 1.3): the genus problem (given knot diagram D and k, is genus(K) ≤ k?) is in PSPACE.
4. **Exponential deterministic bounds**: unknotting O(exp(c·n)) time (Jaco-Tollefson), O(exp(c·n²)) (Haken); genus O(exp(c·n²)) time, O(n²) space.

## Method

### Setup: triangulating the knot complement

Given a link diagram D with crossing measure n, construct in O(n log n) time a combinatorial triangulation of S³ with t = O(n) tetrahedra containing the knot K in its 1-skeleton, and a good triangulation of M_K = S³ − R_K (the knot complement manifold, Lemma 7.2).

### Normal surfaces

A **normal surface** in a triangulated 3-manifold with t tetrahedra is encoded by a **normal coordinate vector** v ∈ Z^{7t}: 4 triangle types + 3 quad types per tetrahedron. Admissibility requires:

```
(i)  v_i ≥ 0   (nonnegativity)
(ii) matching conditions: quad boundaries match across shared faces
(iii) quad conditions: at most one quad type per tetrahedron
```

The **Haken normal cone** C_M is the polyhedral cone in R^{7t} cut out by nonnegativity + matching; admissible vectors = integer points in C_M satisfying the quad conditions. By Haken's Hauptsatz (Theorem 5.1), every admissible vector v gives a unique (up to normal isotopy) embedded normal surface S(v).

**Key size bounds** (Lemma 6.1):
```
vertex solution:  max_i v_i  ≤  2^{7t−1}
Hilbert basis:    max_i v_i  ≤  t · 2^{7t+2}
```
With t = O(n) this means each coordinate needs O(n) bits, giving an O(n²)-bit certificate — polynomial in n.

### NP certificate for unknottedness (Theorem 8.1 → Theorem 1.1)

**Unknottedness ⟺ M_K contains an essential disk S with ∂S a longitude.**

Certificate:
1. Construct M_K (O(n) tetrahedra).
2. **Guess** a vertex fundamental solution v ∈ Z^{7t} (O(n) entries, O(n) bits each = O(n²) total).
3. Verify quadrilateral conditions (O(n) time).
4. Verify S = S(v) is an **essential disk**:
   - (4a) S connected: v is a vertex solution ⟹ S is a fundamental surface ⟹ connected (Lemma 5.3).
   - (4b) S is a disk: check χ(S) = 1 (using `χ(S) = ½S₃ − σ(S) + wt(S)`, eq. 22) and ∂S ≠ ∅.
   - (4c) S is essential: intersection number (mod 2) of ∂S with a meridian = 1 (Lemma 4.2).

The **Vertex Surface Theorem** (Jaco-Tollefson, Theorem 5.6): if M contains any essential disk, it contains one that is a vertex surface. This guarantees the certificate always exists when the knot is unknotted.

The Haken exhaustive search runs in O(exp(c·n²)) (searches all Hilbert-basis vectors); the Jaco-Tollefson improvement to O(exp(c·n)) searches only vertex solutions (|L_V| ≤ 2^{7t}).

### PSPACE for genus (Theorem 1.3)

The genus algorithm iterates through the exhausting list L_H in lexicographic order, computing χ(S) for each admissible v and tracking the minimum genus. Connectivity of S is checked in PSPACE via Savitch's theorem (undirected reachability ∈ PSPACE). Space is O(n²); time O(exp(c·n²)).

## Results summary

| Problem   | Upper bound | Algorithm       |
|-----------|-------------|-----------------|
| UNKNOT    | NP          | Jaco-Tollefson  |
| SPLITTING | NP          | Jaco-Tollefson  |
| GENUS     | PSPACE      | Haken exhaustive|
| UNKNOT (det.) | O(exp(c·n)) | Jaco-Tollefson |
| GENUS (det.)  | O(exp(c·n²)), O(n²) space | Haken |

No non-trivial lower bounds known (as of 1999); UNKNOT NP-hardness, NP∩co-NP, and P membership all open.

## Connection to the word-problem complexity ladder

This paper is the **base case** of the Delpeuch series:
- **HLP (this paper):** UNKNOT ∈ NP.
- **[delpeuch-2022-braided-word-problem]:** UNKNOT ≤_p word problem for braided monoidal categories (Theorem 43), so the braided word problem is NP-hard if UNKNOT is NP-hard. Also shows the Reidemeister II loop gives non-termination of naïve saturation for braided diagrams.
- **[delpeuch-2022-normalization-planar]** (1804.07832): planar case — quadratic algorithm, normalization terminates.

## Assumptions & limitations

- Input is a **link diagram** (2D projection with crossing information); the crossing number n is the input size. Different from braid-word representations — polynomial-time equivalence holds but constant factors differ.
- NP certificate requires a nondeterministic guess; no polynomial-time deterministic unknotting algorithm follows.
- UNKNOT ∈ co-NP unknown in 1999 (later shown by Lackenby, outside this paper's scope).

## Open questions (as of 1999)

- Is UNKNOT in co-NP? (subsequently resolved by Lackenby)
- Is the knot equivalence problem primitive recursive? (remains hard)
- Any non-trivial lower bound for UNKNOT?

## References to follow up

- Haken (1961), *Theorie der Normalflachen* — original decidability + normal surface theory.
- Jaco & Tollefson (1995), *Algorithms for the complete decomposition of a closed 3-manifold*, Ill. J. Math. 39 — the Vertex Surface Theorem used for the NP certificate.
- [delpeuch-2022-braided-word-problem] (arXiv:2105.04237) — reduction UNKNOT ≤_p braided word problem.
- Lackenby, *The efficient certification of knottedness and Thurston norm* (arXiv:1604.00290) — UNKNOT ∈ NP ∩ co-NP (later result).

## File map

- `alphaxiv.md` — readable full text
- `paper.html` — exact equations (MathML alttext, 690 math nodes)
- `src/hlp.tex` — LaTeX source (equation backstop; one EPS figure)
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
