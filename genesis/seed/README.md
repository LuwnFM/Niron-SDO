# Genesis G0 — HEX seed

G0 is an auditable native streaming decoder, not a Niron compiler or symbolic assembler. It decodes two hexadecimal digits into a byte, ignoring ASCII whitespace (09–0D and 20) and comments beginning with # until LF or EOF. Hex digits are case insensitive. stdin/stdout are byte streams; use file redirection. Exit: 0 complete, 1 I/O error (Linux default SIGPIPE can also terminate), 2 invalid character or dangling nibble. On error, already-emitted bytes are not rolled back; discard the output. No heap allocation by seed code; one byte buffer, two parser state registers, 16 bytes explicit stack reservation on Linux; 88 bytes on Windows for local state, ABI alignment, shadow space and arguments. OS/loader/API memory is outside this count. Windows PE declares a bounded stack reserve and standard default process heap metadata; the seed does not allocate from it.

The .hex files contain complete native executables, including ELF or PE headers. The companion .S files are readable audit descriptions, not build dependencies. Initial materialization may use any independently trusted byte writer (or manual hex editor). After that the seed itself materializes its own image or any target image.

| Target | Bytes | SHA-256 | Initial validation |
|---|---:|---|---|
| x86_64-linux | 331 | 83917d4fecf93de7c5447109fa97bdb5e4a667e40a4804dbe175bd662f5a3cb7 | Executed locally, all 256 byte values and self reproduction |
| aarch64-linux | 376 | f43507934d4a7772cc5f7ba89eb0f0c8ee656b2ea036c549052a7f0126841395 | Cross-assembled, ELF headers inspected; native execution pending |
| x86_64-windows | 1536 | 6093b2c2663feab20c26243a669e361c95228d3014b308665266382216085c20 | PE headers, imports and disassembly inspected; native execution pending |

Windows uses documented Kernel32 APIs, not fixed syscall numbers. The initial PE is fixed-base, without unwind metadata; it is an experimental bootstrap, not a hardened production executable. Use cmd.exe for binary redirection, not a PowerShell text pipeline.

Initial materialization (optional audit tool):
```sh
python3 -c "from pathlib import Path; Path('seed').write_bytes(bytes.fromhex(Path('genesis/seed/x86_64-linux.hex').read_text()))"
chmod +x seed
./seed < genesis/seed/x86_64-linux.hex > seed-next
chmod +x seed-next
cmp seed seed-next
```
Windows (cmd.exe after materialization):
```bat
seed.exe < genesis\seed\x86_64-windows.hex > seed-next.exe
fc /b seed.exe seed-next.exe
```

Audit on Linux with GNU as/objcopy and optional clang/LLD:
```sh
as --64 -o seed.o genesis/seed/x86_64-linux.S
objcopy -O binary -j .text seed.o seed
as --64 -o win.o genesis/seed/x86_64-windows.S
objcopy -O binary -j .text win.o seed.exe
clang --target=aarch64-linux-gnu -c genesis/seed/aarch64-linux.S -o arm.o
ld.lld -m aarch64elf --oformat=binary -o arm-seed arm.o
```

G1 next: seed assembles a small symbolic label/relocation assembler. Hex self-reproduction is only the first bootstrap gate, not self-hosting of the language.
