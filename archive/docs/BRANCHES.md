# Genesis G1d.4 — control flow

NAS0 now supports ARM64 B.cond with signed imm19, checking instruction and target
four-byte alignment. All ordinary condition codes 0..13 are mapped to uppercase
markers G..T in NAS0. The bounded 64 KiB image makes the signed imm19 range
sufficient; AL/NV are deliberately not exposed. B/BL imm26 behavior is unchanged.
NAS1 syntax: a64.b.eq:name, a64.b.ne:name, a64.b.hs:name, a64.b.lo:name,
a64.b.mi:name, a64.b.pl:name, a64.b.vs:name, a64.b.vc:name, a64.b.hi:name,
a64.b.ls:name, a64.b.ge:name, a64.b.lt:name, a64.b.gt:name, a64.b.le:name.
NAS2 emits CMP (register or 12-bit immediate) updating NZCV. It rejects x31
and immediates outside the fixed three-digit hexadecimal syntax.
x86-64 NAS1 also adds jb, jae, jbe, ja, jl, jge, jle, jg near rel32 forms.
All native stages remain bounded-memory and heap-free.

Test programs loop42 compute 6*7 with a backward conditional branch and return
42. CI executes the generated ELF and PE files on the existing three platforms.
Independent Clang checks cover 961 register CMP and 124 immediate CMP variants,
42 forward/backward/self branches, and GNU as checks all eight added x64 forms.
Negative tests cover missing symbols, misalignment and malformed operands.

These are raw assembler facilities, not yet Niron's verified flow/typestate.
Static writable/read-only data sections, inter-section relocation, object
linking and native Windows/ARM64 compiler hosts are not implemented here.
