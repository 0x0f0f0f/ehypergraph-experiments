# Source provenance

- **arXiv ID:** 2205.02425 (version v1, 5 May 2022)
- **Fetched:** 2026-06-04
- **Readable layer:** alphaXiv full text (`alphaxiv.md`, ~113 KB) — the NOTES.md base.
- **Exact-math layer:** **LaTeX e-print source** (`src/fastlk.tex`, 2218 lines) — the
  authoritative source for every equation copied verbatim into NOTES.md. The
  ar5iv HTML render (`paper.html`, ~3.9 MB, 453 `<math>` nodes with MathML
  `alttext`) was also obtained and agrees; equations were taken from the `.tex`.
- **Diagram layer:** TikZ / `xymatrix` / `tikzcd` source present in `src/fastlk.tex`
  (the chase-step pushout square, the cograph collage, the filtered-colimit
  diagrams). Copied where needed.
- **Equation fidelity:** **exact** — from the LaTeX e-print (`.tex`), cross-checked
  against ar5iv MathML `alttext`. Not lossy.
- **Notes on failed fetches:**
  - arXiv's own HTML endpoint (`arxiv.org/html/2205.02425`) returned only a
    10 KB stub with no body and no `<math>` (this 2022 paper predates arXiv-HTML
    coverage). Re-fetched from ar5iv instead — that one is real.
  - Authors / abstract / year were taken from the paper's own title page and
    agree with the arXiv Atom record (`metadata.atom`). The published journal
    version and its DOI have **not** been verified; the front-matter `venue`
    records the arXiv preprint.

- **Files:**
  - `alphaxiv.md` — readable full text (NOTES.md base)
  - `paper.html` — ar5iv HTML (exact equations via MathML `alttext`; backup to `.tex`)
  - `src/fastlk.tex` — LaTeX source: verbatim equations + TikZ/xymatrix diagram code (entry point; `\begin{document}` here)
  - `src/fastlk.bib`, `src/newbib.bib`, `src/fastlk.bbl` — bibliography
  - `src/*.png` — scalability plots (Figures 4–5)
  - `metadata.atom` — arXiv API metadata
  - `arxiv-id.txt` — for re-fetching
