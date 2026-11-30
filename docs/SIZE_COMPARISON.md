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
boot sectors, and [punycc](https://github.com/ryanwoodsmall/punycc) (different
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
