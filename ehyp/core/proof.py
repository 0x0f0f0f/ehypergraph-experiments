"""
``ehyp.core.proof`` — proof shard + explain (justified spanning forest).

# === PROOF SHARD + EXPLAIN (Flatt 2022 LCA + egg congruence recursion) ===
# Proof step = a real grade-ℓ+1 cell (native homoiconicity, SEMANTICS §14.1).
# op ∈ {REFL, APPLY, CONGRUENCE, DEFINITION, TRANS, INJECTIVE, ABSURD, CASES}
# (the last three reserved per [zakhour-2026-proof-primitives]; not implemented now).
#
# The forest is a JUSTIFIED SPANNING FOREST over WIRES (egg's explanation
# union-find, [flatt-2022] §4): every recorded merge adds one tree edge between
# the two wires it unified, labelled with WHY they merged —
#   * APPLY      — a theory rule fired (the rule's name + gid);
#   * CONGRUENCE — REBUILD's functional-dependency collapse merged two congruent
#                  cells' outputs (the two cell gids are the witnesses);
#   * DEFINITION — a canonizer rung absorbed a structural law (e.g. the special
#                  Frobenius law S(1,1)=id) and merged a wire pair directly.
# ``explain(a, b)`` re-roots the tree at ``a`` (path-reversal) then walks ``b``
# back to ``a``; each edge becomes a proof step. A CONGRUENCE edge is expanded by
# RECURSING on the witness cells' inputs ([egg explain_adjacent]) — a cycle-guarded
# recursion so a saturated cyclic e-graph (f;f=id,
# spider loops) terminates.
#
# Cobordism reading: proof a≡b = 2-cell src=a tgt=b. LCA = cobordism join.
# verify_proof is STORE-FREE per [suciu] independence requirement: it replays the
# tree's endpoint chain (TRANS), recurses CONGRUENCE children, and trusts leaf
# rule/law steps (the carrier-side firing already checked them).
#
# Cite: SEMANTICS.md §3.2, §9, §14; egg (github.com/egraphs-good/egg) src/explain.rs
#       (Flatt 2022 LCA + Justification::{Rule,Congruence});
#       the predecessor prototype (not published; NumProofForest: add_rule_edges /
#       add_cong_edges / _cong_step / _walk);
#       references/papers/proof-primitives-versioned-egraphs/ (Zakhour 2026).
"""
from __future__ import annotations

import enum
from dataclasses import dataclass, field
from typing import Any, Callable, Optional


class ProofOp(enum.Enum):
    """Proof primitive opcodes.

    The five LIVE opcodes implement the classic congruence-closure proof set —
    Zakhour/Salvaneschi 2026 Def 3.1 primitives (1)-(5) on the Nieuwenhuis-Oliveras /
    Flatt 2022 forest: ``refl`` · ``apply`` (= their ``rewrite r e``) · ``congruence``
    (``congr f p``) · ``definition`` · ``trans`` (``seq``). We EXTEND the edge-label
    grammar with an Axis-1 ``(σ,v)`` group payload the datatype provers have no analogue
    for (their Def 3.2 labels carry no algebraic value). The three RESERVED opcodes are
    Zakhour's NEW contributions (``injective``/``absurd``/``cases`` + versioned e-graphs)
    — NOT yet implemented (they raise on verify) and would need re-derivation for the
    string-diagram setting, not a literal port of the datatype forms."""

    REFL = "refl"
    APPLY = "apply"
    CONGRUENCE = "congruence"
    DEFINITION = "definition"
    TRANS = "trans"
    # Zakhour 2026 contributions — reserved; raise NotImplementedError on verify.
    INJECTIVE = "injective"
    ABSURD = "absurd"
    CASES = "cases"


@dataclass(frozen=True)
class ProofStep:
    """[DEF] One justified edge in the proof forest (a grade-ℓ+1 cell).

    ``src``/``tgt`` are the two wires this edge unifies. ``label`` is the
    human-readable rule/law name (rendered in the proof table / Lean export).
    ``cong_cells`` carries the two congruent cell gids for a CONGRUENCE edge
    (so ``explain`` can recurse on their inputs)."""
    op: ProofOp
    src: tuple[int, ...]    # source cell/wire gids
    tgt: tuple[int, ...]    # target cell/wire gids
    rule_gid: int = -1      # the rule gid that fired (NULL = -1 for CONGRUENCE)
    label: str = ""         # rule / absorbed-law name (rendering + Lean)
    cong_cells: tuple[int, ...] = ()   # (gid_a, gid_b) witnesses for CONGRUENCE
    # ``leg_perm[i] = j``: input i of cell gid_a pairs with input j of gid_b (the leg
    # witness recorded at REBUILD-merge time via the op's WireSymmetry;
    # ``()`` ⇒ positional/identity pairing). ``explain`` replays this instead of the
    # greedy canon-class re-pairing, so the leg-canon proof is witnessed, not re-derived.
    leg_perm: tuple[int, ...] = ()
    subst: tuple[tuple[str, int], ...] = ()   # μ: the rule's leaf binding (name→wire)
    # ── Axis-1 (group/label) soundness: the enriched-UF relation this edge asserts.
    #    ``sign`` = σ ∈ G, ``val`` = v ∈ Q — the same int64 columns the
    #    UF folds (canon), materialised on the edge at record time (Flatt/Delmas: the
    #    label rides the leaf edge; congruence derives from children). ``direction`` =
    #    the Rossel forward/back orientation bit. σ folds by G's op, v by Q's — a DIRECT
    #    product with σ acting TRIVIALLY on v (semidirect G⋉Q is the future rung;
    #    trigger: a doctrine whose colour/orientation change transforms the value).
    sign: int = 0           # σ ∈ G  (identity 0 = the "no enrichment" / proofs-off case)
    val: int = 0            # v ∈ Q
    direction: int = 0      # d ∈ ℤ/2 — rewrite orientation (0 = fwd, 1 = bwd)
    # ── Enrichment-Descent re-entry (SEMANTICS §10.6), defaulted here:
    #    a canonizer/absorbed-law step could be expanded into a sub-proof at a
    #    lower enrichment rung. Not populated yet — ``Proof.descend`` re-proves the
    #    whole goal at a lower rung instead.
    rung: int = -1                       # enrichment level k this step was taken at
    enrich_mask: int = 0                 # matcher mask (generators+laws) at rung k
    absorbed_law: int = -1               # homoiconic cell id (grade ℓ+2) of the law
    operands: tuple[int, ...] = ()       # PRE-absorption endpoint wires (sub-goal)
    expandable: bool = True              # False ⇒ trust as opaque (σ,v) certificate


@dataclass
class ProofTree:
    """[DEF] Nested proof tree (the output of ``explain``).

    A leaf is REFL / APPLY / DEFINITION (``children == []``); a TRANS chains its
    children end-to-end (``a ≡ … ≡ b``); a CONGRUENCE justifies ``f(x⃗) ≡ f(y⃗)``
    by its children (one sub-proof ``xᵢ ≡ yᵢ`` per input)."""
    op: ProofOp
    src: tuple[int, ...]
    tgt: tuple[int, ...]
    children: list["ProofTree"] = field(default_factory=list)
    rule_gid: int = -1
    label: str = ""
    subst: tuple[tuple[str, int], ...] = ()   # μ for a RULE leaf (check_ruleapp input)
    # Axis-1 (σ,v) mirror + Descent re-entry (see ProofStep) so the tree is the
    # single drivable surface for verify + Enrichment Descent.
    sign: int = 0
    val: int = 0
    direction: int = 0
    rung: int = -1
    enrich_mask: int = 0
    absorbed_law: int = -1
    operands: tuple[int, ...] = ()
    expandable: bool = True
    leg_perm: tuple[int, ...] = ()
    cong_cells: tuple[int, ...] = ()   # (gid_a, gid_b) — carried onto a CONGRUENCE tree
                                       # node so a store-coupled ``check_congruence`` can
                                       # resolve a childless (nullary-op) congruence


# The shared EDGE-LABEL payload carried verbatim between a stored ``ProofStep`` and the
# explained ``ProofTree`` (everything but the endpoints ``op``/``src``/``tgt`` and the
# tree's ``children``/step's ``cong_cells``). One list so adding a (σ,v)/Descent label
# field is a single edit, not a hand-copy across ``_edge_step`` + both dataclasses.
# ``ProofStep`` and ``ProofTree`` can't share a dataclass base — one is frozen,
# the other mutable — so the payload is transferred programmatically instead.
_EDGE_LABEL_FIELDS = (
    "rule_gid", "label", "subst", "sign", "val", "direction",
    "rung", "enrich_mask", "absorbed_law", "operands", "expandable", "leg_perm",
)


def _carry_label(edge) -> dict:
    """The edge-label payload of ``edge`` (a ProofStep or ProofTree) as kwargs."""
    return {f: getattr(edge, f) for f in _EDGE_LABEL_FIELDS}


# Resolver: gid -> (op_name, raw_src_wires, raw_tgt_wires) or None.
CellResolver = Callable[[int], Optional[tuple]]
# Wire canonicaliser: wire -> canon root.
Canon = Callable[[int], int]


class ProofForest:
    """[DEF] Justified spanning forest over wires (the grade-ℓ+1 layer).

    ``add_step`` appends a step to the log AND unions its two endpoint wires in
    the spanning tree, recording the step as the edge's justification. ``explain``
    reconstructs the path (LCA via path-reversal re-root) and expands congruence
    edges recursively."""

    def __init__(self) -> None:
        self._steps: list[ProofStep] = []
        # The spanning forest: wire -> parent wire (None at a root); wire -> the
        # ProofStep justifying the edge to its parent.
        self._parent: dict[int, Optional[int]] = {}
        self._edge: dict[int, ProofStep] = {}

    # ─── recording ───────────────────────────────────────────────────────

    @property
    def steps(self) -> list[ProofStep]:
        return list(self._steps)

    def add_step(self, step: ProofStep) -> int:
        """Append ``step`` to the log and, when it connects exactly two wires
        (a single src + single tgt, op ≠ REFL), union them in the spanning
        forest with ``step`` as the edge justification. Returns the log index."""
        idx = len(self._steps)
        self._steps.append(step)
        if (step.op is not ProofOp.REFL
                and len(step.src) == 1 and len(step.tgt) == 1):
            self._union(int(step.src[0]), int(step.tgt[0]), step)
        return idx

    def record_apply(self, a: int, b: int, *, sign: int = 0, val: int = 0,
                     label: str = "", rule_gid: int = -1, direction: int = 0,
                     subst: tuple[tuple[str, int], ...] = ()) -> int:
        """Record a rule firing ``a ≡ b`` under the enriched-UF relation ``(sign,val)``
        (the rule ``label``/``rule_gid``).

        ``sign``/``val`` are the ``(σ,v)`` the merge asserted; they default to the group
        identity ``(0,0)`` — the correct value when a rewrite relates its two sides at
        the same enrichment (the common case: colour/phase lives in the canon'd
        endpoints, not the rewrite edge). A merge that asserts a non-identity relation
        must pass it (and a justifying ``label``); ``verify_proof`` rejects a
        non-identity leaf that carries no label (the silent-hole check).
        ``subst`` is μ — the rule's leaf binding — so a store-coupled ``check_ruleapp``
        can re-instantiate the rule."""
        return self.add_step(ProofStep(
            op=ProofOp.APPLY, src=(int(a),), tgt=(int(b),),
            rule_gid=int(rule_gid), label=label, subst=tuple(subst),
            sign=int(sign), val=int(val), direction=int(direction),
        ))

    def record_congruence(self, a: int, b: int, gid_a: int, gid_b: int,
                          leg_perm: tuple[int, ...] = ()) -> int:
        """Record a congruence merge ``a ≡ b`` (output wires of the two congruent
        cells ``gid_a``, ``gid_b`` whose inputs are pairwise equal).

        A congruence edge stores the identity relation: its ``(σ,v)`` is derived from
        the children at explain time (Flatt — the parent equality is recomputed from
        the sub-proofs), not materialised here. ``leg_perm`` is the input-pairing
        witness (from the op's WireSymmetry at merge time); ``()`` ⇒
        positional pairing. ``explain`` replays it instead of greedy re-pairing."""
        return self.add_step(ProofStep(
            op=ProofOp.CONGRUENCE, src=(int(a),), tgt=(int(b),),
            cong_cells=(int(gid_a), int(gid_b)), leg_perm=tuple(int(p) for p in leg_perm),
        ))

    def record_canonizer(self, a: int, b: int, *, sign: int = 0, val: int = 0,
                         label: str = "", operands: tuple[int, ...] = ()) -> int:
        """Record a canonizer-absorbed law ``a ≡ b`` under ``(sign,val)`` (the rung's
        law ``label``). ``sign``/``val`` default to the identity ``(0,0)``; when the
        canonizer/solver chose a non-identity relation it must be passed (Lean export =
        ``a = σ·b``). ``operands`` = the pre-absorption cell gids the law consumed (the
        sub-goal to re-pose under Enrichment Descent, SEMANTICS §10.6). Trusted as an
        opaque ``(σ,v)`` certificate."""
        return self.add_step(ProofStep(
            op=ProofOp.DEFINITION, src=(int(a),), tgt=(int(b),), label=label,
            sign=int(sign), val=int(val),
            operands=tuple(int(o) for o in operands),
        ))

    # ─── spanning-forest union-find (Flatt 2022 explanation tree) ─────────

    def _root(self, x: int) -> int:
        """Walk to the tree root (NO path compression — the tree structure is the
        proof). Length-bounded against a corrupt cycle (should never trigger)."""
        steps = 0
        cap = len(self._parent) + 1
        while self._parent.get(x) is not None:
            x = self._parent[x]   # type: ignore[assignment]
            steps += 1
            if steps > cap:
                break
        return x

    def _reroot(self, a: int) -> None:
        """Reverse the parent/edge pointers along ``a``'s path to its root so that
        ``a`` becomes the root (egg's ``Explain`` re-root)."""
        prev: Optional[int] = None
        prev_edge: Optional[ProofStep] = None
        cur: Optional[int] = a
        while cur is not None:
            nxt = self._parent.get(cur)
            nxt_edge = self._edge.get(cur)
            self._parent[cur] = prev
            if prev_edge is None:
                self._edge.pop(cur, None)
            else:
                self._edge[cur] = prev_edge
            prev, prev_edge = cur, nxt_edge
            cur = nxt

    def _union(self, a: int, b: int, step: ProofStep) -> None:
        """Connect ``a`` and ``b`` with edge ``step`` (skip if already connected —
        keeps the forest a tree, mirroring the UF's already-equal guard)."""
        self._parent.setdefault(a, None)
        self._parent.setdefault(b, None)
        if a == b or self._root(a) == self._root(b):
            return
        self._reroot(a)            # a becomes a root
        self._parent[a] = b        # then point it at b
        self._edge[a] = step

    def connected(self, a: int, b: int) -> bool:
        if a == b:
            return True
        if a not in self._parent or b not in self._parent:
            return False
        return self._root(a) == self._root(b)

    # ─── explain (LCA path + congruence recursion + cycle guard) ─────────

    def explain(
        self, a: int, b: int,
        *,
        cell: CellResolver | None = None,
        canon: Canon | None = None,
        _visiting: frozenset | None = None,
    ) -> ProofTree | None:
        """[See [flatt-2022]] Reconstruct a proof ``a ≡ b`` from the forest.

        Returns ``None`` when ``a`` and ``b`` are not connected. ``cell``/``canon``
        (supplied by ``Carrier.explain``) let CONGRUENCE edges expand recursively;
        without them a congruence edge stays an opaque leaf."""
        a, b = int(a), int(b)
        if a == b:
            return ProofTree(op=ProofOp.REFL, src=(a,), tgt=(b,))
        if not self.connected(a, b):
            return None

        # Re-root at a, then capture the edge path b → … → a as a snapshot BEFORE
        # building step trees (congruence recursion re-roots again; connectivity is
        # invariant so the snapshot stays valid).
        self._reroot(a)
        path: list[tuple[int, int, ProofStep]] = []   # (parent, child, edge)
        cur = b
        guard = 0
        cap = len(self._parent) + 1
        while cur != a:
            parent = self._parent.get(cur)
            edge = self._edge.get(cur)
            if parent is None or edge is None:
                return None
            path.append((parent, cur, edge))   # edge connects parent~child
            cur = parent
            guard += 1
            if guard > cap:
                return None
        path.reverse()   # now oriented a → … → b

        visiting = _visiting or frozenset()
        steps = [self._edge_step(u, v, edge, cell, canon, visiting)
                 for (u, v, edge) in path]
        if len(steps) == 1:
            return steps[0]
        return ProofTree(op=ProofOp.TRANS, src=(a,), tgt=(b,), children=steps)

    def _edge_step(
        self, u: int, v: int, edge: ProofStep,
        cell: CellResolver | None, canon: Canon | None, visiting: frozenset,
    ) -> ProofTree:
        """Build a one-edge proof tree for ``u ≡ v`` from its justification."""
        if edge.op is ProofOp.CONGRUENCE and cell is not None:
            return self._cong_step(u, v, edge, cell, canon, visiting)
        return ProofTree(op=edge.op, src=(u,), tgt=(v,), **_carry_label(edge))

    def _cong_step(
        self, u: int, v: int, edge: ProofStep,
        cell: CellResolver, canon: Canon | None, visiting: frozenset,
    ) -> ProofTree:
        """Expand a CONGRUENCE edge: ``f(x⃗) ≡ f(y⃗)`` because each ``xᵢ ≡ yᵢ``.

        Pair the witness cells' inputs by the recorded ``leg_perm`` witness when present
        (``src_a[i] ~ src_b[leg_perm[i]]``, produced by the op's
        WireSymmetry at merge time), else fall back to greedy canon-class matching
        ([egg explain_adjacent]). Cycle-guarded by ``visiting``
        so a saturated cyclic e-graph terminates with a bridge leaf."""
        ga, gb = (edge.cong_cells + (-1, -1))[:2]
        info_a = cell(int(ga)) if ga >= 0 else None
        info_b = cell(int(gb)) if gb >= 0 else None
        op_name = (info_a[0] if info_a else info_b[0] if info_b else "") or ""
        children: list[ProofTree] = []
        if info_a and info_b:
            src_a = [int(w) for w in info_a[1]]
            src_b = [int(w) for w in info_b[1]]
            if len(src_a) == len(src_b):
                perm = edge.leg_perm
                if perm and len(perm) == len(src_a):
                    # REPLAY the recorded leg witness — exact, not re-derived.
                    for i, x in enumerate(src_a):
                        children.append(
                            self._cong_child(x, src_b[perm[i]], cell, canon, visiting))
                else:
                    # No witness (positional / legacy) → greedy canon-class pairing.
                    cfn = canon or (lambda w: w)
                    pool = list(src_b)
                    for x in src_a:
                        cx = cfn(x)
                        j = next((k for k, y in enumerate(pool) if cfn(y) == cx), None)
                        y = pool.pop(j) if j is not None else (pool.pop(0) if pool else x)
                        children.append(self._cong_child(x, y, cell, canon, visiting))
        return ProofTree(
            op=ProofOp.CONGRUENCE, src=(u,), tgt=(v,),
            label=str(op_name), children=children,
            cong_cells=tuple(int(g) for g in edge.cong_cells),
        )

    def _cong_child(
        self, x: int, y: int,
        cell: CellResolver, canon: Canon | None, visiting: frozenset,
    ) -> ProofTree:
        """One input sub-proof ``x ≡ y`` of a congruence step (cycle-guarded)."""
        x, y = int(x), int(y)
        if x == y:
            return ProofTree(op=ProofOp.REFL, src=(x,), tgt=(y,))
        key = frozenset((x, y))
        if key in visiting:
            # Already explaining this pair higher in the recursion — bridge with a
            # reflexive leaf so a cyclic e-graph does not recurse forever.
            return ProofTree(op=ProofOp.REFL, src=(x,), tgt=(y,), label="cycle-bridge")
        sub = self.explain(x, y, cell=cell, canon=canon, _visiting=visiting | {key})
        if sub is None:
            return ProofTree(op=ProofOp.REFL, src=(x,), tgt=(y,), label="gap")
        return sub

    def __len__(self) -> int:
        return len(self._steps)


# ─── render backend plug (late-bound; installed by ``ehyp.functors``) ──
class ProofRenderUnavailable(RuntimeError):
    """Raised by ``Proof.draw``/``Proof.replay`` when the functor render backend
    hasn't been installed (i.e. ``ehyp.functors`` has not been imported)."""


_RENDER: dict[str, Any] = {"draw": None, "replay": None, "mimebundle": None,
                           "descend": None}

# The store-coupled verify-hook builder (late-bound plug). ``core`` never
# imports ``functors``; ``functors`` installs a ``carrier -> {check_ruleapp, check_congruence}``
# builder here so ``Proof.verify()`` (called with no args in the matrix) gets the independent
# store-coupled checkers automatically. Until installed, ``verify`` stays store-free.
_VERIFY_HOOKS: dict[str, Any] = {"builder": None}


def set_verify_backend(builder) -> None:
    """Install the ``carrier -> {"check_ruleapp":…, "check_congruence":…}`` hook builder
    (the late-bound plug; ``functors`` calls this once at import). ``Proof.verify`` uses it
    to auto-supply store-coupled checkers from its carrier, so verification is INDEPENDENT
    of the verdict layer everywhere, not only where a caller threads the hook by hand."""
    _VERIFY_HOOKS["builder"] = builder


def set_render_backend(*, draw=None, replay=None, mimebundle=None, descend=None) -> None:
    """Install the discopy render backend for ``Proof`` — the LATE-BOUND PLUG.

    ``core`` never imports ``functors``; instead ``functors`` calls this once at
    import to attach ``.draw``/``.replay``/mimebundle rendering (the same idiom as
    ``core.matcher_cache`` and discopy's ``Diagram.draw = drawing.draw`` patch).
    Until then a ``Proof`` still verifies, flattens, and prints as text — only the
    diagram rendering is deferred."""
    if draw is not None:
        _RENDER["draw"] = draw
    if replay is not None:
        _RENDER["replay"] = replay
    if mimebundle is not None:
        _RENDER["mimebundle"] = mimebundle
    if descend is not None:
        _RENDER["descend"] = descend


@dataclass
class Proof:
    """[DEF] A first-class, representable proof that ``lhs ≡ rhs``.

    One object owning the whole proof surface: the endpoints, the ``ProofTree``
    certificate, and its renderings. Three layers,
    following the reference consensus (egglog ``Proof``, Zakhour proof primitives):

      * **proposition** — the endpoints ``lhs``/``rhs`` (e-class wires; the source
        diagrams when built from a user-facing ``prove``);
      * **justification** — ``certificate`` (the ``explain`` ``ProofTree`` — the
        ``ProofOp`` DAG; a path of ``(n+1)``-cells with ``congr``/``cases`` nesting);
      * **representation** — ``draw`` (a SINGLE discopy equation with the rule name
        on each arrow), text/markdown reprs, and the mimebundle hook.

    ``.draw``/``.replay`` are late-bound to the functor layer (``set_render_backend``);
    everything else (verify, steps, table, text repr) is pure and works store-side."""

    certificate: ProofTree
    lhs: int
    rhs: int
    carrier: Any = None          # the saturated store (for extraction/replay)
    theory: Any = None
    # rich-render ingredients — present when built from a user-facing ``prove``
    # (Equation.prove / harness.prove), so ``.draw`` can produce DISTINCT
    # intermediate diagrams via forward replay; absent from a bare
    # ``Carrier.explain`` (text repr still works).
    lhs_diagram: Any = None
    rhs_diagram: Any = None
    enrichment: Any = None
    name: str = "proof"

    # ─── structural forwarding (back-compat + REPL ergonomics) ──────────────
    # so ``verify_proof(proof)`` and ``proof.op`` keep working on a Proof.
    @property
    def op(self) -> ProofOp:
        return self.certificate.op

    @property
    def src(self) -> tuple[int, ...]:
        return self.certificate.src

    @property
    def tgt(self) -> tuple[int, ...]:
        return self.certificate.tgt

    @property
    def children(self) -> list[ProofTree]:
        return self.certificate.children

    # ─── owned behaviour ────────────────────────────────────────────────────
    def verify(self, *, check_ruleapp: Any = None,
               check_congruence: Any = None) -> bool:
        """Replay this proof against an independent checker (``verify_proof``),
        folding the ``(σ,v)`` labels via this proof's enrichment groups.

        When a hook is not passed explicitly, it is auto-supplied from ``self.carrier``
        via the late-bound ``set_verify_backend`` plug — so a store-coupled
        ``check_congruence`` (nullary congruence) and ``check_ruleapp`` (rule replay) make
        verification independent of the verdict layer without the caller threading them by
        hand. Explicit args always win; no carrier / no plug ⇒ store-free."""
        enr = self.enrichment
        if enr is None and self.carrier is not None:
            enr = getattr(self.carrier, "_enrichment", None)
        if (check_ruleapp is None or check_congruence is None) and self.carrier is not None:
            builder = _VERIFY_HOOKS.get("builder")
            if builder is not None:
                hooks = builder(self.carrier) or {}
                if check_ruleapp is None:
                    check_ruleapp = hooks.get("check_ruleapp")
                if check_congruence is None:
                    check_congruence = hooks.get("check_congruence")
        return verify_proof(self.certificate, self.theory, enrichment=enr,
                            check_ruleapp=check_ruleapp,
                            check_congruence=check_congruence)

    @property
    def steps(self) -> list[ProofTree]:
        """The ordered micro-steps (auto-extracted; ``flatten_steps``)."""
        return flatten_steps(self.certificate)

    @property
    def table(self) -> list[dict]:
        """The proof as display rows (``proof_table``)."""
        return proof_table(self.certificate)

    def replay(self, **kw):
        """The forward destructive reduction chain (distinct intermediate
        diagrams). Late-bound to the functor layer."""
        fn = _RENDER["replay"]
        if fn is None:
            raise ProofRenderUnavailable(
                "Proof.replay needs the functor layer — import ehyp.functors first."
            )
        return fn(self, **kw)

    def draw(self, **kw):
        """Draw the proof as a SINGLE discopy equation with the rule name on each
        arrow (``⟦L⟧ ─[r₁]→ ⟦i⟧ ─[r₂]→ ⟦R⟧``). Late-bound to the functor layer."""
        fn = _RENDER["draw"]
        if fn is None:
            raise ProofRenderUnavailable(
                "Proof.draw needs the functor layer — import ehyp.functors first."
            )
        return fn(self, **kw)

    def descend(self, descend_to: Any = None):
        """Enrichment Descent (SEMANTICS §10.6): re-prove this goal at a lower enrichment
        rung so the absorbed ``*`` (canonizer/``DEFINITION``) steps de-absorb into
        EXPLICIT generator firings — the meta-spider becomes opaque generator rows.
        ``descend_to`` is the caller's chosen "satisfiable bottom" (default: this
        enrichment with the absorbing structure stripped — the explicit rung). Returns
        the expanded ``Proof`` if the lower rung converges, else ``self`` (the absorbed
        ``(σ,v)`` certificate is trusted — ``expandable=False`` fallback). Late-bound
        to the functor layer (it re-lowers + re-saturates)."""
        fn = _RENDER["descend"]
        if fn is None:
            raise ProofRenderUnavailable(
                "Proof.descend needs the functor layer — import ehyp.functors first."
            )
        return fn(self, descend_to)

    # ─── representation (pure; egglog-style labelled chain) ─────────────────
    def _arrows(self) -> list[tuple[int, int, str, bool]]:
        """(src, tgt, rule-label, absorbed?) per micro-step. ``absorbed`` marks a
        DEFINITION (canonizer-absorbed law) step — rendered with a trailing ``*``."""
        out: list[tuple[int, int, str, bool]] = []
        for s in self.steps:
            if s.op is ProofOp.REFL:
                continue
            absorbed = s.op is ProofOp.DEFINITION
            lbl = s.label or s.op.value
            src = s.src[0] if s.src else self.lhs
            tgt = s.tgt[0] if s.tgt else self.rhs
            out.append((int(src), int(tgt), lbl, absorbed))
        return out

    def chain_str(self) -> str:
        """The labelled reduction chain WITHOUT the leading name —
        ``⟦L⟧ ─[r₁]→ ⟦i⟧ ─[r₂*]→ ⟦R⟧`` (``*`` = absorbed law)."""
        arrows = self._arrows()
        if not arrows:
            return f"⟦{self.lhs}⟧ ≡ ⟦{self.rhs}⟧  (refl)"
        chain = f"⟦{arrows[0][0]}⟧"
        for _src, tgt, lbl, absorbed in arrows:
            mark = "*" if absorbed else ""
            chain += f" ─[{lbl}{mark}]→ ⟦{tgt}⟧"
        return chain

    def __str__(self) -> str:
        return f"{self.name}: {self.chain_str()}"

    def _repr_markdown_(self) -> str:
        arrows = self._arrows()
        if not arrows:
            return f"**{self.name}** — $⟦{self.lhs}⟧ \\equiv ⟦{self.rhs}⟧$ &nbsp;(reflexivity)"
        parts = [f"⟦{arrows[0][0]}⟧"]
        for _src, tgt, lbl, absorbed in arrows:
            mark = r"\ast" if absorbed else ""
            safe = lbl.replace("_", r"\_")
            parts.append(f"\\xrightarrow{{\\;\\texttt{{{safe}}}{mark}\\;}} ⟦{tgt}⟧")
        body = " ".join(parts)
        legend = " &nbsp;·&nbsp; ``*`` = absorbed law" if any(a[3] for a in arrows) else ""
        return f"**{self.name}** &nbsp; ({len(arrows)} step(s)){legend}\n\n$${body}$$"

    def _repr_mimebundle_(self, include=None, exclude=None):
        fn = _RENDER["mimebundle"]
        if fn is None:
            return None   # no render backend → frontends fall back to _repr_markdown_
        return fn(self, include, exclude)

    def __repr__(self) -> str:
        n = len(self._arrows())
        return f"Proof({self.name!r}, {n} step(s), {self.op.value})"


def _as_tree(proof) -> "ProofTree | None":
    """Accept a ``Proof`` or a raw ``ProofTree`` (or None) — the free functions
    stay callable on either, so every existing caller keeps working."""
    if proof is None:
        return None
    return proof.certificate if isinstance(proof, Proof) else proof


def _column_identity(group: Any) -> int:
    """The int64-column identity of a ``Group`` (the value the UF ``sign``/``val``
    column holds for the identity element). 0 for every ``numba_fold`` group
    (``xor``/``add`` identity = 0); a non-int group identity (e.g. a Braid word,
    which the column stores abelianised) still reads 0 on the column."""
    ident = getattr(group, "identity", 0)
    return ident if isinstance(ident, int) else 0


def verify_proof(proof: ProofTree, theory: Any = None, *,
                 enrichment: Any = None, check_ruleapp: Any = None,
                 check_congruence: Any = None) -> bool:
    """[See [suciu] independence] Proof replay — the same tree verifier the
    references use (egg/egglog re-apply rewrites; the predecessor prototype's
    ``verify_proof(proof, theory, check_ruleapp=)``).

    Three layers:
      * AXIS-1 (σ,v) (always; generic via ``enrichment``): REFL must be the IDENTITY
        relation; a leaf (APPLY/DEFINITION) asserting a NON-identity ``(σ,v)`` must carry
        a justifying ``label`` (the silent-hole check). σ folds by ``G``, v by
        ``Q_uf`` — a direct product, σ acting trivially on v (semidirect G⋉Q is the future
        rung). With ``enrichment=None`` the identity is the numba-column 0 (sound for every
        numba_fold doctrine).
      * STRUCTURAL (always): REFL is valid ONLY for ``x ≡ x`` (a mismatched REFL —
        explain's gap/cycle-bridge leaf — is rejected); TRANS children chain
        end-to-end (``childᵢ.tgt == childᵢ₊₁.src``) and span the endpoints; a
        CONGRUENCE must carry witness children (a childless non-reflexive congruence
        is rejected) and each recurses; a malformed shape is rejected. APPLY and
        DEFINITION leaves are TRUSTED store-free (see below) — the structural layer
        does not re-derive them, so store-free verification is necessary, not
        sufficient; the store-coupled hook is the sound checker.
      * RULE-LEAF (``check_ruleapp`` hook): for an APPLY leaf, ``check_ruleapp(step)``
        is the domain replay — the STORE-COUPLED checker (``carrier_matcher.
        make_ruleapp_checker``) re-instantiates the rule under the recorded ``subst``
        (μ) and confirms it reaches the step's endpoints. With NO hook the structural
        check stands (store-free; an APPLY leaf is trusted — the carrier-side firing
        already derived it). DEFINITION (canonizer law) leaves are trusted either way
        (accepted as absorbed-law certificates; not re-derived).

    Returns True if the proof verifies; False if a step is malformed or a
    ``check_ruleapp`` replay fails."""
    proof = _as_tree(proof)   # accept a Proof wrapper or a raw ProofTree
    if proof is None:
        return False
    # Axis-1 (σ,v): the identity element of the enrichment groups (generic — no
    # ``if doctrine ==``; a trivial doctrine folds by ``Trivial`` so this is 0 and the
    # checks below are no-ops). ``enrichment=None`` ⇒ the numba-column identity 0.
    g_id = _column_identity(enrichment.G) if enrichment is not None else 0
    q_id = _column_identity(enrichment.Q_uf) if enrichment is not None else 0

    op = proof.op
    if op is ProofOp.REFL:
        # Reflexivity justifies ONLY ``x ≡ x`` at the IDENTITY relation. ``explain``
        # emits ``REFL(x, y)`` with x ≠ y as a "gap"/"cycle-bridge" leaf when it cannot
        # close a sub-proof — an UN-closed proof, rejected. A REFL carrying a
        # non-identity (σ,v) is likewise unsound (it claims x≡x but with a real
        # relation), so require identity labels too.
        return proof.src == proof.tgt and proof.sign == g_id and proof.val == q_id
    if op in (ProofOp.INJECTIVE, ProofOp.ABSURD, ProofOp.CASES):
        raise NotImplementedError(
            f"Zakhour primitive {op.value!r} is not implemented"
        )

    def _recurse(c):
        return verify_proof(c, theory, enrichment=enrichment,
                            check_ruleapp=check_ruleapp,
                            check_congruence=check_congruence)

    def _leaf_relation_ok(leaf) -> bool:
        # The silent-hole check: a leaf asserting a non-identity relation
        # (σ,v) MUST carry a justifying label — an unlabelled non-trivial relation is
        # exactly the dropped-σ bug. Identity relations need no label.
        if leaf.sign == g_id and leaf.val == q_id:
            return True
        return bool(leaf.label)

    if op is ProofOp.TRANS:
        kids = proof.children
        if not kids:
            return proof.src == proof.tgt
        if kids[0].src != proof.src or kids[-1].tgt != proof.tgt:
            return False
        for i in range(len(kids) - 1):
            if kids[i].tgt != kids[i + 1].src:
                return False
        return all(_recurse(c) for c in kids)
    if op is ProofOp.CONGRUENCE:
        # A childless CONGRUENCE justifies nothing (``all([]) == True`` would let it
        # "prove" any a ≡ b). Store-free we can only accept the degenerate reflexive
        # case; a genuine same-op/no-input congruence must be checked with the
        # store-coupled resolver (Carrier.explain supplies it), not trusted blind.
        if not proof.children:
            if proof.src == proof.tgt:
                return True
            # NULLARY-op congruence (``f() ≡ f()``): vacuously true but childless.
            # ``check_congruence`` resolves ``cong_cells`` in the carrier and accepts
            # iff both are the same op with zero inputs — an independent store-coupled
            # check, not a blind trust. No hook ⇒ reject (store-free).
            return check_congruence is not None and check_congruence(proof)
        return all(_recurse(c) for c in proof.children)
    if op is ProofOp.APPLY:
        if not _leaf_relation_ok(proof):
            return False
        if check_ruleapp is not None and not proof.children and not check_ruleapp(proof):
            return False
        return all(_recurse(c) for c in proof.children)
    if op is ProofOp.DEFINITION:
        if not _leaf_relation_ok(proof):
            return False
        return all(_recurse(c) for c in proof.children)
    return False


def flatten_steps(proof: ProofTree | None) -> list[ProofTree]:
    """Left-to-right leaf steps of a proof tree — the ordered micro-steps
    (APPLY / DEFINITION / REFL leaves and CONGRUENCE nodes with no children).

    A CONGRUENCE node WITH children is recursed into (its children are the real
    micro-steps); a childless leaf (APPLY rule firing, DEFINITION absorbed law,
    REFL bridge, opaque congruence) is emitted as one step. This is what the
    proof table / drawn chain iterate over — auto-extracted, never hand-written."""
    proof = _as_tree(proof)
    if proof is None:
        return []
    out: list[ProofTree] = []

    def walk(node: ProofTree) -> None:
        if node.children:
            for c in node.children:
                walk(c)
        else:
            out.append(node)

    walk(proof)
    return out


def proof_table(proof: ProofTree | None) -> list[dict]:
    """Auto-extract the proof as table rows (one per micro-step) for display.

    Each row: ``step`` index, ``kind`` (the ProofOp), ``rule`` (the authored rule
    / absorbed-law name), and the ``src → tgt`` e-class wires the step equated.
    Pure — no carrier needed."""
    rows: list[dict] = []
    for i, step in enumerate(flatten_steps(proof)):
        rows.append({
            "step": i + 1,
            "kind": step.op.value,
            "rule": step.label or ("—" if step.op is ProofOp.REFL else step.op.value),
            "src": step.src[0] if step.src else None,
            "tgt": step.tgt[0] if step.tgt else None,
        })
    return rows


__all__ = [
    "ProofOp", "ProofStep", "ProofTree", "ProofForest", "Proof",
    "CellResolver", "Canon",
    "verify_proof", "flatten_steps", "proof_table",
    "set_render_backend", "ProofRenderUnavailable",
]
