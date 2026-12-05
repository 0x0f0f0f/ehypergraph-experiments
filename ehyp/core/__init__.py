"""
``ehyp.core`` — the one columnar carrier.

Re-exports the public ``Carrier`` and the leaf modules it is built from
(SymbolTable + GidAllocator, enriched UF, Enrichment, …).
"""
from __future__ import annotations

# SymbolTable + GidAllocator + grade-axis (leaf)
from ehyp.core._symbols import (
    GRADE_SHIFT,
    MAX_GRADES,
    POS_MASK,
    GidAllocator,
    SymbolTable,
)

# Enriched UF (the equality authority)
from ehyp.core._uf import IntUF, UnionFind

# Per-shard numba hashcons
from ehyp.core._hashcons import BatchHashcons

# SoA shards
from ehyp.core._store import Shape, ShardKey, SoAStore

# REBUILD (Hopcroft signature refinement worklist)
from ehyp.core._rebuild import WorkList, rebuild, rebuild_incremental

# Q_ext extraction quantales
from ehyp.core._additive import (
    BooleanQuantale,
    Extraction,
    LogProbQuantale,
    Quantale,
    TropicalQuantale,
    extract,
)

# Proof shard + explain (Flatt LCA + Zakhour primitives)
from ehyp.core.proof import (
    Proof,
    ProofForest,
    ProofOp,
    ProofRenderUnavailable,
    ProofStep,
    ProofTree,
    flatten_steps,
    proof_table,
    set_render_backend,
    verify_proof,
)

# The late-bound matcher-cache plug (READ is inlined in Carrier.saturate)
from ehyp.core._read import MatcherCache

# Public Carrier
from ehyp.core.carrier import Carrier, CarrierStats

# Enrichment (leaf)
from ehyp.core.enrichment import (
    BRAIDED,
    CARTESIAN,
    COMPACT_CLOSED,
    FROBENIUS,
    MARKOV,
    MONOIDAL,
    PIVOTAL,
    RIBBON,
    RIGID,
    SYMMETRIC,
    ZX,
    ZX_ABSORBED,
    ZX_EXPLICIT,
    BRAID,
    TRIVIAL,
    Z,
    Z2,
    Enrichment,
    Group,
    Supply,
    Tier,
    derive_tier,
)

__all__ = [
    # symbols
    "SymbolTable", "GidAllocator", "MAX_GRADES", "POS_MASK", "GRADE_SHIFT",
    # enriched UF
    "UnionFind", "IntUF",
    # hashcons
    "BatchHashcons",
    # store
    "SoAStore", "Shape", "ShardKey",
    # rebuild
    "WorkList", "rebuild", "rebuild_incremental",
    # extraction
    "Quantale", "TropicalQuantale", "LogProbQuantale", "BooleanQuantale",
    "Extraction", "extract",
    # proof
    "ProofOp", "ProofStep", "ProofTree", "ProofForest", "Proof", "verify_proof",
    "flatten_steps", "proof_table", "set_render_backend", "ProofRenderUnavailable",
    # matcher plug
    "MatcherCache",
    # carrier
    "Carrier", "CarrierStats",
    # enrichment
    "Enrichment", "Supply", "Group", "TRIVIAL", "Z2", "Z", "BRAID", "Tier",
    "derive_tier",
    "MONOIDAL", "SYMMETRIC", "CARTESIAN", "MARKOV", "COMPACT_CLOSED",
    "RIGID", "PIVOTAL", "RIBBON", "FROBENIUS", "ZX", "ZX_EXPLICIT", "ZX_ABSORBED", "BRAIDED",
]
