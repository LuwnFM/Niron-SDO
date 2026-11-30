# Standalone upstream

Canonical standalone repository: https://github.com/LuwnFM/Niron-Genesis

Imported revision: `b16a07161edcf3b042fb8853b446dd00b9d72992`.

The machine sources and canonical native images in genesis/ match this
revision byte for byte (24 tracked non-Markdown files at import).
Component documentation can differ to preserve relative links in each
repository. Historical seeds live in the standalone project only.

Niron-SDO intentionally retains a vendored snapshot instead of requiring
a Git submodule or network access during compilation. This is a pinned
vendor import, not a configured Git subtree. Future changes should be
developed in standalone Genesis, imported at an explicit reviewed commit,
and followed by the full Niron-SDO regression suite. Do not silently
follow upstream main or make the bootstrap depend on network availability.

Standalone compact NAS profiles (805/1335/1382/1179 B, 4951 B minimum chain)
passed upstream differential and independent assembler CI at revision
`6199bf0bebd6f42b152a2148b2f6c5ae8577bd5f`. They are optional in upstream
`optimized/`; the vendored default NAS images remain unchanged until a
full downstream compact-profile regression is performed. The SIMD test
fixture performance fix is also applied locally.
