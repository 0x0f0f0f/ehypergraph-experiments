"""The single 'test everything' gate.

One parametrized node per ``(Theorem, config)`` cell of the whole catalog. Each
node runs the atomic engine call once and asserts the cell against the theorem's
ground truth + sparse overrides. SKIP cells (inapplicable backend, unwired
descent) are ``pytest.skip``; known-failing cells (``tests/theories/_xfail.py``)
are ``pytest.xfail`` — everything else must PASS, so a new regression surfaces
immediately as a failing node here.
"""
from __future__ import annotations

import pytest

from tests._theorem import FAIL, SKIP
from tests.theories._xfail import DESCENT_FIRING_GAPS, XFAIL_CELLS


def test_matrix_cell(matrix_cell):
    thm, cfg = matrix_cell
    cell = thm.check(cfg)
    if cell.status == SKIP:
        pytest.skip(cell.reason or "skipped")
    if cell.status == FAIL:
        # A descent firing gap: the structural law is true but the firing engine
        # can't yet reduce it at the opaque rung — a visible xfail, not a silent skip.
        if cfg.run.descent == "opaquify" and thm.name in DESCENT_FIRING_GAPS:
            pytest.xfail(f"descent firing gap: {thm.name} [{cfg.id}]: {cell.reason}")
        if (thm.name, cfg.id) in XFAIL_CELLS:
            pytest.xfail(f"{thm.name} [{cfg.id}]: {cell.reason}")
        pytest.fail(f"{thm.name} [{cfg.id}]: {cell.reason}")
    # PASS — nothing to assert; reaching here IS the pass.
