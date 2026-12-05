"""Unit tests for the per-shard ``BatchHashcons``."""
from __future__ import annotations

import numpy as np
import pytest

from ehyp.core import BatchHashcons


def _key(*xs) -> np.ndarray:
    return np.array(xs, dtype=np.int64)


def _batch(*keys) -> np.ndarray:
    return np.vstack([np.array(k, dtype=np.int64) for k in keys])


class TestSingleInsert:
    def test_roundtrip(self):
        t = BatchHashcons(n_slots=3)
        keys = _batch([1, 2, 3])
        gids = t.intern_batch(keys)
        assert len(gids) == 1
        assert t.get(_key(1, 2, 3)) == gids[0]

    def test_lookup_miss(self):
        t = BatchHashcons(n_slots=3)
        assert t.get(_key(99, 99, 99)) is None

    def test_size_increments(self):
        t = BatchHashcons(n_slots=2)
        t.intern_batch(_batch([1, 2]))
        assert t.size == 1
        t.intern_batch(_batch([3, 4]))
        assert t.size == 2


class TestBatchInsert:
    def test_distinct_keys_distinct_gids(self):
        t = BatchHashcons(n_slots=2)
        keys = _batch([1, 1], [2, 2], [3, 3])
        gids = t.intern_batch(keys)
        assert len(set(gids.tolist())) == 3

    def test_duplicate_in_batch(self):
        """Two identical keys in one batch share a gid."""
        t = BatchHashcons(n_slots=2)
        keys = _batch([1, 1], [2, 2], [1, 1])
        gids = t.intern_batch(keys)
        assert gids[0] == gids[2]
        assert gids[0] != gids[1]

    def test_hashcons_hit(self):
        """Second intern of same key returns same gid."""
        t = BatchHashcons(n_slots=2)
        g1 = t.intern_batch(_batch([5, 7]))[0]
        g2 = t.intern_batch(_batch([5, 7]))[0]
        assert g1 == g2


class TestCollisionHandling:
    def test_many_keys_no_loss(self):
        """1000 random keys → all round-trip via get()."""
        t = BatchHashcons(n_slots=3)
        rng = np.random.default_rng(42)
        keys = rng.integers(0, 10000, size=(1000, 3), dtype=np.int64)
        # Dedup the keys array first so we know the expected number of distinct.
        seen = {tuple(k.tolist()) for k in keys}
        gids = t.intern_batch(keys)
        assert t.size == len(seen)
        # Every key should look up the gid we got back.
        for i, k in enumerate(keys):
            assert t.get(k) == gids[i]


class TestGrow:
    def test_grow_on_load_factor(self):
        """Insert > initial capacity * 0.7 → table grows; lookups still work."""
        t = BatchHashcons(n_slots=2, initial_capacity=8)
        # Force grow.
        keys = _batch(*[[i, i] for i in range(20)])
        gids = t.intern_batch(keys)
        assert t.capacity >= 32        # grew at least once
        # Every key still looks up.
        for i in range(20):
            assert t.get(_key(i, i)) == gids[i]

    def test_capacity_grows_by_doubling(self):
        t = BatchHashcons(n_slots=1, initial_capacity=4)
        cap_before = t.capacity
        # Insert enough to force grow.
        for i in range(100):
            t.intern_batch(_batch([i]))
        assert t.capacity > cap_before
        # Capacity should be a power of 2 (doubling).
        assert t.capacity & (t.capacity - 1) == 0


class TestValidation:
    def test_invalid_n_slots(self):
        with pytest.raises(ValueError):
            BatchHashcons(n_slots=0)
        with pytest.raises(ValueError):
            BatchHashcons(n_slots=-1)

    def test_wrong_key_shape_raises(self):
        t = BatchHashcons(n_slots=3)
        with pytest.raises(ValueError):
            t.intern_batch(_batch([1, 2]))   # 2 slots, expected 3
        with pytest.raises(ValueError):
            t.get(_key(1, 2))               # 2 slots, expected 3
