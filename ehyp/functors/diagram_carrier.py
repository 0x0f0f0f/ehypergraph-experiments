"""
``ehyp.functors.diagram_carrier`` — lowering functor.

# === LOWERING — boundary-threaded frame walk (alifib pushout in flat SoA) ===
# Algorithm: walk diagram.boxes + offsets, maintain int64 frame of active wires.
# Each box consumes n_in wires from frame at offset, produces n_out fresh wires.
# Wire reuse via frame slot identification = alifib's pushout in disguise.
# Cite: [bonchi-i] cospan encoding; [tiurin-2024-e-hypergraphs];
#       [hk-book] §8.3 pasting; alifib (github.com/ahadziha/alifib) src/core/pushout.rs.

Roles:
  - program: lower is a functor discopy.monoidal → Carrier_internal.
  - datum:   the frame (int64[current_width]) is data, mutated in place per box.
  - proof:   lower(d).equiv(lower(d)) trivial via gid identity (hashcons hit).

Not kept: alifib retains paste_history[dim] for higher-categorical reasoning;
we flatten to SoA shards. A CSR view could reconstruct it on demand.
"""
from __future__ import annotations


import numpy as np

from discopy.monoidal import Box, Diagram

from ehyp.functors._phase import phase_value


def _op_sym_of(box: Box):
    """Get the op symbol from a Box. OpBox uses data; plain Box falls back to name."""
    # Defer to syntax module's helper.
    from ehyp.rewrite import _op_sym
    return _op_sym(box)


def _is_tracer_authored(diagram) -> bool:
    """True iff every box of ``diagram`` is a tracer ``OpBox`` head (or the diagram
    is boxless, e.g. a bare-variable wire ``Id(?x)``).

    This is the PROVENANCE discriminator that separates the two authoring styles a
    rule LHS/RHS can come from, which look IDENTICAL once lowered (both have
    ``?``-prefixed ``VarTy`` boundary feet):

      * **term-tracer fragment** (``vars``/``term``; all ``OpBox``): a repeated
        foot name like ``?x⊗?x`` MEANS the *same* variable (the Cartesian/coarity-1
        ``x+x`` idempotence convention — copy is free). These must be keyed by NAME
        so the matcher emits the equality guard.
      * **string-diagram fragment** (raw discopy generators — ``Merge``, ``Spider``,
        ``Swap``, …): repeated feet of the same VarTy ``?A⊗?A⊗?A`` are *distinct*
        linear wires (a monoid law ``(μ⊗id);μ`` has three independent inputs that
        merely share a type). These must be keyed by OCCURRENCE, else they collapse
        to the diagonal ``merge(merge(v,v),v)`` and the rule never fires.

    ``_is_term_fragment`` cannot make this call: a ``Merge`` box is coarity-1 and
    non-hole, so it classifies ``merge_assoc`` as a term fragment. The box TYPE
    (``OpBox`` vs a discopy structural generator) is the provenance signal."""
    from ehyp.rewrite import OpBox
    return all(isinstance(b, OpBox) for b in diagram.boxes)


def _rule_is_redundant_after_canon(carrier, rule) -> bool:
    """True iff ``rule`` reduces to ``LHS ≡ RHS`` (the same object) once both sides
    are lowered and the carrier's enrichment canonizer runs — i.e. firing it would
    be a no-op. Saturate must skip such redundant rules.

    This is doctrine-dependent on purpose. Policy: a rule in the theory fires
    unless, after lowering, it collapses to an identity. Examples:

      * Frobenius/ZX spider laws (``monoid_assoc``, ``frobenius_law``, ``special``):
        under a spider enrichment both sides fuse to the same spider, so the rule is
        redundant → skip (this is what keeps ``fuse_spiders`` the sole spider path
        and avoids the divergent ``S(0,0)`` intern from firing the special law).
      * the same spider law under MONOIDAL (no canonizer): the sides do not collapse,
        so the rule is not redundant → it fires (a spider equation in the theory
        is used as an ordinary rewrite).
      * markov ``merge_assoc`` (no canonizer fuses ``Merge``): sides stay distinct →
        fires.

    Implemented by replaying the rule in a throwaway carrier with the same
    enrichment but no theory (so ``saturate`` only canonizes + closes congruence,
    never fires a rule) and asking whether the two roots are boundary-equivalent."""
    from ehyp.core.carrier import Carrier

    enr = getattr(carrier, "_enrichment", None)
    if enr is None:
        return False
    scratch = Carrier(enrichment=enr)
    env: dict = {}
    lhs = lower(scratch, rule.lhs, wire_env=env, share_by="occurrence")
    rhs = lower(scratch, rule.rhs, wire_env=env, share_by="occurrence")
    if lhs.shape[0] == 0 or rhs.shape[0] == 0 or lhs.shape[0] != rhs.shape[0]:
        return False
    scratch.saturate(fuel=4)            # canonize + congruence only (no rules)
    return all(
        scratch.boundary_equiv(int(lhs[i]), int(rhs[i]))
        for i in range(lhs.shape[0])
    )


def _is_symmetric_swap(box) -> bool:
    """True iff ``box`` is a symmetric-monoidal swap (``discopy.symmetric.Swap``).

    A braided ``Braid`` (σ²≠id) is NOT a symmetric ``Swap`` so it is never
    absorbed — correct, braids are genuine cells (`[delpeuch-vicary]`). Lazy
    import keeps this functor loadable without the symmetric module."""
    try:
        from discopy.symmetric import Swap
    except ImportError:
        return False
    return isinstance(box, Swap)


def _generator_op_sym(box):
    """The op identity of any box, type-erased — basic e-matching: a rule pattern's
    head matches a concrete instance's head regardless of the wire types.

    Why this is general. A plain user ``Box`` / our ``OpBox`` /
    ``HoleBox`` already has a type-free ``name``/``data`` (``'f'``), so a pattern
    ``f`` already matches an instance ``f``. But every discopy
    structural generator (Braid/Twist/Swap/Cup/Cap/Curry/Eval/…) bakes the wire types
    into ``.name`` (``'Braid(A, B)'``, ``'Twist(A)'``, ``'Cup(A, A.r)'``), so a
    pattern ``Twist(?A)`` (``.name == 'Twist(?A)'``) could never equal a concrete
    ``'Twist(C)'`` — the matcher compares op symbols literally.

    The rule (one, for all boxes): key a generator on its head = ``("gen", class,
    phase, is_dagger, z)`` — the generator kind (class) + its non-type intrinsic data
    (ZX ``phase``, orientation ``is_dagger`` for braid/twist/dagger, winding ``z`` for
    rigid duals), with wire types erased (they live on the wires; the generators'
    laws are type-parametric, so erasure preserves them). The
    Frobenius/ZX spider is dispatched separately (``_spider_op_sym``) because its key
    also drives the fusion canonizer (needs colour+typ, phase summed not distinguished)."""
    cls = type(box).__name__
    # A box whose CLASS name ends in ``Box`` is a plain user box / our ``OpBox`` /
    # ``_HoleBox`` — its ``name``/``data`` is the type-free head already (discopy's
    # convention: only the named-``*Box`` classes carry a user head; every STRUCTURAL
    # GENERATOR is a differently-named subclass — Braid/Twist/Swap/Cup/Cap/Curry/Eval/
    # … — whose ``.name`` bakes in the wire types). So: ``*Box`` ⇒ name/data;
    # otherwise ⇒ the type-erased generator head.
    if cls.endswith("Box"):
        return _op_sym_of(box)
    return ("gen", cls, getattr(box, "phase", None),
            bool(getattr(box, "is_dagger", False)), getattr(box, "z", None))


def _is_copy(box) -> bool:
    """True iff ``box`` is a Cartesian/Markov copy (``discopy.markov.Copy``).

    A copy has an atomic dom and ``cod = dom^⊗n``; absorbing it as a frame
    duplication is sound only when copy is NATURAL (Cartesian, `[fox-1976]`).
    Lazy import keeps this functor loadable without the markov module."""
    try:
        from discopy.markov import Copy
    except ImportError:
        return False
    return isinstance(box, Copy)


def _is_discard(box) -> bool:
    """True iff ``box`` is a Cartesian/Markov discard (``discopy.markov.Discard``).

    A discard has ``cod = I``; absorbing it as a frame drop is sound whenever
    discard is natural (semicartesian/affine, `[cho-jacobs-2019]`)."""
    try:
        from discopy.markov import Discard
    except ImportError:
        return False
    return isinstance(box, Discard)


def _is_cap(box) -> bool:
    """True iff ``box`` is a rigid cap ``η : I → x*⊗x`` (``discopy.rigid.Cap``,
    the base of compact/pivotal/ribbon). Absorbed as a bent wire (a frame
    DOUBLING) when ``absorb_snakes``. Lazy import keeps the functor loadable."""
    try:
        from discopy.rigid import Cap
    except ImportError:
        return False
    return isinstance(box, Cap)


def _is_cup(box) -> bool:
    """True iff ``box`` is a rigid cup ``ε : x⊗x* → I`` (``discopy.rigid.Cup``).
    Absorbed as a wire UNION (the bend connects the two consumed wires)."""
    try:
        from discopy.rigid import Cup
    except ImportError:
        return False
    return isinstance(box, Cup)


def _mergeable_operator_names(enrichment) -> frozenset:
    """The operator names the enrichment declares fusable — a mergeable-spider vertex — read from the
    PROP supply ``W``: the special-Frobenius operators (``W.frobenius``) and the colour spiders
    (``W.colours_on_sign``). Empty ⇒ the doctrine supplies no fusion (every generator is an opaque
    ordered vertex). Config-driven, maps to the PROP; no type/string gate."""
    W = enrichment.W
    return frozenset(W.frobenius) | frozenset(W.colours_on_sign)


def _is_mergeable_generator(box, enrichment) -> bool:
    """True iff ``box``'s operator is declared a mergeable spider by the enrichment (``W``) —
    a config-driven check, not a per-class one.
    A doctrine that SUPPLIES special-commutative-Frobenius / colour spiders lists their
    operators in ``W``; the engine reads that config to decide mergeable-vs-opaque. Every generator is
    a UF vertex either way — this only decides whether its legs fuse as a multiset (spider) or stay an
    ordered opaque box. The algebra ``(G, Q, W)`` dictates the doctrine; no stringy per-op branch."""
    return type(box).__name__ in _mergeable_operator_names(enrichment)


def _spider_op_sym(box) -> tuple:
    """The op key for a spider = its OPERATOR IDENTITY alone: ``("spider",
    operator_name)`` where ``operator_name = type(box).__name__`` (``Z``/``X`` for ZX,
    ``Spider`` for Frobenius). "colour" is a ZX-consumer word; the data structure knows
    only named operators. The enrichment declares which operators fuse
    (``SpiderFusion.operators``).

    Neither arity nor phase live in the key: arity is the REBUILD signature's ``n_out``;
    phase is a per-cell analysis value (the ``_val`` column — ``phase_value`` /
    ``_phase.Phase``), summed on fusion by the value's own ``+`` (pyzx `add_to_phase`).
    So ``Z(2,1,¼)`` and ``Z(1,2,½)`` share the op ``("spider","Z")`` and differ only by
    (arity, value) — exactly what lets the fusion canonizer group connected
    same-operator spiders and add their phases."""
    return ("spider", type(box).__name__)


def _is_trace(box) -> bool:
    """True iff ``box`` is a categorical trace (``discopy.traced.Trace`` — base
    of symmetric/balanced). Absorbed as a feedback loop when ``absorb_trace``.
    A balanced/ribbon trace carries a twist and is gated OFF (see
    ``Enrichment.absorb_trace``). Lazy import keeps the functor loadable."""
    try:
        from discopy.traced import Trace
    except ImportError:
        return False
    return isinstance(box, Trace)


def _is_identity_box(box) -> bool:
    """Test if a box is an identity — skip intern in that case.

    discopy.Id is a factory, not a class; identity diagrams have empty .boxes
    so they never reach the per-box walk. Plain Box with name="" + matching
    dom/cod would also be id-like."""
    return (
        hasattr(box, "name") and box.name == ""
        and len(box.dom) == len(box.cod)
    )


def lower(
    carrier, diagram: Diagram, *,
    wire_env: dict | None = None,
    in_frame: np.ndarray | None = None,
    share_by: str = "name",
    dom_out: list | None = None,
    type_wires: bool = True,
) -> np.ndarray:
    """Lower a discopy Diagram into the carrier; return the output-wire frame.

    Functor laws [See tests/functors/diagram_carrier.py]:
      * lower(Id(X)) returns same frame (no intern calls)
      * lower(f >> g) sequences the box-walk; outputs of f are inputs of g
      * lower(f @ g) tensors via frame concatenation

    Args:
        carrier: a ``ehyp.core.Carrier`` (has ``_uf`` + ``_store``).
        diagram: any ``discopy.monoidal.Diagram``.
        wire_env: optional ``dict[str, int]`` mapping VarTy names → wire ids;
            used to SHARE wires across the LHS/RHS of a Rule. When None, every
            dom slot gets a fresh wire.
        in_frame: optional explicit positional input frame. When given it IS the
            starting frame (the dom-slot allocation is skipped) — used by the
            ``Trace`` branch to lower an inner diagram with caller-chosen wires
            (the traced feedback leg). Mutually exclusive with ``wire_env``.
        share_by: how ``wire_env`` keys boundary wires.
            ``"name"`` (default) — by object name, the binding mechanism for
            RULE pattern variables (a VarTy ``?x`` on lhs and rhs is one wire).
            ``"position"`` — by dom INDEX, the correct interface sharing for an
            equation GOAL: the i-th input boundary is one wire shared lhs↔rhs and
            DISTINCT from the j-th. Name-keying collides on repeated types
            (``X⊗X`` → one wire), which silently weakens a multi-input theorem to
            its diagonal; position-keying proves it generally. Position-keying
            also handles ``PRO`` (integer) objects that have no ``.name`` (ZX).

    Returns:
        ``int64[len(diagram.cod)]`` — wire-ids of the output boundary.
    """
    # Input boundary. Either supplied positionally (recursive Trace lowering) or
    # built per dom slot, reusing a shared wire from wire_env else fresh.
    n_in = len(diagram.dom)
    if in_frame is not None:
        frame = np.asarray(in_frame, dtype=np.int64).copy()
    elif n_in > 0:
        frame = np.empty(n_in, dtype=np.int64)
        _occ: dict[str, int] = {}
        for i, ob in enumerate(diagram.dom.inside):
            name = str(getattr(ob, "name", ob))
            if share_by == "position":
                key = i
            elif share_by == "occurrence":
                # ``name#occurrence`` — distinct-named vars share by name (so a
                # reorder like b+a vs a+b stays DISTINCT until a rule fires),
                # while a repeated type (X⊗X) gets distinct wires per occurrence
                # (no spurious diagonal collapse). The correct goal-boundary key.
                occ = _occ.get(name, 0)
                _occ[name] = occ + 1
                key = f"{name}#{occ}"
            elif share_by == "varty":
                # VarTy pattern variables (names starting with ``?``) share by
                # name across LHS/RHS of a rule — the binding mechanism. Concrete
                # types (``X``, ``qubit``) get per-occurrence fresh wires so that
                # ``g : X@X -> X`` does not collapse its two input wires (a
                # spurious diagonal constraint that makes the rule unmatchable on
                # non-diagonal inputs).
                if name.startswith("?"):
                    key = name
                else:
                    occ = _occ.get(name, 0)
                    _occ[name] = occ + 1
                    key = f"{name}#{occ}"
            else:  # "name" — pattern-variable binding for RULES (repeats collide)
                key = name
            if wire_env is not None and key in wire_env:
                frame[i] = wire_env[key]
            else:
                w = carrier._uf.fresh()
                frame[i] = w
                if wire_env is not None:
                    wire_env[key] = w
            # Label the input-boundary wire with its object (the dom slot's ``Ob``),
            # so a derived/extracted diagram is faithfully typed.
            # Skipped for rule PATTERNS (``type_wires=False``): a pattern's ``VarTy``
            # ``?A`` must NOT pollute ``op_cod`` and so leak ``?A`` onto concrete
            # derived wires (the goal lowers concrete objects ⇒ those win).
            if type_wires:
                carrier._store.type_wire(int(frame[i]), ob)
    else:
        frame = np.empty(0, dtype=np.int64)

    # Capture the INPUT-boundary frame for callers that need the full interface
    # (e.g. ``extract_to_diagram`` / ``forward_replay`` reconstruct a diagram between
    # its dom and cod wires). Snapshot before the box-walk mutates ``frame``.
    if dom_out is not None:
        dom_out.clear()
        dom_out.extend(int(w) for w in frame)

    # Symmetric-structure absorption: when the enrichment says so, a swap is
    # not a cell — it is how wires cross (the Bonchi SDRT-II / chyp cospan
    # encoding). Lowering it as a frame-slot permutation makes swap_invol
    # (σ²=id) and swap_nat hold by construction — zero cells, zero rules.
    _enr = getattr(carrier, "_enrichment", None)
    absorb_swaps = bool(getattr(_enr, "absorb_swaps", False))
    # Cartesian/Markov-structure absorption (the SAFE-tier analogue of swap):
    # copy Δ = a frame DUPLICATION (output wires ARE the input wire) and discard
    # ε = a frame DROP. Lowering them as frame ops — not cells — makes the
    # comonoid counit/coassoc + copy_nat (cartesian) and discard naturality
    # (semicartesian) hold by construction/congruence. Enrichment-gated:
    # copy is absorbed only when natural (CARTESIAN, not MARKOV).
    absorb_copy = bool(getattr(_enr, "absorb_copy", False))
    absorb_discard = bool(getattr(_enr, "absorb_discard", False))
    # Compact-closed/rigid-structure absorption (AMBER): a cap η = a bent wire
    # (frame DOUBLING), a cup ε = a wire UNION (the bend joins two wires). The
    # snake/yanking identity then holds by construction. Closed loops (a cup
    # whose two wires are already connected) are recorded as scalar `loop` cells,
    # not silently dropped (cospan-of-hypergraph: a boundary-free component is a
    # scalar dimension).
    absorb_snakes = bool(getattr(_enr, "absorb_snakes", False))
    # Traced-structure absorption (AMBER): a trace is a feedback loop. Lowering
    # recurses into the inner diagram with a fresh interior wire for the traced
    # leg, then unions the inner output back to it. Yanking Tr(σ)=id and
    # vanishing Tr(f⊗id)=f hold by construction. The feedback union is between
    # interior wires (never two shared-boundary wires) so it does not leak —
    # unlike spider fusion, which is a canonizer, not a lowering op. SYMMETRIC
    # only; a balanced/ribbon trace has a twist.
    absorb_trace = bool(getattr(_enr, "absorb_trace", False))
    # Involution sign-fold (ℤ/2 enriched UF): a self-inverse 1→1 box (the ZX
    # Hadamard `H`) is lowered not as a cell but as a signed UF edge (sign 1).
    # Two applications XOR to sign 0 ⇒ `H;H = id` by construction; `H ≠ id`
    # (sign 1) stays distinct via the sign-aware `eq`.
    involution_ops = frozenset(getattr(_enr, "involution_ops", ()) or ())

    # Walk boxes by their offsets within the frame.
    for box, off in zip(diagram.boxes, diagram.offsets):
        n_box_in = len(box.dom)
        n_box_out = len(box.cod)

        if _is_identity_box(box):
            # Id passes its inputs through; no intern needed.
            continue

        if absorb_swaps and _is_symmetric_swap(box):
            # Permute the left/right blocks in the frame — no cell interned.
            n_left = len(box.left)
            seg = frame[off : off + n_box_in]
            frame = np.concatenate([
                frame[:off],
                seg[n_left:],
                seg[:n_left],
                frame[off + n_box_in:],
            ])
            continue

        if absorb_copy and _is_copy(box):
            # Δ : x → x^⊗n (atomic dom) — duplicate the consumed block n times.
            # The outputs ARE the inputs: zero cells, comonoid laws free.
            seg = frame[off : off + n_box_in]
            reps = n_box_out // n_box_in if n_box_in else n_box_out
            frame = np.concatenate([
                frame[:off],
                np.tile(seg, reps),
                frame[off + n_box_in:],
            ])
            continue

        if absorb_discard and _is_discard(box):
            # ε : x → I — drop the consumed slot(s). Zero cells.
            frame = np.concatenate([
                frame[:off],
                frame[off + n_box_in:],
            ])
            continue

        if absorb_snakes and _is_cap(box):
            # η : I → x*⊗x — a bent wire. Its 2k outputs are k bent wires; the
            # two ends of each bend ARE the same wire (nested pairing i ↔ 2k-1-i,
            # matching rigid's nested cups). Append [w0..w_{k-1}, w_{k-1}..w0].
            k = n_box_out // 2
            ws = carrier._uf.fresh_batch(k) if k > 0 else np.empty(0, dtype=np.int64)
            if type_wires:                                  # type the bent wires
                _cod = list(box.cod.inside)
                for _i, _w in enumerate(ws):
                    carrier._store.type_wire(int(_w), _cod[_i] if _i < len(_cod) else None)
            # Cap consumes nothing (n_box_in == 0); insert the bent wires at off.
            frame = np.concatenate([
                frame[:off],
                ws,
                ws[::-1],
                frame[off + n_box_in:],
            ])
            continue

        if absorb_snakes and _is_cup(box):
            # ε : x⊗x* → I — the bend joins the two consumed wires. Nested
            # pairing seg[i] ↔ seg[2k-1-i]. A pair already in the same UF class
            # closes a LOOP (a scalar dimension): record it as a `loop` cell
            # rather than silently dropping it.
            seg = frame[off : off + n_box_in]
            k = n_box_in // 2
            for i in range(k):
                p, q = int(seg[i]), int(seg[n_box_in - 1 - i])
                if carrier._uf.eq(p, q):
                    rep = int(carrier._uf.canon(p)[0])
                    carrier._store.intern(
                        grade=1, op_sym=("loop",), src=[rep], tgt=[rep],
                    )
                else:
                    carrier._uf.assert_eq(p, q)
            frame = np.concatenate([
                frame[:off],
                frame[off + n_box_in:],
            ])
            continue

        if absorb_trace and _is_trace(box):
            # Trace = feedback. box.dom/cod are the NON-traced boundary; the
            # inner ``arg`` has ``n_tr`` extra wires (left or right) fed back.
            arg = box.arg
            left = bool(getattr(box, "left", False))
            n_tr = len(arg.dom) - n_box_in
            b_in = frame[off : off + n_box_in]
            u = (carrier._uf.fresh_batch(n_tr) if n_tr > 0
                 else np.empty(0, dtype=np.int64))
            # Build the inner diagram's input frame: traced wires on the chosen
            # side, boundary wires on the other.
            arg_in = (np.concatenate([u, b_in]) if left
                      else np.concatenate([b_in, u]))
            arg_out = lower(carrier, arg, in_frame=arg_in)
            if left:
                u_out, y_out = arg_out[:n_tr], arg_out[n_tr:]
            else:
                y_out, u_out = arg_out[: len(arg_out) - n_tr], arg_out[len(arg_out) - n_tr:]
            # Feedback: union each traced output back to its fresh interior
            # input. An already-connected pair closes a loop (a scalar
            # dimension) → record a `loop` cell rather than dropping it.
            for i in range(n_tr):
                p, q = int(u_out[i]), int(u[i])
                if carrier._uf.eq(p, q):
                    rep = int(carrier._uf.canon(p)[0])
                    carrier._store.intern(
                        grade=1, op_sym=("loop",), src=[rep], tgt=[rep],
                    )
                else:
                    carrier._uf.assert_eq(p, q)
            frame = np.concatenate([
                frame[:off],
                y_out,
                frame[off + n_box_in:],
            ])
            continue

        if (involution_ops and n_box_in == 1 and n_box_out == 1
                and _op_sym_of(box) in involution_ops):
            # Self-inverse 1→1 box (Hadamard): a SIGNED UF edge, not a cell.
            # out = H(in); assert_eq(in, out, sign=1). Two H's XOR to sign 0.
            in_w = int(frame[off])
            out_w = int(carrier._uf.fresh())
            if type_wires:
                carrier._store.type_wire(out_w, box.cod.inside[0] if len(box.cod) else None)
            carrier._uf.assert_eq(in_w, out_w, sign=1)
            frame = np.concatenate([
                frame[:off],
                np.array([out_w], dtype=np.int64),
                frame[off + n_box_in:],
            ])
            continue

        # A phased ``(1,1)`` spider is not a UF edge — it falls through to a normal store
        # cell whose phase rides the ``_val`` analysis value the congruence keys on (the
        # ``SpiderFusion`` canonizer's phaseless-``S(1,1)=id`` pass still unions a zero-phase
        # spider's boundary). One phase carrier, one equality UF.

        # Slice the input wires from current frame.
        in_slice = frame[off : off + n_box_in].tolist()

        # Allocate output wires.
        if n_box_out > 0:
            out_wires = carrier._uf.fresh_batch(n_box_out)
        else:
            out_wires = np.empty(0, dtype=np.int64)

        # Colour on σ: a colourless spider whose colour rides the UF sign. The op key
        # is ``("spider",)`` for every colour; the box's colour maps to a σ-parity (its
        # index in ``colours_on_sign``; index 0 = the σ=0 reference colour). A σ=1 colour
        # (X) is lowered as the reference spider (Z) conjugated by an H on every leg — the
        # H is the ``G=ℤ/2`` σ=1 edge (``uf.assert_eq(..., sign=1)``), not a cell. The
        # σ-aware store preserves the leg σ, so σ-keyed fusion fuses
        # only same-colour neighbours and extraction reads colour from the leg σ.
        cos = carrier._enrichment.colours_on_sign
        if cos and _is_mergeable_generator(box, carrier._enrichment):
            # σ-parity = the box's index in ``colours_on_sign`` (Z→0 reference, X→1). A colourless/base
            # mergeable spider whose name is not a colour maps to parity 0 (the σ=0 reference) — colour
            # lives on the UF sign (the spider's colour is part of the UF enrichment σ).
            _nm = type(box).__name__
            parity = cos.index(_nm) if _nm in cos else 0
            value = phase_value(box)
            # Dart-model (1,1) fragment — "a 1-1 wire always has an implicit spider", made
            # literal: a phaseless (1,1) spider is a wire (a degree-2 identity vertex), so union
            # its in/out wire directly with colour on σ (its parity), no cell. The (1,1)
            # phaseless spider becomes a UF edge at lowering instead of a cell the
            # identity-removal canonizer collapses post-hoc. Guarded on ``type_wires`` (real data
            # only) — a rule pattern's (1,1) spider stays a cell so the matcher can match it.
            # A phased (1,1) spider stays a cell (below): our carrier is the Poincaré dual of a face
            # poset — a spider is a cell (a hyperedge with wire legs), so ``X = Z with σ=1 legs`` is
            # representable per-leg and colour-change ``H;Z(α);H = X(α)`` is definitional. Collapsing a
            # phased (1,1) to a single in→out UF edge loses the per-leg σ (the two H's cancel to σ=0)
            # and makes X ≡ Z, which is wrong across colours (pyzx: spider=vertex, H=edge type).
            if type_wires and n_box_in == 1 and n_box_out == 1 and not value:
                out_w = int(out_wires[0])
                if type_wires:
                    carrier._store.type_wire(
                        out_w, box.cod.inside[0] if len(box.cod) else None)
                carrier._uf.assert_eq(int(in_slice[0]), out_w, sign=parity)
                frame = np.concatenate([frame[:off], out_wires, frame[off + n_box_in:]])
                continue
            cell_out = out_wires.tolist()
            if parity == 0:
                cell_in, ext_out = in_slice, out_wires
            else:
                # X = the reference spider conjugated by an H on every leg, lowered with the
                # exact same σ=1 edge as an ``H`` box (a σ=1 UF edge, the fresh wire the
                # child) — so a standalone ``X(n,m,α)`` and ``Hⁿ;Z(n,m,α);Hᵐ`` lower to the
                # identical carrier state, making colour-change definitional (absorbed), not a
                # rule. Inputs: an H before the cell (frame wire → σ=1 edge → cell input);
                # outputs: an H after (cell output → σ=1 edge → frame). Mirrors the
                # ``involution_ops`` branch's convention (the new wire is the child).
                cell_in = []
                for w in in_slice:
                    nw = int(carrier._uf.fresh())
                    carrier._uf.assert_eq(int(w), nw, sign=1)
                    cell_in.append(nw)
                ext_list = []
                for w in cell_out:
                    nw = int(carrier._uf.fresh())
                    carrier._uf.assert_eq(int(w), nw, sign=1)
                    ext_list.append(nw)
                ext_out = np.array(ext_list, dtype=np.int64)
            carrier._store.intern(
                grade=1, op_sym=("spider",), src=cell_in, tgt=cell_out, value=value,
                dom_obj=list(box.dom.inside) if type_wires else None,
                cod_obj=list(box.cod.inside) if type_wires else None,
            )
            frame = np.concatenate([frame[:off], ext_out, frame[off + n_box_in:]])
            continue

        # Intern the box as a grade-1 cell. A Frobenius/ZX spider gets an
        # ARITY-INDEPENDENT colour key so that ``S(2,1)`` and ``S(1,2)`` on the
        # same object share an op_id (they differ only by coarity, which the
        # REBUILD signature now carries) — this is what lets the fusion
        # canonizer group connected same-colour spiders. Without it discopy
        # bakes the arity into the box name (``"Spider(2, 1, X)"``).
        if _is_mergeable_generator(box, carrier._enrichment):
            op_sym = _spider_op_sym(box)           # operator identity
            value = phase_value(box)               # phase → ANALYSIS VALUE (_val slot)
        else:
            op_sym = _generator_op_sym(box)        # GENERAL type-erased head (all boxes)
            value = None
        carrier._store.intern(
            grade=1, op_sym=op_sym,
            src=in_slice, tgt=out_wires.tolist(), value=value,
            dom_obj=list(box.dom.inside) if type_wires else None,
            cod_obj=list(box.cod.inside) if type_wires else None,
        )

        # Replace the consumed slice with the new outputs.
        frame = np.concatenate([
            frame[:off],
            out_wires,
            frame[off + n_box_in:],
        ])

    return frame


def lower_rule(carrier, rule) -> int:
    """Lower a syntax ``Rule`` into the carrier as a grade-2 cell.

    The rule is a real grade-2 cell whose src = [lhs_root_gid]
    and tgt = [rhs_root_gid]. Shared VarTy names between lhs/rhs use shared
    wire ids (the rule's pattern variables — bound by name).

    Returns the rule's gid (grade-2 tagged int64).
    """
    # Lower both sides with a shared wire environment so the rule's pattern
    # variables map to the SAME wires on lhs and rhs. The KEYING is provenance-
    # aware:
    #   * term-tracer rules (``x+x``) → ``share_by="varty"``: a repeated foot name
    #     means the same variable, so feet are shared by name and the
    #     matcher applies the equality guard (idempotence ``x+x→x`` fires only on the
    #     diagonal). Concrete (non-``?``) types still get per-occurrence wires.
    #   * redundant-after-canon rules → ``share_by="varty"`` too: if a rule's two
    #     sides collapse to the same object once the enrichment's canonizer runs
    #     (``_rule_is_redundant_after_canon``), firing it is a no-op — and for the
    #     Frobenius/ZX spider laws it is also divergent (firing the special law drives
    #     ``fuse_spiders`` to intern a degenerate ``S(0,0)``). Keeping these diagonal-
    #     collapsed (dead) leaves the canonizer the sole path. This is doctrine-
    #     dependent: the same spider law under MONOIDAL is not redundant (no canonizer)
    #     so it fires.
    #   * other string-diagram rules the canonizer does not absorb (markov ``Merge``,
    #     custom ``f``/``g``/``h``) → ``share_by="occurrence"``: repeated
    #     feet of one VarTy (``?A⊗?A⊗?A`` in a monoid law ``(μ⊗id);μ``) are distinct
    #     linear wires shared lhs↔rhs by position. ``varty`` would collapse them to
    #     the diagonal ``merge(merge(v,v),v)`` and the rule could never fire.
    term_authored = _is_tracer_authored(rule.lhs) and _is_tracer_authored(rule.rhs)
    share = "varty" if (term_authored or _rule_is_redundant_after_canon(carrier, rule)) else "occurrence"
    shared_env: dict = {}
    # ``type_wires=False``: a rule PATTERN's ``VarTy`` objects must not register into
    # ``op_cod`` (they would leak ``?A`` onto concrete WRITE-derived wires). Concrete
    # datum lowering supplies the real objects; the matcher is type-erased anyway.
    lhs_frame = lower(carrier, rule.lhs, wire_env=shared_env, share_by=share,
                      type_wires=False)
    rhs_frame = lower(carrier, rule.rhs, wire_env=shared_env, share_by=share,
                      type_wires=False)

    # For coarity-1 rules (the common case), frames are single wires.
    # The "rule cell" at grade 2 references the output wires of both sides.
    # We use the wires as the rule's src/tgt for now.
    if len(lhs_frame) == 0 or len(rhs_frame) == 0:
        # Empty cod is not supported yet; skip the rule.
        return -1

    rule_gid = carrier._store.intern(
        grade=2,
        op_sym=("rule", rule.name, getattr(rule, "equiv", False)),
        src=lhs_frame.tolist(),
        tgt=rhs_frame.tolist(),
    )
    return rule_gid


def lower_theory(carrier, theory, *, immutable: bool = False):
    """Lower a syntax ``Theory`` into the carrier as a grade-3 ``theory_set``
    cell (SEMANTICS §14.1).

    Two-step lowering:
      1. Lower each rule → grade-2 cell, collect ``rule_gids``.
      2. Append ONE grade-3 row with ``op_sym=("theory_set", theory.name)``,
         ``src=()``, ``tgt=tuple(rule_gids)``. The carrier becomes
         **homoiconic at grade-3** — the theory IS a cell.

    Auto-alpha-renames the theory before lowering (idempotent — re-calling
    on an already-renamed theory short-circuits). This guarantees pattern
    variables across rules cannot alias through the shared ``wire_env``.

    Categorically: ``lower_theory`` factors as
    ``alpha_rename ; lower_rules ; intern_theory_set`` — three functorial
    legs of the same lowering pipeline (SEMANTICS §14.1: one pipeline).

    Args:
        carrier: a ``ehyp.core.Carrier``.
        theory: a ``ehyp.rewrite.Theory``.
        immutable: when True, shallow-copy the carrier first; return
            ``(new_carrier, theory_cell_gid)`` instead of just the gid.

    Returns:
        ``int`` — the theory cell's gid (tagged at grade-3); OR
        ``(Carrier, int)`` when ``immutable=True``.
    """
    if not theory._renamed:
        from ehyp.rewrite import alpha_rename
        theory = alpha_rename(theory)

    if immutable:
        import copy as _copy
        carrier = _copy.copy(carrier)

    # The grade-1 cells lowered from the rules' LHS/RHS patterns are program, not
    # datum — the matcher must not self-match them. Snapshot the grade-1 gids around
    # rule lowering and mark the delta (SEMANTICS §14.1).
    _g1_before = {int(g) for shape in carrier._store.iter_shards(1)
                  for g in shape.gid}
    rule_gids = [lower_rule(carrier, r) for r in theory.rules]
    carrier._store.program_cells |= ({
        int(g) for shape in carrier._store.iter_shards(1) for g in shape.gid
    } - _g1_before)
    theory_gid = carrier._store.intern(
        grade=3,
        op_sym=("theory_set", theory.name),
        src=[],
        tgt=rule_gids,
    )

    if immutable:
        return carrier, theory_gid
    return theory_gid


__all__ = ["lower", "lower_rule", "lower_theory"]
