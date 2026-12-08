"""patches/wiicompiled/series.txt: every patch is listed once, and every listed patch exists.

series.txt: cada parche está una vez, y cada parche de la lista existe.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import apply_wiicompiled_patches as apply  # noqa: E402

PATCHES = Path(__file__).resolve().parent.parent / 'patches' / 'wiicompiled'


def test_every_patch_is_listed_once():
    names = [name for _, name in apply.read_series()]
    assert len(names) == len(set(names))
    assert set(names) == {patch.stem for patch in PATCHES.glob('*.patch')}


def test_aurora_patches_apply_in_the_aurora_submodule():
    for folder, name in apply.read_series():
        assert folder in ('.', 'aurora-main')
        assert (folder == 'aurora-main') == name.startswith('aurora-')


def test_the_achievements_library_the_runtime_patch_builds_is_vendored():
    # runtime-recomp-achievements.patch builds it from what apply_wiicompiled_patches.py copies.
    assert (apply.ACHIEVEMENTS / 'sdk' / 'CMakeLists.txt').is_file()
    assert (apply.ACHIEVEMENTS / 'LICENSE').is_file()
    assert 'runtime-recomp-achievements' in [name for _, name in apply.read_series()]
