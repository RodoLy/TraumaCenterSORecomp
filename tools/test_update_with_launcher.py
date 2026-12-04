"""Click "Update to vX" in a real launcher window and follow the update to the end.

tools/test_update.py runs update.ps1 the way the launcher does; this one leaves it to the launcher
itself, as a player would: it opens Launcher.exe from an unpacked older package, waits for the page
to offer the newer version (the page asks GitHub when it opens), presses the button through Windows'
UI Automation, and then watches the launcher close, update.ps1 put the new package in place and the
new launcher open. What the windows show on the way (their text, through UI Automation) goes to the
output, so a failure can be read in the workflow's log.

Hace clic en "Actualizar a la vX" en una ventana de launcher de verdad y sigue la actualización hasta
el final, escribiendo lo que muestran las ventanas.

Needs Windows, the WebView2 Runtime, and: pip install pywinauto psutil
Usage:
    python tools/test_update_with_launcher.py <package folder> <version, e.g. 0.1.3>
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

import psutil
from pywinauto import Desktop


def texts(window) -> list[str]:
    """The names UI Automation gives the window's parts: buttons, headings and text on the page."""
    seen: list[str] = []
    try:
        for part in window.descendants():
            name = (part.window_text() or '').strip()
            if name and name not in seen:
                seen.append(name)
    except Exception as error:  # The window went away while it was being read.
        seen.append(f'(could not read the window: {error})')
    return seen


def launcher_windows(pid: int):
    return [w for w in Desktop(backend='uia').windows() if w.process_id() == pid]


def launchers(folder: Path) -> list[psutil.Process]:
    found = []
    for process in psutil.process_iter(['name', 'exe']):
        try:
            if process.info['name'] == 'Launcher.exe' and Path(process.info['exe']).parent == folder:
                found.append(process)
        except (psutil.Error, TypeError):
            pass
    return found


def show(title: str, lines: list[str]) -> None:
    print(f'--- {title}')
    for line in lines[:80]:
        print('    ' + line.replace('\n', ' ')[:160])
    sys.stdout.flush()


def main() -> int:
    # The windows' text has arrows and accents; the runner's console is not UTF-8 by itself.
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    folder = Path(sys.argv[1]).resolve()
    version = sys.argv[2]
    before = (folder / 'version.txt').read_text(encoding='utf-8-sig').strip()
    print(f'{folder} is at {before}; the launcher should offer v{version}', flush=True)

    first = subprocess.Popen([str(folder / 'Launcher.exe')], cwd=folder)
    started = time.monotonic()

    # The page asks GitHub for the newest release as it opens; the offer is a button.
    button = None
    window = None
    while time.monotonic() - started < 120 and button is None:
        time.sleep(3)
        if first.poll() is not None:
            print(f'The launcher closed by itself (exit code {first.returncode})')
            return 1
        for window in launcher_windows(first.pid):
            for part in window.descendants(control_type='Button'):
                name = part.window_text() or ''
                if f'v{version}' in name:
                    button = part
                    break
            if button is not None:
                break
    if button is None:
        for window in launcher_windows(first.pid):
            show('the launcher shows (no offer of the new version)', texts(window))
        first.kill()
        return 1
    show('the launcher shows', texts(window))
    print(f'pressing "{button.window_text()}" after {time.monotonic() - started:.0f} s', flush=True)
    button.invoke()

    # The download, then "apply": the launcher closes.
    clicked = time.monotonic()
    last: list[str] = []
    while first.poll() is None and time.monotonic() - clicked < 900:
        time.sleep(5)
        for window in launcher_windows(first.pid):
            now = [line for line in texts(window) if 'UPDAT' in line.upper() or 'ACTUALIZ' in line.upper()
                   or 'error' in line.lower() or '%' in line]
            if now != last:
                show(f'after {time.monotonic() - clicked:.0f} s', now)
                last = now
    if first.poll() is None:
        for window in launcher_windows(first.pid):
            show('the launcher never closed; it shows', texts(window))
        first.kill()
        return 1
    print(f'the launcher closed after {time.monotonic() - clicked:.0f} s (exit code {first.returncode})', flush=True)

    # update.ps1 copies the package over the folder and opens the launcher again.
    reopened = None
    while time.monotonic() - clicked < 1200 and reopened is None:
        time.sleep(3)
        reopened = next((p for p in launchers(folder) if p.pid != first.pid), None)
    now = (folder / 'version.txt').read_text(encoding='utf-8-sig').strip()
    print(f'version.txt says {now}', flush=True)
    log = folder / 'UserData' / 'Logs' / 'update.log'
    show('update.log', log.read_text(encoding='utf-8-sig', errors='replace').splitlines() if log.is_file() else ['(none)'])
    if reopened is None:
        print('The launcher was not opened again.')
        return 1
    # Long enough for the page to load and, after an update, show what is new.
    time.sleep(25)
    for window in launcher_windows(reopened.pid):
        show('the launcher that opened again shows', texts(window))
    for process in launchers(folder):
        process.kill()

    ok = now == f'v{version}'
    print('UPDATE WITH THE LAUNCHER OK' if ok else 'UPDATE WITH THE LAUNCHER FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
