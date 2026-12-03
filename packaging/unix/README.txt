Trauma Center: Second Opinion - native build for Linux and macOS
=================================================================

Español abajo.

This package has no game in it. It builds the game on your computer from your own disc
(RKDEEB, the USA release, or RKDP01, the European one), with WiiCompiled's runtime and no
emulator. You can keep both discs. Only the European disc has other languages (Spanish,
French, German, Italian).

THIS IS A TEST BUILD, and the first one for Linux and macOS: expect rough edges. There is no
launcher window here yet: play.sh does the work, and the game's options are in its F10 menu.

What you need
-------------
- Your disc image (.rvz, .iso, .wbfs, .wia, .ciso or .gcz), the same one Dolphin plays, or a folder
  you extracted with Dolphin (the one with sys/main.dol, sys/fst.bin and files/).
- About 6 GB free for each disc: the extracted disc and the build.
- Linux: your system's C and C++ development files (the package brings its own compiler,
  which still needs them):
    Debian, Ubuntu, Mint:  sudo apt install build-essential
    Fedora:                sudo dnf install gcc-c++ glibc-devel
    Arch, SteamOS:         sudo pacman -S base-devel
  and a graphics driver with Vulkan.
- macOS (Apple Silicon): Apple's Command Line Tools. If they are missing, play.sh opens
  Apple's installer; install them and run play.sh again.

How to play
-----------
1. Unpack the package somewhere with a short path, like ~/TCSO.
2. Open a terminal in that folder and run:
       ./play.sh /path/to/your/disc.rvz
   (On macOS, if the file was downloaded: bash play.sh /path/to/your/disc.rvz)
3. It extracts the disc (once, a few minutes), translates the game (under a minute) and
   compiles it (a while the first time; much less after that). Then the game starts.
4. After that, ./play.sh alone plays the same disc. ./play.sh with the other disc changes
   to it; ./play.sh --id RKDEEB or --id RKDP01 goes back to one you used before.

./play.sh --help lists the rest (--rebuild builds everything again).

New versions: ./play.sh says in the terminal when one is out. To update, unpack the new
package over this folder: UserData (settings, saves) stays, and the game is built again once.

Controls (the mouse is the Wii Remote's pointer)
-------------------------------------------------
Mouse only, like the DS stylus: left click is A (hold it to grab, like A+B), right click is B,
the middle button is Z, the side buttons are C and +, and clicking a tool's hexagon picks the
tool. F10 opens the menu with every option: how you play (mouse only, mouse and keys, mouse
and a controller), the picture, the language (European disc) and more.

Where things are
----------------
- UserData/Config.toml   the settings (also changed in the F10 menu)
- UserData/NAND          your saves
- UserData/Logs          the logs, to send with a report
- Game/USA, Game/Europe  the built game (Game/USA.app and Game/Europe.app on macOS)

Not tested yet: macOS, Linux on ARM, and a real Wii Remote on Linux. On macOS a real Wii
Remote has to be paired in the system's Bluetooth settings first.

The game is Atlus's; this package is an unofficial fan project and has none of its files.
Its source: https://github.com/RodoLy/TraumaCenterSORecomp


-----------------------------------------------------------------------------------------
Español
-----------------------------------------------------------------------------------------

Este paquete no trae el juego. Lo compila en tu computadora desde tu propio disco (RKDEEB,
el de EE. UU., o RKDP01, el europeo), con el runtime de WiiCompiled y sin emulador. Puedes
tener los dos discos. Solo el disco europeo trae otros idiomas (español, francés, alemán,
italiano).

ES UNA VERSIÓN DE PRUEBA, y la primera para Linux y macOS. Aquí todavía no hay ventana de
launcher: play.sh hace el trabajo, y las opciones del juego están en su menú F10.

Qué necesitas
-------------
- Tu imagen del disco (.rvz, .iso, .wbfs, .wia, .ciso o .gcz), la misma con la que juegas en
  Dolphin, o una carpeta extraída con Dolphin (la que tiene sys/main.dol, sys/fst.bin y files/).
- Unos 6 GB libres por disco: el disco extraído y la compilación.
- Linux: los archivos de desarrollo de C y C++ de tu sistema (el paquete trae su compilador,
  que igual los necesita):
    Debian, Ubuntu, Mint:  sudo apt install build-essential
    Fedora:                sudo dnf install gcc-c++ glibc-devel
    Arch, SteamOS:         sudo pacman -S base-devel
  y un controlador de gráficos con Vulkan.
- macOS (Apple Silicon): las Command Line Tools de Apple. Si faltan, play.sh abre el
  instalador de Apple; instálalas y vuelve a correr play.sh.

Cómo jugar
----------
1. Descomprime el paquete en una ruta corta, como ~/TCSO.
2. Abre una terminal en esa carpeta y corre:
       ./play.sh /ruta/a/tu/disco.rvz
   (En macOS, si el archivo se descargó: bash play.sh /ruta/a/tu/disco.rvz)
3. Extrae el disco (una vez, unos minutos), traduce el juego (menos de un minuto) y lo compila
   (un rato la primera vez; mucho menos después). Luego se abre el juego.
4. Después, ./play.sh solo juega el mismo disco. ./play.sh con el otro disco cambia a ese;
   ./play.sh --id RKDEEB o --id RKDP01 regresa a uno que ya usaste.

./play.sh --help muestra lo demás (--rebuild compila todo otra vez).

Versiones nuevas: ./play.sh avisa en la terminal cuando sale una. Para actualizar, desempaca el
paquete nuevo encima de esta carpeta: UserData (ajustes, partidas) se queda, y el juego se
compila otra vez una sola vez.

Controles (el mouse es el puntero del Wii Remote)
--------------------------------------------------
Solo mouse, como el stylus del DS: clic izquierdo es A (mantenlo para agarrar, como A+B),
clic derecho es B, el botón de en medio es Z, los botones laterales son C y +, y hacer clic
en el hexágono de una herramienta la elige. F10 abre el menú con todas las opciones: cómo se
juega (solo mouse, mouse y teclas, mouse y control), la imagen, el idioma (disco europeo) y más.

Dónde está cada cosa
--------------------
- UserData/Config.toml   la configuración (también se cambia en el menú F10)
- UserData/NAND          tus partidas
- UserData/Logs          los registros, para mandar con un reporte
- Game/USA, Game/Europe  el juego compilado (Game/USA.app y Game/Europe.app en macOS)

Sin probar todavía: macOS, Linux en ARM y un Wii Remote real en Linux. En macOS, un Wii Remote
real se empareja primero en la configuración de Bluetooth del sistema.

El juego es de Atlus; este paquete es un proyecto de fans no oficial y no trae ninguno de sus
archivos. Su código: https://github.com/RodoLy/TraumaCenterSORecomp
