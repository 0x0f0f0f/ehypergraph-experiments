# Source provenance

- **arXiv ID:** 2410.01421 (version v1)
- **Fetched:** 2026-07-04
- **Readable layer:** alphaXiv full text (`alphaxiv.md`)
- **Exact-math layer:** arXiv HTML MathML (`paper.html`) + LaTeX e-print (`src/`)
- **Diagram layer:** TikZ source in `src/figures/` and `src/sty/` (tikzit); the core rules are in `src/tex/disconnection-rules.tex`
- **Equation fidelity:** exact (MathML `alttext` / `.tex`)
- **Files:**
  - `alphaxiv.md` — readable full text (NOTES.md base)
  - `paper.html` — arXiv HTML (exact equations via MathML alttext)
  - `src/` — LaTeX source (TikZ diagram code + math backstop), entry point `main.tex`
  - `metadata.atom` — arXiv API metadata (empty on fetch; title/authors taken from source)
  - `arxiv-id.txt` — for re-fetching
