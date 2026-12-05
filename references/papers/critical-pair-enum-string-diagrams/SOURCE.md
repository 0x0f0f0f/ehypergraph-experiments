# Source provenance

- **arXiv ID:** 2603.09433v1
- **Fetched:** 2026-05-27
- **Published:** 2026-03-10
- **Journal:** EPTCS 442, 2026, pp. 91–105 (ACT 2025)
- **DOI:** 10.4204/EPTCS.442.7

- **Readable layer:** alphaXiv full text (`alphaxiv.md`) — complete, clean prose
- **Exact-math layer:** ar5iv/arXiv HTML (`paper.html`) — 183 `<math>` elements via LaTeXML MathML; equations can be read from alttext attributes
- **Diagram layer:** TikZ source in `src/ACT25_12pp.tex` — full tikz-cd diagram code for all commutative diagrams; entry point is `src/ACT25_12pp.tex` (uses `\input{preamble}`)
- **Equation fidelity:** exact — LaTeX source available in `src/`, MathML alttext in `paper.html`

- **Files:**
  - `alphaxiv.md` — readable full text (NOTES.md base)
  - `paper.html` — ar5iv HTML (equations via MathML alttext)
  - `src/ACT25_12pp.tex` — main LaTeX source with all TikZ diagrams
  - `src/preamble.tex` — macro definitions
  - `src/ACT25_12pp.bbl` — bibliography
  - `src/quiver.sty` — quiver tikzcd style
  - `metadata.atom` — arXiv API metadata
  - `arxiv-id.txt` — for re-fetching
