# Core V5 — causal reuse of packed physical views

Native x86-64 Linux ELF, 1374 bytes, SHA-256:
f81904d4695529a8a554545c8d0130cf2612576b47a3f17d74feeaaec3a78a90.
Explicit compiler frame 7672 bytes + 8-byte return address. No heap.
Canonical NAS0 and hex reproduction, independent .S audit.

Same wire protocol, opcodes, typed-index checks, capacities and trusted
SysV arena ABI as V3 (core/checked_domains). Descriptors are now arbitrary
in order and may overlap physically. Every extent must still be checked
within the arena. All domain operations remain causally ordered within
their own domain. On acquire, for each physically overlapping other
domain, require inactive state and either no previous operation or its
last event in the strict transitive predecessor closure. Inactive with a
nonempty history implies its last event was release. Therefore reuse
requires a proved release-to-acquire edge, direct or transitive; order
in the serialized plan alone does not suffice. Independent disjoint
domains need no ordering edge. At EOF require exactly one read result
and no live tokens. Same checked operations drive direct emission; no
unchecked user-supplied machine code.

V5 intentionally models views of one persistent initialized byte arena.
A later view sees the actual surviving bits of the previous view;
acquire does NOT create fresh zeroed or initialized storage. Distinct
logical objects with uninitialized fields or confidentiality requirements
need an additional initialization/erasure proof; do not silently treat
a reused region as newly initialized. The caller must guarantee a live,
exclusive initialized arena. No arbitrary external aliases, async DMA,
actual concurrency, field typestate, split/merge, CFG or dynamic index
lowering. V4 remains separate. This is a finite checked reuse primitive,
not the automatic placement solver or general proof of memory safety.

No runtime ownership metadata, ticks or epochs. Output code is identical
to V3 on accepted disjoint plans. A read may precede later writes, and
its returned value remains in RAX. The payload is sequential, with
constant offsets and bit masks. Limits: 64 domains/events, 4096-byte
arena, 4000-byte payload; reject beyond these prototype capacities.
Exit 0 success, 1 I/O, 2 invalid, 3 capacity/overflow; output provisional
until success.
