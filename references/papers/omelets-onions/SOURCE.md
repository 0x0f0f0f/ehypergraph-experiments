# Source provenance

- **arXiv ID:** 2504.14340 (version v1)
- **Fetched:** 2026-05-23 (HTML); 2026-05-27 (alphaXiv text + LaTeX source added)
- **Readable layer:** alphaXiv full text (`alphaxiv.md`)
- **Exact-math layer:** arXiv HTML (`paper.html`, MathML `alttext`) + LaTeX e-print (`src/toy.tex`)
- **Diagram layer:** LaTeX source in `src/toy.tex` (no TikZ diagrams; paper uses lstlisting code blocks and matrices only)
- **Equation fidelity:** exact (MathML `alttext` in `paper.html` and verbatim LaTeX in `src/toy.tex`)
- **Files:**
  - `alphaxiv.md` — alphaXiv extracted full text (readable base)
  - `paper.html` — arXiv HTML rendering (exact equations via MathML alttext)
  - `src/toy.tex` — LaTeX source (equations verbatim, entry point)
  - `src/toy.bbl` — bibliography
  - `metadata.atom` — arXiv API metadata
  - `arxiv-id.txt` — bare ID for re-fetching
