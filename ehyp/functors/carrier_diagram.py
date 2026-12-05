"""
``ehyp.functors.carrier_diagram`` — extraction functor.

# === EXTRACTION — Q_ext section walk back to discopy.Diagram ===
# Reads ``core._additive.extract(carrier, quantale)``'s result; walks chosen gids back
# to discopy boxes. Pure Python; runs once per query.
#
# Cite: SEMANTICS §12 (extraction as quantale enrichment).

Roles:
  - program: extract is a functor Carrier → discopy.monoidal.Diagram.
  - datum:   the Q_ext section (chosen cell per e-class).
  - proof:   round-trip law extract(lower(d)) ≅ d (tests/functors/carrier_diagram.py).
"""
from __future__ import annotations

from discopy.monoidal import Box, Diagram, Id, Ty

from ehyp.core._additive import TropicalQuantale, extract


def _wire_to_ty(carrier, w) -> Ty:
    """The discopy ``Ty`` carried by wire ``w`` — its tracked object,
    falling back to a synthetic ``w{id}`` type only when the wire was never
    labelled (e.g. a doctrine path not yet threading types)."""
    obj = carrier._store.wire_type(int(w))
    if obj is not None:
        return obj if isinstance(obj, Ty) else Ty(obj)
    return Ty(f"w{int(w)}")


def extract_diagram(carrier, output_wire: int, *, quantale=None,
                    _visiting: frozenset | None = None,
                    _extraction=None) -> Diagram:
    """Extract a discopy.Diagram for the e-class of ``output_wire``.

    Args:
        carrier: the saturated Carrier.
        output_wire: the wire id whose e-class we want to extract.
        quantale: Q_ext quantale; defaults to TropicalQuantale.

    Returns:
        A discopy.monoidal.Diagram whose output is the e-class member.

    Returns a single-box diagram for the chosen member; composite
    structures (chains of cells) are walked recursively.

    **Cycle guard** (``_visiting``): a saturated e-graph is cyclic (``f;f=id``
    merges an output wire back onto an input; spider fusion creates loops), so a
    naive recursive walk down ``src`` wires can recurse forever. ``_visiting``
    carries the canon e-class roots already on the extraction stack; re-entering
    one returns a leaf (the wire as an identity) — the predecessor prototype's ``_walk``
    length-bound, adapted to the e-class DAG.

    The quantale section (``extract``) is a whole-store DP; it is computed once at
    the top-level call and threaded down via ``_extraction``."""
    if quantale is None:
        quantale = TropicalQuantale()
    if _extraction is None:
        _extraction = extract(carrier._store, quantale)

    visiting = _visiting or frozenset()
    root, _, _ = carrier._uf.canon(output_wire)
    root = int(root)
    if root in visiting:
        # Already extracting this e-class higher up — break the cycle with a leaf.
        return Id(_wire_to_ty(carrier, output_wire))

    chosen_gid = _extraction.chosen.get(root)
    if chosen_gid is None:
        # No cell outputs to this wire — treat as a leaf.
        return Id(_wire_to_ty(carrier, output_wire))

    inner = visiting | {root}
    # Find the cell whose gid == chosen_gid.
    store = carrier._store
    for shape in store.view_cells_at(1):
        for k in range(shape.K):
            if int(shape.gid[k]) == chosen_gid:
                op_sym = store.symbols.lookup(shape.op_id)
                # Build inputs by recursively extracting each src wire.
                n_in = shape.n_in
                if n_in == 0:
                    # Nullary constant.
                    return Box(str(op_sym), Ty(), _wire_to_ty(carrier, output_wire))
                # Recurse on srcs (cycle-guarded); reuse the one section.
                in_diagrams = []
                for s in shape.src[k]:
                    in_diagrams.append(
                        extract_diagram(carrier, int(s), quantale=quantale,
                                        _visiting=inner, _extraction=_extraction))
                # Tensor inputs.
                inputs = in_diagrams[0]
                for d in in_diagrams[1:]:
                    inputs = inputs @ d
                # Compose with the operator box.
                box = Box(str(op_sym), inputs.cod, _wire_to_ty(carrier, output_wire))
                return inputs >> box

    # Fallback: leaf wire.
    return Id(_wire_to_ty(carrier, output_wire))


# ─── full-boundary extraction (carrier → discopy Hypergraph → Diagram) ───────


def _obj_of(carrier, w):
    """The ``frobenius.Ob`` carried by wire ``w`` for a spider-types map — the
    tracked object coerced to a frobenius ``Ob`` (a ``cat.Ob`` / metalanguage
    ``VarTy`` / monoidal ``Ty`` from a rule pattern is coerced by name), or a
    synthetic ``w{id}`` placeholder when the wire was never labelled."""
    from discopy import frobenius as fr
    obj = carrier._store.wire_type(int(w))
    if obj is None:
        return fr.Ty(f"w{int(w)}").inside[0]
    if isinstance(obj, fr.Ob):
        return obj
    if isinstance(obj, Ty):                      # a Ty (mono/frob) → its first Ob
        inside = obj.inside
        if inside and isinstance(inside[0], fr.Ob):
            return inside[0]
        name = getattr(inside[0], "name", inside[0]) if inside else str(obj)
        return fr.Ty(str(name)).inside[0]
    name = getattr(obj, "name", obj)             # bare Ob (cat.Ob / VarTy) → by name
    return fr.Ty(str(name)).inside[0]


def _zx_operator(op_sym):
    """The ZX colour ``∈ {Z, X}`` if ``op_sym`` is a ZX spider operator ``("spider",
    "Z"/"X")``, else ``None``. "colour" is the ZX-consumer reading of the carrier's
    operator name; the phase is the cell's analysis value, read separately."""
    if (isinstance(op_sym, tuple) and len(op_sym) == 2 and op_sym[0] == "spider"
            and op_sym[1] in ("Z", "X")):
        return op_sym[1]
    return None


def _cell_to_box(carrier, shape, k, dom, cod, *, colour_index=None):
    """Reconstruct the ``frobenius`` box of a grade-1 cell from its op symbol + the
    typed dom/cod. A frobenius spider rebuilds a real ``frobenius.Spider`` (draws +
    fuses); a ZX spider is encoded as ``frobenius.Box("Z|turns")`` — the colour is the
    operator name, the phase (in discopy full-turn units, exact ``Fraction``) is read
    from the cell's analysis value (``_val`` → `Phase.turns`) — so both survive
    ``to_diagram`` and ``_frob_to_zx`` can remap it (there is no ``zx.Hypergraph``);
    everything else is a named ``frobenius.Box``.

    ``colour_index`` (colour-on-σ recolour): when the extraction has computed a
    consistent signed 2-colouring, a colourless ``("spider",)`` cell is emitted directly
    as ``colours_on_sign[colour_index]`` (the σ-conjugation absorbed into the colour — no
    graph-like ``H`` boxes). ``None`` ⇒ not recolouring (reference colour + H-splice)."""
    from discopy import frobenius as fr
    op_sym = carrier._store.symbols.lookup(shape.op_id)
    # Colour on σ: a colourless spider ("spider",) carries its colour on the UF sign of
    # its legs (X = the reference spider conjugated by an H / σ=1 edge).
    cos = getattr(carrier._enrichment, "colours_on_sign", ())
    if cos and isinstance(op_sym, tuple) and op_sym == ("spider",):
        value = carrier._store.value_of(int(shape.val[k]))
        turns = value.turns if value is not None else 0
        # RECOLOUR (colour-consistent state): the spider's leg σ-pattern is uniform under
        # the boundary-anchored 2-colouring, so it IS one colour — emit it directly, the
        # H-conjugation absorbed (exact original diagram). Otherwise emit the REFERENCE
        # colour and let the H-splice post-pass re-materialise the σ-boundaries (graph-like).
        idx = colour_index if colour_index is not None else 0
        return fr.Box(f"{cos[idx]}|{turns}", dom, cod)
    colour = _zx_operator(op_sym)
    if colour is not None:
        value = carrier._store.value_of(int(shape.val[k]))   # a `Phase` or None
        turns = value.turns if value is not None else 0       # discopy full-turn phase
        return fr.Box(f"{colour}|{turns}", dom, cod)        # ZX spider, encoded
    if isinstance(op_sym, tuple) and op_sym and op_sym[0] == "spider":
        obj_ty = cod[:1] if len(cod) else (dom[:1] if len(dom) else fr.Ty("?"))
        return fr.Spider(shape.n_in, shape.n_out, obj_ty)   # frobenius spider
    # OPAQUE spider (a doctrine that does NOT declare Spider fusable — e.g. SYMMETRIC — lowers
    # it via ``_generator_op_sym`` as ``("gen", "Spider", phase, is_dagger, z)``). Extraction is
    # the faithful INVERSE of lowering: the class name IS "Spider", so rebuild a real
    # ``fr.Spider`` (phase from op_sym[2]), NOT a generic ``fr.Box("Spider")`` — else an
    # explicitly-fired spider law (``special`` on SYMMETRIC) reaches an S(n,m) that no longer
    # ``==`` the goal ``fr.Spider(n,m)`` (``test_same_law``). Only the reconstructed CLASS
    # differs from the ``("spider",)`` fusable path; the doctrine still never fuses it.
    if (isinstance(op_sym, tuple) and len(op_sym) >= 2
            and op_sym[0] == "gen" and op_sym[1] == "Spider"):
        obj_ty = cod[:1] if len(cod) else (dom[:1] if len(dom) else fr.Ty("?"))
        phase = op_sym[2] if len(op_sym) > 2 else None
        return fr.Spider(shape.n_in, shape.n_out, obj_ty, phase)
    if isinstance(op_sym, str):
        name = op_sym
    elif isinstance(op_sym, tuple) and len(op_sym) > 1:
        name = str(op_sym[1])
    else:
        name = str(op_sym)
    return fr.Box(name, dom, cod)


def _frob_to_zx(diagram):
    """Remap a frobenius ``diagram`` (whose ZX spiders are encoded as ``Z|p``/``X|p``
    boxes and whose routing uses ``frobenius.Swap``) to a real ``discopy.quantum.zx``
    diagram, layer by layer. Reuses discopy's ``to_diagram`` for the wiring; only the
    box heads change."""
    from fractions import Fraction

    import discopy.quantum.zx as zx
    from discopy import frobenius as fr

    def box_to_zx(b):
        nm = getattr(b, "name", "")
        if "|" in nm and nm.split("|", 1)[0] in ("Z", "X"):
            colour, ph = nm.split("|", 1)
            S = zx.Z if colour == "Z" else zx.X
            # ph is the discopy full-turn phase, encoded as an exact Fraction str
            # ("1/4", "0") — parse back to Fraction (float("1/4") would raise).
            return S(len(b.dom), len(b.cod), Fraction(ph))
        if nm == "H":
            return zx.H
        # A WIRE PERMUTATION — dispatched by the discopy TYPE (``Swap``/``Braid`` are the
        # symmetry generator of every symmetric/braided category), never a name string.
        if isinstance(b, fr.Swap):
            return zx.SWAP
        # ANY Frobenius STRUCTURAL GENERATOR maps to a PHASELESS Z-spider OF ITS ARITY: a
        # spider ``(n,m)``, a cap η : I→x⊗x = ``(0,2)``, a cup ε : x⊗x→I = ``(2,0)``, a
        # scalar loop ``(1,0);(0,1)`` — the SAME self-dual special-commutative Frobenius
        # structure (ZX is self-dual), so ``Z(n,m,0)`` covers every arity. Dispatch by the
        # generator's discopy TYPE (its categorical role — the Frobenius structure classes
        # ``to_diagram`` emits for routing), generic over arity — no box-name list, no
        # per-generator special case.
        if isinstance(b, (fr.Spider, fr.Cap, fr.Cup)):
            return zx.Z(len(b.dom), len(b.cod), 0)
        raise ValueError(f"_frob_to_zx: cannot map box {nm!r} ({type(b).__name__})")

    res = zx.Id(zx.PRO(len(diagram.dom)))
    width = len(diagram.dom)
    for box, off in zip(diagram.boxes, diagram.offsets):
        zb = box_to_zx(box)
        left, right = off, width - off - len(box.dom)
        res = res >> (zx.Id(zx.PRO(left)) @ zb @ zx.Id(zx.PRO(right)))
        width = left + len(box.cod) + right
    return res


def _recolour_bits(carrier, cells, dom_wires, cod_wires):
    """Colour-on-σ recolour — the signed 2-colouring that recovers each colourless
    spider's ZX colour from the enriched-UF sign, so extraction hands the carrier back in
    the requested colour BASIS (Z/X spiders) rather than the graph-like form (reference
    spiders + H boxes). Symmetric to lowering (X = the reference spider H-conjugated on
    every leg): here we read the conjugation off the σ and fold it into the colour.

    A leg ``(root, σ)`` has colour ``bit[root] XOR σ``; a colourless spider is MONOCHROME
    (all legs one colour) — that is the constraint. Boundary (free) wires anchor the
    reference side: a boundary ``(root, σ)`` forces ``bit[root] = σ`` (its leg reads colour
    0 = ``colours_on_sign[0]``). BFS 2-colours the roots (spider legs ⇒ equal-XOR-σ-diff,
    boundary ⇒ anchor). Returns ``bit : {root: 0|1}`` when CONSISTENT (every spider is
    monochrome — always true for a freshly-lowered / destructively-rewritten monogamous
    term), or ``None`` when the state is genuinely NOT colour-consistent (a spider wears a
    Hadamard self-loop) ⇒ the caller falls back to the graph-like H-splice.

    Signed union of ROOTS (not a second UF on the pointer — a throwaway per-extraction BFS
    over the handful of live roots); the enrichment UF is untouched."""
    import collections

    uf = carrier._uf
    store = carrier._store

    def cs(w):
        r, s, _ = uf.canon(int(w))
        return int(r), int(s)

    adj = collections.defaultdict(list)     # root -> [(root2, parity)] : bit[r]^bit[r2]=parity
    anchor: dict[int, int] = {}             # root -> forced bit (boundary reference)
    for w in list(dom_wires) + list(cod_wires):
        r, s = cs(w)
        if anchor.get(r, s) != s:
            return None                     # a boundary root pinned to two colours
        anchor[r] = s
    for shape, k, _src, _tgt in cells:
        if shape is None:
            legs = [cs(_src[0]), cs(_tgt[0])]     # overlay (1,1) phase edge: single colour
        else:
            op = store.symbols.lookup(shape.op_id)
            if not (isinstance(op, tuple) and op and op[0] == "spider"):
                continue                          # non-spider box: legs not forced monochrome
            legs = [cs(w) for w in shape.src[k]] + [cs(w) for w in shape.tgt[k]]
        for a in range(len(legs)):
            ra, sa = legs[a]
            for b in range(a + 1, len(legs)):
                rb, sb = legs[b]
                adj[ra].append((rb, sa ^ sb))
                adj[rb].append((ra, sa ^ sb))

    bit: dict[int, int] = {}
    roots = set(adj) | set(anchor)
    # Seed anchored components first so a component that touches the boundary is coloured
    # from its reference side; unanchored components (scalar loops) seed arbitrarily at 0.
    for start in list(anchor) + [r for r in roots if r not in anchor]:
        if start in bit:
            continue
        bit[start] = anchor.get(start, 0)
        dq = collections.deque([start])
        while dq:
            u = dq.popleft()
            for v, par in adj[u]:
                want = bit[u] ^ par
                if v in bit:
                    if bit[v] != want:
                        return None               # parity contradiction — not colour-consistent
                elif v in anchor and anchor[v] != want:
                    return None                   # would violate a boundary anchor
                else:
                    bit[v] = want
                    dq.append(v)
    return bit


def extract_to_diagram(carrier, dom_wires, cod_wires) -> Diagram:
    """Reconstruct the FULL discopy ``Diagram`` between the boundary wires
    ``dom_wires`` (inputs) and ``cod_wires`` (outputs) of a MONOGAMOUS carrier
    state — i.e. one holding a single current term (a freshly-lowered diagram or a
    DESTRUCTIVELY-rewritten one), not an additively-saturated e-graph.

    Builds a discopy ``frobenius.Hypergraph`` (wire ids → consecutive spider labels,
    typed via the store's wire types, one box per live grade-1 cell) and calls its
    mature ``to_diagram()`` — reusing discopy's hypergraph→diagram (multi-output,
    spiders, layout) instead of reinventing extraction. This is the rendering path
    for ``forward_replay``'s reduction chain.

    The live cells are emitted in **topological** (producer-before-consumer) order:
    after a destructive rewrite the shard-iteration order is no longer topological,
    and ``to_diagram`` would otherwise insert spurious swaps/caps/cups to route a wire
    "backward" to a box listed before its producer (a tangle that is layout, not
    structure)."""
    import heapq
    from collections import defaultdict

    from discopy import frobenius as fr

    store = carrier._store
    uf = carrier._uf
    # ``skip`` = NOT is_live (dead e-nodes) OR a PROGRAM cell; hoisted once for the
    # grade-1 walk below rather than a per-cell ``store.is_live`` call.

    def canon(w):
        return int(uf.canon(int(w))[0])

    # Collect the live boxes with their canon boundary, then TOPOLOGICALLY SORT
    # (Kahn) so each box is emitted after every box producing one of its inputs.
    cells: list = []                            # (shape, k, src_canon, tgt_canon)
    for shape, k in store.scan(grade=1, exclude=store.program_cells):
        if shape.n_in == 0 and shape.n_out == 0:
            continue                            # true SCALAR (0→0) — not a box. An EFFECT
                                                # (n_in>0, n_out=0 — a cup, a Bell/measurement
                                                # effect) IS a real box: it consumes wires, and
                                                # dropping it strands them (disconnection bug).
        cells.append((shape, k,
                      [canon(w) for w in shape.src[k]],
                      [canon(w) for w in shape.tgt[k]]))
    # Egg-term fusion: a fused web is a single merged spider cell, so extraction
    # emits it directly — no vertex-collapse pass. The destructive reducer marks constituents
    # dead (only the merged cell is live); the additive graph's constituents are extracted too
    # but the round-trip/replay paths read the destructive (monogamous) store.
    # No phase UF-overlay: every phased spider is a real store cell already in ``cells``.
    producer: dict[int, int] = {}               # canon wire → producing cell index
    for i, (_s, _k, _src, tgt) in enumerate(cells):
        for w in tgt:
            producer.setdefault(w, i)
    consumers: dict[int, list[int]] = defaultdict(list)
    indeg = [0] * len(cells)
    for i, (_s, _k, src, _tgt) in enumerate(cells):
        for p in {producer[w] for w in src if producer.get(w, i) != i}:
            consumers[p].append(i)
            indeg[i] += 1
    # Tie-break ready cells LEFT-TO-RIGHT by the dom-boundary position of their inputs
    # (a cell consuming earlier dom wires lays out further left), so two
    # simultaneously-ready front cells don't get an arbitrary order that forces a swap.
    dom_pos = {canon(w): idx for idx, w in enumerate(dom_wires)}
    BIG = len(cells) + len(dom_pos) + 1

    def left_key(i: int) -> int:
        src = cells[i][2]
        return min((dom_pos.get(w, BIG) for w in src), default=BIG)

    order: list[int] = []
    heap = [(left_key(i), i) for i in range(len(cells)) if indeg[i] == 0]
    heapq.heapify(heap)
    while heap:
        _key, i = heapq.heappop(heap)
        order.append(i)
        for j in consumers[i]:
            indeg[j] -= 1
            if indeg[j] == 0:
                heapq.heappush(heap, (left_key(j), j))
    if len(order) < len(cells):                 # a cycle (saturated loop) — append rest
        order += [i for i in range(len(cells)) if i not in set(order)]

    # Assign each canon wire a consecutive integer spider label (dom boundary first,
    # then boxes in topological order, then cod boundary).
    # Colour on σ: key the label by the full canon ``(root, σ)`` (not root alone), so a
    # producer leg and a consumer leg separated by an H (σ=1) UF edge get distinct labels;
    # a post-pass then splices an explicit ``H`` box between the two σ-labels of each root
    # (the graph-like form). For op-colour doctrines σ is always 0 ⇒ one label per root,
    # identical to keying by root.
    _sig_colour = bool(getattr(carrier._enrichment, "colours_on_sign", ()))
    # Recolour: try the signed 2-colouring. When it succeeds (the state is colour-
    # consistent — every colourless spider is monochrome) we key labels by root and fold the
    # σ-conjugation straight into each spider's colour (exact Z/X diagram, no H boxes). When
    # it fails (a genuine graph-like state), ``colour_bit`` is None ⇒ key by (root,σ) and
    # splice explicit H boxes at the σ-boundaries. For op-colour doctrines σ≡0 ⇒ bit≡0, so
    # keying is identical to root-keying.
    colour_bit = _recolour_bits(carrier, cells, dom_wires, cod_wires) if _sig_colour else None
    _recolour = colour_bit is not None
    label: dict = {}
    sp_types: list = []
    root_sigs: dict = {}                            # root -> {σ: label}

    def _key(w):
        if _sig_colour and not _recolour:
            r, s, _ = uf.canon(int(w))
            return (int(r), int(s))
        return canon(w)

    def _leg_colour(w):
        """The colour index of leg ``w`` under the recolour: ``bit[root] XOR σ``."""
        r, s, _ = uf.canon(int(w))
        return colour_bit.get(int(r), 0) ^ int(s)

    def lab(w):
        c = _key(w)
        if c not in label:
            label[c] = len(sp_types)
            sp_types.append(fr.Ty(_obj_of(carrier, canon(w))))
            if _sig_colour and not _recolour:
                root_sigs.setdefault(c[0], {})[c[1]] = label[c]
        return label[c]

    dom_w = tuple(lab(w) for w in dom_wires)

    boxes: list = []
    box_wires: list = []
    for i in order:
        shape, k, _src, _tgt = cells[i]
        if shape is None:
            # An overlay (1,1) spider: ``k`` holds the prebuilt fr.Box; src/tgt are one
            # canon wire each (already canonical). No leg-sort (single leg).
            boxes.append(k)
            box_wires.append((tuple(lab(w) for w in _src), tuple(lab(w) for w in _tgt)))
            continue
        dom = fr.Ty(*[_obj_of(carrier, w) for w in shape.src[k]])
        cod = fr.Ty(*[_obj_of(carrier, w) for w in shape.tgt[k]])
        box_in = tuple(lab(w) for w in shape.src[k])
        box_out = tuple(lab(w) for w in shape.tgt[k])
        op_sym = store.symbols.lookup(shape.op_id)
        if isinstance(op_sym, tuple) and op_sym and op_sym[0] == "spider":
            # A spider is COCOMMUTATIVE: its legs are interchangeable, so order them by
            # label (boundary-first) — otherwise the arbitrary post-fusion leg order
            # differs from the planar boundary order and ``to_diagram`` realises the
            # permutation as a tangle of swaps. (Sound only for spiders / homogeneous
            # type; a plain box's leg order is meaningful and kept.)
            box_in = tuple(sorted(box_in))
            box_out = tuple(sorted(box_out))
        # Recolour: fold the σ-conjugation into the colourless spider's colour.
        colour_index = None
        if _recolour and isinstance(op_sym, tuple) and op_sym == ("spider",):
            legs = list(shape.src[k]) + list(shape.tgt[k])
            colour_index = _leg_colour(legs[0]) if legs else 0
        boxes.append(_cell_to_box(carrier, shape, k, dom, cod, colour_index=colour_index))
        box_wires.append((box_in, box_out))

    # Monogamy lift: a destructive rewrite + hashcons can merge
    # two structurally-identical state cells (state-copy's ``X(0,1)⊗X(0,1)``) into one
    # e-class, so two cod-boundary ports alias a single-output producer. The monogamous
    # ``to_diagram`` would fan them out of one spider (``X(0,2)`` — a different diagram).
    # Split them: each EXTRA cod occurrence of a class produced by a STATE (nullary-input,
    # single-output — safe to copy, unlike a box whose inputs would fan out) gets a fresh
    # spider label + a duplicated producer box, so the boundary is monogamous again (one
    # producer port per cod port). Non-state aliases fall through to the spider fan-out.
    state_producer: dict[int, int] = {}         # label -> producing box index (states)
    for j, (bin_w, bout_w) in enumerate(box_wires):
        if not bin_w and len(bout_w) == 1:
            state_producer.setdefault(bout_w[0], j)
    seen_cod: set[int] = set()
    cod_w_labels: list[int] = []
    for w in cod_wires:
        L = lab(w)
        if L in seen_cod and L in state_producer:
            src_j = state_producer[L]
            dup_L = len(sp_types)
            sp_types.append(sp_types[L])        # same wire type
            boxes.append(boxes[src_j])          # discopy Box is an immutable value
            box_wires.append(((), (dup_L,)))
            cod_w_labels.append(dup_L)
        else:
            seen_cod.add(L)
            cod_w_labels.append(L)
    cod_w = tuple(cod_w_labels)

    # Colour-on-σ H-splice: each root that carries both a σ=0 and a σ=1 label has an H
    # (σ=1) UF edge between them — re-materialise it as an explicit ``H`` box so the extracted
    # diagram is the graph-like form (colourless spiders = the reference colour, Hadamard
    # boxes on the colour boundaries), tensor-equal to the original Z/X diagram. Orient the
    # box producer→consumer (the σ-label that is a box OUTPUT / dom feeds the one that is a
    # box INPUT / cod), so ``to_diagram`` wires ``…→H→…`` without a double producer.
    if _sig_colour and not _recolour:
        produced = set(dom_w)
        consumed = set(cod_w)
        for _bin, _bout in box_wires:
            produced.update(_bout)
            consumed.update(_bin)
        for _root, sigs in root_sigs.items():
            if 0 in sigs and 1 in sigs:
                l0, l1 = sigs[0], sigs[1]
                if l1 in produced and l0 in consumed:
                    h_in, h_out = l1, l0
                else:
                    h_in, h_out = l0, l1
                boxes.append(fr.Box("H", sp_types[l0], sp_types[l0]))
                box_wires.append(((h_in,), (h_out,)))

    # LAYOUT OFFSETS: a STATE (nullary-input box) feeding a cod port directly has no
    # input to fix its horizontal position, so ``to_diagram`` defaults its offset to a
    # left-insert + a Swap to route it right — spurious for PARALLEL states (the monogamy
    # split above, ``X(0,1)⊗X(0,1)``, extracts as ``X;X;Swap``, which the strict ZX
    # comparator then reads ≠ ``X⊗X``). Pin each such state to its cod-port column so the
    # states lay out left-to-right with no swap. Every other box keeps ``None`` (discopy
    # infers it from the box's inputs).
    cod_col = {}
    for p, L in enumerate(cod_w):
        cod_col.setdefault(L, p)
    offsets = [None] * len(boxes)
    for j, (bin_w, bout_w) in enumerate(box_wires):
        if not bin_w and len(bout_w) == 1 and bout_w[0] in cod_col:
            offsets[j] = cod_col[bout_w[0]]

    dom_ty = fr.Ty(*[_obj_of(carrier, w) for w in dom_wires])
    cod_ty = fr.Ty(*[_obj_of(carrier, w) for w in cod_wires])
    wiring = (dom_w, tuple(box_wires), cod_w)
    hg = fr.Hypergraph(dom_ty, cod_ty, tuple(boxes), wiring,
                       spider_types=tuple(sp_types),
                       offsets=tuple(offsets))
    diagram = hg.simplify().to_diagram()
    # ZX carrier: the spiders were encoded as ``Z|p``/``X|p`` boxes; remap to a real
    # ``discopy.quantum.zx`` diagram (no ``zx.Hypergraph`` exists). Detected from the
    # live spiders' colour.
    def _is_zx_cell(s) -> bool:
        sym = carrier._store.symbols.lookup(s.op_id)
        if _zx_operator(sym) is not None:
            return True
        # colour-on-σ: a colourless ("spider",) cell + the reference-colour Box("Z|…") /
        # spliced H boxes ARE a ZX diagram → remap so ``H``/``Z|p`` become real zx boxes.
        return bool(_sig_colour and isinstance(sym, tuple) and sym == ("spider",))
    if _sig_colour or any(
            _is_zx_cell(s) for s, _k, _src, _tgt in cells if s is not None):
        return _frob_to_zx(diagram)
    return diagram


__all__ = ["extract_diagram", "extract_to_diagram"]
