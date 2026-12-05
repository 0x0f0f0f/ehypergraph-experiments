"""
``ehyp.core._hashcons`` — per-shard numba hashcons.

# === PER-SHARD NUMBA HASHCONS ===
# Open-addressing int64 table, FNV-1a-mixed key, linear probing, verify-on-collision.
# Algorithm ported from the predecessor prototype's (not published) batch hashcons.
#
# Key generalised from (op, *args) to (grade, op, n_in, n_out, canon(src…),
# canon(tgt…)). Per-shard scope (not global): one table per
# (grade, n_in, n_out, op) shard.
#
# Hashcons-as-structural-dedup is the Cartesian collapse (classic e-graphs are the
# cartesian tier of the carrier). Staging dedup uses this only for byte-identical rows;
# REBUILD is where doctrine-aware canonicalization decides what to merge.
#
# Possible optimisation (not implemented): run hashcons-as-CC at staging time when
# doctrine.tier ∈ {SAFE/CART}.
# Cite: no Python in hot loops (ARCHITECTURE.md §4.1);
#       SEMANTICS.md §3.2 (columnar store), §10.4 (intern as free extension).

Roles (SEMANTICS §14.1):
  - PROGRAM: ``intern`` names a program fragment.
  - DATUM:   the int64 hash-table backing array; keys = canonical row tuples; values = gid.
  - PROOF:   byte-identical rows return the same gid; doctrine-aware identification
             happens at REBUILD, not here.
"""
from __future__ import annotations

import numba
import numpy as np


# Sentinel for empty slots. Real gids are non-negative.
_EMPTY = np.int64(-1)


@numba.njit(cache=True, inline="always")
def _fnv1a_step(h: np.int64, x: np.int64) -> np.int64:
    """FNV-1a step over one int64; mixes via XOR + prime multiply."""
    h = h ^ x
    h = (h * np.int64(1099511628211)) & np.int64(0x7FFFFFFFFFFFFFFF)
    return h


@numba.njit(cache=True)
def _hash_key(key):
    """FNV-1a-mixed hash over the int64[K] key. Numba-compatible."""
    h = np.int64(0xCBF29CE484222325 & 0x7FFFFFFFFFFFFFFF)
    for i in range(key.shape[0]):
        h = _fnv1a_step(h, key[i])
    return h


@numba.njit(cache=True)
def _keys_equal(table_keys, slot, key, n_slots):
    """Compare slot's key (row of table_keys) against ``key``."""
    for i in range(n_slots):
        if table_keys[slot, i] != key[i]:
            return False
    return True


@numba.njit(cache=True)
def _probe_slot(table_keys, used, key, n_slots, capacity):
    """Linear-probe to find ``key``'s slot (existing or first empty).

    Returns ``(slot, exists)``.
    """
    h = _hash_key(key)
    slot = int(h % capacity)
    while True:
        if not used[slot]:
            return slot, False
        if _keys_equal(table_keys, slot, key, n_slots):
            return slot, True
        slot = (slot + 1) % capacity


@numba.njit(cache=True)
def _intern_batch_kernel(
    table_keys, table_vals, used, capacity,
    keys, alloc_start, results,
):
    """Batch intern: for each key in ``keys``, look up or allocate.

    ``alloc_start`` = the next free gid; we bump it on insert.
    Returns the new ``alloc_start`` after all inserts.
    """
    n = keys.shape[0]
    n_slots = keys.shape[1]
    cur_alloc = alloc_start
    for i in range(n):
        key = keys[i]
        slot, exists = _probe_slot(table_keys, used, key, n_slots, capacity)
        if exists:
            results[i] = table_vals[slot]
        else:
            for j in range(n_slots):
                table_keys[slot, j] = key[j]
            table_vals[slot] = cur_alloc
            used[slot] = True
            results[i] = cur_alloc
            cur_alloc += 1
    return cur_alloc


class BatchHashcons:
    """Per-shard hashcons table.

    Open-addressing, FNV-1a-mixed key, linear probing, verify-on-collision.
    Grows by doubling when load factor exceeds 0.7.

    [DEF] key shape: ``int64[K, n_slots]`` where ``n_slots`` is fixed at
    construction (one entry per shard slot — typically n_in + n_out + a few
    metadata slots).
    """

    def __init__(self, n_slots: int, initial_capacity: int = 64) -> None:
        if n_slots <= 0:
            raise ValueError("n_slots must be positive")
        self._n_slots = n_slots
        self._capacity = initial_capacity
        self._table_keys = np.zeros((initial_capacity, n_slots), dtype=np.int64)
        self._table_vals = np.full(initial_capacity, _EMPTY, dtype=np.int64)
        self._used = np.zeros(initial_capacity, dtype=np.bool_)
        self._size = 0
        self._next_gid = 0

    @property
    def n_slots(self) -> int:
        return self._n_slots

    @property
    def capacity(self) -> int:
        return self._capacity

    @property
    def size(self) -> int:
        return self._size

    def _grow(self) -> None:
        old_keys = self._table_keys
        old_vals = self._table_vals
        old_used = self._used
        new_cap = self._capacity * 2
        self._capacity = new_cap
        self._table_keys = np.zeros((new_cap, self._n_slots), dtype=np.int64)
        self._table_vals = np.full(new_cap, _EMPTY, dtype=np.int64)
        self._used = np.zeros(new_cap, dtype=np.bool_)
        # Rehash all entries.
        for slot in range(old_used.shape[0]):
            if old_used[slot]:
                key = old_keys[slot]
                gid = old_vals[slot]
                # Re-probe in the NEW table; we know it doesn't exist.
                new_slot, _ = _probe_slot(
                    self._table_keys, self._used, key,
                    self._n_slots, self._capacity,
                )
                for j in range(self._n_slots):
                    self._table_keys[new_slot, j] = key[j]
                self._table_vals[new_slot] = gid
                self._used[new_slot] = True

    def intern_batch(self, keys: np.ndarray, gid_start: int | None = None) -> np.ndarray:
        """Batch intern. ``keys`` is ``int64[K, n_slots]``. Returns ``int64[K]``
        of gids. If a key was new, allocates the next gid; if existing, returns
        the stored gid.

        ``gid_start``: if given, override the next-alloc counter. Otherwise uses
        the table's internal counter (dense incremental within the shard).
        """
        if keys.ndim != 2 or keys.shape[1] != self._n_slots:
            raise ValueError(
                f"keys shape {keys.shape} != (K, {self._n_slots})"
            )
        keys = np.ascontiguousarray(keys, dtype=np.int64)
        # Grow if load would exceed 0.7 after this batch.
        if (self._size + keys.shape[0]) * 10 > self._capacity * 7:
            while (self._size + keys.shape[0]) * 10 > self._capacity * 7:
                self._grow()
        alloc_start = gid_start if gid_start is not None else self._next_gid
        results = np.empty(keys.shape[0], dtype=np.int64)
        new_alloc = _intern_batch_kernel(
            self._table_keys, self._table_vals, self._used, self._capacity,
            keys, alloc_start, results,
        )
        if gid_start is None:
            self._next_gid = int(new_alloc)
        # Update size with the number of newly-inserted entries.
        n_new = int(new_alloc) - int(alloc_start)
        self._size += n_new
        return results

    def get(self, key: np.ndarray) -> int | None:
        """Lookup without insert. Returns the gid or None."""
        if key.shape != (self._n_slots,):
            raise ValueError(f"key shape {key.shape} != ({self._n_slots},)")
        key = np.ascontiguousarray(key, dtype=np.int64)
        slot, exists = _probe_slot(
            self._table_keys, self._used, key,
            self._n_slots, self._capacity,
        )
        if exists:
            return int(self._table_vals[slot])
        return None


__all__ = ["BatchHashcons"]
