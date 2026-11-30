# Size comparison and G0 regression audit

Niron G0 x64 Linux was 331 bytes; compact revision 255 bytes (120-byte
standard ELF headers, 135-byte machine code). Reduction 76 bytes, 22.96%.
[Stage0 AMD64 hex0](https://github.com/oriansj/bootstrap-seeds/blob/master/POSIX/AMD64/hex0_AMD64.hex0)
is 229 bytes, 120-byte headers, 109-byte code. Different contract: Stage0
takes filename arguments, recognizes both # and ; comments, skips
unrecognized characters, does not reject dangling nibbles, does not retry
EINTR or check write result. Niron uses stdin/stdout, strict ASCII grammar,
rejects invalid input and dangling nibbles, retries EINTR and checks errors.
Neither uses a heap. No claim of a world record or identical functionality.
Other compact systems include [SectorC](https://github.com/xorvoid/sectorc)
and [sectorforth](https://github.com/cesarblum/sectorforth), both 512-byte
boot sectors, and [punycc](https://github.com/bobbl/punycc) (different
language and trust model). Niron is not yet a full self-hosting language.

## Independent regression audit (Linux x86-64)
Previous image SHA-256 83917d4fecf93de7c5447109fa97bdb5e4a667e40a4804dbe175bd662f5a3cb7;
new image SHA-256 76be95247b43717457d453c18d6b5219c34839a42556da9349988a85a557ec61.
Locally compared both binaries with an independent Python grammar oracle:
1280 cases (every byte in five parser contexts), 1000 deterministic random
streams, all 256 decoded values, both images' self-materialization, a long
comment, and a long valid stream: 2285 cases, no difference in exit status
or exact stdout. Also injected syscall results using ptrace, skipping the
real syscall at the selected occurrence: first and third read EINTR,
first write EINTR, first and third read EIO, first and second write ENOSPC,
first write zero bytes. All eight produced identical expected output/status.
This tests injected error handling, not every possible OS behavior.
The new code relies on the Linux x86-64 syscall ABI preserving RSI/RDX
across read/write. It uses only explicitly initialized state registers.
No changes to ARM64 or Windows seed. No performance claim.
New CI regressions test parser contexts, random streams, long streams,
and real /dev/full write failure; the full Genesis suite tests bootstrap.

## Native toolchain comparison (2026-11-30)

Measurement convention: sum uncompressed native executable images for a
named host, including executable headers; exclude source, test fixtures,
OS, external dependencies and runtime RAM. Alternatives are counted if
listed. Published competitor sizes are not locally reproduced.

| Project / scope | Bytes | Qualification |
|---|---:|---|
| Helix first five bootstrap rungs | 4423 | hex0/hex1/hex2/catm/M0 |
| Niron G0+NAS0–NAS3 | 5082 | Linux x64 host, two ISA encoders |
| PunyCC x86-to-x86 | 7394 | x86-32, self-compiling C subset |
| Niron before V2, 17 images | 18317 | All x86-64 Linux host stages |
| Niron after V2, 18 images | 19347 | Includes alternative D0/D1 and ELF writers |
| Helix first six rungs | 22399 | Includes cc_amd64 |
| PunyCC five x86-host target variants | 37841 | 7214+7394+7391+8070+7772, includes wasm target |
| Helix nine rungs | 983819 | Includes self-hosting compiler (698392 B) |

Sources: [Helix trust chain](https://299bytes.com/trust-chain/),
[PunyCC size matrix](https://github.com/bobbl/punycc),
[paraforth](https://github.com/mkicjn/paraforth) (sub-1KB native kernel,
additional language source loaded on startup, no self-emitted executable),
[libforth](https://howerj.github.io/libforth/readme.htm) (~50 KB stripped
static interpreter), [TinyCC](https://bellard.org/tcc/) (historical ~100 KB
x86 integrated compiler), [Mucc](https://dom-yan.github.io/Mucc/) (several
MB, full integrated C toolchain). PunyCC omits type checking, linker,
preprocessor and standard library. Helix reports completed self-hosting;
Niron does not yet have a general source compiler or complete SDO safety
proofs. Neither a record nor a functional equivalence claim is justified.
The comparable size target is a full verified Core compiler plus required
backend and bootstrap, measured after self-hosting; use per-host target
variants, shared code and independent reproducibility tests.

## Current decoder revision

Minimal 250 B, Fast 319 B and optional SSE2 SIMD 628 B. Historical comparisons above retain their original revision numbers. The standalone [Genesis benchmark](https://github.com/luwn-dev/Niron-Genesis/blob/main/docs/BENCHMARKS.md) records measured performance against Stage0 and GNU basenc. Minimal plus NAS0–NAS3 is now 5077 B, excluding optional decoder variants. No world-record or universal speed claim.
