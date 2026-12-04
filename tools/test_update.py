"""Update an unpacked package to a newer version the way its launcher does, and say what happened.

The launcher's "Update to vX" (launcher/host/launcher.cpp, StartUpdate) runs update.ps1 with its own
process id, reads its lines through a pipe, and when the script says "apply" it closes the pipe and
closes itself; the script then waits for it to be gone, copies the new package over the folder and
opens the launcher again. This does the same with a stand-in for the launcher, so an update can be
tried on GitHub's Windows without anybody clicking: the update workflow (test-update.yml) installs
an older release, runs this, and compares the result with a fresh package of the newer one.

Actualiza un paquete descomprimido a una versión más nueva igual que lo hace su launcher (con un
proceso que hace de launcher) y dice qué pasó: las líneas del script, su registro y la versión que
quedó.

Usage:
    python tools/test_update.py <package folder> <version, e.g. 0.1.3>
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path


def main() -> int:
    # The windows' text has arrows and accents; the runner's console is not UTF-8 by itself.
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    folder = Path(sys.argv[1]).resolve()
    version = sys.argv[2]

    # The launcher: a process that stays until the script says "apply", then ends.
    launcher = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(3600)'])
    command = ['powershell.exe', '-NoLogo', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
               str(folder / 'update.ps1'), '-Version', version, '-LauncherPid', str(launcher.pid)]
    print('running: ' + ' '.join(command), flush=True)
    started = time.monotonic()
    script = subprocess.Popen(command, cwd=folder, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

    applied = False
    error = ''
    shown = None
    for raw in script.stdout:
        line = raw.decode('utf-8', 'replace').strip()
        if line.startswith('progress '):
            # Every tenth is enough to see it move.
            tenth = int(float(line.split()[1]) * 10)
            if tenth != shown:
                shown = tenth
                print(f'  {line}  ({time.monotonic() - started:.0f} s)', flush=True)
            continue
        print('  ' + line, flush=True)
        if line.startswith('error '):
            error = line[6:]
        if line == 'apply':
            applied = True
            break
    # As the launcher: stop listening, then close.
    script.stdout.close()
    launcher.kill()
    launcher.wait()

    try:
        code = script.wait(timeout=900)
    except subprocess.TimeoutExpired:
        print('update.ps1 was still running after 15 minutes')
        script.kill()
        code = None
    print(f'update.ps1 ended with {code} after {time.monotonic() - started:.0f} s', flush=True)

    # The launcher update.ps1 opened again at the end; this run has no use for it.
    subprocess.run(['taskkill', '/IM', 'Launcher.exe', '/T', '/F'], capture_output=True)

    log = folder / 'UserData' / 'Logs' / 'update.log'
    print('--- update.log')
    print(log.read_text(encoding='utf-8-sig', errors='replace') if log.is_file() else '(none)')
    now = (folder / 'version.txt').read_text(encoding='utf-8-sig').strip() if (folder / 'version.txt').is_file() else '(no version.txt)'
    print(f'--- version.txt now says {now}')
    leftover = folder / '.update'
    if leftover.exists():
        print('--- .update is still there')

    ok = applied and not error and now == f'v{version}' and not leftover.exists()
    print('UPDATE OK' if ok else f'UPDATE FAILED (applied={applied}, error={error!r})')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
