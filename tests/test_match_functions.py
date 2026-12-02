"""Pairing the functions of two builds of the game: the small rules the matcher relies on.

Emparejar las funciones de dos compilaciones del juego: las reglas pequeñas en las que se apoya.

The whole pairing is checked against the real USA and European main.dol files when they are present
(they are not in the repository): a few addresses that a person confirmed by reading both builds must
come out the same.

El emparejamiento completo se comprueba con los main.dol reales de EE. UU. y Europa cuando están (no
vienen en el repositorio): unas direcciones que una persona confirmó leyendo las dos compilaciones
tienen que salir iguales.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from match_functions import BLR, Build, Matcher, is_register_helper, repetition  # noqa: E402

REPOSITORY = Path(__file__).resolve().parent.parent
USA_DOL = REPOSITORY / "orig" / "RKDEEB" / "sys" / "main.dol"
EUROPE_DOL = REPOSITORY / "orig" / "RKDP01" / "sys" / "main.dol"

STW_R24_THROUGH_R11 = 0x930BFFE0  # stw r24, -0x20(r11)
LWZ_R31_THROUGH_R11 = 0x83EBFFFC  # lwz r31, -4(r11)
STW_R31_THROUGH_R1 = 0x93E1000C  # stw r31, 0xc(r1): a normal function's store
MFLR_R0 = 0x7C0802A6


def test_repetition_writes_each_call_as_its_callees_first_appearance():
    assert repetition([0x100, 0x200, 0x100, 0x300]) == [0, 1, 0, 2]
    assert repetition([0x500, 0x600, 0x500, 0x700]) == repetition([0x100, 0x200, 0x100, 0x300])
    assert repetition([0x100, 0x200, 0x300]) != repetition([0x100, 0x200, 0x100])


def test_register_helpers_only_save_or_restore_through_r11():
    assert is_register_helper((STW_R24_THROUGH_R11,))
    assert is_register_helper((LWZ_R31_THROUGH_R11, BLR))
    assert not is_register_helper((STW_R31_THROUGH_R1, BLR))
    assert not is_register_helper((MFLR_R0, STW_R24_THROUGH_R11, BLR))
    assert not is_register_helper(())


# Confirmed by hand, reading both builds (docs/EUROPEAN_DISC.md).
# Confirmadas a mano, leyendo las dos compilaciones.
CONFIRMED = {
    0x8000D6E4: 0x80108184,  # the task creator: same arguments, built with stmw instead of _savegpr
    0x80019238: 0x801057F4,  # the opening movie's frame count: the same two reads of 0x80287320
    0x801215AC: 0x800C411C,  # "TTL DRAW PROC", handed to the task creator next to its name
    0x8006F8B0: 0x800B2848,  # the sound streaming thread's entry, handed to OSCreateThread
    0x8000F120: 0x800F77F4,  # the end of a frame: GXCopyDisp, VIFlush, VIWaitForRetrace
    0x803A7488: 0x80460A00,  # the save data pointer, read by 17 paired functions
}


@pytest.mark.skipif(not (USA_DOL.is_file() and EUROPE_DOL.is_file()), reason="needs both discs' main.dol")
def test_confirmed_addresses_come_out_the_same():
    europe_symbols = REPOSITORY / "config" / "RKDP01" / "symbols.txt"
    matcher = Matcher(
        Build.load(USA_DOL, REPOSITORY / "config" / "RKDEEB" / "symbols.txt"),
        Build.load(EUROPE_DOL, europe_symbols),
    )
    matcher.run()
    for usa, europe in CONFIRMED.items():
        carried = matcher.carry(usa)
        assert carried is not None, f"0x{usa:08X} was not carried over"
        assert carried[0] == europe, f"0x{usa:08X} -> 0x{carried[0]:08X}, expected 0x{europe:08X}"
