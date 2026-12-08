# RecompLauncher

[Español abajo](#español)

[RecompLauncher](https://recomplauncher.com) installs and starts PC ports from their GitHub
releases. Every package carries a `recomplauncher.json` (from `packaging/windows/`), the file
RecompLauncher reads to know how to set the game up, how to start it and which settings to show
on its page. Its format is RecompLauncher's own: `docs/DEVELOPERS.md`, `docs/ADD-SUPPORT.md` and
`docs/recomplauncher.schema.json` in [its repository](https://github.com/elripalda/RecompLauncher).
There the port is called **Trauma Center: Second Recompinion**.

What it says:

- **Easy Setup.** The player picks their disc image (`inputs`: `.rvz`, `.iso`, `.wbfs`, `.wia`,
  `.ciso` or `.gcz`), which RecompLauncher checks by its game ID: `RKDEEB` (USA) or `RKDP01`
  (Europe). The input's label names those formats on purpose: RecompLauncher offers to convert a
  compressed image (`.rvz`, `.wia`, `.wbfs`, `.gcz`) to a plain `.iso` unless the label names it,
  and the port reads them as they are.
- **The setup step** (`prepare`) builds the game from that disc, without a window, the way the
  launcher's Prepare button does: `Launcher.exe --prepare --game=<disc>` on Windows,
  `play.sh --prepare --game=<disc>` on Linux and macOS. Both print `progress <0-1> <text>` lines for
  the setup screen, say `wrong-input game <reason>` for a disc of another game (so RecompLauncher
  asks for it again), print `progress 1 Already built` when the game is current, and leave
  `Game/prepared.txt` when they finish (`done`). The step runs again after every update; it keeps
  the extracted disc in `Disc/<ID>`, so it can build again without the image (`keeps_copy`).
- **Play** runs `Launcher.exe --play` (or `play.sh --play`): the prepared game starts at once,
  without the launcher's window, and RecompLauncher sees it end when the game closes, which is
  when it backs up the saves. A player who turns Easy Setup off gets the launcher's window, which
  hides while the game runs and closes with it when `RECOMPLAUNCHER=1` is set.
- **Settings:** how you play (mouse only, mouse and keys, mouse and controller, or a real Wii
  Remote, with its pairing, sensor bar and sensitivity), pausing in the background, fast-forward,
  the start-up mods, the wide operations, the drawn scenes, the resolution, the display, the frame
  counter and the game's language. Each is a line of `UserData/Config.toml`. The launcher, the F10
  menu and RecompLauncher read and write the same lines, so each one shows what the others
  changed. They all start as the original game.
- **Saves:** both discs', `UserData/NAND/title/00010000/524b4445/data` (USA, RKDE) and
  `.../524b4450/data` (Europe, RKDP). Logs: `UserData/Logs`, with a button to open them.
- **Achievements:** the game reports to RecompLauncher's achievements (Recomp Achievements, not
  RetroAchievements) when RecompLauncher starts it (`RL_SESSION`, which `Launcher.exe --play` and
  `play.sh --play` pass on to the game); the list is written on recomplauncher.com. The game has no
  cheats, so every unlock is Ranked: no option (picture, controls, the comfort mods, fast-forward)
  makes one Casual. See `docs/NATIVE_RUNTIME.md` (`runtime-recomp-achievements.patch`).
- **System:** Windows 10, glibc 2.35 on Linux (the precompiled archives come from Ubuntu 22.04),
  macOS 12.

Everything the game and the build write stays in the package folder (`UserData`, `Disc`, `Game`,
`BuildWorkspace`), so RecompLauncher moves, backs up and removes it as one folder. A moved package
builds again from the start the next time it has to build. Nothing updates itself.

Checked: the file passes RecompLauncher's schema (0.95.0-beta.1), and `play.sh --prepare`,
`--play` and a wrong disc were run on Linux with a made-up package. Not tried yet inside
RecompLauncher itself: its Developer tools (Settings > Developers, then "Add a build" with the
package folder) show its own check. No `dumps`: Redump's sizes and checksums could not be read
from here, and none are written without checking them.

---

## Español

[RecompLauncher](https://recomplauncher.com) instala y abre ports de PC desde sus releases de
GitHub. Cada paquete trae un `recomplauncher.json` (de `packaging/windows/`), el archivo que
RecompLauncher lee para saber cómo preparar el juego, cómo abrirlo y qué ajustes mostrar en su
página. El formato es el de RecompLauncher: `docs/DEVELOPERS.md`, `docs/ADD-SUPPORT.md` y
`docs/recomplauncher.schema.json` en [su repositorio](https://github.com/elripalda/RecompLauncher).
Ahí el port se llama **Trauma Center: Second Recompinion**.

Lo que dice:

- **Easy Setup.** El jugador elige su imagen del disco (`inputs`: `.rvz`, `.iso`, `.wbfs`, `.wia`,
  `.ciso` o `.gcz`), que RecompLauncher revisa por su código: `RKDEEB` (EE. UU.) o `RKDP01` (Europa).
  La etiqueta nombra esos formatos a propósito: RecompLauncher ofrece convertir una imagen comprimida
  (`.rvz`, `.wia`, `.wbfs`, `.gcz`) a `.iso` si la etiqueta no la nombra, y el port las lee tal cual.
- **El paso de preparación** (`prepare`) compila el juego desde ese disco, sin ventana, igual que el
  botón Preparar del launcher: `Launcher.exe --prepare --game=<disco>` en Windows,
  `play.sh --prepare --game=<disco>` en Linux y macOS. Los dos van diciendo
  `progress <0-1> <texto>`, dicen `wrong-input game <motivo>` si el disco es de otro juego (y
  RecompLauncher lo vuelve a pedir), dicen `progress 1 Already built` si el juego ya está al día y
  dejan `Game/prepared.txt` al terminar (`done`). Corre otra vez después de cada actualización;
  guarda el disco extraído en `Disc/<ID>`, así que puede volver a compilar sin la imagen
  (`keeps_copy`).
- **Jugar** corre `Launcher.exe --play` (o `play.sh --play`): el juego preparado abre de inmediato,
  sin la ventana del launcher, y RecompLauncher ve que terminó cuando el juego se cierra, que es
  cuando respalda las partidas. Si el jugador apaga Easy Setup, sale la ventana del launcher, que se
  oculta mientras se juega y se cierra con el juego cuando está `RECOMPLAUNCHER=1`.
- **Ajustes:** cómo se juega (solo mouse, mouse y teclas, mouse y control, o un Wii Remote real, con
  su emparejado, la barra de sensores y la sensibilidad), pausar en segundo plano, adelantar, los
  mods de arranque, las operaciones anchas, las escenas dibujadas, la resolución, la pantalla, los
  cuadros por segundo y el idioma del juego. Cada uno es una línea de `UserData/Config.toml`. El
  launcher, el menú F10 y RecompLauncher leen y escriben las mismas líneas. Todos empiezan como el
  juego original.
- **Partidas:** las de los dos discos, `UserData/NAND/title/00010000/524b4445/data` (EE. UU., RKDE)
  y `.../524b4450/data` (Europa, RKDP). Registros: `UserData/Logs`, con un botón para abrirlos.
- **Logros:** el juego le avisa a los logros de RecompLauncher (Recomp Achievements, no
  RetroAchievements) cuando RecompLauncher lo abre (`RL_SESSION`, que `Launcher.exe --play` y
  `play.sh --play` le pasan al juego); la lista se escribe en recomplauncher.com. El juego no tiene
  trucos, así que todo logro cuenta como Ranked: ninguna opción (imagen, controles, los mods de
  comodidad, el avance rápido) lo hace Casual. Ver `docs/NATIVE_RUNTIME.md`
  (`runtime-recomp-achievements.patch`).
- **Sistema:** Windows 10, glibc 2.35 en Linux (los archivos precompilados salen de Ubuntu 22.04),
  macOS 12.

Todo lo que escriben el juego y la compilación se queda en la carpeta del paquete (`UserData`,
`Disc`, `Game`, `BuildWorkspace`), así que RecompLauncher la mueve, respalda y quita como una sola
carpeta. Un paquete que se movió vuelve a compilar desde el principio la siguiente vez que compila.
Nada se actualiza solo.

Revisado: el archivo pasa el esquema de RecompLauncher (0.95.0-beta.1), y `play.sh --prepare`,
`--play` y un disco equivocado se probaron en Linux con un paquete de prueba. Todavía no se probó
dentro de RecompLauncher: sus herramientas de desarrollador (Settings > Developers, luego "Add a
build" con la carpeta del paquete) muestran su propia revisión. Sin `dumps`: no se pudieron leer
los tamaños y sumas de Redump desde aquí, y no se escriben sin revisarlos.
