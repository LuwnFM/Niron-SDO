<div align="center">

# NIRON · SDO

**Spacetime Dataflow Ownership**

Bounded memory, causal ownership and native machine-code generation.

[![CI](https://github.com/luwn-dev/Niron-SDO/actions/workflows/genesis.yml/badge.svg)](https://github.com/luwn-dev/Niron-SDO/actions/workflows/genesis.yml) · [Downloads](https://github.com/luwn-dev/Niron-SDO/releases) · [Русский](README.ru.md)

</div>

Niron SDO is a research language architecture (1D–8D → 0D) and experimental native toolchain. It is not yet a complete source-language compiler.

## Principles

- Finite, statically bounded memory; no heap, GC or raw pointers in safe IR.
- Domain-specific indices, packed bit types and physical-byte ownership.
- Partial causal order, without mandatory global ticks.
- Erasure of verified static types, permissions and proof metadata; observable runtime state remains.
- Verified lowering to native code without a mandatory external compiler.

[Architecture and dimensional model](ARCHITECTURE.md).

## Current tools

| Component | Available functionality |
|---|---|
| [Core V4](core/verify_split/README.md) | Structured ownership, split/merge and branch joins |
| [Core V5](core/checked_alias/README.md) / [V6](core/causal_layout/README.md) | Checked causal reuse and bounded scratch layout |
| [T0](core/packed/README.md), [T1](core/indexed_read/README.md), [T2](core/indexed_write/README.md) | Packed data, checked indexed reads/writes |
| [R0](crystal/fold/README.md) / [D1](crystal/direct_reg/README.md) | Constant folding and closed u64 IR to x64/AArch64 code |
| [Crystal B0/E0](crystal/binder/README.md) | Native D1 module emission and ELF binding |
| [ELF stream](crystal/stream_elf/README.md), [layout](crystal/layout/README.md), [flat](crystal/formats/README.md), [static](crystal/static/README.md) | Native layout and executable format tools |

Native tools run on Linux x86-64. The D1/Crystal ELF path targets Linux x64 and ARM64, both tested natively. Older flat/static PE writers target Windows x64; B0/E0 does not yet support PE. Windows ARM64 and native non-x64 compiler hosts remain incomplete.

## Quick start: compile a binary IR expression

From a source checkout on Linux x64:

```sh
python3 -c "from pathlib import Path; Path('g0').write_bytes(bytes.fromhex(Path('genesis/seed/x86_64-linux.hex').read_text()))"
chmod +x g0
./g0 < examples/direct42-x64.ir.hex > expression.ir
printf '\000\000\000\001\000\000\000\000' > budget.bin
# RO length 1, RW length 0, BSS length 1, one RO byte
printf '\001\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\001\000\000\000\000\000\000\000\000' > sections.bin
sh crystal/binder/compile.sh ir x ./g0 expression.ir budget.bin sections.bin app
./app
echo $?
```

The example returns 42. The offline driver invokes native D1, E0, Genesis P2/P1/L1/L0, B0 and the streaming ELF writer. It publishes only after all stages succeed; shell and system file utilities remain trusted dependencies. Python is only an optional initial byte writer and independent test oracle.

## Boundaries and reference

The current binary IR covers restricted subsets, not the full SDO ownership/type system. Core certificates are not yet universally bound to every emitted operation. A source frontend, integrated 1D–8D → 0D, general module/section linking, PE binder and self-hosting are pending. The .nir examples describe intended syntax, not accepted source programs.

[Technical reference](docs/README.md) · [Architecture](ARCHITECTURE.md) · [Toolchain profiles](docs/TOOLCHAIN_PROFILES.md) · [Changelog](CHANGELOG.md) · [Roadmap](https://github.com/luwn-dev/.github/blob/main/ROADMAP.md).

[Genesis](https://github.com/luwn-dev/Niron-Genesis) provides the standalone bootstrap and module tools; [Bootstrap](https://github.com/luwn-dev/Niron-Bootstrap) provides offline reproducibility. The pinned copy in genesis/ avoids a network dependency.

## License

[Apache License 2.0](LICENSE). The pinned Genesis code is distributed under the same license ([copy](genesis/LICENSE)); this license overlay does not change the pinned machine sources.
