# SOURCE — coherent-tietze-polygraphs-hott

Provenance for `references/papers/coherent-tietze-polygraphs-hott/`.

## Identity
- **Title:** Coherent Tietze Transformations of 1-Polygraphs in Homotopy Type Theory
- **Authors:** Samuel Mimram, Émile Oleon (LIX, CNRS, École polytechnique, Institut Polytechnique de Paris)
- **Venue:** 10th International Conference on Formal Structures for Computation and Deduction (FSCD 2025), LIPIcs vol. 337, Article No. 30, pp. 30:1–30:17. Editor: Maribel Fernández.
- **DOI:** 10.4230/LIPIcs.FSCD.2025.30
- **Landing page:** https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.FSCD.2025.30
- **License:** CC-BY 4.0
- **Supplementary (Agda proofs):** https://github.com/smimram/agda-polygraphs
  (archived swhId `swh:1:dir:27f2a0c3a496b72c3f4cd458ab51ea174f448eb7`,
  doi:10.4230/artifacts.23666). Lemmas cited in NOTES reference `1Polygraph.agda`.

## Is there an arXiv version?
**No dedicated arXiv id found.** A targeted web search (title + "arXiv"; authors +
"Tietze transformations" + "polygraphs" + "homotopy type theory" + arxiv) on
2026-06-04 surfaced only:
- the Dagstuhl LIPIcs entry (this paper),
- the author's FSCD-25 slides (lix.polytechnique.fr),
- related-but-distinct arXiv papers (2405.03264 "Delooping presented groups in
  HoTT"; 2312.00429 "Polygraphs: From Rewriting to Higher Categories"; 2107.01594
  the Kraus–von Raumer coherence theorem = library entry `rewriting-coherence-hott`).

So this entry is **PDF-only / non-arXiv**, built from the Dagstuhl open-access PDF.

## Sources used (fetched 2026-06-04)
- `paper.pdf` — the open-access LIPIcs PDF, downloaded from
  `https://drops.dagstuhl.de/storage/00lipics/lipics-vol337-fscd2025/LIPIcs.FSCD.2025.30/LIPIcs.FSCD.2025.30.pdf`.
  Verified: PDF 1.5, **17 pages** (matches the published 30:1–30:17 pagination —
  this is the full article, not an abridged/extended-abstract variant).
- `paper.txt` — plain text extraction of the PDF (17 pages, ~47,300 chars).

## Equation / extraction fidelity
**Lossy: equations are not character-exact.** This entry has no LaTeX source
and no MathML; all text comes from a glyph-stream extraction of a
math-heavy LIPIcs PDF. Known systematic damage in `paper.txt`:
- **Missing spaces** around inline math and after punctuation
  (`order3`, `S3 =⟨s,t|s2 = 1...⟩`, `homotopy type theory[19]`).
- **Sub/superscripts flattened onto the baseline** — e.g. `∥P∥0` (set truncation
  ‖P‖₀), `∥A∥−1` (prop. truncation ‖A‖₋₁), `P↑0∂` / `P↑1∂` (the T0/T1 attach
  operators, really `P ↑₀ ∂` / `P ↑₁ ∂`), `γ∗x,y`, `S0P` (S₀P), `F2` (F₂).
- **Diagrams/2-cells are destroyed.** The 5 critical-pair 2-cells of S₃ (p.1),
  the geometric-realization pushout/coequalizer square (p.5), the Tietze-rewrite
  pasting diagrams (`(T0)⇝`, `(T1)⇝` chains, e.g. Examples 10, 17, 26), and the
  functorial-equivalence square (p.12) survive only as scrambled token soup.
- Ligatures and special glyphs mangled (`/envel⌢pe` for the email icon,
  `Martin-L¨of`-style accents elsewhere).
- Page furniture (running heads `30:N`, "FSCD 2025", `© ... CC-BY`) is interleaved
  into the body text mid-paragraph.

**Consequence:** in NOTES.md, mathematical statements are paraphrased and the
notation is reconstructed/normalized by hand; do not treat any formula there as a
character-exact transcription. For an authoritative formula or diagram, open
`paper.pdf` directly (or the Agda source for the formalized lemmas). Each NOTES
claim is tagged to a page of `paper.txt` so you can re-check against the PDF.
