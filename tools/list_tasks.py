#!/usr/bin/env python3
"""List the game's tasks: every call to the function that registers a task, with its name, priority
and main function.

Lista las tareas del juego: cada llamada a la función que registra una tarea, con su nombre, su
prioridad y su función principal.

The game runs almost everything as tasks (docs/GAME_STRUCTURE.md). A task is registered with its
name in r3, its priority in r4 and its main function in r7, so this reads the few instructions
before each call to the registration function and works those registers out. A value it cannot work
out (a name or function passed in from elsewhere) shows as "?".

El juego hace casi todo con tareas (docs/GAME_STRUCTURE.md). Una tarea se registra con su nombre en
r3, su prioridad en r4 y su función principal en r7, así que esto lee las pocas instrucciones antes de
cada llamada a la función que las registra y calcula esos registros. Lo que no se puede calcular (un
nombre o una función que llega de otro lado) sale como "?".

Usage / Uso:
    python3 tools/list_tasks.py orig/RKDEEB/sys/main.dol
    python3 tools/list_tasks.py orig/RKDP01/sys/main.dol --symbols config/RKDP01/symbols.txt
"""

import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from dol import Dol  # noqa: E402
from symbols import SymbolTable  # noqa: E402

REPOSITORY = Path(__file__).resolve().parent.parent
# The function that registers a task, on each disc (told apart by the size of main.dol's code).
# La función que registra una tarea, en cada disco (se distinguen por el tamaño del código de main.dol).
REGISTER = {"RKDEEB": 0x8000D6E4, "RKDP01": 0x80108184}
# How many instructions before a call are read to work out its registers.
LOOK_BACK = 40


def branch_target(word: int, address: int) -> int | None:
    """Where a `bl` at address goes, or None if the word is not a `bl`."""
    if word >> 26 != 18 or word & 3 != 1:
        return None
    offset = word & 0x03FFFFFC
    if offset & 0x02000000:
        offset -= 0x04000000
    return (address + offset) & 0xFFFFFFFF


def registers_before(words: list[int], end: int) -> dict[int, int | None]:
    """The values lis, addi, li and ori leave in the registers over the instructions before `end`."""
    regs: dict[int, int | None] = {}
    for word in words[max(0, end - LOOK_BACK) : end]:
        op, rd, ra, imm = word >> 26, (word >> 21) & 31, (word >> 16) & 31, word & 0xFFFF
        signed = imm - 0x10000 if imm & 0x8000 else imm
        if op == 15:  # lis / addis
            regs[rd] = (imm << 16) & 0xFFFFFFFF if ra == 0 else None
        elif op == 14:  # li / addi
            if ra == 0:
                regs[rd] = signed & 0xFFFFFFFF
            else:
                base = regs.get(ra)
                regs[rd] = (base + signed) & 0xFFFFFFFF if base is not None else None
        elif op == 24:  # ori: rs is the source, ra the destination
            source = regs.get(rd)
            regs[ra] = source | imm if source is not None else None
    return regs


def list_tasks(dol: Dol, register: int) -> list[tuple[int, str | None, int | None, int | None]]:
    """(call address, name, priority, main function) for every registration."""
    found = []
    for section in dol.sections:
        if not section.is_text:
            continue
        data = dol.read(section.address, section.size)
        words = list(struct.unpack(f">{len(data) // 4}I", data))
        for i, word in enumerate(words):
            address = section.address + i * 4
            if branch_target(word, address) != register:
                continue
            regs = registers_before(words, i)
            name_at = regs.get(3)
            name = dol.c_string(name_at) if name_at and dol.is_mapped(name_at) else None
            found.append((address, name, regs.get(4), regs.get(7)))
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("dol", type=Path, help="main.dol")
    parser.add_argument("--symbols", type=Path, help="symbols.txt, to show each main function's name")
    parser.add_argument("--register", type=lambda text: int(text, 16), help="the registration function")
    args = parser.parse_args()

    dol = Dol(args.dol)
    if args.register is not None:
        game, tasks = None, list_tasks(dol, args.register)
    else:
        # The disc is the one whose registration function this main.dol calls most.
        # El disco es aquel cuya función de registro llama más este main.dol.
        found = {game: list_tasks(dol, address) for game, address in REGISTER.items()}
        game = max(found, key=lambda key: len(found[key]))
        tasks = found[game]
    symbols_path = args.symbols or (REPOSITORY / "config" / game / "symbols.txt" if game else None)
    names = {}
    if symbols_path is not None and symbols_path.is_file():
        names = {symbol.address: symbol.name for symbol in SymbolTable.read(symbols_path)}

    print(f"{'call':8}  {'priority':8}  {'main':8}  {'task':24}  function")
    for address, name, priority, main_function in tasks:
        print(
            f"{address:08X}  {'?' if priority is None else f'0x{priority:X}':8}  "
            f"{'?' if main_function is None else f'{main_function:08X}':8}  {name or '?':24}  "
            f"{names.get(main_function, '') if main_function is not None else ''}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
