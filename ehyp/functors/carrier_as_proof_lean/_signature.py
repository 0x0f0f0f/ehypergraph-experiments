"""
``carrier_as_proof_lean._signature`` — name allocator for Lean emission.

Per-Diagram identifier reservation: discopy ``Ty`` carriers and ``Box``
identifiers get mapped to deterministic Lean-friendly names (algorithm adapted
from the predecessor prototype, not published). Output is consumed by the typed
``LeanType``/``LeanTerm`` constructors — not raw strings.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from discopy.monoidal import Box, Diagram


@dataclass
class Signature:
    """Identifier allocator.

    Maps ``Ty`` objects + ``Box`` instances to consistent Lean names. Same
    input ⇒ same name (idempotent), which makes the emit pipeline
    referentially transparent.
    """
    type_names: dict[str, str] = field(default_factory=dict)
    box_names: dict[int, str] = field(default_factory=dict)

    @classmethod
    def from_diagrams(cls, *diagrams: Diagram) -> "Signature":
        sig = cls()
        for d in diagrams:
            for ob in (*d.dom.inside, *d.cod.inside):
                sig.name_of_obj(ob)
            for box in d.boxes:
                sig.name_of_box(box)
        return sig

    def name_of_obj(self, ob) -> str:
        # ``ob.name`` for a named object (most doctrines); a ZX ``PRO`` is int-based and
        # has no ``.name`` — fall back to its str (e.g. the qubit-count type).
        raw = str(getattr(ob, "name", ob))
        # Strip the discopy ``?``-prefix for VarTy holes; keep the rest.
        clean = raw.lstrip("?").replace("__", "_") or "X"
        if clean not in self.type_names:
            self.type_names[clean] = clean
        return self.type_names[clean]

    def name_of_box(self, box: Box) -> str:
        key = id(box)
        if key in self.box_names:
            return self.box_names[key]
        # Box.name might be empty (Id); fall back to a stable token.
        base = (box.name or "f").replace(" ", "_").replace("·", "dot")
        # Operators "+", "*" → ``plus``, ``mul`` for Lean ident-safety.
        sym = {"+": "plus", "*": "mul", "-": "minus", "/": "div"}.get(base)
        if sym:
            base = sym
        # Deduplicate across boxes with the same base name.
        n = sum(1 for v in self.box_names.values() if v.startswith(base))
        name = base if n == 0 else f"{base}{n}"
        self.box_names[key] = name
        return name


__all__ = ["Signature"]
