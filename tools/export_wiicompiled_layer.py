#!/usr/bin/env python3
"""Write the files that let WiiCompiled's native code run this game: where each piece goes here.

Escribe los archivos que dejan correr este juego al código nativo de WiiCompiled: dónde va cada pieza aquí.

Why this exists / Para qué sirve
--------------------------------
WiiCompiled names every guest address by Mario Kart Wii's PAL address: where it registers a native
function (PPC_NATIVE_OVERRIDE, REGISTER_NATIVE_FUNCTION) and where its native code reads a variable or
calls a function (MKW_GADDR). It translates those addresses into the running region through
GuestRegion::Map (runtime/include/guest_abi/guest_region.h). patches/wiicompiled/ adds this game as one
more destination of that map, with an explicit table instead of a shift per stretch; this tool writes
that table and the list of natives the translator needs.

WiiCompiled nombra cada dirección por la de Mario Kart Wii PAL y la traduce a la región que corre con
GuestRegion::Map. El parche de patches/wiicompiled/ agrega este juego como un destino más de ese mapa,
con una tabla explícita; esta herramienta escribe esa tabla y la lista de funciones nativas que necesita
el traductor.

What it writes / Qué escribe
----------------------------
The same files for each of the game's two builds: the USA disc (RKDEEB) as `foreign_game_*`, the
first foreign game of the patched runtime, and the European disc (RKDP01) as `second_foreign_game_*`,
the second (patches/wiicompiled/second-foreign-game.patch). One runtime holds both tables, and the
translator picks the one a build uses.
Los mismos archivos para cada una de las dos versiones del juego: la de EE. UU. como `foreign_game_*`
y la europea como `second_foreign_game_*`. Un solo runtime lleva las dos tablas.

- `guest_abi/foreign_game_addresses.inc`: one `MKW_FOREIGN_ADDRESS(pal, here)` per address, sorted.
  The natives come from tools/wiicompiled_coverage.py, matched by name with symbols.txt; the variables
  and the functions native code calls come from wiicompiled/RKDEEB-*-addresses.txt.
- `guest_abi/foreign_game_ios.inc`: the IOS the game boots under.
- `guest_abi/foreign_game_facts.inc`: what WiiCompiled needs to know of the game itself (its ID, its
  region, where the arena of MEM1 starts), one row of GuestRegion::kFacts.
- `native/natives.cpp`: every native registration that has a counterpart here, copied from WiiCompiled
  with this game's address. The translator reads it (`native_registration_root` in
  wiicompiled/RKDEEB.yml) to know which functions not to translate. It is not compiled: the runtime
  registers the same functions through the table.
- For the European disc, the same with `second_foreign_game_*`, config/RKDP01/symbols.txt,
  wiicompiled/RKDP01-*-addresses.txt and `native-europe/natives.cpp`.

A native whose function this game does not have (Mario Kart Wii's own code, and SDK functions this game
never links) has no row: the patched runtime leaves it unregistered.

Usage / Uso:
    python3 tools/export_wiicompiled_layer.py --wiicompiled /path/to/wiicompiled --out build/wiicompiled
"""

import argparse
import os
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from project import REPOSITORY_ROOT  # noqa: E402
from sdk_libraries import library_of  # noqa: E402
from symbols import SymbolTable  # noqa: E402
from wiicompiled_coverage import Replacement, read_replacements, spelling  # noqa: E402

ADDRESS_TABLES = REPOSITORY_ROOT / "wiicompiled"
COLUMNS = re.compile(r"\s{2,}")
NOTHING = "-"
# The first address of a registration: `PPC_NATIVE_OVERRIDE(801AA9B8,` or
# `REGISTER_NATIVE_FUNCTION(0x801A735C,`.
FIRST_ADDRESS = re.compile(r"(?P<before>\(\s*(?:0x)?)(?P<address>[0-9A-Fa-f]{8})")


@dataclass(frozen=True)
class Placement:
    pal: int  # Mario Kart Wii's address
    here: int  # this game's
    what: str


@dataclass(frozen=True)
class NativePlacement:
    replacement: Replacement
    here: int
    name: str  # the name this game's symbols.txt gives the function


def read_address_tables(game_id: str = "RKDEEB", directory: Path = ADDRESS_TABLES) -> list[Placement]:
    """The rows of wiicompiled/<game_id>-*-addresses.txt that have an address in that build."""
    placements = []
    for path in sorted(directory.glob(f"{game_id}-*-addresses.txt")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            pal, here, what, _evidence = COLUMNS.split(line.strip())
            if here != NOTHING:
                placements.append(Placement(int(pal, 16), int(here, 16), what))
    return placements


# How sure a match is: the map's own name, then the C++ function's name, then the same letters spelled
# with other underscores (`IOS_Open` and `IOSOpen`). A lower number wins.
BY_MAP_NAME, BY_FUNCTION_NAME, BY_SPELLING = 0, 1, 2


def same_letters(name: str) -> str:
    """`IOS_Open` and `IOSOpen` give the same; `__VIInit` and `VIInit` do not, because the underscores in
    front tell an SDK function from its internal twin."""
    underscores_in_front = len(name) - len(name.lstrip("_"))
    return "_" * underscores_in_front + spelling(name)


# Static functions of the SDK that WiiCompiled has as natives. Their names say no library, so they are not
# matched like the rest (a game function could share the name); each one here has its name in
# symbols.txt from the signature database (SelectThread holds the idle loop, docs/FUNCTION_MAP.md).
# Funciones estáticas del SDK que WiiCompiled tiene como nativas; su nombre viene de la base de firmas.
SDK_STATIC_NATIVES = {"SelectThread"}


# SDK functions this game keeps translated although WiiCompiled has a native for them: the native does
# only what Mario Kart Wii needs, and this game needs what the original does.
# Funciones del SDK que este juego deja traducidas aunque WiiCompiled tenga nativa: la nativa hace solo lo
# que necesita Mario Kart Wii, y este juego necesita lo que hace la original.
KEPT_TRANSLATED = {
    # Mario Kart Wii's NAND calls are all natives that find the save folder themselves; its NANDInit only
    # fills the home directory. In Animal Parade the NAND calls were the game's own and resolved their
    # paths against the current directory, which only the original NANDInit sets, so it stayed
    # translated; this game is kept the same way until its saving is tested. It still runs on natives:
    # ISFS_OpenLib, ESP_GetTitleId and ESP_GetDataDir.
    # Como en Animal Parade, NANDInit queda traducida hasta probar cómo guarda este juego.
    "NANDInit",
}


def is_sdk_name(name: str) -> bool:
    return bool(library_of(name)) or name in SDK_STATIC_NATIVES


def match_here(replacement: Replacement, by_name: dict, by_spelling: dict) -> tuple[int, dict[int, str]]:
    """The functions of this game a native could be, and how sure that is. The map's name comes first,
    because the C++ name can drop leading underscores (`AIClockInit_801A1138` is __AIClockInit), so
    comparing spellings alone would take VIInit for __VIInit."""
    tries = []
    if replacement.name_in_map:
        tries.append((BY_MAP_NAME, replacement.name_in_map, by_name))
    tries.append((BY_FUNCTION_NAME, replacement.name_from_function, by_name))
    for name in replacement.names:
        tries.append((BY_SPELLING, same_letters(name), by_spelling))
    for sureness, key, index in tries:
        if not is_sdk_name(key) and index is by_name:
            continue
        found = {symbol.address: symbol.name for symbol in index.get(key, [])}
        if found:
            return sureness, found
    return BY_SPELLING, {}


def place_natives(
    replacements: list[Replacement], symbols: SymbolTable
) -> tuple[list[NativePlacement], list[Replacement], list[tuple[int, list[Replacement]]]]:
    """Each native with the function of the same name in this game.

    Returns the placed natives, those with no counterpart here, and the addresses here that two
    natives would both take just as surely (neither is placed: which one is right needs reading)."""
    by_name: dict[str, list] = defaultdict(list)
    by_spelling: dict[str, list] = defaultdict(list)
    for symbol in symbols:
        if symbol.kind == "function" and not symbol.has_generated_name and is_sdk_name(symbol.name):
            by_name[symbol.name].append(symbol)
            by_spelling[same_letters(symbol.name)].append(symbol)

    candidates: dict[int, list[tuple[int, Replacement, str]]] = defaultdict(list)
    missing = []
    for replacement in replacements:
        sureness, found = match_here(replacement, by_name, by_spelling)
        if len(found) != 1:
            missing.append(replacement)
            continue
        ((here, name),) = found.items()
        if name in KEPT_TRANSLATED:
            continue
        candidates[here].append((sureness, replacement, name))

    placed, clashes = [], []
    for here, natives in sorted(candidates.items()):
        surest = min(sureness for sureness, _, _ in natives)
        best = [(replacement, name) for sureness, replacement, name in natives if sureness == surest]
        if len({replacement.function for replacement, _ in best}) > 1:
            clashes.append((here, [replacement for replacement, _ in best]))
            continue
        replacement, name = best[0]
        placed.append(NativePlacement(replacement, here, name))
    return placed, missing, clashes


def statement_at(replacement: Replacement, here: int) -> str:
    """The registration, as WiiCompiled writes it, with this game's address instead of Mario Kart Wii's."""

    def swap(match: re.Match) -> str:
        return f"{match['before']}{here:08X}"

    return FIRST_ADDRESS.sub(swap, replacement.statement, count=1)


def address_lines(natives: list[NativePlacement], placements: list[Placement]) -> list[str]:
    rows: dict[int, tuple[int, str]] = {}
    for native in natives:
        rows[native.replacement.address] = (native.here, native.name)
    for placement in placements:
        earlier = rows.get(placement.pal)
        if earlier is not None and earlier[0] != placement.here:
            raise ValueError(
                f"0x{placement.pal:08X} is 0x{earlier[0]:08X} as a native ({earlier[1]}) "
                f"but 0x{placement.here:08X} in the address tables"
            )
        rows.setdefault(placement.pal, (placement.here, placement.what))
    return [
        f"MKW_FOREIGN_ADDRESS({pal:08X}, {here:08X})  // {what}" for pal, (here, what) in sorted(rows.items())
    ]


@dataclass(frozen=True)
class Build:
    """One build of the game and where its files go."""

    game_id: str
    title: str
    symbols: Path
    prefix: str  # foreign_game or second_foreign_game: the column of the patched runtime it fills
    natives: str  # the folder of its natives.cpp
    facts: str  # its row of GuestRegion::kFacts
    arena_lo: int
    ios_number: int
    ios_release: int

    @property
    def ios_version(self) -> int:
        return (self.ios_number << 16) | self.ios_release


# The USA disc. The arena of MEM1 starts at __ArenaLo, the address OSInit builds when the boot info has
# none (0x803BBB40, right before its call to OSSetArenaLo at 0x80135910); Mario Kart Wii's 0x80399180
# is the same thing there. The setting.txt defaults are those of a console of the United States. Its
# disc's TMD names IOS9 (system title 00000001-00000009), read with tools/rvz.py's tables; IOS9's last
# release is 1034 (0x40A). Unlike Animal Parade's, this game's older OSInit does not stop when the IOS in
# low memory (0x80003140) is another one: it only reports it (ReportOSInfo, __OSGetIOSRev).
# El disco de EE. UU.: la arena empieza donde la arma OSInit; el TMD del disco dice IOS9.
USA = Build(
    game_id="RKDEEB",
    title="Trauma Center: Second Opinion (RKDEEB)",
    symbols=REPOSITORY_ROOT / "config" / "RKDEEB" / "symbols.txt",
    prefix="foreign_game",
    natives="native",
    facts=(
        "    {\"RKDEEB\", 'E', 0x524B4445u /* RKDE */, 0u /* NTSC */, 0x803BBB40u, "
        '"USA", "RVL-001(USA)", "LU", "NTSC", "US"},'
    ),
    arena_lo=0x803BBB40,
    ios_number=9,
    ios_release=1034,
)

# The European disc. Its OSInit builds __ArenaLo at 0x80474E60 (right before its call to OSSetArenaLo
# at 0x80177454), where __init_registers also starts the stack. Its TV format is PAL, as on a European
# console; the runtime's SCGetEuRgb60Mode answers 60 Hz, so the game still runs at 60 frames a second.
# The setting.txt defaults are Mario Kart Wii PAL's. Its disc's TMD names IOS21 (00000001-00000015),
# whose last release on the Wii is 1039 (0x40F).
# El disco europeo: su arena empieza en 0x80474E60; formato PAL con 60 Hz; el TMD dice IOS21.
EUROPE = Build(
    game_id="RKDP01",
    title="Trauma Center: Second Opinion (RKDP01, Europe)",
    symbols=REPOSITORY_ROOT / "config" / "RKDP01" / "symbols.txt",
    prefix="second_foreign_game",
    natives="native-europe",
    facts=(
        "    {\"RKDP01\", 'P', 0x524B4450u /* RKDP */, 1u /* PAL */, 0x80474E60u, "
        '"EUR", "RVL-001(EUR)", "LEH", "PAL", "EU"},'
    ),
    arena_lo=0x80474E60,
    ios_number=21,
    ios_release=1039,
)

BUILDS = (USA, EUROPE)

# The USA build's values, by the names the tests use.
FACTS = USA.facts
ARENA_LO = USA.arena_lo
IOS_NUMBER = USA.ios_number
IOS_RELEASE = USA.ios_release
IOS_VERSION = USA.ios_version

WRITTEN_BY = """\
// Written by tools/export_wiicompiled_layer.py from TraumaCenterSORecomp; do not edit by hand.
// Escrito por tools/export_wiicompiled_layer.py; no editar a mano.
//
"""


def ios_header(build: Build) -> str:
    return WRITTEN_BY + (
        f"// GuestRegion's IOS for {build.title}:\n"
        "// the IOS it boots under, its number in the high half and its release in the low half.\n"
    )


def facts_header(build: Build) -> str:
    return WRITTEN_BY + (
        f"// GuestRegion::Facts for {build.title}: game ID, letter, game code, TV\n"
        "// format, start of the MEM1 arena, and the setting.txt defaults for a new NAND.\n"
    )


def addresses_header(build: Build) -> str:
    return WRITTEN_BY + f"// Mario Kart Wii's PAL address -> {build.title}. Sorted by the first column.\n"


def natives_header(build: Build) -> str:
    return WRITTEN_BY + (
        f"// WiiCompiled's native registrations that have a counterpart in {build.title},\n"
        "// at that build's addresses. Only the translator reads this file, to know which functions are\n"
        "// native; it is never compiled: the runtime registers the same functions through\n"
        f"// {build.prefix}_addresses.inc.\n"
        "// Solo lo lee el traductor; nunca se compila.\n"
    )


# A native for this game's own code: FOREIGN_GAME_NATIVE(RKDEEB, 8010FF04, Name, ret, (args), (call))
# in WiiCompiled's runtime (see runtime/include/hle_stubs.h). Its address is already that build's.
def game_native(game_id: str) -> re.Pattern:
    return re.compile(
        rf"FOREIGN_GAME_NATIVE\(\s*{game_id}\s*,\s*(?P<address>[0-9A-Fa-f]{{8}})\s*,\s*(?P<rest>[^;]*?)\)\s*;"
    )


# A wrapper around this game's own function: FOREIGN_GAME_WRAPPER(RKDEEB, 801DA5BC, Name). The
# translator keeps the function (the wrapper calls it), so natives.cpp lists it as a wrapper.
def game_wrapper(game_id: str) -> re.Pattern:
    return re.compile(
        rf"FOREIGN_GAME_WRAPPER\(\s*{game_id}\s*,\s*(?P<address>[0-9A-Fa-f]{{8}})\s*,\s*(?P<name>\w+)\s*\)\s*;"
    )


def game_native_blocks(wiicompiled: Path, game_id: str = "RKDEEB") -> list[str]:
    """natives.cpp lines for the runtime's natives of one build's own code."""
    blocks = []
    native, wrapper = game_native(game_id), game_wrapper(game_id)
    for source in sorted((wiicompiled / "runtime" / "src").rglob("*.cpp")):
        text = source.read_text(encoding="utf-8", errors="replace")
        for match in native.finditer(text):
            where = source.relative_to(wiicompiled).as_posix()
            blocks.append(
                f"// This game's own code at 0x{match['address'].upper()} ({where})\n"
                f"PPC_NATIVE_OVERRIDE({match['address'].upper()}, {match['rest']});"
            )
        for match in wrapper.finditer(text):
            where = source.relative_to(wiicompiled).as_posix()
            address, name = match["address"].upper(), match["name"]
            blocks.append(
                f"// A wrapper around this game's own code at 0x{address} ({where})\n"
                f'REGISTER_NATIVE_WRAPPER_AS(0x{address}, {name}, "{name}");'
            )
    return blocks


def write_build(build: Build, replacements: list[Replacement], wiicompiled: Path, out: Path) -> None:
    """One build's table, facts, IOS and natives.cpp, and a summary of what was placed."""
    natives, missing, clashes = place_natives(replacements, SymbolTable.read(build.symbols))
    placements = read_address_tables(build.game_id)

    guest_abi = out / "guest_abi"
    guest_abi.mkdir(parents=True, exist_ok=True)
    addresses = guest_abi / f"{build.prefix}_addresses.inc"
    lines = address_lines(natives, placements)
    addresses.write_text(addresses_header(build) + "\n" + "\n".join(lines) + "\n", encoding="utf-8")
    (guest_abi / f"{build.prefix}_facts.inc").write_text(
        facts_header(build) + "\n" + build.facts + "\n", encoding="utf-8"
    )
    (guest_abi / f"{build.prefix}_ios.inc").write_text(
        ios_header(build) + f"\n0x{build.ios_version:08X}u  // IOS{build.ios_number} v{build.ios_release}\n",
        encoding="utf-8",
    )

    registrations = out / build.natives / "natives.cpp"
    registrations.parent.mkdir(parents=True, exist_ok=True)
    blocks = [
        f"// {native.name}: Mario Kart Wii 0x{native.replacement.address:08X} "
        f"({native.replacement.source.as_posix()})\n{statement_at(native.replacement, native.here)}"
        for native in natives
    ]
    blocks += game_native_blocks(wiicompiled, build.game_id)
    registrations.write_text(natives_header(build) + "\n" + "\n\n".join(blocks) + "\n", encoding="utf-8")

    print(f"{build.title}:")
    print(f"  {len(natives)} natives placed")
    sdk_missing = [replacement for replacement in missing if any(library_of(n) for n in replacement.names)]
    print(f"  {len(sdk_missing)} SDK functions this build does not have (or has not named yet)")
    print(f"  {len(missing) - len(sdk_missing)} of Mario Kart Wii's own code")
    for here, rivals in clashes:
        functions = ", ".join(replacement.function for replacement in rivals)
        print(f"  0x{here:08X} left out, two natives would take it: {functions}")
    print(f"  {len(lines)} addresses in {addresses}")
    print(f"  {len(blocks)} registrations in {registrations}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--wiicompiled",
        type=Path,
        default=os.environ.get("TC_SO_WIICOMPILED"),
        help="a clone of github.com/patchzyy/wiicompiled (default: TC_SO_WIICOMPILED)",
    )
    parser.add_argument(
        "--out", type=Path, required=True, help="where to write guest_abi/, native/ and native-europe/"
    )
    arguments = parser.parse_args()
    if arguments.wiicompiled is None or not Path(arguments.wiicompiled).is_dir():
        parser.error("give a WiiCompiled clone with --wiicompiled or set TC_SO_WIICOMPILED")

    replacements = read_replacements(Path(arguments.wiicompiled))
    print(f"{len(replacements)} native registrations in WiiCompiled")
    print(f"  {len(KEPT_TRANSLATED)} kept translated on purpose: {', '.join(sorted(KEPT_TRANSLATED))}")
    for build in BUILDS:
        write_build(build, replacements, Path(arguments.wiicompiled), arguments.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
