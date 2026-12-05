"""Unit tests for ``SymbolTable`` + ``GidAllocator``."""
from __future__ import annotations

import pytest

from ehyp.core import (
    GRADE_SHIFT,
    MAX_GRADES,
    POS_MASK,
    GidAllocator,
    SymbolTable,
)


class TestSymbolTable:
    def test_intern_roundtrip(self):
        t = SymbolTable()
        a = t.intern("x")
        b = t.intern("x")
        assert a == b

    def test_intern_distinct(self):
        t = SymbolTable()
        assert t.intern("x") != t.intern("y")

    def test_lookup_inverse(self):
        t = SymbolTable()
        for s in ["x", "+", 0, ("ring", "+"), True, 1]:
            assert t.lookup(t.intern(s)) == s

    def test_true_vs_one_distinct(self):
        """``True`` and ``1`` hash the same in Python but are different types."""
        t = SymbolTable()
        assert t.intern(True) != t.intern(1)

    def test_get_without_insert(self):
        t = SymbolTable()
        assert t.get("never_seen") is None
        t.intern("seen")
        assert t.get("seen") is not None

    def test_contains(self):
        t = SymbolTable()
        t.intern("a")
        assert "a" in t
        assert "b" not in t

    def test_len(self):
        t = SymbolTable()
        assert len(t) == 0
        t.intern("a")
        t.intern("b")
        assert len(t) == 2
        t.intern("a")     # idempotent
        assert len(t) == 2

    def test_op_ids_dense_incremental(self):
        """(α) dense incremental: op_ids are 0, 1, 2, …"""
        t = SymbolTable()
        ids = [t.intern(s) for s in ["a", "b", "c", "d"]]
        assert ids == [0, 1, 2, 3]


class TestGidAllocator:
    def test_fresh_monotone_within_grade(self):
        a = GidAllocator()
        gids = [a.fresh(0) for _ in range(5)]
        positions = [a.pos_of(g) for g in gids]
        assert positions == [0, 1, 2, 3, 4]

    def test_grade_of_roundtrip(self):
        a = GidAllocator()
        for k in [0, 1, 5, MAX_GRADES - 1]:
            assert a.grade_of(a.fresh(k)) == k

    def test_pos_of_roundtrip(self):
        a = GidAllocator()
        for k in [0, 1, 5]:
            for _ in range(10):
                gid = a.fresh(k)
                assert a.pos_of(gid) < POS_MASK
                # decode + re-encode round-trips
                decoded = (a.grade_of(gid) << GRADE_SHIFT) | a.pos_of(gid)
                assert decoded == gid

    def test_count_at(self):
        a = GidAllocator()
        a.fresh(2)
        a.fresh(2)
        a.fresh(2)
        assert a.count_at(2) == 3
        assert a.count_at(0) == 0

    def test_grade_out_of_range(self):
        a = GidAllocator()
        with pytest.raises(ValueError):
            a.fresh(MAX_GRADES)
        with pytest.raises(ValueError):
            a.fresh(-1)

    def test_independent_per_grade(self):
        """Different grades have independent position counters."""
        a = GidAllocator()
        for k in range(3):
            for _ in range(3):
                a.fresh(k)
        for k in range(3):
            assert a.count_at(k) == 3

    def test_overflow_raises(self):
        """Force the per-grade counter to POS_MASK to trigger overflow."""
        a = GidAllocator()
        a._pos_counter[5] = POS_MASK
        with pytest.raises(OverflowError):
            a.fresh(5)


def test_module_isolation():
    """``ehyp.core`` must not import discopy/syntax/functors transitively.

    NOTE: This test is best-effort because pytest runs other tests in the same
    process that may legitimately load theories/term/functors as part of their
    own work. We use a SUBPROCESS to get a clean Python interpreter and verify
    that just importing ``ehyp.core`` does NOT pull these in.
    """
    import subprocess
    import sys
    result = subprocess.run(
        [
            sys.executable, "-c",
            "import sys, ehyp.core; "
            "loaded = sorted(k for k in sys.modules if k.startswith('ehyp.')); "
            "print('|'.join(loaded))",
        ],
        capture_output=True, text=True, check=True,
    )
    loaded = result.stdout.strip().split("|")
    leaked = [
        k for k in loaded
        if k.startswith("ehyp.")
        and len(k.split(".")) > 1
        and k.split(".")[1] in {"theories", "term"}
    ]
    leaked += [k for k in loaded if k.startswith("ehyp.functors.")]
    assert leaked == [], f"core leaks: {leaked}"
