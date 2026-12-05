#!/usr/bin/env bash
# Set up the Lean 4 toolchain for the experimental functors/carrier_as_proof_lean export:
#   1. elan (Lean toolchain manager)
#   2. the Lean toolchain pinned by the repository-root `lean-toolchain`
#   3. a locally built Lean REPL pinned to that same toolchain
#
# Run it once per machine (or CI container). If lean (at the pinned version) and the local
# REPL are already present, the short-circuit at the top of this file detects that and exits 0
# immediately. scripts/check_lean.py is a standalone Python version of the same detection.
#
# After this, `lean`/`lake` work. `EHYP_LEAN_LIVE=1 pytest tests/functors/carrier_as_proof_lean.py`
# runs the live gate through lean-interact, which needs the olean cache host
# (lakecache.blob.core.windows.net) reachable: lean-interact's `TempRequireProject` runs
# `lake exe cache get` on first use.
#
# Network:
#   - open network: elan installs the toolchain directly from release.lean-lang.org (tried first).
#   - restricted network (e.g. GitHub/PyPI only): release.lean-lang.org is unreachable, so we
#     fall back to pulling the toolchain tarball straight from GitHub releases and linking it.
#
# Why a locally built REPL (step 3): lean-interact 0.11.3 pins the REPL fork
# `augustepoiroux/repl` @ `v1.3.16`, whose newest toolchain tag is `…-v4.30.0-rc2`; there is
# no `…-v4.30.0` (final) tag. We clone the latest REPL tag and rebuild it against the final
# pinned toolchain. Note: the live check in functors/carrier_as_proof_lean does not use this
# REPL yet (it runs lean-interact with its defaults); only this script and check_lean.py read it.
#
# Idempotent: re-running is a cheap no-op once the toolchain + REPL are present.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
PIN="$(tr -d '[:space:]' < "$HERE/../lean-toolchain" 2>/dev/null || echo 'leanprover/lean4:v4.30.0')"
VER="${PIN##*:}"                       # e.g. v4.30.0
NUM="${VER#v}"                         # e.g. 4.30.0
PYTHON="${PYTHON:-.venv/bin/python}"
# The REPL fork tag to build from: lean-interact 0.11.3's repl_rev is v1.3.16; its newest
# toolchain tag is rc2. We clone that, then override its lean-toolchain to the final ${PIN}.
REPL_TAG="${REPL_TAG:-v1.3.16_lean-toolchain-v4.30.0-rc2}"
REPL_GIT="${REPL_GIT:-https://github.com/augustepoiroux/repl}"
# Same default and override as scripts/check_lean.py (DEFAULT_REPL_DIR).
REPL_DIR="${EHYP_LEAN_REPL:-$HOME/.cache/ehyp/lean-repl}"

export PATH="$HOME/.elan/bin:$PATH"

# ── 0. short-circuit when already set up ────────────────────────────────────────────────
# Skip the whole install/rebuild when all of these hold:
#   - `lean` on PATH (system or elan-shimmed)
#   - it reports the PIN version (full match — defends against stale system installs)
#   - the local REPL binary is already built at $REPL_DIR
#
# To force a fresh setup (e.g. recovering from a corrupted cache) set
# EHYP_FORCE_LEAN_SETUP=1.
if [ "${EHYP_FORCE_LEAN_SETUP:-0}" != "1" ] \
   && command -v lean >/dev/null 2>&1 \
   && lean --version 2>/dev/null | grep -q "$NUM" \
   && [ -x "$REPL_DIR/.lake/build/bin/repl" ]; then
  echo ">> lean ($NUM) + local REPL ($REPL_DIR) already present — skipping setup"
  lean --version
  exit 0
fi

# ── 1. elan ────────────────────────────────────────────────────────────────────────────
if ! command -v elan >/dev/null 2>&1; then
  echo ">> installing elan (GitHub-hosted installer)"
  curl -fsSL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -o /tmp/elan-init.sh
  sh /tmp/elan-init.sh -y --default-toolchain none || true
fi

# ── 2. Lean toolchain pinned by the root lean-toolchain ─────────────────────────────────
if elan toolchain list 2>/dev/null | grep -q "$VER"; then
  echo ">> toolchain ${VER} already installed"
elif elan toolchain install "$PIN" >/dev/null 2>&1; then
  echo ">> installed ${PIN} via elan (release.lean-lang.org reachable)"
else
  echo ">> elan-direct install failed (metadata host blocked?) — GitHub-direct tarball fallback"
  ASSET="lean-${NUM}-linux.tar.zst"
  URL="https://github.com/leanprover/lean4/releases/download/${VER}/${ASSET}"
  echo ">> downloading ${URL}"
  curl -fsSL -o /tmp/lean-tc.tar.zst "$URL"
  "$PYTHON" -c "import zstandard" 2>/dev/null || uv pip install --python "$PYTHON" zstandard
  rm -rf /tmp/lean-tc && mkdir -p /tmp/lean-tc
  "$PYTHON" -c "import zstandard,sys; zstandard.ZstdDecompressor().copy_stream(open('/tmp/lean-tc.tar.zst','rb'), sys.stdout.buffer)" \
    | tar -xf - -C /tmp/lean-tc
  TCDIR="$(find /tmp/lean-tc -maxdepth 1 -mindepth 1 -type d | head -1)"
  # Link under the *distributable* name elan expects (`/`->`--`, `:`->`---`) so a
  # `lean-toolchain` file pinning ${PIN} resolves locally without hitting the blocked host.
  CANON="leanprover--lean4---${VER}"
  if [ ! -e "$HOME/.elan/toolchains/$CANON" ]; then
    ln -sfn "$TCDIR" "$HOME/.elan/toolchains/$CANON"
    echo ">> linked GitHub-direct toolchain as '$CANON' -> $TCDIR"
  fi
fi
elan default "$PIN" >/dev/null 2>&1 || true

# ── 3. local REPL built against the final pinned toolchain ──────────────────────────────
if [ -x "$REPL_DIR/.lake/build/bin/repl" ]; then
  echo ">> local REPL already built at $REPL_DIR"
else
  echo ">> building local REPL ($REPL_TAG, retoolchained to $PIN) at $REPL_DIR"
  rm -rf "$REPL_DIR"
  mkdir -p "$(dirname "$REPL_DIR")"
  git clone --depth 1 --branch "$REPL_TAG" "$REPL_GIT" "$REPL_DIR"
  echo "$PIN" > "$REPL_DIR/lean-toolchain"   # override the fork's rc2 pin with the final pin
  ( cd "$REPL_DIR" && lake build )
fi

echo ">> versions:"
lean --version
lake --version
echo ">> local REPL: $REPL_DIR (lean-toolchain: $(cat "$REPL_DIR/lean-toolchain"))"
echo ">> set EHYP_LEAN_LIVE=1 to run the live gate"
