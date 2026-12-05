# Source provenance

- **arXiv ID:** 2606.10644 (version v1)
- **Fetched:** 2026-07-06
- **Readable layer:** alphaXiv full text (`alphaxiv.md`)
- **Exact-math layer:** LaTeX e-print (`src/sample-sigplan.tex`) — the ASP code blocks and displayed equations come from source
- **Diagram layer:** TikZ source in `src/sample-sigplan.tex` (the Figure 1 e-graph picture); the ASP encodings live in `verbatim` blocks, also in source
- **Equation fidelity:** exact (`.tex`) — all ASP rules and displayed math copied from the LaTeX source
- **Files:**
  - `alphaxiv.md` — readable full text (NOTES.md base)
  - `src/sample-sigplan.tex` — LaTeX source (root; `\documentclass{acmart}`, ACM SIGPLAN extended abstract), exact ASP encodings + equations + TikZ
  - `src/sample-base.bib`, `src/acmart.cls`, `src/ACM-Reference-Format.bst` — build support
  - `arxiv-id.txt` — for re-fetching

Note: no `paper.html` layer was fetched — the paper is a short extended abstract and all
the math/code is plain `verbatim` ASP in the `.tex`, so the LaTeX source is authoritative.
