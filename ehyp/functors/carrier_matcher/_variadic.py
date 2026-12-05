"""
``carrier_matcher._variadic`` — the VARIADIC colour-change driver (any-arity firing).

A static-arity rule fires through the interpreted conjunctive-query matcher (``_ematch``,
fixed ``n_in``/``n_out``). A VARIADIC rule — a spider of ANY arity with the SAME involutive
colour-swap generator on every leg (ZX colour-change ``Kⁿ;S(n,m,α);Kᵐ = S'(n,m,α)``) — is
not one fixed shape, so it fires here: we scan the live spiders of the ``from`` colour and
recolour each one all of whose legs carry the conjugating generator ``K``, deriving the
paired-colour spider on the OUTER wires (before the input K's / after the output K's) with
the phase preserved.

The conjugating generator ``K`` is read STRUCTURALLY from the rule — it is the ``(1,1)`` box
the rule already conjugates the spider by (``K;S(α);K → S'(α)``) — never a literal symbol:
the engine spells no ``H``/``Z``/``X``. ZX's ``H`` is one instance; any doctrine that
writes a colour-swap-conjugated spider rule gets any-arity firing.

The MATCH is interpreted: a spider qualifies iff every input wire is some ``K``'s OUTPUT and
every output wire is some ``K``'s INPUT — exactly the ``k_before``/``k_after`` far-end lookups
below, so the ``KeyError`` filter IS the match (no separate kernel). One rule thus covers
``(1,1)``, ``(2,1)``, ``(2,2)``, …. (The interpreted matcher already handles the ``(1,1)``
instance; this adds every higher arity.)
"""
from __future__ import annotations


def detect_variadic_cc(rule_walk, store, spider_ops) -> tuple[int, object, int] | None:
    """If ``rule_walk`` is a colour-change ``Kⁿ;S(α);Kᵐ → S'(α)`` (one variadic-op spider
    with the SAME ``(1,1)`` conjugating generator ``K`` on EVERY leg, recoloured to the
    PAIRED spider with the SAME phase), return ``(from_op_id, to_op_sym, conj_op_id)`` for
    the variadic driver; else ``None``. This is what routes the rule to the TALL variadic
    matcher (any arity) instead of a fixed-width match — a theory states colour-change
    once (at ``(1,1)``) and it fires at every arity.

    ``spider_ops`` = the enrichment's declared variadic ops (NOT a hardcoded ``"spider"``
    sniff); ``conj_op_id`` = the conjugating generator read from the rule's leg conjuncts
    (NOT a hardcoded ``"H"`` sniff). Every leg box must be the SAME op so the
    involution the driver fires with is well-defined."""
    lhs, rhs = rule_walk.lhs_conjuncts, rule_walk.rhs_conjuncts
    lhs_sp = [c for c in lhs if c.shard_sig[3] in spider_ops]
    rhs_sp = [c for c in rhs if c.shard_sig[3] in spider_ops]
    if len(lhs_sp) != 1 or len(rhs_sp) != 1 or len(rhs) != 1:
        return None
    s, sp = lhs_sp[0], rhs_sp[0]
    others = [c for c in lhs if c is not s]     # the conjugating-generator conjuncts
    if not others:
        return None                             # a bare spider — not conjugated
    # Every non-spider LHS conjunct must be the SAME (1,1) box — the conjugating generator.
    conj_ops = {int(c.shard_sig[3]) for c in others}
    if len(conj_ops) != 1:
        return None                             # legs conjugated by different boxes
    for c in others:
        _g, nin, nout, _op = c.shard_sig
        if not (nin == 1 and nout == 1):
            return None                         # the conjugator is a (1,1) box
    conj_op_id = next(iter(conj_ops))
    k_out = {c.out_names[0] for c in others}     # wires the K's produce (spider inputs)
    k_in = {c.var_names[0] for c in others}      # wires the K's consume (spider outputs)
    if not (set(s.var_names) <= k_out and set(s.out_names) <= k_in):
        return None                             # some spider leg lacks a conjugator
    if int(s.shard_sig[3]) == int(sp.shard_sig[3]):
        return None                             # same colour — not a colour CHANGE
    if store.value_of(s.value) != store.value_of(sp.value):
        return None                             # phase must be carried unchanged
    return int(s.shard_sig[3]), store.symbols.lookup(int(sp.shard_sig[3])), conj_op_id


def fire_variadic_colour_change(carrier, from_op_id, to_op_sym, conj_op_id,
                                *, destructive: bool = False) -> list[tuple[int, int]]:
    """Fire colour-change on every LIVE ``from_op_id`` spider (any arity) all of whose legs
    carry the conjugating generator ``conj_op_id``: derive ``to_op_sym`` on the outer wires
    with the SAME phase. Returns the ``(spider_gid, X_out)`` firings. When ``destructive``
    (the ``add=OFF`` reducer / ``forward_replay``), mark the consumed ``Kⁿ;S;Kᵐ`` chain
    (the spider + its leg K's) DEAD so the store stays monogamous; additively KEEP it
    (congruence links the recoloured cell, which reuses the chain's outer wires).

    ``conj_op_id`` is the involutive colour-swap generator the rule names (no literal
    ``"H"`` sniff). MATCH + WRITE, both interpreted: build the K far-end maps, then for each
    live ``from`` spider look every leg up — a spider fires iff EVERY input wire is a K
    output and every output wire is a K input (the ``KeyError`` is the match filter).
    Idempotent (a recoloured cell hashcons-dedups); the derived cell reuses the actual
    K-far wires, so it sits on the ``Kⁿ;S;Kᵐ`` chain's boundary."""
    store = carrier._store
    uf = carrier._uf
    skip = store.program_cells | store.dead_cells
    hshape = store.view_shard((1, 1, 1, int(conj_op_id)))
    if hshape is None:
        return []

    # K far-end maps (canon): the wire (and K gid) BEFORE an input K / AFTER an output K.
    k_before: dict[int, tuple[int, int]] = {}   # canon(K.out) -> (K.in wire, K gid)
    k_after: dict[int, tuple[int, int]] = {}    # canon(K.in)  -> (K.out wire, K gid)
    for k in range(hshape.K):
        hg = int(hshape.gid[k])
        if hg in skip:
            continue
        s, t = int(hshape.src[k][0]), int(hshape.tgt[k][0])
        k_before[int(uf.canon(t)[0])] = (s, hg)
        k_after[int(uf.canon(s)[0])] = (t, hg)
    if not k_before and not k_after:
        return []

    # Snapshot every LIVE ``from`` spider's (gid, src, tgt, val) BEFORE any intern —
    # deriving the X may create a new shard, which would mutate the shard dict mid-scan.
    hits: list[tuple[int, list[int], list[int], int]] = []
    for shape, k in store.scan(grade=1, op_ids=frozenset({from_op_id}),
                               exclude=store.program_cells):
        hits.append((int(shape.gid[k]), [int(w) for w in shape.src[k]],
                     [int(w) for w in shape.tgt[k]], int(shape.val[k])))

    proposals: list[tuple[int, int]] = []
    for g, src, tgt, val in hits:
        if not src and not tgt:
            continue                           # a bare scalar — no K legs to conjugate
        # THE MATCH: every leg must carry the conjugator — every input wire a K output,
        # every output wire a K input. A missing leg-K ⇒ KeyError ⇒ this spider does not fire.
        try:
            in_ends = [k_before[int(uf.canon(w)[0])] for w in src]
            out_ends = [k_after[int(uf.canon(w)[0])] for w in tgt]
        except KeyError:
            continue
        new_src = [w for w, _kg in in_ends]
        new_tgt = [w for w, _kg in out_ends]
        # The recoloured cell sits on the SAME outer wires as the Kⁿ;S;Kᵐ chain, so it
        # hashconses onto the chain's boundary — congruence links the two; the RHS goal
        # cell (same outer wires + phase) is literally that same cell.
        x_out = store.intern(grade=1, op_sym=to_op_sym, src=new_src, tgt=new_tgt, val=val)
        if destructive:                        # retire the K;S;K chain (monogamous reducer)
            store.dead_cells.add(g)
            for _w, kg in (*in_ends, *out_ends):
                store.dead_cells.add(kg)
        proposals.append((g, int(x_out)))
    return proposals


__all__ = ["fire_variadic_colour_change", "detect_variadic_cc"]
