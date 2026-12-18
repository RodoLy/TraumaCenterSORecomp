# Trauma Center: Second Opinion – native PC port / port nativo para PC

[English](#english) · [Español](#español)

<a href="https://recomplauncher.com"><picture><source media="(prefers-color-scheme: dark)" srcset="https://recomplauncher.com/assets/press/launcher/badge-light.svg"><img alt="Get it on RecompLauncher" src="https://recomplauncher.com/assets/press/launcher/badge-dark.svg" height="48"></picture></a>

| | |
|---|---|
| ![The title screen / La pantalla de título](docs/images/game-title.jpg) | ![An operation, played with the mouse / Una operación, jugada con el mouse](docs/images/game-operation.jpg) |
| ![A story scene / Una escena de la historia](docs/images/game-story.jpg) | ![Choosing an operation / Eligiendo una operación](docs/images/game-chapters.jpg) |

---

## English

A native PC port of *Trauma Center: Second Opinion* (Wii) by static recompilation: the game's
PowerPC code is translated to C++ and compiled for your computer, with no emulator, on top of
[WiiCompiled](https://github.com/patchzyy/wiicompiled)'s runtime. It follows the same path as the
[*Harvest Moon: Animal Parade* port](https://github.com/RodoLy/HarvestMoonAnimalParadeRecomp).

> **Test builds.** The game starts, reaches the title screen and plays its operations and story on
> Windows on ARM. The Windows x64, Linux and macOS packages are new and not tried on those systems
> yet. Expect rough edges; reports with the newest log are welcome.

> [!IMPORTANT]
> **The Wii's motions, with the mouse or the keyboard.** On the Wii you push, turn or pull the Wii
> Remote. Here they are done this way, and the game's tutorials say so too:
>
> | On the Wii | Mouse only | Mouse and keys |
> |---|---|---|
> | Defibrillator (1-8): place the paddles | Hold both buttons and move the mouse forward | R |
> | Defibrillator: the shock, when the gauge reaches the mark | Hold the right click | Left Shift and Q together |
> | Turn bone fragments, and the bomb's screws (3-6) | Hold the left click on the piece and turn the wheel | Hold Space on the piece and hold Z or X |
> | Pull out the bomb's plugs (3-6) | Hold the left click on the plug, then the right click too, and move the mouse back (toward you) | Hold Space on the plug and press F |
>
> Keep holding while you turn: letting go of a bone fragment puts it back, hurts the patient and
> counts as a miss. The remote turns up to 80° each way, enough to finish "From Overseas".

**This repository contains no game data.** You need your own disc: `Trauma Center: Second Opinion
(USA)`, ID `RKDEEB`, or the European one, `RKDP01`, which also has the game in Spanish, French,
German and Italian ([docs/EUROPEAN_DISC.md](docs/EUROPEAN_DISC.md)). The package builds the game on
your computer from it.

### What it has

- **Native**: the whole game runs as a Windows, Linux or macOS program, at 60 frames per second
  like on the Wii.
- **Play with the mouse**: the mouse is the Wii Remote's pointer. Choose how you play: mouse only
  (click a tool to pick it, like the DS stylus), mouse and keys, or mouse and a controller
  ([docs/STYLUS_MODE.md](docs/STYLUS_MODE.md)).
- **A real Wii Remote** works too, paired from the launcher, and then it plays alone.
- **Widescreen**: the operations fill a wide screen, ultrawide ones too, showing more at the
  sides; the drawn scenes stay 4:3 with bars, or zoom or stretch if you prefer
  ([docs/WIDESCREEN.md](docs/WIDESCREEN.md)).
- **Both discs**: the USA one and the European one, kept side by side; with the European disc the
  game is in Spanish, French, German or Italian.
- **A launcher** to choose the disc, prepare the game and change its options, controls and Wii
  Remote before playing.
- **Comfort options**, all off at first so the game starts like the original: skip the start-up
  screens, skip the opening once seen, pause in the background, the game's own skip-the-story question
  also for new episodes, fast text with − (held or toggled), and the story going on by itself while the click
  is held ([docs/QUALITY_OF_LIFE.md](docs/QUALITY_OF_LIFE.md)). Inside the game, F10 opens the menu.
- **Achievements**: Recomp Achievements, when the game is started from
  [RecompLauncher](https://recomplauncher.com) ([see below](#achievements)).

### Playing with the mouse only

The whole game can be played with just the mouse, like the DS stylus (it is how the game starts:
*How you play: MOUSE*). The game's pointer sits right under the mouse.

- **Point**: move the mouse.
- **Menus and dialogue**: left click.
- **Pick a tool**: click its hexagon in the ring at the bottom left of the operation.
- **Use the tool**: left click, or hold the left click and drag (each tool below).
- **Grab** (forceps): hold the left click.
- **Healing Touch**: hold the right click and draw a star.
- **Pause**: the mouse's back side button (with no side buttons, P).
- **The other buttons the game asks for**: right click is B, the middle button is Z and the forward
  side button is C (for example Z and C change the difficulty in the episode menu).

The tutorials explain the mouse instead of the Wii Remote (after restarting the game once the mode
is chosen). Two other ways add to the mouse: **mouse + keys** (keys 1 to 8 pick the tools, clockwise
from the top one, and Space held grabs) and **mouse + controller** (its stick picks the tools, like
the Nunchuk). The launcher's Controls screen changes the keys and buttons.

How each tool is used:

| Tool | With the mouse |
|---|---|
| Antibiotic gel | Hold the left click and paint over the area |
| Scalpel | Hold the left click and draw along the dotted line |
| Sutures | Hold the left click and draw back and forth across the wound |
| Forceps | Point at the piece, hold the left click to grab it, pull it out and let go over the tray |
| Drain | Hold the left click over the blood |
| Laser | Hold the left click on the target |
| Syringe | Click the medicine to fill it, then hold the left click where it goes |
| Ultrasound | Pick it, right-click to turn it on and move it over the area |
| Magnifier | Click the area to look closer |
| Bandage | Click the closed wound |
| Healing Touch | Hold the right click and draw a star |

#### The Wii's motions

What the Wii does by moving the controllers, here with the mouse, or with the keys of *Mouse and
keys* (the pointer is still the mouse there):

| On the Wii | Mouse only | Mouse and keys |
|---|---|---|
| Defibrillator (1-8): push the Wii Remote and Nunchuk toward the screen to place the paddles | Hold both buttons and move the mouse forward | R |
| Defibrillator: B and Z when the gauge reaches the mark | Hold the right click | Left Shift and Q together |
| Turn the Wii Remote in the hand: bone fragments, the bomb's screws (3-6) | Hold the left click on it and turn the wheel | Hold Space on it and hold Z or X |
| Pull the Wii Remote toward you: the bomb's plugs (3-6) | Hold the left click on the plug, then hold the right click too and move the mouse back (toward you) | Hold Space on the plug and press F |
| Healing Touch: hold Z and B and draw a star | Hold the right click and draw | Hold Left Shift and Q and draw with the mouse |

Keep holding while you turn: letting go of a bone fragment puts it back, hurts the patient and
counts as a miss. The remote turns up to 80° each way, enough to finish "From Overseas". R, F, Z
and X do nothing else, and they are changed in the launcher, *Controls > Motions*; if the controller
settings use one of them for something else, it keeps doing that. More on each control in
[docs/STYLUS_MODE.md](docs/STYLUS_MODE.md).

### The launcher

`Launcher.exe` (or `play.cmd`) opens it. You choose your disc, it prepares the game (extracts the
disc, translates it and compiles it, once) and you play. *Change disc* switches between the USA
and the European disc; once both are prepared, changing is instant. Everything it sets is also in
the game's F10 menu ([launcher/README.md](launcher/README.md)). When a new version is out, it
offers it: *Update to vX* downloads it and puts it over this one (saves and settings stay), and the
first time the new version opens, a window shows what's new. *Look for new versions* in Options
turns that off.

| | |
|---|---|
| ![Ready to play](docs/images/launcher-ready-en.png) | ![Both discs](docs/images/launcher-discs-en.png) |
| ![Options, with the European disc's language](docs/images/launcher-options-en.png) | ![Keys and controller buttons](docs/images/launcher-controls-en.png) |

![Pairing a real Wii Remote](docs/images/launcher-wii-en.png)

### How to play

What you need: your disc as an image (`.rvz`, `.iso`, `.wbfs`, `.wia`, `.ciso` or `.gcz`) or as a folder
extracted by Dolphin, and about 6 GB free for each disc. Get the package for your computer from the
[newest release](https://github.com/RodoLy/TraumaCenterSORecomp/releases):

| Computer | Package |
|---|---|
| Windows, Intel or AMD | `TraumaCenterSO-v…-Windows-x64.zip` |
| Windows on ARM (Snapdragon) | `TraumaCenterSO-v…-Windows-arm64.zip` |
| Linux, Intel or AMD | `TraumaCenterSO-v…-Linux-x64.tar.xz` |
| Linux on ARM | `TraumaCenterSO-v…-Linux-arm64.tar.xz` |
| Mac with Apple Silicon | `TraumaCenterSO-v…-macOS-arm64.zip` |

**Windows** (it needs Microsoft Edge WebView2, which comes with Windows 10 and 11):

1. Unzip the package to a short folder, like `C:\TCSO` (the build makes long file names), not one
   that OneDrive keeps in sync. Windows' own unzip is slow with its many files;
   `tar -xf TraumaCenterSO-v…-Windows-x64.zip -C C:\` in a command prompt is much faster.
2. Open `play.cmd`, choose your disc, wait for the first preparation (several minutes) and press
   *Play*.

**Linux and macOS** (no launcher window yet; the options are in the game's F10 menu):

1. Linux needs the system's C and C++ development files (`sudo apt install build-essential`, or your
   system's equivalent); macOS, Apple's Command Line Tools (`play.sh` offers to install them).
2. Unpack the package to a short folder, like `~/TCSO`, and in a terminal there run
   `./play.sh /path/to/your/disc.rvz` (on macOS, `bash play.sh …` the first time). The game starts
   when it is built; after that `./play.sh` alone plays it. The package's `README.txt` has the rest.

**With [RecompLauncher](https://recomplauncher.com)**: it installs the package, asks for your disc,
builds the game and plays it, with the options on the game's page
([docs/RECOMPLAUNCHER.md](docs/RECOMPLAUNCHER.md)).

Settings, saves and logs are in `UserData`. If the game stops, the window says why; please report
that message with the newest file in `UserData/Logs` (the launcher's *Open the newest log*).

### Achievements

The game has [Recomp Achievements](https://recomplauncher.com/achievements), RecompLauncher's
achievements (not RetroAchievements). They work when the game is started from
[RecompLauncher](https://recomplauncher.com): RecompLauncher shows each unlock, keeps it with your
profile and puts it on its leaderboards. Started any other way (the game's own launcher,
`play.cmd`, `play.sh`, a shortcut), the game plays as always and nothing is unlocked.

The first list is in this repository, [achievements/traumacenter-usa.json](achievements/traumacenter-usa.json)
(USA disc): one achievement for each chapter cleared, 1 to 6 for the story (6 beats the game), 7
(Nozomi Weaver's chapter) and the X chapter's two sets of operations, plus a first S rank, a
first XS rank and 200,000 points of best scores added up, and a leaderboard per chapter (its best
scores added up). The game itself tells RecompLauncher when a chapter is cleared or a result is
kept (code events, from the flag and the best result the game saves when it clears an episode), so
they only unlock as it happens while playing; what a loaded save already has is sent as "had it
before" and never counts as Ranked. RecompLauncher hosts the list, so it can grow or be fixed
without a new version of the port.

**Only real cheats would make unlocks Casual**, and this port has none, so every unlock counts on
the leaderboards (Ranked). The picture options (widescreen, drawn scenes, resolution), the ways to
play (mouse, keys, controller, a real Wii Remote), the comfort options (skipping the start-up and
the opening, the skip-the-story question, fast text, holding the click to read on, pausing in the
background) and fast-forward never make an unlock Casual.

### How it is made

- **The function map** ([docs/FUNCTION_MAP.md](docs/FUNCTION_MAP.md)): `config/RKDEEB/symbols.txt`
  names and sizes every function of the game, with the Nintendo SDK's named by signature. The
  European disc's map is matched against it ([docs/EUROPEAN_DISC.md](docs/EUROPEAN_DISC.md)).
- **The native runtime** ([docs/NATIVE_RUNTIME.md](docs/NATIVE_RUNTIME.md)): WiiCompiled runs the
  translated game and replaces the hardware with native code. `wiicompiled/` tells it where this
  game keeps what it looks for, and `patches/wiicompiled/` adds what this game needs: the waits,
  the mouse controls, the widescreen, the second disc, the launcher's switch.
- **The packages**: a GitHub workflow for each system builds the runtime once
  (`.github/workflows/package-*.yml`, with the patches of `patches/wiicompiled/series.txt`), and
  `packaging/windows/play.ps1` or `packaging/unix/play.sh` builds the game on the player's computer
  from their disc. The *Release* workflow puts the five packages in a draft release.
- **How the game is put together**, for mods ([docs/GAME_STRUCTURE.md](docs/GAME_STRUCTURE.md)): its
  tasks, priorities, backgrounds and text, with both discs' addresses.
- **The plan** and what comes next: [docs/PLAN.md](docs/PLAN.md).

#### Working on it

What you need: Python 3.11 or newer and your disc.

```sh
pip install -r requirements-dev.txt
python3 tools/extract_system_files.py "Trauma Center - Second Opinion (USA).rvz"   # writes orig/RKDEEB/sys/
python3 tools/check_disc.py                                                        # "OK: this is the target binary."
python3 -m pytest                                                                  # needs no game data
```

`orig/` is never committed. Many tests also check the address tables against your own `main.dol`
when `TC_SO_DOL` (and `TC_SO_EUROPE_DOL`) point at it, and against a WiiCompiled clone with
`TC_SO_WIICOMPILED`.

### Thanks

- [WiiCompiled](https://github.com/patchzyy/wiicompiled), the recompiler and runtime this port is
  built on, and [aurora](https://github.com/encounter/aurora), its graphics.
- [decomp-toolkit](https://github.com/encounter/decomp-toolkit), and Dolphin's signature database
  for the SDK's names.
- The launcher's fonts: Noto Serif Display, Michroma and Barlow Semi Condensed (SIL Open Font
  License).
- Atlus, for the game. This is an unofficial fan project, not affiliated with or endorsed by
  Atlus, Sega or Nintendo.

### License

GPL-3.0 (see [LICENSE](LICENSE)). The license covers this repository's code only; it grants
nothing for the game. The screenshots show the game running on this port, from the author's own
disc.

The achievements library in `third_party/RecompAchievements` is under its own Recomp Achievements
License 1.0 ([its LICENSE](third_party/RecompAchievements/LICENSE)), which lets an open-source game
use it under the game's own license, and carries rcheevos and cJSON under the MIT license. The
packages include all three in `licenses/`.

---

## Español

Un port nativo para PC de *Trauma Center: Second Opinion* (Wii) por recompilación estática: el
código PowerPC del juego se traduce a C++ y se compila para tu computadora, sin emulador, sobre el
runtime de [WiiCompiled](https://github.com/patchzyy/wiicompiled). Sigue el mismo camino que el
[port de *Harvest Moon: Animal Parade*](https://github.com/RodoLy/HarvestMoonAnimalParadeRecomp).

> **Versiones de prueba.** El juego arranca, llega a la pantalla de título y se juegan sus
> operaciones y su historia en Windows en ARM. Los paquetes de Windows x64, Linux y macOS son nuevos
> y todavía no se prueban en esos sistemas. Puede tener detalles; los reportes con el registro más
> nuevo son bienvenidos.

> [!IMPORTANT]
> **Los movimientos del Wii, con el mouse o el teclado.** En el Wii se empuja, se gira o se jala el
> Wii Remote. Aquí se hacen así, y los tutoriales del juego también lo dicen:
>
> | En el Wii | Solo mouse | Mouse y teclas |
> |---|---|---|
> | Desfibrilador (1-8): colocar las paletas | Mantén los dos botones y mueve el mouse hacia adelante | R |
> | Desfibrilador: la descarga, cuando el medidor llega a la marca | Mantén el clic derecho | Shift izquierdo y Q juntos |
> | Girar fragmentos de hueso, y los tornillos de la bomba (3-6) | Mantén el clic izquierdo sobre la pieza y gira la rueda | Mantén Espacio sobre la pieza y mantén Z o X |
> | Sacar los enchufes de la bomba (3-6) | Mantén el clic izquierdo sobre el enchufe, luego también el derecho, y mueve el mouse hacia atrás (hacia ti) | Mantén Espacio sobre el enchufe y presiona F |
>
> Sigue sosteniendo mientras giras: si sueltas un fragmento de hueso, regresa a su lugar, lastima al
> paciente y cuenta como fallo. El control gira hasta 80° a cada lado, y con eso alcanza para terminar
> "From Overseas".

**Este repositorio no contiene datos del juego.** Necesitas tu propio disco: `Trauma Center: Second
Opinion (USA)`, ID `RKDEEB`, o el europeo, `RKDP01`, que también trae el juego en español, francés,
alemán e italiano ([docs/EUROPEAN_DISC.md](docs/EUROPEAN_DISC.md)). El paquete compila el juego en
tu computadora a partir de él.

### Qué tiene

- **Nativo**: todo el juego corre como un programa de Windows, Linux o macOS, a 60 cuadros por
  segundo como en el Wii.
- **Se juega con el mouse**: el mouse es el puntero del Wii Remote. Eliges cómo se juega: solo con
  el mouse (clic en una herramienta para elegirla, como el stylus del DS), mouse y teclas, o mouse
  y control ([docs/STYLUS_MODE.md](docs/STYLUS_MODE.md)).
- **Un Wii Remote real** también sirve, emparejado desde el launcher, y entonces juega solo él.
- **Pantalla ancha**: las operaciones llenan una pantalla ancha, también las ultrapanorámicas, y
  muestran más a los lados; las escenas dibujadas se quedan en 4:3 con barras, o con zoom o
  estiradas si lo prefieres ([docs/WIDESCREEN.md](docs/WIDESCREEN.md)).
- **Los dos discos**: el de EE. UU. y el europeo, uno junto al otro; con el europeo el juego está en
  español, francés, alemán o italiano.
- **Un launcher** para elegir el disco, preparar el juego y cambiar sus opciones, controles y Wii
  Remote antes de jugar.
- **Opciones de comodidad**, todas apagadas al principio para que el juego arranque como el
  original: saltar las pantallas del inicio, saltar la apertura ya vista, pausar en segundo plano,
  la pregunta del propio juego para saltar la historia también en episodios nuevos, texto rápido
  con − (mantenido o con un toque), y la historia que sigue sola mientras se mantiene el clic
  ([docs/QUALITY_OF_LIFE.md](docs/QUALITY_OF_LIFE.md)). Dentro del juego, F10 abre el menú.
- **Logros**: Recomp Achievements, cuando el juego se abre desde
  [RecompLauncher](https://recomplauncher.com) ([ver abajo](#logros)).

### Jugar solo con el mouse

Todo el juego se puede jugar solo con el mouse, como con el stylus del DS (así arranca:
*Cómo se juega: MOUSE*). El puntero del juego queda justo debajo del mouse.

- **Apuntar**: mueve el mouse.
- **Menús y diálogos**: clic izquierdo.
- **Elegir herramienta**: clic en su hexágono, en el anillo de abajo a la izquierda de la operación.
- **Usar la herramienta**: clic izquierdo, o mantenerlo y arrastrar (cada herramienta abajo).
- **Agarrar** (pinzas): mantén el clic izquierdo.
- **Healing Touch**: mantén el clic derecho y dibuja una estrella.
- **Pausa**: el botón lateral de atrás del mouse (si no tiene botones laterales, P).
- **Los otros botones que pide el juego**: el clic derecho es B, el botón de en medio es Z y el
  lateral de adelante es C (por ejemplo, Z y C cambian la dificultad en el menú de episodios).

Los tutoriales explican el mouse en lugar del Wii Remote (después de reiniciar el juego una vez
elegido el modo). Hay otras dos formas que se suman al mouse: **mouse + teclas** (las teclas 1 a 8
eligen las herramientas, en el sentido del reloj desde la de arriba, y Espacio sostenido agarra) y
**mouse + control** (su palanca elige las herramientas, como el Nunchuk). La pantalla de Controles
del launcher cambia las teclas y los botones.

Cómo se usa cada herramienta:

| Herramienta | Con el mouse |
|---|---|
| Gel antibiótico | Mantén el clic izquierdo y pinta sobre la zona |
| Bisturí | Mantén el clic izquierdo y traza sobre la línea punteada |
| Sutura | Mantén el clic izquierdo y ve de un lado a otro de la herida |
| Pinzas | Apunta a la pieza, mantén el clic izquierdo para agarrarla, sácala y suéltala sobre la bandeja |
| Drenaje | Mantén el clic izquierdo sobre la sangre |
| Láser | Mantén el clic izquierdo sobre el objetivo |
| Jeringa | Haz clic en el medicamento para llenarla y luego mantén el clic izquierdo donde va |
| Ultrasonido | Elígelo, haz clic derecho para encenderlo y muévelo sobre la zona |
| Lupa | Haz clic en la zona para verla de cerca |
| Venda | Haz clic en la herida ya cerrada |
| Healing Touch | Mantén el clic derecho y dibuja una estrella |

#### Los movimientos del Wii

Lo que en el Wii se hace moviendo los controles, aquí con el mouse, o con las teclas de *Mouse y
teclas* (ahí el puntero sigue siendo el mouse):

| En el Wii | Solo mouse | Mouse y teclas |
|---|---|---|
| Desfibrilador (1-8): empujar el Wii Remote y el Nunchuk hacia la pantalla para colocar las paletas | Mantén los dos botones y mueve el mouse hacia adelante | R |
| Desfibrilador: B y Z cuando el medidor llega a la marca | Mantén el clic derecho | Shift izquierdo y Q juntos |
| Girar el Wii Remote en la mano: fragmentos de hueso, los tornillos de la bomba (3-6) | Mantén el clic izquierdo sobre la pieza y gira la rueda | Mantén Espacio sobre la pieza y mantén Z o X |
| Jalar el Wii Remote hacia ti: los enchufes de la bomba (3-6) | Mantén el clic izquierdo sobre el enchufe, luego mantén también el clic derecho y mueve el mouse hacia atrás (hacia ti) | Mantén Espacio sobre el enchufe y presiona F |
| Healing Touch: mantener Z y B y dibujar una estrella | Mantén el clic derecho y dibuja | Mantén Shift izquierdo y Q y dibuja con el mouse |

Sigue sosteniendo mientras giras: si sueltas un fragmento de hueso, regresa a su lugar, lastima al
paciente y cuenta como fallo. El control gira hasta 80° a cada lado, y con eso alcanza para terminar
"From Overseas". R, F, Z y X no hacen nada más, y se cambian en el launcher, *Controles > Movimientos*; si los
ajustes del control usan alguna para otra cosa, sigue haciendo eso. Más sobre cada control en
[docs/STYLUS_MODE.md](docs/STYLUS_MODE.md).

### El launcher

Lo abre `Launcher.exe` (o `play.cmd`). Eliges tu disco, prepara el juego (extrae el disco, lo
traduce y lo compila, una sola vez) y juegas. *Cambiar de disco* pasa del disco de EE. UU. al
europeo y al revés; cuando los dos están preparados, cambiar es instantáneo. Todo lo que ajusta
también está en el menú F10 del juego ([launcher/README.md](launcher/README.md)). Cuando sale una
versión nueva, la ofrece: *Actualizar a la vX* la baja y la pone encima de esta (las partidas y los
ajustes se quedan), y la primera vez que abre la versión nueva, una ventana muestra sus novedades.
*Buscar versiones nuevas* en Opciones lo apaga.

| | |
|---|---|
| ![Listo para jugar](docs/images/launcher-ready-es.png) | ![Los dos discos](docs/images/launcher-discs-es.png) |
| ![Opciones, con el idioma del disco europeo](docs/images/launcher-options-es.png) | ![Teclas y botones del control](docs/images/launcher-controls-es.png) |

![Emparejando un Wii Remote real](docs/images/launcher-wii-es.png)

### Cómo jugar

Qué necesitas: tu disco como imagen (`.rvz`, `.iso`, `.wbfs`, `.wia`, `.ciso` o `.gcz`) o como carpeta
extraída con Dolphin, y unos 6 GB libres por disco. Descarga el paquete de tu computadora del
[release más nuevo](https://github.com/RodoLy/TraumaCenterSORecomp/releases):

| Computadora | Paquete |
|---|---|
| Windows, Intel o AMD | `TraumaCenterSO-v…-Windows-x64.zip` |
| Windows en ARM (Snapdragon) | `TraumaCenterSO-v…-Windows-arm64.zip` |
| Linux, Intel o AMD | `TraumaCenterSO-v…-Linux-x64.tar.xz` |
| Linux en ARM | `TraumaCenterSO-v…-Linux-arm64.tar.xz` |
| Mac con Apple Silicon | `TraumaCenterSO-v…-macOS-arm64.zip` |

**Windows** (necesita Microsoft Edge WebView2, que viene con Windows 10 y 11):

1. Descomprime el paquete en una carpeta corta, como `C:\TCSO` (la compilación crea nombres de
   archivo largos), que no sea una que OneDrive sincroniza. El descompresor de Windows tarda mucho
   con tantos archivos; `tar -xf TraumaCenterSO-v…-Windows-x64.zip -C C:\` en una terminal es mucho
   más rápido.
2. Abre `play.cmd`, elige tu disco, espera la primera preparación (varios minutos) y presiona
   *Jugar*.

**Linux y macOS** (todavía sin ventana de launcher; las opciones están en el menú F10 del juego):

1. Linux necesita los archivos de desarrollo de C y C++ del sistema (`sudo apt install
   build-essential`, o lo equivalente en tu sistema); macOS, las Command Line Tools de Apple
   (`play.sh` ofrece instalarlas).
2. Descomprime el paquete en una carpeta corta, como `~/TCSO`, y en una terminal ahí corre
   `./play.sh /ruta/a/tu/disco.rvz` (en macOS, `bash play.sh …` la primera vez). El juego se abre
   cuando termina de compilarse; después `./play.sh` solo lo juega. El `README.txt` del paquete
   tiene lo demás.

**Con [RecompLauncher](https://recomplauncher.com)**: instala el paquete, pide tu disco, compila el
juego y lo juega, con las opciones en la página del juego
([docs/RECOMPLAUNCHER.md](docs/RECOMPLAUNCHER.md)).

La configuración, las partidas y los registros están en `UserData`. Si el juego se detiene, la
ventana dice por qué; reporta ese mensaje con el archivo más nuevo de `UserData/Logs` (*Abrir el
registro más nuevo* en el launcher).

### Logros

El juego tiene [Recomp Achievements](https://recomplauncher.com/achievements), los logros de
RecompLauncher (no RetroAchievements). Funcionan cuando el juego se abre desde
[RecompLauncher](https://recomplauncher.com): RecompLauncher muestra cada logro, lo guarda en tu
perfil y lo pone en sus tablas de clasificación. Abierto de cualquier otra forma (el launcher del
juego, `play.cmd`, `play.sh`, un acceso directo), el juego se juega igual que siempre y no se
desbloquea nada.

La primera lista está en este repositorio, [achievements/traumacenter-usa.json](achievements/traumacenter-usa.json)
(disco de EE. UU.): un logro por cada capítulo terminado, del 1 al 6 de la historia (el 6 es ganar
el juego), el 7 (el capítulo de Nozomi Weaver) y los dos grupos de operaciones del capítulo X, más
un primer rango S, un primer rango XS y 200.000 puntos sumando los mejores puntajes, y una tabla
por capítulo (sus mejores puntajes sumados). El propio juego le avisa a RecompLauncher cuando se
termina un capítulo o se guarda un resultado (eventos de código, a partir de la bandera y el mejor
resultado que el juego guarda al terminar un episodio), así que un logro solo se desbloquea en el
momento en que se juega; lo que una partida cargada ya tiene se envía como "ya lo tenía" y nunca
cuenta como Ranked. RecompLauncher hospeda la lista, así que puede crecer o
corregirse sin una versión nueva del port.

**Solo los trucos de verdad harían que un logro cuente como Casual**, y este port no tiene
ninguno, así que todos los logros cuentan en las tablas (Ranked). Las opciones de imagen (pantalla
ancha, escenas dibujadas, resolución), las formas de jugar (mouse, teclas, control, un Wii Remote
real), las opciones de comodidad (saltar el inicio y la apertura, la pregunta para saltar la
historia, el texto rápido, mantener el clic para leer, pausar en segundo plano) y el avance rápido
nunca lo hacen.

### Cómo está hecho

- **El mapa de funciones** ([docs/FUNCTION_MAP.md](docs/FUNCTION_MAP.md)):
  `config/RKDEEB/symbols.txt` nombra y mide cada función del juego, con las del SDK de Nintendo
  nombradas por firma. El mapa del disco europeo se empareja con él
  ([docs/EUROPEAN_DISC.md](docs/EUROPEAN_DISC.md)).
- **El runtime nativo** ([docs/NATIVE_RUNTIME.md](docs/NATIVE_RUNTIME.md)): WiiCompiled corre el
  juego traducido y reemplaza el hardware con código nativo. `wiicompiled/` le dice dónde guarda
  este juego lo que busca, y `patches/wiicompiled/` agrega lo que este juego necesita: las esperas,
  los controles con mouse, la pantalla ancha, el segundo disco, el interruptor del launcher.
- **Los paquetes**: un workflow de GitHub por sistema compila el runtime una vez
  (`.github/workflows/package-*.yml`, con los parches de `patches/wiicompiled/series.txt`), y
  `packaging/windows/play.ps1` o `packaging/unix/play.sh` compila el juego en la computadora de
  quien juega, desde su disco. El workflow *Release* pone los cinco paquetes en un release borrador.
- **Cómo está armado el juego**, para mods ([docs/GAME_STRUCTURE.md](docs/GAME_STRUCTURE.md)): sus
  tareas, prioridades, fondos y texto, con las direcciones de los dos discos.
- **El plan** y lo que sigue: [docs/PLAN.md](docs/PLAN.md).

#### Para trabajar en él

Qué necesitas: Python 3.11 o más nuevo y tu disco.

```sh
pip install -r requirements-dev.txt
python3 tools/extract_system_files.py "Trauma Center - Second Opinion (USA).rvz"   # escribe orig/RKDEEB/sys/
python3 tools/check_disc.py                                                        # "OK: this is the target binary."
python3 -m pytest                                                                  # no necesita datos del juego
```

`orig/` nunca se sube. Muchas pruebas también revisan las tablas de direcciones contra tu propio
`main.dol` cuando `TC_SO_DOL` (y `TC_SO_EUROPE_DOL`) apuntan a él, y contra un clon de WiiCompiled
con `TC_SO_WIICOMPILED`.

### Gracias

- [WiiCompiled](https://github.com/patchzyy/wiicompiled), el recompilador y runtime sobre el que
  está hecho este port, y [aurora](https://github.com/encounter/aurora), sus gráficos.
- [decomp-toolkit](https://github.com/encounter/decomp-toolkit), y la base de firmas de Dolphin
  para los nombres del SDK.
- Las fuentes del launcher: Noto Serif Display, Michroma y Barlow Semi Condensed (SIL Open Font
  License).
- Atlus, por el juego. Este es un proyecto de fans no oficial, sin relación con Atlus, Sega ni
  Nintendo ni respaldado por ellas.

### Licencia

GPL-3.0 (ver [LICENSE](LICENSE)). La licencia cubre solo el código de este repositorio; no otorga
nada sobre el juego. Las capturas muestran el juego corriendo en este port, desde el disco propio
del autor.

La biblioteca de logros de `third_party/RecompAchievements` tiene su propia licencia, la Recomp
Achievements License 1.0 ([su LICENSE](third_party/RecompAchievements/LICENSE)), que deja a un
juego de código abierto usarla con la licencia del propio juego, y trae rcheevos y cJSON con la
licencia MIT. Los paquetes traen las tres en `licenses/`.
