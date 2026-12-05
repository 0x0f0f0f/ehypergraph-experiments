"""
``ehyp.core._uf`` — the enriched union-find (the equality authority).

# === ENRICHED UF (SEMANTICS.md §3.4–3.5) ===
# UF is the most-iterated seam in core. Categorical presentation:
# discrete groupoid on wires enriched in (G, Q_UF), both groups.
# Absorption of doctrine structural laws happens at the canonizer.
# Path compression composes (σ, v) along the chain (not a constant +1).
#
# === ONE FOLD, ONE AUTHORITY ===
# The (σ, v) fold has a single authority read three ways, not three rival folds:
#   * the abstract ``Group`` object (``_valuegroup.Sign``/``AdditiveInt``/``Braid``)
#     is the spec — its ``compose``/``inverse``/``numba_fold`` declare the fold;
#   * the numba kernel (``_find_with_path_compression`` / ``_union_with_composed_sign``)
#     is the fast implementation the group opts into via ``numba_fold`` (abelian ℤ/2
#     sign + ℤ val); the ``IntUF.__init__`` guard forbids a group whose fold the kernel
#     cannot realise, so the two never silently drift (oracle: test_uf
#     ``TestKernelMatchesGroupSpec``);
#   * ``ValuedUF`` (``_valuegroup``) is the same fold for a non-abelian group (Braid),
#     driving a generic UF from ``compose``/``inverse`` directly — used only where the
#     kernel's abelian columns cannot apply.
# ``eq`` (root ∧ σ ∧ v) and ``ValuedUF.rel`` are the same relation read on the two
# adapters; a caller never has to pick — the enrichment's ``Q_uf`` selects the adapter.
# Cite: SEMANTICS §3.4 (UF interface, group-labelled instance), §3.5 (why the enriched
#       UF suffices); [zucker-2025-omelets-onions] (semantic e-ids / theory canonizer
#       ladder); ncatlab.org/nlab/show/groupoid (categorical inspiration).
#
# Possible extensions (not implemented): further canonizers (AC, linear algebra via
# Gaussian elimination, polynomials via Gröbner bases); a per-grade UF on cells instead of
# hashcons-only dedup.
#
# A wire-namespace experiment (script not included in this repository) found that a
# parallel int64 namespace wins ≥2× on fresh @ 1e6.

Roles (SEMANTICS §14.1):
  - PROGRAM: fresh, canon, assert_eq, eq — the four ops form the surface.
  - DATUM:   parent/sign/val int64 arrays = the equivalence relation as data.
  - PROOF:   every assert_eq(a, b, σ, v) records a derivation a ≈[σ,v] b; UF edge
             labels are proof witnesses.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

import numba
import numpy as np


# G and Q_UF generic params (algebraically: both groups per SEMANTICS §3.4–3.5).
G = TypeVar("G")
Q_UF = TypeVar("Q_UF")


# ─── Abstract base — the categorical interface ─────────────────────────────


class UnionFind(ABC, Generic[G, Q_UF]):
    """[DEF] The discrete groupoid on wires enriched in ``(G, Q_UF)``.

    Per ``nLab: groupoid`` (https://ncatlab.org/nlab/show/groupoid):

    - Objects = wires.
    - Morphisms ``w_a → w_b`` = recorded equality witnesses, each labeled
      ``(σ, v) ∈ G × Q_UF``.
    - Every morphism is invertible (G, Q_UF are groups per SEMANTICS §3.4–3.5 — required
      for path compression's fold).
    - Composition ``(σ_1, v_1) ⊕ (σ_2, v_2) = (σ_1 ⊕ σ_2, v_1 ⊗ v_2)``.

    The abstraction lets us swap the groupoid: today ``G = ℤ/2, Q_UF = ℤ``
    (concrete: :class:`IntUF`); further canonizers (AC, LinAlg, Polynomial) per
    the omelets-onions ladder would replace this with theory-specific groupoids
    where the morphisms encode reductions to canonical form.

    Four typed ops per SEMANTICS.md §3.4:

    - ``fresh()`` returns a fresh wire id.
    - ``canon(w)`` returns ``(root, σ, v)`` with composed labels from w → root.
    - ``assert_eq(a, b, σ, v)`` adjoins a labeled invertible morphism.
    - ``eq(a, b)`` returns ``canon(a).wire == canon(b).wire``.
    """

    @abstractmethod
    def fresh(self) -> int:
        """Allocate a fresh wire id; return it."""

    @abstractmethod
    def canon(self, w: int) -> tuple[int, int, int]:
        """Path-chase + compose labels. Returns ``(root, σ_composed, v_composed)``."""

    @abstractmethod
    def assert_eq(self, w_a: int, w_b: int, sign: int, val: int) -> None:
        """Adjoin the morphism ``w_a →_(σ,v) w_b``. Idempotent: if already equal
        under the same labels, no-op. Composed-sign rule per SEMANTICS §3.4."""

    @abstractmethod
    def eq(self, w_a: int, w_b: int) -> bool:
        """``canon(w_a).root == canon(w_b).root``."""


# ─── Numba kernels for IntUF[ℤ/2, ℤ] ────────────────────────────────────────


@numba.njit(cache=True)
def _find_with_path_compression(parent, sign, val, x):
    """Path-compressing find (Tarjan 1979, amortised O(α(N))) with label fold per
    SEMANTICS.md §3.4 (composes σ/v along the path rather than adding a constant).

    Returns ``(root, sigma_composed, val_composed)`` where:
      - ``sigma_composed`` ∈ ℤ/2 (0 = +1, 1 = -1) is the composed sign x→root.
      - ``val_composed`` ∈ ℤ is the composed val x→root.

    Path compression rewrites stored labels to root-relative form for every
    node on the path — requires groupoid structure (every morphism invertible).
    """
    # Pass 1: chase parent + compose labels.
    s = 0       # ℤ/2: identity = 0 (i.e. +1)
    v = 0       # ℤ: identity = 0
    cur = x
    while parent[cur] != cur:
        s = s ^ sign[cur]   # ℤ/2 XOR
        v = v + val[cur]    # ℤ additive
        cur = parent[cur]
    root = cur

    # Pass 2: path compression — rewrite each node on x→root to point at root
    # with the ROOT-RELATIVE composed labels.
    cur = x
    cur_s = 0
    cur_v = 0
    while parent[cur] != root:
        # The remainder from cur to root.
        next_node = parent[cur]
        # Save current cur's labels before overwriting.
        old_s = sign[cur]
        old_v = val[cur]
        # Rewrite cur to point directly at root with composed labels.
        # composed sign cur→root = old_s ⊕ (residual from next_node → root)
        # We track residual via subtracting the prefix we already composed.
        residual_s = s ^ cur_s
        residual_v = v - cur_v
        parent[cur] = root
        sign[cur] = residual_s
        val[cur] = residual_v
        # Move to next; update prefix counters.
        cur_s = cur_s ^ old_s
        cur_v = cur_v + old_v
        cur = next_node
    return root, s, v


@numba.njit(cache=True, parallel=True)
def _find_batch_kernel(parent, sign, val, xs, out_root, out_sigma, out_val):
    """Batched find. Each iter independently runs ``_find_with_path_compression``."""
    n = xs.shape[0]
    for i in numba.prange(n):
        r, s, v = _find_with_path_compression(parent, sign, val, xs[i])
        out_root[i] = r
        out_sigma[i] = s
        out_val[i] = v


@numba.njit(cache=True)
def _union_with_composed_sign(parent, sign, val, size, w_a, w_b, edge_sgn, edge_val):
    """Union-by-size with composed-sign merge edge (SEMANTICS.md §3.4).

    Computes:
        sigma_a = canon(w_a).sigma
        sigma_b = canon(w_b).sigma
        We want canon(w_a).root == canon(w_b).root after union, and the caller-
        supplied (edge_sgn, edge_val) constraint must hold.

    The actual merge edge stored on the smaller root is the composition that makes
    root-relative labels consistent — the same relation ``canon(w_a) ⊖ canon(w_b) =
    (edge_sgn, edge_val)`` must hold whichever tree wins by size. The two branches are
    not symmetric for a non-self-inverse group: sign (ℤ/2) is self-inverse so both use
    ``⊕ edge_sgn``, but the ℤ ``val`` needs the group inverse on the branch that
    relinks ``root_b`` — ``+edge_val`` when root_a sinks, ``-edge_val`` when root_b
    sinks (``σ_edge = σ_ow · σ_rep⁻¹``). Pseudocode (root_a sinks):
        sigma_edge_root = sigma_a XOR sigma_b XOR edge_sgn
        val_edge_root   = -val_a + val_b + edge_val      (additive group)

    Returns the new root.
    """
    root_a, sigma_a, val_a = _find_with_path_compression(parent, sign, val, w_a)
    root_b, sigma_b, val_b = _find_with_path_compression(parent, sign, val, w_b)
    if root_a == root_b:
        # Already in same e-class; union is idempotent — silently succeed.
        return root_a
    # Union-by-size. Whichever root becomes the child, the stored edge label must make
    # the constraint ``label(w_a → w_b) = (edge_sgn, edge_val)`` hold in root-relative
    # form — i.e. after union, ``canon(w_a) ⊖ canon(w_b) = (edge_sgn, edge_val)``
    # regardless of which tree won by size (root-relative labels agree post-union,
    # ``σ_edge = σ_ow · σ_rep⁻¹``).
    # The group inverse is applied to whichever composed label sits on the far side of
    # the new edge: for ℤ/2 sign the inverse is the identity (``⊕``), but for the ℤ val
    # the two branches must negate ``edge_val`` oppositely — the child that carries the
    # constraint towards ``w_a`` uses ``+edge_val`` (root_a sinks under root_b), the one
    # that carries it towards ``w_b`` uses ``-edge_val`` (root_b sinks under root_a).
    if size[root_a] < size[root_b]:
        # root_a becomes a child of root_b; the edge sits on root_a's path to w_a.
        sigma_edge = sigma_a ^ sigma_b ^ edge_sgn
        val_edge = -val_a + val_b + edge_val
        parent[root_a] = root_b
        sign[root_a] = sigma_edge
        val[root_a] = val_edge
        size[root_b] += size[root_a]
        return root_b
    else:
        # root_b becomes a child of root_a; the constraint now runs the other way, so
        # ``edge_val`` is NEGATED (its ℤ group inverse). Sign is self-inverse ⇒ ``⊕``.
        sigma_edge = sigma_b ^ sigma_a ^ edge_sgn
        val_edge = -val_b + val_a - edge_val
        parent[root_b] = root_a
        sign[root_b] = sigma_edge
        val[root_b] = val_edge
        size[root_a] += size[root_b]
        return root_a


# ─── Concrete IntUF[ℤ/2, ℤ] ─────────────────────────────────────────────────


class IntUF(UnionFind[int, int]):
    """[DEF] Concrete enriched UF with ``G = ℤ/2`` (XOR sign) and
    ``Q_UF = ℤ`` (additive val). Today's syntactic case.

    Arena layout (grow-by-doubling):
      ``parent[capacity]``, ``sign[capacity]``, ``val[capacity]``, ``size[capacity]``.
    Wire ids are ``[0, W)`` — a parallel int64 namespace.

    Roles: see the module docstring.
    """

    def __init__(self, capacity: int = 1024, value_group=None, sign_group=None) -> None:
        self._capacity = capacity
        self._parent = np.arange(capacity, dtype=np.int64)
        self._sign = np.zeros(capacity, dtype=np.int64)
        self._val = np.zeros(capacity, dtype=np.int64)
        self._size = np.ones(capacity, dtype=np.int64)
        self._W = 0
        from ehyp.core._valuegroup import AdditiveInt, Sign
        # ``IntUF`` is the fast enriched-UF adapter: it carries the sign group ``G`` on the
        # ``_sign`` column (numba XOR fold) and the value group ``Q_uf`` on ``_val`` (numba ADD
        # fold). Each group declares its own ``numba_fold`` (``'xor'``/``'add'``/``''``) — the
        # kernel is the specialised path the group opts into. A ``numba_fold == ''`` group (a
        # non-abelian free product / braid) cannot ride these columns; it must use the polymorphic
        # ``ValuedUF`` (GeneralUF) instead — asserted here so it is never silently wrong. (This
        # numba fold is the one place the group is not called per-element.)
        if value_group is None:
            value_group = AdditiveInt()
        if sign_group is None:
            sign_group = Sign()
        if getattr(value_group, "numba_fold", "") != "add":
            raise ValueError(
                f"IntUF's _val column is an ADD fold; value group {value_group!r} declares "
                f"numba_fold={getattr(value_group, 'numba_fold', '')!r} — use the ValuedUF overlay")
        if getattr(sign_group, "numba_fold", "") not in ("xor", "add"):
            raise ValueError(
                f"IntUF's _sign column is a ℤ/2 (XOR) fold; sign group {sign_group!r} declares "
                f"numba_fold={getattr(sign_group, 'numba_fold', '')!r} — use the ValuedUF overlay")
        self.value_group = value_group
        self.sign_group = sign_group

    def _grow(self, new_cap: int) -> None:
        old_cap = self._capacity
        new_cap = max(new_cap, old_cap * 2)
        new_parent = np.arange(new_cap, dtype=np.int64)
        new_sign = np.zeros(new_cap, dtype=np.int64)
        new_val = np.zeros(new_cap, dtype=np.int64)
        new_size = np.ones(new_cap, dtype=np.int64)
        new_parent[:old_cap] = self._parent
        new_sign[:old_cap] = self._sign
        new_val[:old_cap] = self._val
        new_size[:old_cap] = self._size
        self._parent = new_parent
        self._sign = new_sign
        self._val = new_val
        self._size = new_size
        self._capacity = new_cap

    def fresh(self) -> int:
        if self._W >= self._capacity:
            self._grow(self._W + 1)
        w = self._W
        self._parent[w] = w
        self._sign[w] = 0
        self._val[w] = 0
        self._size[w] = 1
        self._W += 1
        return w

    def fresh_batch(self, n: int) -> np.ndarray:
        """Batch-allocate ``n`` fresh wires; return contiguous range (a bump
        allocator, so a batch of new wires costs one bounds check)."""
        if self._W + n > self._capacity:
            self._grow(self._W + n)
        start = self._W
        self._W += n
        # parent already arange-initialised; sign/val are zero from init or grow.
        # For grown arrays we already reset; for never-grown we trust the
        # arange initialiser. Be defensive on the relevant slice:
        rng = np.arange(start, start + n, dtype=np.int64)
        self._parent[start:start + n] = rng
        self._sign[start:start + n] = 0
        self._val[start:start + n] = 0
        self._size[start:start + n] = 1
        return rng

    def canon(self, w: int) -> tuple[int, int, int]:
        if w < 0 or w >= self._W:
            raise IndexError(f"wire id {w} out of range [0, {self._W})")
        r, s, v = _find_with_path_compression(
            self._parent, self._sign, self._val, w
        )
        return int(r), int(s), int(v)

    def canon_batch(self, xs: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Vectorised canon over a batch. Returns (roots, sigmas, vals)."""
        n = xs.shape[0]
        out_root = np.empty(n, dtype=np.int64)
        out_sigma = np.empty(n, dtype=np.int64)
        out_val = np.empty(n, dtype=np.int64)
        _find_batch_kernel(
            self._parent, self._sign, self._val,
            xs.astype(np.int64, copy=False),
            out_root, out_sigma, out_val,
        )
        return out_root, out_sigma, out_val

    def assert_eq(self, w_a: int, w_b: int, sign: int = 0, val: int = 0) -> None:
        """Union with composed-sign merge edge (SEMANTICS.md §3.4).

        Args:
            w_a, w_b: wires to merge.
            sign: ℤ/2 element (0 or 1). Default 0 = +1 identity.
            val: ℤ element. Default 0 = additive identity.
        """
        if w_a < 0 or w_a >= self._W or w_b < 0 or w_b >= self._W:
            raise IndexError(f"wire id out of range [0, {self._W})")
        _union_with_composed_sign(
            self._parent, self._sign, self._val, self._size,
            w_a, w_b, sign & 1, val,
        )

    def eq(self, w_a: int, w_b: int) -> bool:
        """Enrichment-aware equality: same root and same σ and same v (the full
        ``(σ, v) ∈ G × Q_uf`` group label relative to the root). Two wires are
        equal only when their group label agrees: differing σ means
        "related by the sign group" (a single Hadamard, an odd-many swap) and
        differing v means "related by the value group" (a spider phase α ≠ 0) —
        neither is equality. This is the direct generalisation of the σ-check to
        the enriched groupoid (SEMANTICS §3.4: ``assert_eq(a,b,σ,v)`` asserts
        ``a = σ·v·b``; equal ⟺ the label is the identity). With trivial enrichment
        every σ,v is 0, so this is exactly plain UF equality — the σ-check bites
        for ℤ/2 doctrines (ZX ``H²=id``), the v-check for phase doctrines once
        phase rides v (``Z(α) ≠ id`` for α≠0)."""
        ra, sa, va = self.canon(w_a)
        rb, sb, vb = self.canon(w_b)
        return ra == rb and sa == sb and va == vb

    def __len__(self) -> int:
        return self._W

    def n_nonroots(self) -> int:
        """The number of non-root wires (``parent[w] != w``) — a monotone progress
        signature (merges only ever turn a root into a non-root). Public so callers read
        UF progress without reaching the raw ``_parent`` array."""
        w = self._W
        return int(np.count_nonzero(self._parent[:w] != np.arange(w)))


__all__ = ["UnionFind", "IntUF"]
