# Niron SDO

Spacetime Dataflow Ownership — экспериментальный системный язык с конечной памятью, причинным временем и самохостингом.

**Статус:** спецификация, Genesis G0/G1a/G1b/G1c/G1d.1/G1d.2/G1d.3/G1d.4/G1d.5/G1d.6a-b и эталонная модель SEC, Core V0 (ограниченный причинный сертификат), Crystal Direct D0/D1 (бинарный IR → машинный код, регистровый cache), T0 packed types, T1 checked indexed read и R0 fold; полноценный компилятор ещё не реализован.

- [Обязательные правила разработки](AGENTS.md)
- [Архитектура 1D–8D → 0D](ARCHITECTURE.md)
- [Genesis: bootstrap и самохостинг](docs/GENESIS.md)
- [Crystal: платформы и машинный backend](docs/CRYSTAL.md)
- [G0: машинные seed и тесты](genesis/seed/README.md)
- [G1a: нативный ассемблер меток](genesis/assembler/README.md)
- [G1b: именованные метки и мнемоники NAS1](genesis/nas1/README.md)
- [G1c: регистры и операнды NAS2](genesis/nas2/README.md)
- [G1d.1: нативный генератор ELF/PE](crystal/formats/README.md)
- [G1d.2: адресация памяти NAS3, знаковые ARM64 смещения](genesis/nas3/README.md)
- [G1d.4: условные переходы и сравнения](docs/BRANCHES.md)
- [G1d.5: статические секции и ABS64](crystal/static/README.md)
- [G1d.6a: потоковое размещение](crystal/layout/README.md)
- [G1d.6b: потоковый ELF](crystal/stream_elf/README.md)
- [Компактный компилятор и аудит манифеста](docs/COMPACT_COMPILER.md)
- [Core V0: нативная проверка причинных сертификатов](core/verify/README.md)
- [Crystal Direct D0: прямая генерация машинного кода](crystal/direct/README.md)
- [Crystal Direct D1: регистры и ограниченный spill](crystal/direct_reg/README.md)
- [Аудит No-Raw-Pointers, индексов и erasure](docs/INDEX_ERASURE.md)
- [Core T0: упакованные типизированные индексы](core/packed/README.md)
- [Core T1: проверяемое динамическое чтение упакованного топоса](core/indexed_read/README.md)
- [Crystal R0: нативная свёртка констант](crystal/fold/README.md)
- [SEC: пространственно-временные классы эквивалентности](docs/SEC.md)
- [Пример SEC](examples/semantic_resonance.nir)
- [Пример предлагаемого синтаксиса](examples/adaptive_sensor.nir)

Приоритет: x86-64 и AArch64, Windows и Linux. ARM32/Thumb — отдельный следующий backend. Без обязательных Rust, C, LLVM или Cranelift в цепочке воспроизводимой сборки.

Python в репозитории используется для независимых тестов и исследовательской модели SEC; нативные стадии и обычная компиляция после материализации не требуют Python. Подробности и ограничения — в аудите выше.

[Сравнение размеров и отдельный регрессионный аудит G0](docs/SIZE_COMPARISON.md): x64 seed сокращён с 331 до 255 байт без изменения строгой грамматики.

[Core T2](core/indexed_write/README.md): динамическая запись packed bits<W> через проверяемый index<N>; эксклюзивность физических байтов пока обязательная предпосылка trusted ABI, не доказанное свойство общего IR.
