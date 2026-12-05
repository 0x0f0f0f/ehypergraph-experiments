"""End-to-end pipeline tests: user-syntax → carrier → saturate → equiv."""
from __future__ import annotations

from ehyp.core import Carrier, MONOIDAL
from ehyp.functors import (
    extract_diagram,
    lower,
    lower_theory,
    saturate_with_theory,
)
from ehyp.rewrite import equation, theory, vars
from ehyp.rewrite._trace import to_diagram


def _fresh_carrier_with_comm():
    """Helper: builds a carrier with `a+b` and `b+a` interned + comm theory
    lowered. Returns (carrier, theory_gid, out_ab, out_ba)."""
    c = Carrier(enrichment=MONOIDAL)
    x, y = vars("x y")
    comm = equation(x + y, y + x, name="comm")
    theory_gid = lower_theory(c, theory(comm))
    a, b = vars("a b")
    d_ab, d_ba = to_diagram(a + b), to_diagram(b + a)
    env: dict = {}
    out_ab = lower(c, d_ab, wire_env=env)
    out_ba = lower(c, d_ba, wire_env=env)
    return c, theory_gid, int(out_ab[0]), int(out_ba[0])


class TestEndToEnd:
    def test_commutativity_merges_outputs(self):
        c, theory_gid, out_ab, out_ba = _fresh_carrier_with_comm()
        assert not c._uf.eq(out_ab, out_ba)
        stats = saturate_with_theory(c, theory_gid)
        assert stats["reached_fp"] is True
        assert c._uf.eq(out_ab, out_ba)

    def test_congruence_propagates(self):
        """(a+b)+c and (b+a)+c should also become equivalent after saturate
        via REBUILD's congruence closure propagation."""
        c, theory_gid, _, _ = _fresh_carrier_with_comm()
        # Add (a+b)+c and (b+a)+c, sharing wires with a, b.
        a, b, cc = vars("a b cc")
        d_abc = to_diagram((a + b) + cc)
        d_bac = to_diagram((b + a) + cc)
        env: dict = {}
        out_abc = lower(c, d_abc, wire_env=env)
        out_bac = lower(c, d_bac, wire_env=env)
        saturate_with_theory(c, theory_gid)
        assert c._uf.eq(int(out_abc[0]), int(out_bac[0]))

    def test_saturate_reaches_fixpoint(self):
        c, theory_gid, _, _ = _fresh_carrier_with_comm()
        stats = saturate_with_theory(c, theory_gid)
        assert stats["reached_fp"] is True
        # rounds is small (≤ 3 for this case).
        assert stats["rounds"] <= 5

    def test_extract_returns_discopy_diagram(self):
        c, theory_gid, out_ab, _ = _fresh_carrier_with_comm()
        saturate_with_theory(c, theory_gid)
        result = extract_diagram(c, out_ab)
        # discopy Diagram (Box, Id, or composed).
        assert hasattr(result, "dom")
        assert hasattr(result, "cod")

    def test_no_theory_no_merges(self):
        """Carrier with no theory armed → saturate does only canonizer +
        congruence, fires no rule (0 matches), reaches fixpoint."""
        c = Carrier(enrichment=MONOIDAL)
        a, b = vars("a b")
        lower(c, to_diagram(a + b))
        _rounds, matches, reached_fp = c.saturate(fuel=8)
        assert matches == 0
        assert reached_fp is True
