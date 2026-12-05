"""
``ehyp.rewrite._trace`` — the coarity-1 tracer.

Pythonic term-builder API that produces coarity-1 ``discopy.monoidal`` diagrams.
A handle wraps an underlying ``Diagram``; its ``+``/``*``/``>>``/``@``/``__call__``
build a new diagram by composing through coarity-1 ``OpBox``es. Repeated
occurrences of the same variable produce repeated boundary feet (the
monogamous fan-out — the Cartesian/coarity-1 collapse).

**Self-contained.** Imports from ``ehyp.rewrite`` (sibling — non-circular
because ``__init__.py`` does not eagerly import ``_trace``) and from
``discopy.monoidal``. No ``ir``, no ``core``.

Cite: `SEMANTICS §4` (the Cartesian/coarity-1 collapse).
"""
from __future__ import annotations

from discopy.monoidal import Diagram, Id, Ty

from ehyp.rewrite import OpBox, VarTy


_SORT = Ty("·")
"""Default coarity-1 output sort — term sorts are erased on collapse (`§4`)."""


class Var:
    """A tracer handle wrapping a coarity-1 ``discopy.Diagram``. ``Var(name)`` builds
    an identity wire ``Id(VarTy(name))`` (the leaf); operators build composites.

    Constructor forms:
      * ``Var(name)``                — a wire/leaf with one ``?name`` boundary foot;
      * ``Var(diagram=d)``           — wrap an already-built coarity-1 diagram;
      * ``Var.constant(value)``      — a nullary ``OpBox`` constant.
    """

    __slots__ = ("_d",)

    def __init__(self, name: str | None = None, *, diagram: Diagram | None = None):
        if diagram is not None:
            self._d = diagram
        elif name is not None:
            self._d = Id(VarTy(name))
        else:
            raise TypeError("Var: provide name or diagram=…")

    @classmethod
    def constant(cls, value) -> "Var":
        """A nullary constant: an ``OpBox`` with empty dom and ``data=value``."""
        return cls(diagram=OpBox(value, Ty(), _SORT))

    @property
    def diagram(self) -> Diagram:
        return self._d

    @property
    def dom(self) -> Ty:
        return self._d.dom

    @property
    def cod(self) -> Ty:
        return self._d.cod

    def __repr__(self) -> str:
        return f"Var(diagram={self._d!r})"

    # The composition operators — all return a new ``Var`` wrapping a new diagram.

    def __add__(self, other):  return _binop("+", self, other)
    def __radd__(self, other): return _binop("+", other, self)
    def __sub__(self, other):  return _binop("-", self, other)
    def __rsub__(self, other): return _binop("-", other, self)
    def __mul__(self, other):  return _binop("*", self, other)
    def __rmul__(self, other): return _binop("*", other, self)
    def __truediv__(self, other):  return _binop("/", self, other)
    def __rtruediv__(self, other): return _binop("/", other, self)
    def __floordiv__(self, other): return _binop("//", self, other)
    def __rfloordiv__(self, other): return _binop("//", other, self)
    def __mod__(self, other):  return _binop("%", self, other)
    def __rmod__(self, other): return _binop("%", other, self)
    def __pow__(self, other):  return _binop("**", self, other)
    def __rpow__(self, other): return _binop("**", other, self)
    def __and__(self, other):  return _binop("&", self, other)
    def __or__(self, other):   return _binop("|", self, other)
    def __xor__(self, other):  return _binop("^", self, other)
    def __lshift__(self, other):  return _binop("<<", self, other)
    def __rshift__(self, other):  return _then(self, other)
    def __matmul__(self, other):  return _tensor(self, other)

    def __neg__(self):    return _unop("neg", self)
    def __pos__(self):    return _unop("pos", self)
    def __invert__(self): return _unop("~", self)

    def __call__(self, *args) -> "Var":
        """Term-application: ``f(x, y)`` builds an ``OpBox`` with head ``f`` and inputs
        the tensored arg diagrams. The ``Var`` ``self`` must be a single-wire identity
        (its ``cod`` is a 1-wire VarTy); its name becomes the head symbol."""
        if len(self._d.cod) != 1:
            raise TypeError(f"Var: __call__ requires a single-wire handle (got cod={self._d.cod})")
        head = str(self._d.cod.inside[0].name).lstrip("?")
        if not args:
            return Var(diagram=OpBox(head, Ty(), _SORT))
        d = to_diagram(args[0])
        for a in args[1:]:
            d = d @ to_diagram(a)
        return Var(diagram=d >> OpBox(head, d.cod, _SORT))


def to_diagram(obj) -> Diagram:
    """Unwrap a ``Var`` to its underlying ``Diagram``; pass a ``Diagram`` through;
    coerce a literal to a nullary ``OpBox`` constant. The public entry point used
    by ``__init__.py::_coerce_diagram``."""
    if isinstance(obj, Var):
        return obj._d
    if isinstance(obj, Diagram):
        return obj
    return OpBox(obj, Ty(), _SORT)


def _coerce_to_var(obj) -> Var:
    if isinstance(obj, Var):
        return obj
    if isinstance(obj, Diagram):
        return Var(diagram=obj)
    return Var.constant(obj)


def _binop(sym: str, a, b) -> Var:
    """Build ``OpBox(sym, a.cod @ b.cod, _SORT) ∘ (a @ b)``."""
    av, bv = _coerce_to_var(a), _coerce_to_var(b)
    paired = av._d @ bv._d
    return Var(diagram=paired >> OpBox(sym, paired.cod, _SORT))


def _unop(sym: str, a) -> Var:
    av = _coerce_to_var(a)
    return Var(diagram=av._d >> OpBox(sym, av._d.cod, _SORT))


def _tensor(a, b) -> Var:
    """``a @ b`` — parallel composition. Both sides remain coarity-1 in their parts."""
    return Var(diagram=_coerce_to_var(a)._d @ _coerce_to_var(b)._d)


def _then(a, b) -> Var:
    """``a >> b`` — sequential composition. ``a.cod`` must match ``b.dom`` (discopy
    enforces the type check)."""
    return Var(diagram=_coerce_to_var(a)._d >> _coerce_to_var(b)._d)


def vars(*names):
    """Coarity-1 term variables. ``vars("x y z")`` splits on whitespace; ``vars("x", "y")``
    takes positional names. Returns a single ``Var`` if one name, a tuple otherwise."""
    flat: list[str] = []
    for n in names:
        flat.extend(n.split())
    if not flat:
        raise ValueError("vars: needs at least one name")
    handles = tuple(Var(n) for n in flat)
    return handles[0] if len(handles) == 1 else handles


def term(*args, **kwargs) -> Diagram:
    """Two forms:

    * ``term(handle)`` — return the underlying ``Diagram`` (idempotent for ``Var``
      and ``Diagram`` inputs; coerces a literal to a nullary ``OpBox`` constant);
    * ``term(name, *args)`` — build a coarity-1 application ``OpBox(name)`` applied
      to the tensored arg diagrams.
    """
    if not args:
        raise TypeError("term: needs at least one positional argument")
    head, *rest = args
    if not rest and not kwargs:
        return to_diagram(head)
    if rest:
        d = to_diagram(rest[0])
        for a in rest[1:]:
            d = d @ to_diagram(a)
        return d >> OpBox(head, d.cod, _SORT)
    # head only, no args, no rest — treat as a nullary OpBox constant
    return OpBox(head, Ty(), _SORT)


__all__ = ["Var", "to_diagram", "vars", "term"]
