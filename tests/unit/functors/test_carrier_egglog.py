"""
``tests/unit/functors/test_carrier_egglog.py`` — egglog emitter + differential oracle.

We treat egglog as a SECOND, INDEPENDENT eqsat engine: for any rule + diagram
pair, our Carrier's verdict on `equiv(lhs, rhs)` must agree with egglog's
verdict on the emitted source. The tests are SKIPPED if the `egglog` binary
isn't on PATH (CI without cargo).
"""
from __future__ import annotations

import pytest

from ehyp.rewrite import equation, vars
from ehyp.rewrite._trace import to_diagram
from ehyp.functors.carrier_egglog import (
    check_egglog_available,
    emit_egglog,
    run_egglog,
)


pytestmark = pytest.mark.skipif(
    not check_egglog_available(),
    reason="egglog CLI not on PATH",
)


# ---------------------------------------------------------------------------
# Source-level shape tests (no subprocess; check we emit valid-looking egglog)
# ---------------------------------------------------------------------------

def test_emit_commutativity_has_datatype_and_rewrite():
    x, y = vars("x y")
    comm = equation(x + y, y + x, name="comm")
    a, b = vars("a b")
    src = emit_egglog([comm], to_diagram(a + b), to_diagram(b + a))
    assert "(datatype T" in src
    assert "(Const String)" in src
    assert "(rewrite" in src
    assert "(check (= lhs rhs))" in src
    assert "(let lhs" in src
    assert "(let rhs" in src


def test_emit_no_rules_still_well_formed():
    a, b = vars("a b")
    src = emit_egglog([], to_diagram(a + b), to_diagram(b + a))
    assert "(check (= lhs rhs))" in src
    assert "(datatype T" in src


# ---------------------------------------------------------------------------
# Differential oracle: emit + actually run egglog, check verdict
# ---------------------------------------------------------------------------

def test_differential_commutativity_holds():
    """a+b ≡ b+a under commutativity: egglog says True."""
    x, y = vars("x y")
    comm = equation(x + y, y + x, name="comm")
    a, b = vars("a b")
    src = emit_egglog([comm], to_diagram(a + b), to_diagram(b + a))
    result = run_egglog(src)
    assert result.verdict is True, f"egglog said {result.verdict}; stderr={result.stderr[:300]}"


def test_differential_no_rules_fails():
    """a+b ≢ b+a without any rule: egglog must say False."""
    a, b = vars("a b")
    src = emit_egglog([], to_diagram(a + b), to_diagram(b + a))
    result = run_egglog(src)
    assert result.verdict is False
    assert result.exit_code != 0


def test_differential_three_terms_congruence():
    """(a+b)+c ≡ (b+a)+c under commutativity — congruence closure."""
    x, y = vars("x y")
    comm = equation(x + y, y + x, name="comm")
    a, b, c = vars("a b c")
    lhs = to_diagram((a + b) + c)
    rhs = to_diagram((b + a) + c)
    src = emit_egglog([comm], lhs, rhs, fuel=20)
    result = run_egglog(src)
    assert result.verdict is True, f"stderr={result.stderr[:300]}"


def test_differential_distinct_constants():
    """a ≢ b egglog says False (constants distinct)."""
    a, b = vars("a b")
    src = emit_egglog([], to_diagram(a), to_diagram(b))
    result = run_egglog(src)
    assert result.verdict is False


# ---------------------------------------------------------------------------
# Carrier ↔ egglog AGREEMENT — the real differential test
# ---------------------------------------------------------------------------

def _carrier_equiv(rule, lhs_d, rhs_d, *, fuel=20) -> bool:
    """Run our Carrier pipeline; return the verdict."""
    from ehyp.core import MONOIDAL, Carrier
    from ehyp.functors import lower, lower_theory, saturate_with_theory
    from ehyp.rewrite import theory

    carrier = Carrier(enrichment=MONOIDAL)
    theory_gid = lower_theory(carrier, theory(rule))
    shared = {}
    out_lhs = lower(carrier, lhs_d, wire_env=shared)
    out_rhs = lower(carrier, rhs_d, wire_env=shared)
    saturate_with_theory(carrier, theory_gid, max_rounds=fuel)
    return carrier._uf.eq(int(out_lhs[0]), int(out_rhs[0]))


def test_differential_carrier_agrees_with_egglog_on_commutativity():
    x, y = vars("x y")
    comm = equation(x + y, y + x, name="comm")
    a, b = vars("a b")
    d_ab = to_diagram(a + b)
    d_ba = to_diagram(b + a)

    carrier_verdict = _carrier_equiv(comm, d_ab, d_ba)
    egglog_verdict = run_egglog(emit_egglog([comm], d_ab, d_ba)).verdict

    assert carrier_verdict == egglog_verdict == True, (
        f"DIFFERENTIAL DISAGREE: carrier={carrier_verdict} egglog={egglog_verdict}"
    )


def test_differential_carrier_agrees_with_egglog_on_congruence():
    x, y = vars("x y")
    comm = equation(x + y, y + x, name="comm")
    a, b, c = vars("a b c")
    lhs = to_diagram((a + b) + c)
    rhs = to_diagram((b + a) + c)

    carrier_verdict = _carrier_equiv(comm, lhs, rhs, fuel=30)
    egglog_verdict = run_egglog(emit_egglog([comm], lhs, rhs, fuel=30)).verdict

    assert carrier_verdict == egglog_verdict == True, (
        f"DIFFERENTIAL DISAGREE: carrier={carrier_verdict} egglog={egglog_verdict}"
    )
