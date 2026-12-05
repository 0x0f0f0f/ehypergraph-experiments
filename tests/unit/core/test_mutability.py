"""``@immutable_option`` decorator + Carrier ``__copy__`` semantics.

The decorator adds ``immutable: bool = False`` to every mutable Carrier
operation. Default is in-place (additive engine). True forces a shallow
copy first so the original carrier is unchanged.

Per SEMANTICS §14.1, the unchanged carrier is the program and the mutated copy is
the datum.
"""
from __future__ import annotations

import copy
import inspect

from ehyp.core.carrier import Carrier
from ehyp.core._mutability import immutable_option
from ehyp.rewrite import rulestr


def _simple_diagram():
    """A coarity-1 ``x + y`` diagram (one grade-1 cell when interned)."""
    return rulestr("x + y", "x + y").lhs


def test_immutable_kwarg_default_off():
    """Without the kwarg, ``intern`` mutates ``c`` in place (additive)."""
    c = Carrier()
    before = c._store.n_cells_at(1)
    _ = c.intern(_simple_diagram())
    after = c._store.n_cells_at(1)
    assert after > before, "intern should append at least one grade-1 cell"


def test_immutable_kwarg_on_isolates_changes():
    """With ``immutable=True``, ``intern`` returns the wire-id but does NOT
    leak shard rows back into the original carrier."""
    c = Carrier()
    before_g1 = c._store.n_cells_at(1)
    _ = c.intern(_simple_diagram(), immutable=True)
    after_g1 = c._store.n_cells_at(1)
    assert after_g1 == before_g1, "original carrier mutated despite immutable=True"


def test_carrier_copy_shares_matcher_cache():
    """Per SEMANTICS §14.1: matcher_cache is content-addressed by theory_gid, so sharing
    it across copies is safe."""
    c = Carrier()
    c2 = copy.copy(c)
    assert c2.matcher_cache is c.matcher_cache


def test_carrier_copy_shares_doctrine():
    c = Carrier()
    c2 = copy.copy(c)
    assert c2.enrichment is c.enrichment   # frozen value type


def test_carrier_copy_isolates_store():
    """Appends to the copy's store must NOT show up in the original."""
    c = Carrier()
    c.intern(_simple_diagram())
    g1_before = c._store.n_cells_at(1)
    c2 = copy.copy(c)
    c2.intern(rulestr("a + b + c", "a + b + c").lhs)
    # original unchanged
    assert c._store.n_cells_at(1) == g1_before


def test_carrier_copy_isolates_uf():
    """A union in the copy must NOT propagate to the original."""
    c = Carrier()
    w0 = c._uf.fresh()
    w1 = c._uf.fresh()
    c2 = copy.copy(c)
    c2._uf.assert_eq(w0, w1)
    # The copy's UF unifies them, but the original's UF stays disjoint.
    assert c._uf.eq(w0, w1) is False
    assert c2._uf.eq(w0, w1) is True


def test_decorator_preserves_signature_has_immutable_kwarg():
    sig = inspect.signature(Carrier.intern)
    assert "immutable" in sig.parameters
    assert sig.parameters["immutable"].default is False


def test_decorator_is_pure_passthrough_when_immutable_false():
    """The decorator must be transparent when immutable=False — i.e.,
    identical to calling the underlying fn directly."""
    @immutable_option
    def _f(self, x: int) -> int:
        self.tag = x
        return x * 2

    class _Obj:
        tag = -1

    o = _Obj()
    assert _f(o, 7) == 14
    assert o.tag == 7   # in-place mutation visible
