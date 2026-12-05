# Source provenance

- **arXiv ID:** 2507.15843 (v1, submitted 2025-07-21)
- **Fetched:** 2026-05-31
- **Readable layer:** alphaXiv full text (`alphaxiv.md`)
- **Exact-math layer:** arXiv native HTML (`paper.html`) — 1008 MathML elements, reliable (2023+ paper has native HTML)
- **Diagram layer:** LaTeX e-print (`src/`) — multi-file; `main.tex` (278 lines) `\input`s ~30 section files
- **Equation fidelity:** exact (MathML `alttext` in `paper.html`; LaTeX source backstop in `src/`)
- **Files:**
  - `alphaxiv.md` — readable full text (NOTES.md base)
  - `paper.html` — arXiv native HTML with 1008 MathML elements (exact equations)
  - `src/main.tex` — entry point (278 lines), inputs all section files
  - `src/01-Introduction.tex` through `src/16-Conclusions.tex` — section sources
  - `src/machine_TAM.tex`, `src/machine_Lifted_TAM.tex` — machine definitions
  - `metadata.atom` — arXiv API metadata
  - `arxiv-id.txt` — for re-fetching
