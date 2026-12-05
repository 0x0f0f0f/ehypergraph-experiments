# Source provenance

- **arXiv ID:** 2001.09029 (version 2)
- **Fetched:** 2026-05-24 (HTML + metadata); enriched 2026-05-27 (alphaXiv full text + LaTeX source)
- **Readable layer:** alphaXiv full text (`alphaxiv.md`) — 55 KB, full paper text
- **Exact-math layer:** arXiv official HTML (`paper.html`) — ~1.9 MB, 168 `<math>` tags, MathML with `alttext`
- **Diagram layer:** TikZ source in `src/` — 44 diagram `.tex` files in `src/assets/`; entry point `src/reopn-arxiv-v2.tex`; uses `\usepackage{tikz}` + `circuitikz`; each figure is a separate `\input{assets/<name>.tex}`
- **Equation fidelity:** exact (MathML `alttext` in `paper.html` + `.tex` source in `src/`)

## Files

- `alphaxiv.md` — readable full text (NOTES.md base), fetched from alphaXiv 2026-05-27
- `paper.html` — arXiv official HTML rendering (exact equations via MathML `alttext`)
- `src/reopn-arxiv-v2.tex` — LaTeX entry point; `\input`s assets/
- `src/assets/` — 44 diagram `.tex` files (TikZ), `preamble.tex`, `biblio.bib`
- `metadata.atom` — arXiv API metadata
- `NOTES.md` — structured summary
- `arxiv-id.txt` — for re-fetching
- `SOURCE.md` — this file

## Key diagram files in src/assets/

| File | Depicts |
|------|---------|
| `spanStrCsp.tex` | Span of structured cospans (rewrite rule shape: $x' \leftarrow x \to x''$ with fixed $La, Lb$) |
| `vk-cube.tex` | VK-square / cube (adhesivity witness in ${}_{L}\mathsf{StrCsp}$) |
| `derivedRule.tex` | Derived rule morphism ($\ell \leftarrow k \to r$ over $\ell' \leftarrow k' \to r'$) |
| `dpoRelates.tex` | Rewrite relation example (squash loop: graph with loop $\rightsquigarrow$ no loop) |
| `computadTwoCell.tex` | 2-cell in the $\mathbf{Lang}$ computad (inductive rewriting) |
| `constructDpoInFlatGrammar{01,02,03}.tex` | DPO construction in discrete grammar $P_\flat$ |
| `inductiveRewriting{12,13,2,3,4}.tex` | Inductive rewriting decomposition steps |
| `discreteHypergraphs1.tex` | Directed hypergraph example (Def 4.6) |
| `discreteComonadExample.tex` | Discrete comonad $\flat$ on a graph |

## Re-fetch

```bash
curl -sS -o alphaxiv.md "https://www.alphaxiv.org/abs/2001.09029.md"
curl -L -sS -o paper.html "https://arxiv.org/html/2001.09029v2"
curl -sS "http://export.arxiv.org/api/query?id_list=2001.09029" -o metadata.atom
# LaTeX source:
curl -L -sS -o source.tar.gz "https://arxiv.org/e-print/2001.09029v2"
mkdir -p src && tar -xzf source.tar.gz -C src && rm source.tar.gz
```
