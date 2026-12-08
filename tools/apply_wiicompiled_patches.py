"""Applies this project's patches to a WiiCompiled checkout.

    python tools/apply_wiicompiled_patches.py --wiicompiled <WiiCompiled folder>

The patches are in patches/wiicompiled, and patches/wiicompiled/series.txt says the order and the
folder each one applies in (the checkout's root, or the aurora-main submodule). First the Recomp
Achievements library (third_party/RecompAchievements) is copied to runtime/third_party, where
runtime-recomp-achievements.patch builds it. Each patch is applied with `git apply`, and the first
one that does not apply stops everything with its name. Then the game's icon
(packaging/windows/TraumaCenterSO.ico) takes the place of WiiCompiled's, which is Mario Kart Wii's,
in the game's .exe and its window. The package workflows of every system run this, so they always
build the same runtime.

Aplica los parches de este proyecto a WiiCompiled, en el orden de patches/wiicompiled/series.txt, y
pone el icono del juego en lugar del de WiiCompiled. Antes copia la biblioteca de logros
(third_party/RecompAchievements) a runtime/third_party.
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATCHES = ROOT / 'patches' / 'wiicompiled'
GAME_ICON = ROOT / 'packaging' / 'windows' / 'TraumaCenterSO.ico'
# Recomp Achievements' library, which runtime-recomp-achievements.patch builds from runtime/third_party.
ACHIEVEMENTS = ROOT / 'third_party' / 'RecompAchievements'


def read_series():
    """The (folder, patch name) pairs of series.txt, in order."""
    series = []
    for number, line in enumerate((PATCHES / 'series.txt').read_text(encoding='utf-8').splitlines(), 1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split()
        if len(parts) != 2:
            sys.exit(f'series.txt line {number}: expected "<folder> <patch name>", got: {line}')
        series.append((parts[0], parts[1]))
    return series


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--wiicompiled', required=True, type=Path, help='the WiiCompiled checkout')
    arguments = parser.parse_args()

    series = read_series()
    listed = {name for _, name in series}
    unlisted = sorted(p.stem for p in PATCHES.glob('*.patch') if p.stem not in listed)
    if unlisted:
        sys.exit('patches not in series.txt: ' + ', '.join(unlisted))

    # Copied before the patches, so the runtime's CMakeLists.txt finds it once patched.
    achievements = arguments.wiicompiled / 'runtime' / 'third_party' / 'RecompAchievements'
    if achievements.exists():
        shutil.rmtree(achievements)
    shutil.copytree(ACHIEVEMENTS, achievements)
    print(f'Recomp Achievements copied to {achievements}')

    for folder, name in series:
        patch = PATCHES / f'{name}.patch'
        if not patch.is_file():
            sys.exit(f'series.txt names {name}, but there is no {patch}')
        target = arguments.wiicompiled / folder
        result = subprocess.run(['git', '-C', str(target), 'apply', '--verbose', str(patch)])
        if result.returncode != 0:
            sys.exit(f'{name}.patch does not apply in {target}')
    print(f'{len(series)} patches applied')

    # runtime/resources/WiiCompiled.rc puts this file in the .exe as its icon.
    shutil.copyfile(GAME_ICON, arguments.wiicompiled / 'runtime' / 'resources' / 'WiiCompiled.ico')
    print('the game\'s icon is in place')


if __name__ == '__main__':
    main()
