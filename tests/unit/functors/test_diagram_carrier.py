"""Unit tests for diagram_carrier (lowering functor)."""
from __future__ import annotations


from discopy.monoidal import Box, Id, Ty

from ehyp.core import Carrier
from ehyp.functors.diagram_carrier import (
    lower, lower_rule, lower_theory,
)
from ehyp.rewrite import equation, theory, vars
from ehyp.rewrite._trace import to_diagram


class TestLowerIdentity:
    def test_lower_empty_diagram_returns_empty_frame(self):
        c = Carrier()
        empty_ty = Ty()
        # An identity on the unit type.
        diagram = Id(empty_ty)
        frame = lower(c, diagram)
        assert frame.shape == (0,)

    def test_lower_id_one_wire(self):
        c = Carrier()
        X = Ty("X")
        diagram = Id(X)
        frame = lower(c, diagram)
        # Single wire passing through.
        assert frame.shape == (1,)


class TestLowerBox:
    def test_single_box_interns_one_cell(self):
        c = Carrier()
        X, Y = Ty("X"), Ty("Y")
        f = Box("f", X, Y)
        n_before = c._store.n_cells_at(1)
        lower(c, f)
        assert c._store.n_cells_at(1) == n_before + 1

    def test_sequential_composition(self):
        """lower(f >> g) interns BOTH f and g."""
        c = Carrier()
        X, Y, Z = Ty("X"), Ty("Y"), Ty("Z")
        f = Box("f", X, Y)
        g = Box("g", Y, Z)
        composed = f >> g
        lower(c, composed)
        # Two cells interned.
        assert c._store.n_cells_at(1) == 2


class TestLowerSharedEnv:
    def test_shared_env_reuses_wires_for_same_varty(self):
        """Two diagrams sharing VarTy names through wire_env should get
        the same wire ids."""
        c = Carrier()
        x = vars("x")
        d1 = to_diagram(x)
        d2 = to_diagram(x)
        env: dict = {}
        f1 = lower(c, d1, wire_env=env)
        f2 = lower(c, d2, wire_env=env)
        # Same VarTy name → same wire.
        assert f1[0] == f2[0]

    def test_no_shared_env_gets_fresh_wires(self):
        """Without env, each lower call allocates fresh wires."""
        c = Carrier()
        x = vars("x")
        d1 = to_diagram(x)
        d2 = to_diagram(x)
        f1 = lower(c, d1)
        f2 = lower(c, d2)
        assert f1[0] != f2[0]


class TestLowerRule:
    def test_lower_rule_creates_grade2_cell(self):
        """A lowered rule appears at grade 2."""
        c = Carrier()
        x, y = vars("x y")
        r = equation(x + y, y + x, name="comm")
        gid = lower_rule(c, r)
        assert gid >> 56 == 2
        assert c._store.n_cells_at(2) == 1

    def test_lower_rule_shares_vars_across_lhs_rhs(self):
        """The same VarTy `?x` on lhs and rhs ends up at the SAME wire id."""
        c = Carrier()
        x, y = vars("x y")
        r = equation(x + y, y + x, name="comm")
        lower_rule(c, r)
        # Both `+` cells (lhs and rhs of rule) live in the `+` shard.
        # Their srcs are permutations: [wx, wy] and [wy, wx].
        plus_id = c._store.symbols.get("+")
        shape = c._store.view_shard((1, 2, 1, plus_id))
        srcs = [tuple(int(w) for w in shape.src[k]) for k in range(shape.K)]
        # Both must use the SAME set of wires (just swapped order).
        assert sorted(srcs[0]) == sorted(srcs[1])


class TestLowerTheory:
    """``lower_theory`` emits a grade-3 ``theory_set`` cell and
    returns a single int (the theory cell gid), not a list of rule gids."""

    def test_lower_theory_returns_theory_gid(self):
        c = Carrier()
        x, y = vars("x y")
        r1 = equation(x + y, y + x, name="comm")
        r2 = equation(x * y, y * x, name="comm_mul")
        t = theory(r1, r2)
        theory_gid = lower_theory(c, t)
        # Single int (grade-3 cell), not a list.
        assert isinstance(theory_gid, int)
        # gid is tagged at grade 3.
        assert theory_gid >> 56 == 3
        # Carrier has exactly one grade-3 cell.
        assert c._store.n_cells_at(3) == 1
        # Both rule cells exist at grade-2.
        assert c._store.n_cells_at(2) == 2

    def test_lower_theory_idempotent_via_alpha_rename(self):
        """Pre-renamed theory should produce the same grade-3 cell shape."""
        from ehyp.rewrite import alpha_rename
        x, y = vars("x y")
        r1 = equation(x + y, y + x, name="comm")
        t1 = theory(r1)
        t2 = alpha_rename(theory(r1))
        c1 = Carrier()
        c2 = Carrier()
        g1 = lower_theory(c1, t1)
        g2 = lower_theory(c2, t2)
        assert g1 >> 56 == 3 and g2 >> 56 == 3
        # Both have exactly one grade-3 cell.
        assert c1._store.n_cells_at(3) == c2._store.n_cells_at(3) == 1

    def test_lower_theory_immutable_returns_pair(self):
        c = Carrier()
        before_grade3 = c._store.n_cells_at(3)
        x, y = vars("x y")
        r1 = equation(x + y, y + x, name="comm")
        t = theory(r1)
        new_c, gid = lower_theory(c, t, immutable=True)
        assert new_c is not c
        assert isinstance(gid, int)
        assert c._store.n_cells_at(3) == before_grade3   # original untouched
        assert new_c._store.n_cells_at(3) == before_grade3 + 1
