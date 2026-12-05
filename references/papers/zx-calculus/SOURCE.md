# Source provenance

- **arXiv ID:** 2012.13966 (version v1)
- **Title:** ZX-calculus for the working quantum computer scientist
- **Authors:** John van de Wetering
- **Published:** 2020-12-27 (~75 pages + appendices)
- **Fetched:** 2026-05-23
- **Readable layer:** alphaXiv full text (`alphaxiv.md`, 8509 lines) — upgraded 2026-05-29
- **Exact-math layer:** LaTeX e-print (`src/`, 2 .tex + 314 .tikz files) — added 2026-05-29
- **Diagram layer:** TikZ source in `src/figures/` (314 .tikz files — spider rules, bialgebra, Hopf law)
- **Equation fidelity:** exact (`.tex` source in `src/`) — no HTML rendering available (arXiv stub)
- **Prior state:** PDF-only (`paper.pdf` + lossy `paper.txt`); those files remain but superseded.

## Files

| File | Role |
|------|------|
| `alphaxiv.md` | Readable full text (alphaXiv, 8509 lines) — primary readable layer |
| `src/` | LaTeX e-print: `main.tex` (entry), `preamble.tex`, 314 .tikz spider-rule figures |
| `paper.pdf` | Original PDF (kept for figure layout, Appendix A cheatsheets) |
| `paper.txt` | Lossy plain-text extraction (superseded) |
| `metadata.atom` | arXiv API metadata |
| `arxiv-id.txt` | Bare ID for re-fetching |
| `SOURCE.md` | This provenance record |
| `NOTES.md` | Structured summary (read first) |

## Re-fetch commands

```bash
curl -sS "http://export.arxiv.org/api/query?id_list=2012.13966" -o metadata.atom
curl -L -sS -o paper.pdf "https://arxiv.org/pdf/2012.13966v1"
# then extract paper.txt from paper.pdf with a layout-preserving PDF-to-text tool
```

## External references

- Rule cheatsheets and accessibility colours: https://zxcalculus.com/
- Publication list maintained by author (linked from paper §1)

## Fidelity notes

- This is a **tutorial review**, not a single completeness theorem paper. It aggregates ZX, ZH, ZW, Clifford, and categorical background.
- Spider fusion (Eq. 47), bialgebra (66), Hopf rule in `NOTES.md` follow section numbering in `paper.txt`; **figure numbers in PDF may differ slightly from arXiv v1 text extraction**.
