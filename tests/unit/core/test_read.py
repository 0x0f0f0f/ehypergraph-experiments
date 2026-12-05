"""Unit tests for the matcher cache plug + READ entry.

Core stays plan-ADT-free: rule planning lives entirely in the matcher functor
(``functors/carrier_matcher``); core only holds the ``MatcherCache`` plug.
"""
from __future__ import annotations

import pytest

from ehyp.core import MatcherCache


class TestMatcherCache:
    def test_unwired_raises(self):
        cache = MatcherCache()
        with pytest.raises(NotImplementedError, match="matcher-unwired"):
            cache[42]

    def test_set_and_get(self):
        cache = MatcherCache()
        cache[42] = lambda carrier: "result"
        assert cache[42] is not None
        assert 42 in cache
