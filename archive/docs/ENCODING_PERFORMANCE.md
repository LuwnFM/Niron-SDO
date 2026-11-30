# Представления кода и стоимость обработки

HEX, текст из 0/1 и ассемблер — способы описать машинные байты, а не разные
скорости исполнения одних и тех же инструкций. Для 1024 байт payload raw
занимает 1024 B, HEX без пробелов 2048 B, HEX с одиночными разделителями
3071 B, ASCII 0/1 без разделителей 8192 B. Мнемоники зависят от инструкции.
При идентичном финальном образе runtime не меняется.

WebAssembly [design rationale](https://github.com/WebAssembly/design/blob/main/Rationale.md)
сообщает о раннем эксперименте: binary decoding ~23x быстрее parsing
соответствующего asm.js (не полная компиляция). [Core spec introduction](https://webassembly.github.io/spec/core/intro/introduction.html)
описывает compact/streamable binary. [LLVM bitcode](https://llvm.org/docs/BitCodeFormat.html)
использует binary bitstream и abbreviations. Это технические ориентиры,
не зависимости и не прогноз ускорения Niron.

## Локальный микротест

Linux x86-64, 16384 повторения RET (C3). Медианы wall clock, проверка
идентичных выходных байтов. Для процессов 9 прогонов, для Python 41,
без прогрева, кроме одного предварительного контрольного запуска.
Результаты одного окружения, не универсальная статистика.

| Путь | Вход, B | Медиана, ms |
|---|---:|---:|
| raw copy (cat, pipe) | 16384 | 1.7024 |
| Niron G0 255 B, HEX без разделителей | 32768 | 14.9826 |
| GNU as + objcopy, файл .text + ret\\n | 65542 | 9.1098 |
| Python int(hex,16).to_bytes | 32768 | 0.0608 |
| Python int(bits,2).to_bytes | 131072 | 0.2092 |

Разные реализации, I/O и запуск процессов: не сравнение производительности
языков и не тест полноценной компиляции. G0 выполняет read/write по байту,
поэтому буферизация потенциально намного важнее записи HEX vs binary.
Python показывает эффект длины текста внутри одного метода преобразования,
но не является production зависимостью. Не сравнивать его in-process
время напрямую с subprocess. GNU as использовался только для замера.

Решение: frontend -> typed binary IR -> checked direct machine emission.
NAS/HEX остаются для воспроизводимого bootstrap и аудита. Не вводить
текст 0/1 в обычную цепочку. В будущем измерять отдельно parsing, validation,
lowering, I/O, cold/warm runs; буферизовать G0 только с явным учётом
рабочей памяти и сохранением поведения при ошибках. Не жертвовать
проверками ради скорости.

## G0 Fast (implemented)

[Fast](../../genesis/fast/README.md) is a 344-byte ELF with a fixed 4096-byte in-place buffer. The original 255-byte seed remains available. Local medians for identical decoded data: 16 KiB 16.714 -> 0.434 ms (9 runs), 1 MiB 909.921 -> 8.101 ms (5 runs). Subprocess wall clock including pipe I/O; no universal speedup claim. Finite successful I/O streams preserve output and syntax status; read-ahead and I/O failure interleaving differ. Run `python tests/test_seed_fast.py --benchmark` for reproducible measurements; Python is an independent test harness only.

## Compact and SIMD revisions

Minimal 250 B, Fast 319 B, SIMD 628 B. Fast and SIMD use the same fixed 4096-byte buffer. Local file-I/O medians (five runs, random data, exact decoded bytes): dense 1 MiB Fast 15.610 ms, SIMD 6.105 ms, GNU basenc 8.497 ms; formatted 1 MiB Fast 20.261 ms, SIMD 25.393 ms. These are environment-specific measurements, not guaranteed speedups. Keep Fast for formatted input, SIMD optional for dense input, Minimal for initial trust. All older measurements refer to their named revisions.
