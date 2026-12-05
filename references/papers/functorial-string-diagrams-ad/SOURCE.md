# Source provenance

- **arXiv ID:** 2107.13433 (v1, submitted 2021-07-28)
- **Fetched:** 2026-05-31
- **Readable layer:** alphaXiv full text (`alphaxiv.md`)
- **Exact-math layer:** ar5iv HTML (`paper.html`) — only 88 MathML elements (partial rendering); LaTeX source (`src/arxiv.tex`) is primary math authority
- **Diagram layer:** LaTeX e-print (`src/`) — `arxiv.tex` (1541 lines) is entry point; `src/compiled-figures/` and `src/pics/` contain pre-rendered figures
- **Equation fidelity:** prefer LaTeX source (`src/arxiv.tex`) over ar5iv HTML (partial)
- **Note:** ar5iv rendered only 88 math elements — suspicious for a math paper of this length. All equations should be verified against `src/arxiv.tex`.
- **Files:**
  - `alphaxiv.md` — readable full text (NOTES.md base)
  - `paper.html` — ar5iv HTML (88 MathML elements, partial — verify against src)
  - `src/arxiv.tex` — LaTeX source (1541 lines), primary math authority
  - `src/compiled-figures/` — pre-rendered figure PDFs
  - `src/pics/` — additional figure sources
  - `metadata.atom` — arXiv API metadata
  - `arxiv-id.txt` — for re-fetching
