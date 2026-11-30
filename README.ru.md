<div align="center">

# NIRON · SDO

**Spacetime Dataflow Ownership**

Конечная память, причинное владение и нативная генерация машинного кода.

[![CI](https://github.com/luwn-dev/Niron-SDO/actions/workflows/genesis.yml/badge.svg)](https://github.com/luwn-dev/Niron-SDO/actions/workflows/genesis.yml) · [Скачать](https://github.com/luwn-dev/Niron-SDO/releases) · [English](README.md)

</div>

Niron SDO — исследовательская архитектура языка (1D–8D → 0D) и экспериментальный нативный инструментарий. Полноценный компилятор исходного языка пока не реализован.

## Принципы

- Статически ограниченная конечная память, без кучи, GC и сырых указателей в безопасном IR.
- Индексы конкретных доменов, битовые типы и владение физическими байтами.
- Частичный причинный порядок без обязательных глобальных тиков.
- Стирание проверенных типов, прав и доказательств с сохранением наблюдаемого runtime-состояния.
- Проверяемое прямое машинное кодирование без обязательного внешнего компилятора.

[Архитектура и модель измерений](ARCHITECTURE.md).

## Доступный инструментарий

| Компонент | Назначение |
|---|---|
| [Core V4](core/verify_split/README.md) | Структурированное владение, split/merge, соединение ветвей |
| [Core V5](core/checked_alias/README.md) / [V6](core/causal_layout/README.md) | Причинное переиспользование и ограниченное размещение scratch |
| [T0](core/packed/README.md), [T1](core/indexed_read/README.md), [T2](core/indexed_write/README.md) | Упаковка и проверяемые обращения по индексам |
| [R0](crystal/fold/README.md) / [D1](crystal/direct_reg/README.md) | Свёртка констант и замкнутый u64 IR в x64/AArch64 |
| [Crystal B0/E0](crystal/binder/README.md) | Нативные модули D1 и ELF binder |
| [ELF stream](crystal/stream_elf/README.md), [layout](crystal/layout/README.md), [flat](crystal/formats/README.md), [static](crystal/static/README.md) | Размещение и форматы исполняемых файлов |

Хост инструментов — Linux x86-64. D1/Crystal ELF генерирует проверенные нативным запуском программы Linux x64 и ARM64. Flat/static PE поддерживает Windows x64; B0/E0 пока не поддерживает PE. Windows ARM64 и остальные нативные хосты предстоят.

## Быстрый старт

Сборка бинарного IR из исходного дерева на Linux x64:

```sh
python3 -c "from pathlib import Path; Path('g0').write_bytes(bytes.fromhex(Path('genesis/seed/x86_64-linux.hex').read_text()))"
chmod +x g0
./g0 < examples/direct42-x64.ir.hex > expression.ir
printf '\000\000\000\001\000\000\000\000' > budget.bin
# RO: 1 байт, RW: 0, BSS: 1 байт; один нулевой байт RO
printf '\001\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\001\000\000\000\000\000\000\000\000' > sections.bin
sh crystal/binder/compile.sh ir x ./g0 expression.ir budget.bin sections.bin app
./app
echo $?
```

Программа возвращает 42. Сценарий вызывает нативные D1, E0, Genesis P2/P1/L1/L0, B0 и потоковый ELF writer. Публикация только после успеха всех стадий. Доверенные зависимости — shell и системные файловые утилиты; Python используется для начальной записи байтов и независимых тестов.

## Ограничения и документация

Бинарный IR пока реализует ограниченные подмножества. Нет универсальной привязки сертификата Core ко всем машинным операциям, общего frontend, объединённого 1D–8D → 0D, межсекционного линковщика, PE binder и самохостинга. Примеры .nir показывают проектируемый синтаксис.

[Технический указатель](docs/README.md) · [Архитектура](ARCHITECTURE.md) · [Рабочие цепочки](docs/TOOLCHAIN_PROFILES.md) · [Изменения](CHANGELOG.md) · [План](https://github.com/luwn-dev/.github/blob/main/ROADMAP.md).

[Genesis](https://github.com/luwn-dev/Niron-Genesis) — самостоятельные bootstrap-инструменты, [Bootstrap](https://github.com/luwn-dev/Niron-Bootstrap) — воспроизводимая офлайн-сборка. Закреплённая копия genesis/ исключает обязательную сеть.

## Лицензия

[Apache License 2.0](LICENSE). Закреплённый код Genesis распространяется под той же лицензией ([копия](genesis/LICENSE)); добавление лицензии не меняет машинные исходники.
