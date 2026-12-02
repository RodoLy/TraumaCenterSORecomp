#!/usr/bin/env python3
"""Pair the functions of two builds of the game by their code, and carry addresses from one to the other.

Empareja las funciones de dos compilaciones del juego por su código, y pasa direcciones de una a la otra.

The European disc (RKDP01) was not built from the same object files as the USA one (RKDEEB): its
main.dol is larger and moved around, so the mods' addresses cannot be shifted by a fixed amount. They
are found the way a person would find them, in five steps, each one using what the previous ones found:

1. Same code. A function whose code, with what moves between builds masked out (branch targets, address
   parts, load and store offsets), appears exactly once in each build is the same function.
2. Same calls. Two paired functions call their callees in the same order, so the n-th function one calls
   is the n-th function the other calls. When they make a different number of calls, the calls are lined
   up by the callees already paired.
3. Same pointer. A function handed around by its address (a task's main function, a thread's entry) is
   paired through the functions that hand it, the way step 4 pairs variables.
4. Same place. The linker keeps the functions of a source file in order, so a function that sits between
   two paired functions in one build sits between the same two in the other. Inside such a gap, the
   function whose code is most alike is taken, when it is clearly more alike than any other.
5. Variables. Two paired functions that reach the same kinds of variables in the same order (a word
   loaded, an address put together...) reach the same variables, so the n-th variable one reaches is
   the n-th the other reaches. Every pair votes; a variable is carried over only when the votes agree.

La versión europea (RKDP01) no se compiló de los mismos objetos que la de EE. UU. (RKDEEB): su main.dol es
más grande y está movido, así que las direcciones de los mods no se pueden correr una cantidad fija. Se
encuentran como lo haría una persona, en cinco pasos, cada uno con lo que encontraron los anteriores:
mismo código, mismas llamadas, la misma función pasada por su dirección, mismo lugar entre funciones ya
emparejadas y, para las variables, el orden
en que las alcanzan dos funciones emparejadas que las alcanzan de la misma forma (todas votan y tienen
que coincidir).

Usage / Uso:
    python3 tools/match_functions.py --target-dol orig/RKDP01/sys/main.dol \\
        --target-symbols config/RKDP01/symbols.txt 0x801215AC 0x803A7430 ...
    python3 tools/match_functions.py ... --names-out config/RKDP01/symbols.txt
"""

import argparse
import difflib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace
from pathlib import Path
from struct import unpack

sys.path.insert(0, str(Path(__file__).resolve().parent))

from function_finder import INSTRUCTION_SIZE  # noqa: E402
from port_addresses import Game, reaches_in_order  # noqa: E402
from ppc import Instruction  # noqa: E402
from project import MAIN_DOL_PATH, SYMBOLS_PATH  # noqa: E402
from symbols import Symbol  # noqa: E402,F401

# Step 4 takes a function only when its code is at least this much alike (difflib's ratio, 0 to 1)...
# El paso 4 toma una función solo si su código se parece al menos esto...
SIMILAR_ENOUGH = 0.75
# ...and clearly more alike than the next best candidate in the gap.
# ...y claramente más que el siguiente mejor candidato del hueco.
CLEAR_MARGIN = 0.10
# How alike two functions' sizes must be: closely for step 4, loosely for a callee lined up in step 2.
# Qué tan parecidos deben ser los tamaños: mucho en el paso 4, poco para una llamada del paso 2.
CLOSE_SIZE_RATIO = 2 / 3
LOOSE_SIZE_RATIO = 1 / 4
# A call next to a lined-up call, in stretches of different lengths, is taken at this likeness.
# Una llamada junto a otra ya alineada, en tramos de distinto largo, se toma con este parecido.
EDGE_SIMILARITY = 0.5
# A gap with more functions than this on either side is too uncertain to search in.
# Un hueco con más funciones que esto en cualquier lado es demasiado incierto para buscar en él.
LARGEST_GAP = 40


# A string is looked for by its text when it is at least this long (shorter ones repeat by chance).
# Una cadena se busca por su texto cuando mide al menos esto (las más cortas se repiten por casualidad).
SHORTEST_TEXT = 4
LONGEST_TEXT = 256


@dataclass
class Build:
    """One build of the game: its functions in address order, their code shapes and their calls."""

    game: Game
    functions: list[Symbol] = field(default_factory=list)
    shapes: dict[int, tuple[int, ...]] = field(default_factory=dict)
    calls: dict[int, list[int]] = field(default_factory=dict)

    @classmethod
    def load(cls, dol_path: Path, symbols_path: Path) -> "Build":
        build = cls(Game.load(dol_path, symbols_path))
        build.functions = sorted(
            (s for s in build.game.symbols if s.kind == "function" and s.size > 0), key=lambda s: s.address
        )
        helpers = {f.address for f in build.functions if is_register_helper(build.words(f))}
        for function in build.functions:
            build.shapes[function.address] = build.game.shape(function)
            build.calls[function.address] = [
                callee
                for callee in calls_in_order(build.game, function)
                if (called := build.function_at(callee)) is None or called.address not in helpers
            ]
        return build

    def function_at(self, address: int) -> Symbol | None:
        return self.game.symbols.containing(address)

    def words(self, function: Symbol) -> tuple[int, ...]:
        count = function.size // INSTRUCTION_SIZE
        return unpack(f">{count}I", self.game.dol.read(function.address, function.size))


# stw, lwz, stfd and lfd: the instructions of the compiler's register save and restore helpers.
SAVE_AND_RESTORE_OPCODES = {32, 36, 50, 54}
BLR = 0x4E800020
HELPERS_STACK_REGISTER = 11


def is_register_helper(words: tuple[int, ...]) -> bool:
    """Whether a function is one of the compiler's helpers that save or restore registers through r11
    (_savegpr_24 and the like). One build calls them where the other writes stmw and lmw, so their
    calls are left out when lining calls up."""
    for word in words:
        if word == BLR:
            continue
        if word >> 26 not in SAVE_AND_RESTORE_OPCODES or (word >> 16) & 0x1F != HELPERS_STACK_REGISTER:
            return False
    return bool(words)


def calls_in_order(game: Game, function: Symbol) -> list[int]:
    """The functions `function` calls with bl, in the order the calls are written."""
    count = function.size // INSTRUCTION_SIZE
    words = unpack(f">{count}I", game.dol.read(function.address, function.size))
    targets = []
    for index, word in enumerate(words):
        instruction = Instruction(function.address + index * INSTRUCTION_SIZE, word)
        target = instruction.branch_target() if instruction.is_call else None
        if target is not None:
            targets.append(target)
    return targets


def repetition(calls: list[int]) -> list[int]:
    """Each call written as the order its callee first appears in: [x, y, x] -> [0, 1, 0]."""
    first_seen: dict[int, int] = {}
    return [first_seen.setdefault(callee, len(first_seen)) for callee in calls]


class Matcher:
    """The pairs found so far between a reference build (`a`) and a target build (`b`)."""

    def __init__(self, a: Build, b: Build) -> None:
        self.a, self.b = a, b
        self.pairs: dict[int, int] = {}  # address in a -> address in b
        self.taken: dict[int, int] = {}  # address in b -> address in a
        self.how: dict[int, str] = {}  # address in a -> which step paired it
        self._data_votes: dict[int, Counter] | None = None

    def pair(self, address_a: int, address_b: int, how: str) -> bool:
        if address_a in self.pairs or address_b in self.taken:
            return False
        if address_a not in self.a.shapes or address_b not in self.b.shapes:
            return False
        self.pairs[address_a] = address_b
        self.taken[address_b] = address_a
        self.how[address_a] = how
        return True

    def same_code(self, address_a: int) -> bool:
        return self.a.shapes[address_a] == self.b.shapes[self.pairs[address_a]]

    # Step 1 / Paso 1
    def by_same_code(self) -> int:
        in_a: dict[tuple, list[int]] = defaultdict(list)
        in_b: dict[tuple, list[int]] = defaultdict(list)
        for function in self.a.functions:
            in_a[self.a.shapes[function.address]].append(function.address)
        for function in self.b.functions:
            in_b[self.b.shapes[function.address]].append(function.address)
        found = 0
        for shape, addresses in in_a.items():
            if len(addresses) == 1 and len(in_b.get(shape, ())) == 1:
                found += self.pair(addresses[0], in_b[shape][0], "same code")
        return found

    # Step 2 / Paso 2
    def by_same_calls(self) -> int:
        found = 0
        for address_a, address_b in list(self.pairs.items()):
            calls_a, calls_b = self.a.calls[address_a], self.b.calls[address_b]
            if len(calls_a) == len(calls_b) and repetition(calls_a) == repetition(calls_b):
                lined_up = zip(calls_a, calls_b, strict=True)
            else:
                lined_up = self._line_up_calls(calls_a, calls_b)
            for callee_a, callee_b in lined_up:
                # The European build is more optimized: a small function can shrink to a third of its
                # size (no stack frame, a tail call), so a callee lined up by its call is let through
                # with a looser check than step 4 uses.
                if self._sizes_alike(callee_a, callee_b, LOOSE_SIZE_RATIO):
                    found += self.pair(callee_a, callee_b, "same calls")
        return found

    def _line_up_calls(self, calls_a: list[int], calls_b: list[int]) -> list[tuple[int, int]]:
        """Calls lined up by the callees already paired; the ones between two lined-up calls are
        paired in order when there are as many on both sides."""
        keys_a = [self.pairs.get(callee, -callee) for callee in calls_a]
        keys_b = [callee if callee in self.taken else -callee - 1 for callee in calls_b]
        matcher = difflib.SequenceMatcher(None, keys_a, keys_b, autojunk=False)
        lined_up = []
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            # Taken only when the two stretches repeat their callees the same way: [x, y, x] lines up
            # with [p, q, p], not with [p, q, r].
            if tag != "replace":
                continue
            if repetition(calls_a[i1:i2]) == repetition(calls_b[j1:j2]):
                lined_up.extend(zip(calls_a[i1:i2], calls_b[j1:j2], strict=True))
                continue
            # Stretches of different lengths: the calls right next to a lined-up call on both sides
            # are taken when their code is alike, since that is where the two builds still agree.
            # Tramos de distinto largo: se toman las llamadas pegadas a una llamada ya alineada si su
            # código se parece, porque ahí las dos compilaciones todavía coinciden.
            for callee_a, callee_b in ((calls_a[i1], calls_b[j1]), (calls_a[i2 - 1], calls_b[j2 - 1])):
                if self._code_alike(callee_a, callee_b):
                    lined_up.append((callee_a, callee_b))
        return lined_up

    def _code_alike(self, address_a: int, address_b: int) -> bool:
        if address_a not in self.a.shapes or address_b not in self.b.shapes:
            return False
        if not self._sizes_alike(address_a, address_b):
            return False
        ratio = difflib.SequenceMatcher(
            None, self.a.shapes[address_a], self.b.shapes[address_b], autojunk=False
        ).ratio()
        return ratio >= EDGE_SIMILARITY

    def _sizes_alike(self, address_a: int, address_b: int, ratio: float = CLOSE_SIZE_RATIO) -> bool:
        size_a = len(self.a.shapes.get(address_a, ()))
        size_b = len(self.b.shapes.get(address_b, ()))
        return size_a > 0 and size_b > 0 and min(size_a, size_b) >= max(size_a, size_b) * ratio

    # Step 4 / Paso 4
    def by_same_place(self) -> int:
        found = 0
        anchors = sorted(self.pairs.items())
        index_a = {f.address: i for i, f in enumerate(self.a.functions)}
        index_b = {f.address: i for i, f in enumerate(self.b.functions)}
        for (start_a, start_b), (end_a, end_b) in zip(anchors, anchors[1:], strict=False):
            if not start_b < end_b:
                continue  # the two anchors are in another order there: not a gap
            gap_a = [f.address for f in self.a.functions[index_a[start_a] + 1 : index_a[end_a]]]
            gap_b = [f.address for f in self.b.functions[index_b[start_b] + 1 : index_b[end_b]]]
            gap_a = [address for address in gap_a if address not in self.pairs]
            gap_b = [address for address in gap_b if address not in self.taken]
            if not gap_a or not gap_b or len(gap_a) > LARGEST_GAP or len(gap_b) > LARGEST_GAP:
                continue
            for address_a in gap_a:
                best = self._most_alike(
                    address_a, [address for address in gap_b if address not in self.taken]
                )
                if best is not None:
                    found += self.pair(address_a, best, "same place")
        return found

    def _most_alike(self, address_a: int, candidates: list[int]) -> int | None:
        shape_a = self.a.shapes[address_a]
        scored = []
        for address_b in candidates:
            if not self._sizes_alike(address_a, address_b):
                continue
            ratio = difflib.SequenceMatcher(None, shape_a, self.b.shapes[address_b], autojunk=False).ratio()
            scored.append((ratio, address_b))
        scored.sort(reverse=True)
        if not scored or scored[0][0] < SIMILAR_ENOUGH:
            return None
        if len(scored) > 1 and scored[0][0] - scored[1][0] < CLEAR_MARGIN:
            return None
        return scored[0][1]

    # Step 3 / Paso 3: functions handed around by address (a task's main function, a thread's entry)
    def by_pointers(self) -> int:
        self._data_votes = None  # the votes change as functions are paired
        found = 0
        for address_a in list(self.data_votes()):
            function = self.a.function_at(address_a)
            if function is None or function.address != address_a or address_a in self.pairs:
                continue
            carried = self.data_address(address_a)
            target = self.b.function_at(carried[0]) if carried is not None else None
            if target is not None and target.address == carried[0]:
                found += self.pair(address_a, carried[0], "pointed to")
        self._data_votes = None
        return found

    def run(self) -> None:
        self.by_same_code()
        while True:
            found = 0
            while (more := self.by_same_calls()) > 0:
                found += more
            found += self.by_pointers()
            found += self.by_same_place()
            if found == 0:
                return

    # Carrying addresses over / Pasar direcciones
    def code_address(self, address: int) -> tuple[int, str] | None:
        """The target's address for an instruction or function of the reference build."""
        function = self.a.function_at(address)
        if function is None or function.address not in self.pairs:
            return None
        start_b = self.pairs[function.address]
        offset = (address - function.address) // INSTRUCTION_SIZE
        if self.same_code(function.address):
            return start_b + offset * INSTRUCTION_SIZE, self.how[function.address]
        if offset == 0:
            return start_b, self.how[function.address] + ", built differently"  # a function's entry
        after_call = self._after_call(function, address, start_b)
        if after_call is not None:
            return after_call, self.how[function.address] + ", after the same call"
        # Built differently: find the instruction in the stretch of code both builds share.
        target = self.b.function_at(start_b)
        matcher = difflib.SequenceMatcher(
            None, self.a.shapes[function.address], self.b.shapes[start_b], autojunk=False
        )
        for block in matcher.get_matching_blocks():
            if block.a <= offset < block.a + block.size:
                return target.address + (block.b + offset - block.a) * INSTRUCTION_SIZE, self.how[
                    function.address
                ] + ", code lined up"
        return None

    def _after_call(self, function: Symbol, address: int, start_b: int) -> int | None:
        """A return address: the instruction after the n-th call to some function is, in the target,
        the instruction after the n-th call to the paired function."""
        call = Instruction(address - INSTRUCTION_SIZE, self.a.game.dol.u32(address - INSTRUCTION_SIZE))
        callee = call.branch_target() if call.is_call else None
        if callee is None or callee not in self.pairs:
            return None
        nth = [a for a in self._call_sites(self.a, function) if a[1] == callee].index((call.address, callee))
        sites_b = [
            a for a in self._call_sites(self.b, self.b.function_at(start_b)) if a[1] == self.pairs[callee]
        ]
        if len(sites_b) != len([a for a in self._call_sites(self.a, function) if a[1] == callee]):
            return None
        return sites_b[nth][0] + INSTRUCTION_SIZE

    @staticmethod
    def _call_sites(build: Build, function: Symbol) -> list[tuple[int, int]]:
        sites = []
        for index, word in enumerate(build.words(function)):
            instruction = Instruction(function.address + index * INSTRUCTION_SIZE, word)
            target = instruction.branch_target() if instruction.is_call else None
            if target is not None:
                sites.append((instruction.address, target))
        return sites

    def data_votes(self) -> dict[int, Counter]:
        if self._data_votes is None:
            votes: dict[int, Counter] = defaultdict(Counter)
            for address_a, address_b in self.pairs.items():
                reached_a = reaches_in_order(self.a.game, self.a.function_at(address_a))
                reached_b = reaches_in_order(self.b.game, self.b.function_at(address_b))
                kinds_a = [how for _, how in reached_a]
                kinds_b = [how for _, how in reached_b]
                if kinds_a == kinds_b:
                    for (variable_a, _), (variable_b, _) in zip(reached_a, reached_b, strict=True):
                        votes[variable_a][variable_b] += 1
                    continue
                # Built differently: only the functions it hands around by address are lined up, as a
                # code address cannot be mistaken for a variable, and step 3 checks it is a function.
                matcher = difflib.SequenceMatcher(None, kinds_a, kinds_b, autojunk=False)
                for block in matcher.get_matching_blocks():
                    for k in range(block.size):
                        (variable_a, how), (variable_b, _) = reached_a[block.a + k], reached_b[block.b + k]
                        if how.endswith(" code"):
                            votes[variable_a][variable_b] += 1
            self._data_votes = votes
        return self._data_votes

    def data_address(self, address: int) -> tuple[int, str] | None:
        # Only answers with the same alignment as the variable count: a word stays a word.
        votes = Counter(
            {
                there: count
                for there, count in self.data_votes().get(address, {}).items()
                if there % 4 == address % 4
            }
        )
        if not votes:
            return None
        (variable_b, count), *others = votes.most_common()
        against = sum(other for _, other in others)
        if against and (count < 2 or count < 3 * against):
            return None  # the pairs disagree: left for a person
        if count == 1:
            # One function is weak evidence: the European build sometimes puts two addresses together
            # in the other order, which lines them up crossed. Kept, but marked for a person to check.
            # Una sola función es poca evidencia: la versión europea a veces arma dos direcciones en el
            # otro orden y quedan cruzadas. Se da, pero marcada para que una persona la revise.
            return variable_b, "only 1 function: check it by hand"
        agree = f"{count} functions agree"
        return variable_b, agree + (f", {against} not" if against else "")

    def same_text(self, address: int) -> tuple[int, str] | None:
        """A string (a task's name, a file name) found by its text, when the target holds it once."""
        dol_a, dol_b = self.a.game.dol, self.b.game.dol
        if not dol_a.is_mapped(address):
            return None
        text = dol_a.read_up_to(address, LONGEST_TEXT).split(b"\0")[0]
        if len(text) < SHORTEST_TEXT or not all(0x20 <= byte < 0x7F for byte in text):
            return None
        wanted = b"\0" + text + b"\0"
        hits = []
        start = dol_b.data.find(wanted)
        while start >= 0:
            if (there := dol_b.address_of(start + 1)) is not None:
                hits.append(there)
            start = dol_b.data.find(wanted, start + 1)
        return (hits[0], "same text") if len(hits) == 1 else None

    def carry(self, address: int) -> tuple[int, str] | None:
        if self.a.game.dol.is_code(address):
            return self.code_address(address)
        return self.data_address(address) or self.same_text(address)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--reference-dol", type=Path, default=MAIN_DOL_PATH)
    parser.add_argument("--reference-symbols", type=Path, default=SYMBOLS_PATH)
    parser.add_argument("--target-dol", type=Path, required=True)
    parser.add_argument("--target-symbols", type=Path, required=True)
    parser.add_argument(
        "--names-out", type=Path, help="write the target's symbols with the reference's names"
    )
    parser.add_argument("addresses", nargs="*", help="reference addresses to carry over (0x801215AC ...)")
    args = parser.parse_args()

    matcher = Matcher(
        Build.load(args.reference_dol, args.reference_symbols),
        Build.load(args.target_dol, args.target_symbols),
    )
    matcher.run()
    steps = Counter(matcher.how.values())
    print(
        f"paired {len(matcher.pairs)} of {len(matcher.a.functions)} functions: "
        + ", ".join(f"{count} by {how}" for how, count in steps.most_common()),
        file=sys.stderr,
    )

    for text in args.addresses:
        address = int(text, 16)
        carried = matcher.carry(address)
        if carried is None:
            print(f"0x{address:08X}  ?")
        else:
            print(f"0x{address:08X}  0x{carried[0]:08X}  {carried[1]}")

    if args.names_out is not None:
        names = {
            matcher.pairs[s.address]: s.name
            for s in matcher.a.functions
            if s.address in matcher.pairs and not s.has_generated_name
        }
        symbols = matcher.b.game.symbols
        lines = []
        for symbol in sorted(symbols, key=lambda s: s.address):
            if symbol.kind == "function" and symbol.has_generated_name and symbol.address in names:
                symbol = replace(symbol, name=names[symbol.address])
            lines.append(symbol.to_line())
        args.names_out.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"named {len(names)} functions in {args.names_out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
