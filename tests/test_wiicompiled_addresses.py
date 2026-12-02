"""The tables wiicompiled/RK*-*-addresses.txt, checked against each disc's main.dol and WiiCompiled's sources.

Las tablas de direcciones para el código nativo de WiiCompiled, comprobadas contra el main.dol real y el
código de WiiCompiled.

- Every function row: symbols.txt gives this game's address the function's name.
- Every variable row: the function named as evidence loads, stores or builds the address; or, for
  "held at 0x...", main.dol holds the address in that word.
- An "entry point" row: main.dol's header starts the game there.
- With a WiiCompiled clone (TC_SO_WIICOMPILED), each table holds exactly the addresses that the
  WiiCompiled sources on its `# covers:` line name with MKW_GADDR(), no more and no fewer.
- A row still marked "?" (tools/port_addresses.py could not carry it over from Animal Parade) is only
  counted: it is work left to do, not a claim to check.

Una fila marcada con "?" (que tools/port_addresses.py no pudo pasar desde Animal Parade) solo se cuenta:
es trabajo pendiente, no una afirmación que comprobar.
"""

import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from code_facts import read_code_facts  # noqa: E402
from dol import Dol  # noqa: E402
from function_finder import find_small_data_bases  # noqa: E402
from project import SYMBOLS_PATH  # noqa: E402
from symbols import SymbolTable  # noqa: E402

REPOSITORY = Path(__file__).resolve().parent.parent
# The USA disc's tables (RKDEEB) and the European disc's (RKDP01), each checked against its own main.dol.
# Las tablas del disco de EE. UU. y las del europeo, cada una contra su propio main.dol.
TABLES = sorted((REPOSITORY / "wiicompiled").glob("RK*-*-addresses.txt"))
COLUMNS = re.compile(r"\s{2,}")
COVERS = "# covers:"
FUNCTION_EVIDENCE = "name"
HELD_AT = "held at "
ENTRY_POINT = "entry point"
NOTHING = "-"
NOT_FOUND_YET = "?"
# MKW_GUEST_FUNC and MKW_GUEST_NEXT call a translated function at its PAL address, so they need it too.
GUEST_ADDRESS = re.compile(
    r"MKW_(?:GADDR(?:_CT|_LAZY|_IF_PRESENT|_IS)?|GUEST_FUNC|GUEST_NEXT)\((?P<address>[0-9A-Fa-f]{8})[,)]"
)

WIICOMPILED = os.environ.get("TC_SO_WIICOMPILED")
# Each game's main.dol: TC_SO_DOL for the USA disc, TC_SO_EUROPE_DOL for the European one.
# El main.dol de cada juego: TC_SO_DOL para el de EE. UU., TC_SO_EUROPE_DOL para el europeo.
GAMES = {
    "RKDEEB": (os.environ.get("TC_SO_DOL"), SYMBOLS_PATH),
    "RKDP01": (os.environ.get("TC_SO_EUROPE_DOL"), REPOSITORY / "config" / "RKDP01" / "symbols.txt"),
}
needs_wiicompiled = pytest.mark.skipif(
    not WIICOMPILED or not (Path(WIICOMPILED) / "runtime/src/hle").is_dir(),
    reason="set TC_SO_WIICOMPILED to a clone of WiiCompiled",
)


@dataclass(frozen=True)
class Row:
    table: str
    reference_address: int
    address: int | None
    what: str
    evidence: str


@dataclass(frozen=True)
class Table:
    name: str
    covers: list[str]
    rows: list[Row]
    not_found_yet: list[int]  # the reference addresses of the rows still marked "?"


def read_table(path: Path) -> Table:
    covers, rows, not_found_yet = [], [], []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith(COVERS):
            covers += line[len(COVERS) :].split()
        if not line.strip() or line.startswith("#"):
            continue
        reference, address, what, evidence = COLUMNS.split(line.strip())
        if address == NOT_FOUND_YET:
            not_found_yet.append(int(reference, 16))
            continue
        address_or_none = None if address == NOTHING else int(address, 16)
        rows.append(Row(path.name, int(reference, 16), address_or_none, what, evidence))
    return Table(path.name, covers, rows, not_found_yet)


ALL_TABLES = [read_table(path) for path in TABLES]
ALL_ROWS = [row for table in ALL_TABLES for row in table.rows]


def row_id(row: Row) -> str:
    game_id, table = row.table.split("-")[:2]
    return f"{game_id}-{table}-0x{row.reference_address:08X}"


@pytest.mark.parametrize("table", ALL_TABLES, ids=lambda table: table.name)
def test_a_table_says_what_it_covers_and_each_row_says_how_it_was_found(table):
    assert table.covers, "a table needs a '# covers:' line"
    references = [row.reference_address for row in table.rows] + table.not_found_yet
    assert len(references) == len(set(references))
    for row in table.rows:
        assert (row.address is None) == (row.evidence == NOTHING), row.what


_LOADED: dict[str, tuple] = {}


def game_of(row: Row) -> tuple:
    """The main.dol, symbols and small data bases of the game a row's table is for; skips without it."""
    game_id = row.table.split("-")[0]
    dol_path, symbols_path = GAMES[game_id]
    if not dol_path or not Path(dol_path).is_file():
        variable = "TC_SO_DOL" if game_id == "RKDEEB" else "TC_SO_EUROPE_DOL"
        pytest.skip(f"set {variable} to {game_id}'s main.dol")
    if game_id not in _LOADED:
        dol = Dol(Path(dol_path))
        _LOADED[game_id] = dol, SymbolTable.read(Path(symbols_path)), find_small_data_bases(dol)
    return _LOADED[game_id]


@pytest.mark.parametrize("row", [row for row in ALL_ROWS if row.evidence == FUNCTION_EVIDENCE], ids=row_id)
def test_a_function_row_is_the_function_of_that_name(row):
    _, symbols, _ = game_of(row)
    assert symbols.by_address[row.address].name == row.what.split()[0]


@pytest.mark.parametrize("row", [row for row in ALL_ROWS if row.evidence.startswith(HELD_AT)], ids=row_id)
def test_a_variable_row_is_held_where_it_says(row):
    dol, _, _ = game_of(row)
    assert dol.u32(int(row.evidence[len(HELD_AT) :], 16)) == row.address


@pytest.mark.parametrize("row", [row for row in ALL_ROWS if row.evidence == ENTRY_POINT], ids=row_id)
def test_an_entry_point_row_is_where_main_dol_starts(row):
    dol, _, _ = game_of(row)
    assert dol.entry == row.address


@pytest.mark.parametrize(
    "row",
    [
        row
        for row in ALL_ROWS
        if row.evidence not in (FUNCTION_EVIDENCE, NOTHING, ENTRY_POINT)
        and not row.evidence.startswith(HELD_AT)
    ],
    ids=row_id,
)
def test_a_variable_row_is_touched_by_its_evidence_function(row):
    dol, symbols, bases = game_of(row)
    if row.evidence.startswith("0x"):
        function = symbols.by_address[int(row.evidence, 16)]
    else:
        function = symbols.by_name(row.evidence)
    facts = read_code_facts(dol, function, symbols, bases)
    assert row.address in facts.addresses | facts.accessed_addresses


@needs_wiicompiled
@pytest.mark.parametrize("table", ALL_TABLES, ids=lambda table: table.name)
def test_the_table_holds_every_address_the_sources_it_covers_name(table):
    named = set()
    for covered in table.covers:
        path = Path(WIICOMPILED) / covered
        sources = [path] if path.is_file() else sorted(path.rglob("*"))
        for source in sources:
            if source.suffix not in (".cpp", ".h", ".inc"):
                continue
            for match in GUEST_ADDRESS.finditer(source.read_text(encoding="utf-8", errors="replace")):
                named.add(int(match["address"], 16))
    assert {row.reference_address for row in table.rows} | set(table.not_found_yet) == named
