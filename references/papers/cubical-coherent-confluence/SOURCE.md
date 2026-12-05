# Source provenance

- **arXiv ID:** 2511.16852 (v1, 20 Nov 2025; cs.LO)
- **Fetched:** 2026-06-04
- **Readable layer:** alphaXiv full text (`alphaxiv.md`, ~8.5k lines) — the NOTES base.
- **Exact-math layer:** none. arXiv-HTML (`https://arxiv.org/html/2511.16852`) returns a 404
  "no HTML" stub for this paper; ar5iv has no render for a Nov-2025 paper. The LaTeX e-print was
  not pulled in this pass.
- **Diagram layer:** none. The paper is **cube-diagram heavy** (cubical coherence cells);
  the alphaXiv extraction mangles the cube TikZ into broken ASCII (e.g. lines 60–80). For any
  exact cube, pull the e-print: `curl -L -sS "https://arxiv.org/e-print/2511.16852"`.
- **Equation fidelity:** **lossy** — equations/diagrams are alphaXiv-extracted, not verbatim. Do
  **not** quote displayed math or cube diagrams as exact without checking the e-print/PDF.
- **Files:**
  - `alphaxiv.md` — readable full text (NOTES base)
  - `arxiv-id.txt` — for re-fetching
