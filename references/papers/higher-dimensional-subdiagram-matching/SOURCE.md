# Source provenance

- **arXiv ID:** 2304.09216 (version v1)
- **Reference:** Hadzihasanovic & Kessler (2023), *Higher-Dimensional Subdiagram Matching*.
- **Fetched:** 2026-06-05 (alphaXiv text + arXiv LaTeX source).
- **Readable layer:** alphaXiv full text (`alphaxiv.md`).
- **Exact-math layer:** arXiv **LaTeX e-print** (`src/`) — equations copied verbatim from the `.tex`.
  (arXiv HTML returned the "No HTML for this paper" stub for this ID, so MathML was unavailable; the LaTeX
  source is the equation authority.)
- **Diagram layer:** **TikZ source in `src/`** (`src/matching.tex`, `src/rewritable.tex`, `src/lowdim.tex` and `src/img/*.tex` where present) — exact.
- **Equation fidelity:** **exact** (from `.tex`). `paper.pdf` retained as the rendered reference.
- **Files:**
  - `alphaxiv.md` — readable full text (NOTES.md base)
  - `src/` — LaTeX e-print: exact equations + TikZ diagram code; entry point `src/main.tex`
  - `metadata.atom` — arXiv API metadata
  - `paper.pdf` — rendered PDF (cross-check)
  - `arxiv-id.txt` — for re-fetching
