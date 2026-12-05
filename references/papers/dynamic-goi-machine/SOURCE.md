# Source provenance

- **arXiv ID:** 1703.10027 (version 1, 2017-03-29)
- **Fetched:** 2026-05-31
- **Readable layer:** alphaXiv full text (`alphaxiv.md`) — 50KB, complete
- **Exact-math layer:** ar5iv HTML (`paper.html`, 4.5MB, 531 MathML elements) — equations are exact via MathML `alttext`
- **Diagram layer:** LaTeX e-print (`src/arxiv.tex` + `src/graph.tex` + `src/picture.tex`) — graph transition figures are TikZ/custom picture macros
- **Equation fidelity:** exact (ar5iv MathML alttext + `.tex` source)
- **Files:**
  - `alphaxiv.md` — readable full text (NOTES.md base)
  - `paper.html` — ar5iv HTML (exact equations via MathML alttext, 531 math elements)
  - `src/arxiv.tex` — main LaTeX source (1666 lines), `\documentclass` entry point
  - `src/graph.tex` — graph/diagram macro definitions
  - `src/picture.tex` — additional picture environments
  - `metadata.atom` — arXiv API metadata
  - `arxiv-id.txt` — for re-fetching
