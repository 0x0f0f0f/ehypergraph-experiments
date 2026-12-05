---
type: repo
key: llvmlite
name: llvmlite
title: "llvmlite — Python LLVM IR builder and bindings (v0.47.0)"
authors: [Numba contributors]
year: 2024
version: "v0.47.0"
repo_url: "https://github.com/numba/llvmlite"
release_tag: "v0.47.0"
entry_points:
  - "llvmlite/ir/builder.py"
  - "llvmlite/ir/types.py"
  - "llvmlite/ir/values.py"
  - "llvmlite/binding/targets.py"
  - "llvmlite/binding/executionengine.py"
  - "llvmlite/binding/orcjit.py"
  - "examples/ir_fpadd.py"
  - "examples/llvmir.py"
fetch: "python3 scripts/fetch_references.py --repos --only llvmlite"
summary: >
  Lightweight Python LLVM IR builder + ctypes bindings. Two-layer API:
  llvmlite.ir constructs LLVM IR as a Python object graph (pure Python, no C);
  llvmlite.binding wraps LLVM-C for parsing, optimization, target-machine
  compilation and MCJIT/ORC JIT execution. The canonical Python path from
  hand-built LLVM IR to a callable native function pointer.
consult_for: >
  (Historical) the retired llvmlite matcher codegen: building SoA pointer-chasing match
  kernels as LLVM IR, compiling them to a native callable, and attaching them to
  the carrier. Two-phase pipeline (ir-build → binding-JIT), type system, IRBuilder
  instruction set, MCJIT vs LLJIT trade-offs.
---

# llvmlite v0.47.0 (upstream reference)

> **Historical.** This overlay grounded an llvmlite JIT for the matcher (theory → LLVM IR →
> native callable) that was retired and is not part of this repository. The shipped matcher is the
> interpreted `ehyp/functors/carrier_matcher/_ematch.py`; mentions below of `QueryPlan`,
> `carrier.matcher = cfunc` and "the only codegen layer" describe that retired design.

**Upstream:** https://github.com/numba/llvmlite · **Release:** v0.47.0 · **Docs:** https://llvmlite.readthedocs.io/

Python interface to LLVM used by Numba (and hence, indirectly, by every numba kernel in
`ehyp/core/`). License: BSD-2-Clause. Fetch a local clone with `python3 scripts/fetch_references.py --repos --only llvmlite` (into `references/repos/llvmlite/`, gitignored; pinned in `references/repos.toml`). The pin is tag `v0.47.0`.

---

## Two-layer architecture

```
llvmlite.ir          ─── pure Python IR builder (no LLVM C calls)
  Module / Function / BasicBlock / IRBuilder / Types / Constants / GlobalVariable
  ↓  str(module)  →  LLVM IR text
llvmlite.binding     ─── ctypes bindings to LLVM-C
  parse_assembly()   →  ModuleRef
  Target / TargetMachine / create_target_machine()
  create_mcjit_compiler() / LLJIT
  ExecutionEngine.get_function_address() / LLJIT.lookup()
  ↓  ctypes.CFUNCTYPE(...)(<address>)
native callable
```

---

## Directory map

```
llvmlite/
  ir/
    types.py          ← Type hierarchy: IntType, DoubleType, PointerType, FunctionType, …
    values.py         ← Module, Function, GlobalVariable, Constant, Argument, Block
    builder.py        ← IRBuilder — all instructions (arithmetic, memory, branch, cast, …)
    module.py         ← Module: add_metadata, add_named_metadata, get_unique_name
    instructions.py   ← raw Instruction / Terminator / PHINode / GEP / etc.
    transforms.py     ← add_ref_prune_pass (numba-specific)
    _utils.py         ← _StrCaching mixin
  binding/
    targets.py        ← get_process_triple, Target, TargetMachine, create_target_data
    executionengine.py← create_mcjit_compiler, ExecutionEngine
    orcjit.py         ← JITLibraryBuilder, LLJIT, create_lljit_compiler
    module.py         ← parse_assembly, ModuleRef, verify (wraps LLVM verify pass)
    analysis.py       ← create_pass_manager_builder, ModulePassManager, FunctionPassManager
    newpassmanagers.py← new PM: ModulePassManager, create_new_module_pass_manager
    ffi.py            ← ctypes load + OutputString / ObjectRef base
    initfini.py       ← initialize_native_target, initialize_all_targets, llvm_version_info
    context.py        ← create_context (LLVMContext)
    value.py          ← ValueRef (read-only access to parsed IR values)
    typeref.py        ← TypeRef (read-only access to LLVM types from parsed IR)
  tests/
    test_ir.py        ← IR construction + round-trip tests (good usage examples)
    test_binding.py   ← JIT compilation + execution tests
examples/
  ir_fpadd.py         ← minimal IR-build → print (no JIT)
  llvmir.py           ← richer IR: alloca/load/store, cbranch, multiple BBs
  lljit.py            ← full ORC JIT pipeline (build IR → LLJIT → lookup → call)
  sum.py              ← MCJIT pipeline
ffi/
  core.cpp / core.h   ← C shim exposing LLVM-C to Python ctypes
  orcjit.cpp          ← ORC JIT shim
  executionengine.cpp ← MCJIT shim
```

---

## Types (`llvmlite.ir`)

```python
import llvmlite.ir as ll

ll.VoidType()
ll.IntType(n)          # i1, i8, i16, i32, i64, i128, …
ll.HalfType()          # f16
ll.FloatType()         # f32
ll.DoubleType()        # f64
ll.PointerType(ty)     # ty*  (opaque ptr in LLVM 15+: ll.PointerType(ll.IntType(8)))
ll.ArrayType(ty, n)    # [n x ty]
ll.VectorType(ty, n)   # <n x ty>
ll.LiteralStructType([ty, ...])          # { ty, … }  (anonymous)
ll.IdentifiedStructType(ctx, name)       # %name = type { … }
ll.FunctionType(ret, [arg, ...], var_arg=False)
```

### Opaque / typed pointer toggle (v0.47)

```python
from llvmlite import ir_layer_typed_pointers_enabled
# True  → typed pointers (legacy, LLVM 14 compat)
# False → opaque pointers (LLVM 15+, default in 0.47)
```

---

## Module + Function boilerplate

```python
import llvmlite.ir as ll

module = ll.Module(name="my_kernel")

# declare external function
fntype = ll.FunctionType(ll.VoidType(), [ll.PointerType(ll.IntType(64)),
                                          ll.IntType(64)])
fn = ll.Function(module, fntype, name="kernel")
fn.attributes.add("nounwind")

# entry block
bb = fn.append_basic_block("entry")
builder = ll.IRBuilder(bb)

# global constant
g = ll.GlobalVariable(module, ll.ArrayType(ll.IntType(64), 4), name="LUT")
g.linkage = "internal"
g.global_constant = True
g.initializer = ll.Constant(g.type.pointee, [1, 2, 3, 4])
```

---

## IRBuilder instruction reference

### Arithmetic

```python
builder.add(a, b, name="")          # integer add
builder.sub(a, b)   builder.mul(a, b)
builder.sdiv(a, b)  builder.udiv(a, b)
builder.srem(a, b)  builder.urem(a, b)
builder.and_(a, b)  builder.or_(a, b)  builder.xor(a, b)
builder.shl(a, b)   builder.lshr(a, b)  builder.ashr(a, b)
builder.not_(v)     builder.neg(v)
builder.fadd(a, b)  builder.fsub(a, b)  builder.fmul(a, b)  builder.fdiv(a, b)
```

### Comparison

```python
builder.icmp_signed(op, a, b)    # op ∈ '<','<=','>','>=','==','!='
builder.icmp_unsigned(op, a, b)
builder.fcmp_ordered(op, a, b)   # NaN-safe
builder.fcmp_unordered(op, a, b)
builder.select(cond, a, b)       # i1 → ternary
```

### Memory

```python
ptr = builder.alloca(ty, size=None, name="")   # stack slot
val = builder.load(ptr, name="", align=None)
      builder.store(val, ptr, align=None)
ptr2 = builder.gep(ptr, [idx, ...], inbounds=True, name="",
                   source_etype=None)           # getelementptr
# atomic
builder.load_atomic(ptr, ordering, align)
builder.store_atomic(val, ptr, ordering, align)
builder.atomic_rmw(op, ptr, val, ordering)   # op: 'add','sub','and','or','xor','xchg'
builder.cmpxchg(ptr, cmp, val, ordering)
builder.fence(ordering)
```

### Casts

```python
builder.trunc(v, ty)     # integer narrow
builder.zext(v, ty)      # zero-extend
builder.sext(v, ty)      # sign-extend
builder.bitcast(v, ty)   # reinterpret bits
builder.inttoptr(v, ty)  # int → ptr
builder.ptrtoint(v, ty)  # ptr → int
builder.sitofp(v, ty)    # signed int → float
builder.uitofp(v, ty)
builder.fptosi(v, ty)
builder.fptoui(v, ty)
```

### Control flow

```python
builder.branch(bb)                    # unconditional
builder.cbranch(cond, bb_true, bb_false)
builder.ret(val)   builder.ret_void()
builder.switch(val, default_bb)       # .add_case(const, bb)
phi = builder.phi(ty, name="")
phi.add_incoming(val, pred_bb)
builder.unreachable()
# structured helpers
with builder.if_then(cond):   ...     # falls through to merge
with builder.if_else(cond) as (then, else_):
    with then:  ...
    with else_: ...
```

### Aggregates / vectors

```python
builder.extract_value(agg, idx)       # struct/array field
builder.insert_value(agg, val, idx)
builder.extract_element(vec, idx)     # vector lane
builder.insert_element(vec, val, idx)
builder.shuffle_vector(v1, v2, mask)
```

### Calls

```python
builder.call(fn, [args...], name="", cconv=None, tail=False, fastmath=())
builder.invoke(fn, args, normal_to, unwind_to)  # for exception handling
builder.asm(ftype, asm_str, constraint, args, side_effect)  # inline asm
```

### Intrinsics

```python
builder.bswap(v)          builder.bitreverse(v)
builder.ctpop(v)          # popcount
builder.ctlz(v, flag)     # count leading zeros
builder.cttz(v, flag)     # count trailing zeros
builder.fma(a, b, c)      # fused multiply-add
# declare_intrinsic pattern:
fn_sqrt = module.declare_intrinsic("llvm.sqrt", [ll.DoubleType()])
result = builder.call(fn_sqrt, [val])
```

---

## Full JIT pipeline — MCJIT

```python
import llvmlite.ir as ll
import llvmlite.binding as llvm
import ctypes

# 1. initialise target
llvm.initialize()
llvm.initialize_native_target()
llvm.initialize_native_asmprinter()

# 2. build IR
module_ir = str(my_ll_module)   # ll.Module → str

# 3. parse + verify
with llvm.parse_assembly(module_ir) as mod:
    mod.verify()   # raises RuntimeError on bad IR

    # 4. optional: optimise
    pmb = llvm.create_pass_manager_builder()
    pmb.opt_level = 2
    pm = llvm.create_module_pass_manager()
    pmb.populate(pm)
    pm.run(mod)

    # 5. create target machine
    target = llvm.Target.from_default_triple()
    tm = target.create_target_machine(
        cpu=llvm.get_host_cpu_name(),
        features=llvm.get_host_cpu_features().flatten(),
        opt=2,
    )

    # 6. JIT compile
    ee = llvm.create_mcjit_compiler(mod, tm)
    ee.finalize_object()
    ee.run_static_constructors()

    # 7. get callable
    fn_ptr = ee.get_function_address("kernel")
    cfunc = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_int64)(fn_ptr)
    cfunc(buf_ptr, n)   # call
```

---

## Full JIT pipeline — ORC LLJIT (preferred for v0.47+)

```python
import llvmlite.ir as ll
import llvmlite.binding as llvm
import ctypes

llvm.initialize()
llvm.initialize_native_target()
llvm.initialize_native_asmprinter()

target = llvm.Target.from_default_triple()
tm = target.create_target_machine(opt=2)

lljit = llvm.create_lljit_compiler(tm)          # creates a JITDylib "main"

# add IR module
lib = (llvm.JITLibraryBuilder()
         .add_current_process()                  # expose libc / numpy symbols
         .add_ir(str(my_ll_module))
         .link(lljit, "main"))

# look up and call
fn_addr = lljit.lookup("main", "kernel")
cfunc = ctypes.CFUNCTYPE(ctypes.c_int64, ctypes.c_void_p)(fn_addr)
result = cfunc(buf_ptr)
```

---

## Pointer chasing / SoA pattern (matcher use case)

Pattern for the (retired) `carrier_matcher` kernel: stride-indexed access into int64 SoA columns.

```python
# columns passed as bare pointers (from numpy .ctypes.data)
i64 = ll.IntType(64)
ptr_i64 = ll.PointerType(i64)

fnty = ll.FunctionType(i64, [
    ptr_i64,    # src_col  (int64*)
    ptr_i64,    # tgt_col  (int64*)
    ptr_i64,    # op_col   (int64*)
    i64,        # n_rows
])
fn = ll.Function(module, fnty, name="match_kernel")
src_col, tgt_col, op_col, n_rows = fn.args

bb_entry = fn.append_basic_block("entry")
bb_loop  = fn.append_basic_block("loop")
bb_exit  = fn.append_basic_block("exit")
builder  = ll.IRBuilder(bb_entry)

i_ptr = builder.alloca(i64, name="i")
builder.store(ll.Constant(i64, 0), i_ptr)
builder.branch(bb_loop)

builder.position_at_end(bb_loop)
i = builder.load(i_ptr, name="i")

# load src_col[i]
gep_src  = builder.gep(src_col, [i], inbounds=True, source_etype=i64)
val_src  = builder.load(gep_src, name="src")

# compare and accumulate …
i_next = builder.add(i, ll.Constant(i64, 1))
builder.store(i_next, i_ptr)
cond = builder.icmp_signed('<', i_next, n_rows)
builder.cbranch(cond, bb_loop, bb_exit)

builder.position_at_end(bb_exit)
builder.ret(ll.Constant(i64, 0))
```

---

## Useful binding helpers

```python
llvm.get_process_triple()            # e.g. "x86_64-unknown-linux-gnu"
llvm.get_default_triple()
llvm.get_host_cpu_name()             # e.g. "skylake"
llvm.get_host_cpu_features()         # FeatureMap; .flatten() → "+sse4.2,+avx2,…"
llvm.parse_assembly(ir_str)          # context manager → ModuleRef
llvm.llvm_version_info               # (major, minor, patch) tuple
llvm.create_target_data(layout_str)  # TargetData from layout string
tm.target_data                       # TargetData from TargetMachine
tm.emit_object(mod)                  # bytes — object file
tm.emit_assembly(mod)                # str — asm text
```

---

## New Pass Manager (LLVM 15+, v0.47)

```python
from llvmlite.binding import newpassmanagers as npm

# build via the new PM pipeline description string
with llvm.parse_assembly(ir_str) as mod:
    pb = npm.PassBuilder(tm)
    mpm = pb.getModulePassManager()
    # or: pb.parse_passmanager(mpm, "default<O2>")
    pb.parse_passmanager(mpm, "mem2reg,instcombine,gvn")
    mpm.run(mod, pb)
```

---

## Alignment to the retired `carrier_matcher` JIT (historical)

| `carrier_matcher` concept | llvmlite API |
|---------------------------|--------------|
| SoA column pointer (int64*) | `ll.PointerType(ll.IntType(64))` arg |
| Row index loop | `alloca` counter + `gep(..., [i])` + `cbranch` |
| E-class lookup (find ptr) | `load` + `icmp_signed('==', ...)` |
| Op/grade filter | `icmp_signed('==', op_val, const)` |
| Accumulate match IDs | `phi` or write to output column via `store` |
| Compile once, call many | LLJIT `lookup` → `ctypes.CFUNCTYPE` |
| Attach to carrier | `carrier.matcher = cfunc` (late-bound slot) |
| No polars, no numba codegen | the retired design's only codegen layer |

---

## Common pitfalls

- **opaque vs typed pointers**: in v0.47 (LLVM 15) opaque pointers are default; pass
  `source_etype=i64` to `gep` to specify the element type explicitly.
- **module ownership**: `parse_assembly` is a context manager; the `ModuleRef` is
  consumed by `create_mcjit_compiler` — do not use it after.
- **LLJIT dylib "main"**: `create_lljit_compiler` creates a default dylib; always
  `add_current_process()` to expose libc/system symbols.
- **no global state**: call `llvm.initialize_native_target()` once per process;
  `LLJIT` is the recommended path for re-entrant / incremental compilation.
- **int64 indices in GEP**: LLVM 64-bit targets require `i64` (not `i32`) index
  constants in GEP for pointer-sized arrays.
