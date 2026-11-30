# Niron Crystal: собственный многоплатформенный backend

Приоритет P0: x86-64 (AMD64) и AArch64 (ARM64). Windows и Linux — основные ОС. P1: ARM32 A32/T32 и Cortex-M Thumb, затем дополнительные ОС. P2: RISC-V. Собственная Niron ISA — отдельное исследование.

| Target | Формат | ABI | Этап |
|---|---|---|---|
| x86_64-linux | ELF64 | SysV AMD64 | P0 |
| x86_64-windows | PE32+ | Microsoft x64 | P0 |
| aarch64-linux | ELF64 | AAPCS64 / Linux | P0 |
| aarch64-windows | PE32+ | Windows ARM64 | P0 |
| aarch64-macos | Mach-O | Darwin ARM64 | P1 |
| x86_64-macos | Mach-O | Darwin x64 | P1 |
| armv7-linux | ELF32 | AAPCS32 | P1 |
| thumbv7em-baremetal | ELF32/BIN | AAPCS32 + board | P1 |
| riscv64-linux / riscv32-baremetal | ELF/BIN | RISC-V | P2 |

Поддержка цели считается реализованной только после исполнения тестов на соответствующей ОС/устройстве или явно обозначенном эмуляторе. ARM32 и ARM64 — различные ISA; Cortex-M не исполняет произвольный A64.

## Текущая минимальная реализация

[Crystal G1d.1](../crystal/formats/README.md) генерирует ELF64 для Linux x86-64/AArch64 и PE32+ для Windows x86-64, включая вычисляемые размеры секций и точку входа. Это ограниченный writer плоских исполняемых образов, не полноценный линковщик. Хост пока Linux x86-64. [NAS3](../genesis/nas3/README.md) поддерживает машинные операции чтения/записи 64-битных значений с base+offset, включая знаковую немасштабированную адресацию ARM64. NAS0/NAS1 разрешают ARM64 B/BL по меткам; также поддерживаются 14 условных переходов ARM64 и CMP. [Crystal G1d.5](../crystal/static/README.md) добавляет фиксированное размещение RX/R/RW, инициализированные данные, zero-fill и ограниченные ABS64-релокации. [Потоковый ELF](../crystal/stream_elf/README.md) вычисляет размещение сегментов и поддерживает размеры под пользовательский бюджет, без буфера размером с образ. [Layout](../crystal/layout/README.md) — независимый потоковый планировщик объектов. PE сохраняет прежние ограничения; общий линковщик и PIE/ASLR пока не реализованы. Нативный CI Windows использует Windows Server 2022; отдельная проверка Windows 10 ещё не проведена.

## Разделение

Crystal IR → target legalization → instruction selection → register allocation → machine encoding → relocations/linking → executable format.

- isa/: x86_64, aarch64, arm32, thumb, riscv — кодирование и ограничения инструкций.
- abi/: sysv, windows_x64, aapcs64, windows_arm64, aapcs32, darwin — соглашения вызова, стек, регистры, unwind.
- formats/: ELF, PE, Mach-O, raw — заголовки, секции, импорты, релокации.
- platform/: Linux, Windows, macOS, baremetal — I/O, события, старт и завершение, таймеры, доступные устройства.
- assembler/ и linker/: собственные инструменты.

Необходимы отдельные параметры host (где работает компилятор) и target (для чего он создаёт программу). Одна ISA не означает одинаковые ABI. Для Windows использовать документированные системные API и импорт из системных DLL, а не нестабильные номера syscall. Для macOS учесть требования загрузчика и подписи; для bare metal нужны карта памяти, startup и таблица прерываний конкретной платы.

Базовый x86-64 не требует AVX2/AVX-512; AArch64 не требует SVE. SIMD и расширения включаются по профилю цели или проверенному runtime dispatch. Не заменять float на fixed без разрешённой численной семантики.

## Проверка

Golden bytes, независимая дизассемблировка, граничные значения immediate и branch displacement, ABI-тесты, проверка секций/релокаций, выполнение контрольных программ, проверка статического бюджета и одинаковых результатов разных backend. Сторонние инструменты здесь являются тестовыми оракулами, не обязательными зависимостями компиляции.

Документация: [Microsoft PE](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format), [Windows x64 ABI](https://learn.microsoft.com/en-us/cpp/build/x64-calling-convention), [Windows ARM64 ABI](https://learn.microsoft.com/en-us/cpp/build/arm64-windows-abi-conventions), [Arm ABI](https://github.com/ARM-software/abi-aa).

## Прямое бинарное кодирование

[Crystal Direct D0](../crystal/direct/README.md) преобразует типизированный бинарный u64 IR сразу в машинный код x86-64/AArch64, без текстового NAS и повторного разбора. Доверенный Genesis остаётся путём воспроизведения самого инструментария. Компиляция D0 проверяет стек операций, бюджет явной памяти, завершение и границы буфера до выдачи кода. Общий backend обязан принимать только IR после проверок 4D/6D и учитывать все эффекты; D0 ограничен чистыми замкнутыми выражениями и не связан с сертификатами Core V0. Не считать порядок сериализации глобальным временем. Секции, ABI, релокации и платформенные форматы остаются задачей Crystal.

[Direct D1](../crystal/direct_reg/README.md) реализует простое распределение трёх регистровых слотов и spill по необходимости. Порядок операндов, модульная семантика u64 и ABI сохраняются. Отсутствие глобальных тиков не означает отсутствие последовательного машинного исполнения. Это пока замкнутые выражения, а не общий backend проверенного причинного IR.

[Core T0](../core/packed/README.md) выдаёт упакованные данные index<N>/bits<W> без заголовков, [R0](../crystal/fold/README.md) сворачивает закрытый чистый u64 IR до одной константы перед D1. Доверенная адресация машинного backend не является пользовательской pointer type. T1/T2 реализуют ограниченные проверяемые обращения через доверенный ABI; общий типизированный IR и его проверенный erasure ещё не реализованы.

[Core T1](../core/indexed_read/README.md) — прямое машинное кодирование checked indexed read: packed immutable bits<W> data, validated external index<N>, domain ID erasure; x64/AArch64 volatile-register leaf без явного стека. Это ограниченный ABI-примитив с доверенным base, не полный безопасный lowering.

## Genesis Fusion — экспериментальная сквозная связка

В `genesis/fusion/` зафиксированы P0/L1/L0. Интеграционный тест `tests/test_crystal_fusion.py` связывает действительный машинный вывод D1 из закрытого бинарного IR с ABI-совместимым вызывающим модулем, выполняет именованную компоновку и передаёт плоский образ в настоящий `stream_elf`. Проверяются ABS64/REL32/ARM BL, выравнивание по абсолютному адресу, образы свыше 64 КиБ и выполнение. Текущий фиксированный базовый адрес payload: 0x400142 (x64) / 0x400148 (AArch64), из контракта G1d.6b. Python здесь только конструирует тестовый пакет и проверяет результат; это не нативный emitter проверенного IR и не новый production driver. Права владения, полная память и ABI произвольных машинных модулей не доказаны этой связкой. Следующие задачи: проверенный emitter модулей, native binder/driver с согласованным layout, сортированный индекс P1, затем интеграция Core.

## Нативный Crystal Binder B0 / emitter E0

[Binder](../crystal/binder/README.md) (1816 Б) формирует два именованных модуля для проверенного D1-подмножества, привязывает готовые NIRONP1-пакеты к базе G1d.6b и проверяет согласованность L0 manifest, RX и RO/RW/BSS перед упаковкой. `compile.sh` использует D1 → E0 → P2 → P1 → L1 → L0 → B0 → G1d.6b; Python не требуется для сборки. Файлы временные, публикация только после успеха всех стадий. Поддержаны ELF64 x86-64/AArch64, фиксированная база, ABI caller и межмодульные RX-релокации. Нет general multi-function verified IR, cross-section relocations, PE/PIE и доказательства произвольного машинного payload. Для безопасного SDO требуется связать E0 с проверенным Core и расширить IR; named mode остаётся доверенным инструментом, не языковым frontend.
