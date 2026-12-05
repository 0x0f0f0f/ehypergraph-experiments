#!/usr/bin/env bash
# Rebuild the README figures: one Typst + CeTZ source -> <name>-light.svg and <name>-dark.svg.
# Needs typst >= 0.14 (it fetches @preview/cetz:0.5.2 on first use).
# The worked examples' wire ids, rows, merges and round counts come from real runs of the engine:
# `y1 = (a * 2) / 2`, `y2 = a * 2 + b` with strength / reassoc / div_self / mul_one under `MONOIDAL`,
# and quantum teleportation vs the identity under `ZX_ABSORBED` with `zx.explicit_axioms`.
# program.typ and style.typ are shared imports, not figures.
set -euo pipefail
cd "$(dirname "$0")"
for fig in overview carrier rewrites loop teleport; do
  for theme in light dark; do
    typst compile --input theme="$theme" "$fig.typ" "$fig-$theme.svg"
  done
done
