# NAS3 / Genesis G1d.2 — memory operands

Native Linux x86-64 lowering stage, 1057-byte ELF. NAS3 -> NAS2 -> NAS1 -> NAS0.
No dynamic allocation or recursion. Input/output buffers each 64 KiB, stack
reservation 131104 bytes plus at most 16 bytes for one temporary value and
return address. Exit codes 0 success, 1 I/O error (default SIGPIPE may
terminate), 2 invalid operand, 3 capacity overflow. No stdout on syntax/limit
error. Unknown tokens are forwarded to NAS2; use the complete pipeline.

| Syntax | Encoding |
|---|---|
| x64.ld:rD,rB,dddddddd | MOV r64,[base+signed disp32] |
| x64.st:rS,rB,dddddddd | MOV [base+signed disp32],r64 |
| a64.ld:xD,xB,dddd | LDR xD,[base+unsigned byte offset] |
| a64.st:xS,xB,dddd | STR xS,[base+unsigned byte offset] |

x64 register mapping identical to NAS2, all 16 data/base registers. The signed
displacement is represented as eight hexadecimal digits in two's complement;
always emitted as disp32, including SIB for RSP/R12. AArch64 data register
x0..x30, base x0..x30 or literal sp. Offset is four hex digits, 0..0x7ff8
and divisible by eight (scaled unsigned imm12). No index addressing,
writeback, other widths or ARM32 yet. This is machine encoding, NOT a proof
of memory bounds, ownership or instruction safety; those belong to 4D/6D.

Example: examples/memory42-x64.nas3 reserves an eight-byte stack slot,
stores 42, clears the register, loads 42 and returns. ARM64 uses a 16-byte
aligned slot and literal opcodes for SP adjustment until the assembler supports
them. The Crystal packer creates the native executable.

Canonical symbolic source uses 73 named control-flow relocations. The
machine image can be reproduced through G0/NAS3/NAS2/NAS1/NAS0; GNU as is
only the independent development/audit oracle. SHA-256:
1b2ba0f80cc95f6503a6b63d970739cbf62946bbb370d96d2da9952b32dfe4ef.

Tests: 2560 x86-64 and 5952 AArch64 encodings independently compared with
GNU as and Clang; malformed operands and buffer limits. Cross-target programs
are built in Linux CI and executed on native Windows and Linux ARM64 runners.
