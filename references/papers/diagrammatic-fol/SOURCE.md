# Source provenance

- **arXiv ID:** 2401.07055 (version v1)
- **Title:** Diagrammatic Algebra of First Order Logic
- **Authors:** Filippo Bonchi, Alessandro Di Giorgio, Nathan Haydon, Pawel Sobocinski
- **Published:** 2024-01-13
- **Fetched:** 2026-05-23
- **Readable layer:** alphaXiv full text (`alphaxiv.md`, 16231 lines) — **upgraded 2026-05-29**
- **Exact-math layer:** LaTeX e-print (`src/`, 73 .tex + 263 .tikz files) — **added 2026-05-29**
- **Diagram layer:** TikZ source in `src/figures/` (263 .tikz files)
- **Equation fidelity:** exact (`.tex` source in `src/`) — no HTML rendering available (arXiv stub)
- **Prior state:** PDF-only (`paper.pdf` + lossy `paper.txt`); those files remain but superseded.

## Files

| File | Role |
|------|------|
| `alphaxiv.md` | Readable full text (alphaXiv, 16231 lines) — primary readable layer |
| `src/` | LaTeX e-print: `main.tex` (entry), 73 .tex + 263 .tikz figures |
| `paper.pdf` | Original PDF (kept for figure layout verification) |
| `paper.txt` | Lossy text extraction (superseded) |
| `metadata.atom` | arXiv API metadata |
| `arxiv-id.txt` | Bare ID for re-fetching |
| `SOURCE.md` | This provenance record |
| `NOTES.md` | Structured summary (read first) |

## Re-fetch commands

```bash
# Metadata
curl -sS "http://export.arxiv.org/api/query?id_list=2401.07055" -o metadata.atom

# HTML (may work for newer Bonchi papers; try if upgrading fidelity)
curl -L -sS -o paper.html "https://arxiv.org/html/2401.07055v1"

# PDF (text layer extracted separately; superseded by src/)
curl -L -sS -o paper.pdf "https://arxiv.org/pdf/2401.07055v1"
```

## Fidelity notes

- Key equations in `NOTES.md` (Peirce compositions (2)–(3), NPR semantics (8), Theorem 3.2) were copied from `paper.txt` and cross-checked against abstract/intro; **diagrammatic axioms in Figs 2–5 and the full Fig. 9 axiom sheet require `paper.pdf`**.
- This paper is **not** about hypergraph rewriting or e-graphs — it is a **bicategorical syntax/semantics** for FOL. Do not conflate with Bonchi *convex sub-hypergraph* matching (`bonchi-string-diagrams-ii/`).
