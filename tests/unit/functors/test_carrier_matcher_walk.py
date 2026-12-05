"""``walk_theory_cell`` decodes a grade-3 theory cell into a flat
``TheoryWalk``."""
from __future__ import annotations

from ehyp.core import Carrier
from ehyp.functors import lower_theory
from ehyp.functors.carrier_matcher import (
    RuleWalk, TheoryWalk, walk_theory_cell,
)
from ehyp.rewrite import rulestr, theory


def _build_with_theory(*rules):
    c = Carrier()
    t = theory(*rules)
    theory_gid = lower_theory(c, t)
    return c, theory_gid


def test_walk_returns_theory_walk():
    c, theory_gid = _build_with_theory(rulestr("x + y", "y + x", name="comm"))
    walk = walk_theory_cell(c, theory_gid)
    assert isinstance(walk, TheoryWalk)
    assert walk.theory_gid == theory_gid
    assert len(walk.rules) == 1
    assert isinstance(walk.rules[0], RuleWalk)


def test_walk_identifies_variables():
    c, theory_gid = _build_with_theory(rulestr("x + y", "y + x", name="comm"))
    walk = walk_theory_cell(c, theory_gid)
    rw = walk.rules[0]
    # n_in=2 → two var names on the LHS conjunct.
    assert len(rw.lhs_conjuncts) == 1
    assert len(rw.lhs_conjuncts[0].var_names) == 2


def test_walk_two_rule_theory():
    c, theory_gid = _build_with_theory(
        rulestr("x + y", "y + x", name="comm_plus"),
        rulestr("x * y", "y * x", name="comm_mul"),
    )
    walk = walk_theory_cell(c, theory_gid)
    assert len(walk.rules) == 2
    sigs = {rw.lhs_conjuncts[0].shard_sig for rw in walk.rules}
    # Two different op_ids ⇒ two distinct shard signatures.
    assert len(sigs) == 2


def test_walk_decodes_depth2_term_tree():
    """A depth-2 LHS `(x+y)+z` decodes to TWO conjuncts joined on the interior
    wire: the root `+(?i,?z)` and the inner `+(?x,?y)`, with
    `root.var_names[0] == inner.out_name` (the join edge). Root-first so
    `conjuncts[0]` is the seed shard."""
    c, theory_gid = _build_with_theory(
        rulestr("(x + y) + z", "x + (y + z)", name="assoc"),
    )
    walk = walk_theory_cell(c, theory_gid)
    rw = walk.rules[0]
    assert len(rw.lhs_conjuncts) == 2
    root, inner = rw.lhs_conjuncts[0], rw.lhs_conjuncts[1]
    assert root.out_name == "?root"
    # The interior join: the root's first slot is the inner conjunct's output.
    assert root.var_names[0] == inner.out_name
    assert root.var_names[0].startswith("?i")
    # The other slots are genuine leaf variables.
    assert root.var_names[1].startswith("?v")
    assert all(n.startswith("?v") for n in inner.var_names)


def test_walk_comm_stays_single_conjunct():
    """Depth-1 `x+y` (comm) stays exactly ONE conjunct — the recursion must not
    over-split a flat rule."""
    c, theory_gid = _build_with_theory(rulestr("x + y", "y + x", name="comm"))
    rw = walk_theory_cell(c, theory_gid).rules[0]
    assert len(rw.lhs_conjuncts) == 1
    assert rw.lhs_conjuncts[0].out_name == "?root"



def test_walk_coarity_gt1_decodes_port_indexed_cq():
    """COARITY>1: a Frobenius cocommutativity rule `Spider(1,2);Swap == Spider(1,2)`
    decodes to a port-indexed CQ (not a tree). Each multi-output cell names BOTH
    output ports in ``out_names``; the swap's inputs join the spider's TWO outputs
    (NOT a spurious leaf — the coarity-1 walk's bug); the only LHS leaf is the
    single shared input wire; the output FRAMES (``lhs_root_names`` /
    ``rhs_root_names``) are length-2 and equated leg-wise."""
    import discopy.frobenius as fr

    from ehyp.rewrite import bind
    R = bind(fr)
    sp = fr.Spider(1, 2, fr.Ty("A"))
    sw = fr.Swap(fr.Ty("A"), fr.Ty("A"))
    c = Carrier()
    gid = lower_theory(c, R.theory(R.equation(sp >> sw, sp, name="cocomm")))
    rw = walk_theory_cell(c, gid).rules[0]

    # Two LHS conjuncts: the swap (n_in=2,n_out=2) and the spider (n_in=1,n_out=2).
    assert len(rw.lhs_conjuncts) == 2
    swap_c = next(cj for cj in rw.lhs_conjuncts if cj.shard_sig[1] == 2)
    spider_c = next(cj for cj in rw.lhs_conjuncts if cj.shard_sig[1] == 1)
    assert len(swap_c.out_names) == 2 and len(spider_c.out_names) == 2
    # The swap's inputs ARE the spider's two outputs (the multi-output join).
    assert set(swap_c.var_names) == set(spider_c.out_names)
    # Output frames are length-2 (coarity 2) and equated leg-wise by position.
    assert len(rw.lhs_root_names) == 2 and len(rw.rhs_root_names) == 2
    # Exactly ONE LHS leaf (the shared input wire) — no spurious multi-output leaf.
    produced = {nm for cj in rw.lhs_conjuncts for nm in cj.out_names}
    leaves = {nm for cj in rw.lhs_conjuncts for nm in cj.var_names
              if nm not in produced}
    assert len(leaves) == 1
