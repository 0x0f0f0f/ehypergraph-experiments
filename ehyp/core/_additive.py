"""
``ehyp.core._additive`` — Q_ext extraction quantales.

# === Q_EXT EXTRACTION QUANTALE ===
# SEMANTICS §3.4–3.5 split: Q_UF (on the UF, must be a group) ≠ Q_ext (post-saturation;
# quantale, no inverses required). Tropical (min,+), log-prob ([0,1], ×),
# Boolean mask all live here. Q_ext never touches the UF.
#
# The ⊥-row e-box of [tiurin-2024-e-hypergraphs §4] is NOT implemented (reserved,
# SEMANTICS §3.5): the shipped additive WRITE joins alternatives by a UF union of output
# classes. Extraction = section over G*, not a UF operation.
#
# Cite: SEMANTICS.md §3.4–3.5 (Q_UF vs Q_ext split), §12 (extraction quantale);
#       [tiurin-2024-e-hypergraphs §4-6]; [cai-smoothe-asplos-2025];
#       [yin-2025-e-boost-extraction]; [foresight].
"""
from __future__ import annotations

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Generic, TypeVar


from ehyp.core._store import SoAStore

Q = TypeVar("Q")


class Quantale(ABC, Generic[Q]):
    """[DEF] Sup-lattice + monoid (no inverses required) — the polymorphic
    extraction/scheduling seam ``Q_ext`` (SEMANTICS.md §12). One interface, three
    adapters: ``TropicalQuantale`` (min-cost extraction — the live one),
    ``LogProbQuantale`` (differentiable/SmoothE extraction), ``BooleanQuantale``
    (rule mask / hard schedule). Adding a scheduling regime = a new adapter here, no
    engine change — so extraction stays generic across doctrines and (n,m). Distinct
    from ``Q_uf`` (on the UF pointer, must be an invertible group); ``Q_ext``
    never touches the UF.

    Categorically: a complete lattice with a monoid structure distributing over sup.
    """

    @property
    @abstractmethod
    def top(self) -> Q:
        """The lattice top (worst cost / lowest mask)."""

    @property
    @abstractmethod
    def bot(self) -> Q:
        """The lattice bottom (best cost / highest mask)."""

    @abstractmethod
    def meet(self, a: Q, b: Q) -> Q:
        """The "pick the better one" operation (e.g. min for tropical)."""

    @abstractmethod
    def join(self, a: Q, b: Q) -> Q:
        """The "pick the worse one" operation (e.g. max for tropical)."""

    @abstractmethod
    def compose(self, a: Q, b: Q) -> Q:
        """Monoid op (e.g. addition for tropical, multiplication for log-prob)."""


class TropicalQuantale(Quantale[float]):
    """``(min, +)`` for min-cost extraction. Default for cost extraction."""

    @property
    def top(self) -> float:
        return math.inf

    @property
    def bot(self) -> float:
        return -math.inf

    def meet(self, a: float, b: float) -> float:
        return min(a, b)

    def join(self, a: float, b: float) -> float:
        return max(a, b)

    def compose(self, a: float, b: float) -> float:
        return a + b


class LogProbQuantale(Quantale[float]):
    """``([0, 1], ×)`` for SmoothE-style differentiable extraction
    (`[cai-smoothe-asplos-2025]`)."""

    @property
    def top(self) -> float:
        return 0.0     # worst probability

    @property
    def bot(self) -> float:
        return 1.0     # best

    def meet(self, a: float, b: float) -> float:
        return max(a, b)   # pick the more probable

    def join(self, a: float, b: float) -> float:
        return min(a, b)

    def compose(self, a: float, b: float) -> float:
        return a * b


class BooleanQuantale(Quantale[bool]):
    """``({0, 1}, AND)`` for rule scheduling masks (`[foresight]`)."""

    @property
    def top(self) -> bool:
        return False

    @property
    def bot(self) -> bool:
        return True

    def meet(self, a: bool, b: bool) -> bool:
        return a or b      # any "on" wins

    def join(self, a: bool, b: bool) -> bool:
        return a and b

    def compose(self, a: bool, b: bool) -> bool:
        return a and b


@dataclass(frozen=True)
class Extraction(Generic[Q]):
    """[DEF] The result of running ``extract`` over a saturated carrier."""

    chosen: dict[int, int]
    """Mapping from canonical wire/cell id → chosen member gid."""

    weights: dict[int, "Q"]
    """Per-class Q_ext weight (the meet-optimal value)."""


def extract(
    store: SoAStore, quantale: Quantale, cost_fn=None,
) -> Extraction:
    """Extraction as a quantale-valued section (SEMANTICS.md §12).

    Bottom-up DP over grade-1 cells. Each cell's intrinsic cost = ``cost_fn(cell)``
    or 1.0 by default. Composed via the quantale's monoid op.

    Returns an :class:`Extraction` mapping each cell to the best-cost member.

    Q_ext NEVER touches the UF (SEMANTICS §3.4–3.5).
    """
    if cost_fn is None:
        def cost_fn(_shape, _k):
            # Default: each cell has intrinsic cost 1.0 (tropical) or 0.9 (logprob).
            if isinstance(quantale, LogProbQuantale):
                return 0.9
            if isinstance(quantale, BooleanQuantale):
                return True
            return 1.0

    from collections import defaultdict

    # Skip e-node-deduped duplicates and rule-pattern (PROGRAM) cells: a dead cell is
    # invisible to every scan, and a destructive rewrite marks the rewritten-away redex
    # dead — extraction must not pick it. PROGRAM cells are the theory's rule patterns,
    # never part of the extracted datum diagram. The ``scan`` seam excludes dead e-nodes;
    # ``exclude=program_cells`` drops the rule-pattern cells.
    canon = store.uf.canon

    # Candidate members per OUTPUT e-class. The class key is the first output wire's
    # canon (a nullary cell — n_out=0 — is its own class, keyed by gid).
    members: dict[int, list[tuple[int, object, int]]] = defaultdict(list)
    for shape, k in store.scan(grade=1, exclude=store.program_cells):
        gid = int(shape.gid[k])
        cls = int(canon(int(shape.tgt[k][0]))[0]) if shape.n_out > 0 else gid
        members[cls].append((gid, shape, k))

    # Egg-style BOTTOM-UP MIN-COST extraction (iterative relaxation to a fixpoint) —
    # the true recursive cost, not just the intrinsic. A member's cost is
    # ``intrinsic ⊗ (⊗ over each PRODUCED src wire's e-class cost)``; a src wire with no
    # producer (a boundary input) contributes the monoid identity (skipped). Costs start
    # at ``top`` (worst) and improve monotonically; a member whose child class is still
    # ``top`` (uncosted, or on a pure cycle) is unusable that pass, so a cyclic e-class
    # is chosen only once some non-cyclic member gives it a finite cost. Converges in
    # ≤ #classes passes (cost propagates one grade-level per pass). Follows egg's
    # extract + the Q_ext quantale section (SEMANTICS.md §12).
    weights: dict[int, "Q"] = {cls: quantale.top for cls in members}
    chosen: dict[int, int] = {}
    changed = True
    guard = 0
    while changed and guard <= len(members):
        changed = False
        guard += 1
        for cls, cands in members.items():
            cur = weights[cls]
            for gid, shape, k in cands:
                c = cost_fn(shape, k)
                usable = True
                for w in shape.src[k]:
                    wc = int(canon(int(w))[0])
                    child = weights.get(wc)
                    if child is None:
                        continue                       # boundary input — monoid identity
                    if child == quantale.top:
                        usable = False                 # child not yet costed / cyclic
                        break
                    c = quantale.compose(c, child)
                if not usable:
                    continue
                if quantale.meet(c, cur) == c and c != cur:   # strictly better
                    cur = c
                    weights[cls] = c
                    chosen[cls] = gid
                    changed = True

    # Any class with NO finite-cost member (a pure cycle) still needs a representative
    # for the extractor — fall back to its first member (the old greedy pick).
    for cls, cands in members.items():
        chosen.setdefault(cls, cands[0][0])

    return Extraction(chosen=chosen, weights=weights)


__all__ = [
    "Quantale", "TropicalQuantale", "LogProbQuantale", "BooleanQuantale",
    "Extraction", "extract",
]
