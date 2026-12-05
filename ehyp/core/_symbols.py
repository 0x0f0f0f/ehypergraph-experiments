"""
``ehyp.core._symbols`` — SymbolTable + GidAllocator + grade-axis.

# === SYMBOL TABLE + GRADE-AXIS ALLOCATOR ===
# Per-Carrier scope (not global); Carrier.union remaps op_ids by symbol equality.
# Tagged gid = 8 bits grade | 56 bits pos. MAX_GRADES = 16.
# Numba hash table ported from the predecessor prototype's (not published)
# batch hashcons (good batch properties).
# Op_id allocator: dense incremental — simpler + faster than hash-stable.
# Possible extensions (not implemented): an FNV-hash allocator for cross-run op-id
# stability; a CAS loop on ``_next_op_id`` for parallel intern (current impl is
# single-threaded).
# Cite: no Python in hot loops (ARCHITECTURE.md §4.1);
#       SEMANTICS.md §3.2 (columnar store); ARCHITECTURE.md (one carrier, self-contained).

Roles (SEMANTICS §14.1):
  - PROGRAM: ``SymbolTable.intern`` names a symbol.
  - DATUM:   the ``int64 ↔ Hashable`` bidirectional table.
  - PROOF:   op_ids appear in proof-step rows; ``verify_proof`` reads the SymbolTable to
             recover original symbols for Lean export.
"""
from __future__ import annotations

from typing import Hashable

import numpy as np


# [DEF] Tagged-gid layout (8-bit grade prefix | 56-bit position).
MAX_GRADES: int = 16
"""Maximum number of grades. 8-bit prefix would allow 256 but realistic
workloads are dim ≤ 4 (programs); 16 is generous + leaves 60 bits for pos."""

GRADE_SHIFT: int = 56
"""How many bits we shift the grade into the top of an int64 gid."""

POS_MASK: int = (1 << GRADE_SHIFT) - 1
"""Mask isolating the position-in-arena from a tagged gid (low 56 bits)."""


class SymbolTable:
    """``Hashable → int64`` interner with inverse lookup.

    Per-Carrier scope (not global). ``Carrier.union(other)``
    remaps op_ids by symbol equality at merge time.

    Algorithm:
      * (α) **dense incremental int64** — every interned symbol gets the next
        free int64. Simple and fast; no collision verify on hot path.
      * For hot-path batches (the matcher returns many new op_ids per round),
        a numba table could mirror the Python dict (as in the predecessor
        prototype's batch hashcons). For now only the Python-dict mirror exists.

    [DEF] interner round-trip: ``lookup(intern(s)) == s`` for any hashable ``s``.
    """

    __slots__ = ("_py_table", "_reverse_table", "_next_op_id")

    def __init__(self) -> None:
        self._py_table: dict[Hashable, int] = {}
        self._reverse_table: list[Hashable] = []
        self._next_op_id: int = 0

    def intern(self, sym: Hashable) -> int:
        """Get the op_id for ``sym``; allocate a new one if first-seen.

        Keys by ``(type(sym), sym)`` so ``True`` (== ``1`` in Python equality
        but ``hash(True) == hash(1)``) is distinguished from the integer ``1``
        when types differ.
        """
        key = (type(sym), sym)
        try:
            return self._py_table[key]
        except KeyError:
            op_id = self._next_op_id
            self._next_op_id += 1
            self._py_table[key] = op_id
            self._reverse_table.append(sym)
            return op_id

    def get(self, sym: Hashable) -> int | None:
        """Lookup without insert. Returns the op_id or ``None``."""
        return self._py_table.get((type(sym), sym))

    def lookup(self, op_id: int) -> Hashable:
        """Recover the original symbol from an op_id. Raises ``IndexError`` on
        unknown op_id (caller bug)."""
        return self._reverse_table[op_id]

    def __len__(self) -> int:
        return self._next_op_id

    def __contains__(self, sym: Hashable) -> bool:
        return (type(sym), sym) in self._py_table


class GidAllocator:
    """Per-grade monotone int64 counter + tagged-gid encoder.

    [DEF] tagged-gid encoding: ``gid = (grade << GRADE_SHIFT) | pos``.

    Categorically: tagged-gid is the coproduct injection ``⨆_grade ℕ_pos ↪ ℤ``;
    ``grade_of`` / ``pos_of`` are the projections.
    """

    __slots__ = ("_pos_counter",)

    def __init__(self) -> None:
        self._pos_counter: np.ndarray = np.zeros(MAX_GRADES, dtype=np.int64)

    def fresh(self, grade: int) -> int:
        """Return a new tagged gid at ``grade``; bump the per-grade counter.

        Raises ``OverflowError`` if the per-grade counter overflows POS_MASK
        (the 56-bit position space). At ~10^18 cells per grade this is a
        theoretical concern only; reachable workloads are far smaller.
        """
        if grade < 0 or grade >= MAX_GRADES:
            raise ValueError(f"grade out of range [0, {MAX_GRADES}): {grade}")
        pos = int(self._pos_counter[grade])
        if pos >= POS_MASK:
            raise OverflowError(
                f"grade {grade} exhausted POS_MASK ({POS_MASK}); "
                "increase GRADE_SHIFT or shard by sub-grade"
            )
        self._pos_counter[grade] = pos + 1
        return (grade << GRADE_SHIFT) | pos

    @staticmethod
    def grade_of(gid: int) -> int:
        """Extract the grade from a tagged gid (high 8 bits)."""
        return gid >> GRADE_SHIFT

    @staticmethod
    def pos_of(gid: int) -> int:
        """Extract the position-in-arena from a tagged gid (low 56 bits)."""
        return gid & POS_MASK

    def count_at(self, grade: int) -> int:
        """How many gids have been allocated at ``grade`` so far."""
        return int(self._pos_counter[grade])


__all__ = [
    "SymbolTable", "GidAllocator",
    "MAX_GRADES", "POS_MASK", "GRADE_SHIFT",
]
