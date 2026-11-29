# Niron SDO

Spacetime Dataflow Ownership — экспериментальный системный язык с конечной памятью, причинным временем и самохостингом.

**Статус:** спецификация и экспериментальный Genesis G0; полноценный компилятор ещё не реализован.

- [Архитектура 1D–8D → 0D](ARCHITECTURE.md)
- [Genesis: bootstrap и самохостинг](docs/GENESIS.md)
- [Crystal: платформы и машинный backend](docs/CRYSTAL.md)
- [G0: машинные seed и тесты](genesis/seed/README.md)
- [Пример предлагаемого синтаксиса](examples/adaptive_sensor.nir)

Приоритет: x86-64 и AArch64, Windows и Linux. ARM32/Thumb — отдельный следующий backend. Без обязательных Rust, C, LLVM или Cranelift в цепочке воспроизводимой сборки.
