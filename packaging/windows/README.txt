Trauma Center: Second Opinion - native PC build (Windows)
=========================================================

Español abajo.

This package has no game in it. It builds the game on your computer from your own disc
(RKDEEB, the USA release, or RKDP01, the European one), with WiiCompiled's runtime and no
emulator. You can keep both discs and change between them in the launcher. Only the
European disc has other languages (Spanish, French, German, Italian); the launcher's
Options show them when that disc plays. With the European disc the game runs, for now,
without the port's start-up mods.

THIS IS A TEST BUILD. Expect rough edges.

What you need
-------------
- Your disc image (.rvz, .iso, .wbfs, .wia, .ciso or .gcz), the same one Dolphin plays. A folder
  you already extracted with Dolphin (the one with sys\main.dol, sys\fst.bin and files\)
  works too.
- About 6 GB free for each disc: the extracted disc and the build.
- A short folder for this package, like C:\TCSO: the build makes long file names. Not a
  folder OneDrive keeps in sync.

How to play
-----------
1. Unzip the package to C:\TCSO (or another short folder).
2. Double click play.cmd (or Launcher.exe): the launcher opens.
3. Choose your disc with "Find disc..." (or drop it on the window).
4. It extracts the disc (once, a few minutes), translates the game (under a minute) and
   compiles it (a while the first time; much less after that). Then press Play.

To play the other disc, press "Change disc" and choose it. Each disc is built into its
own folder (Game\USA, Game\Europe), so once both are prepared, changing is instant.

Settings, saves and logs are in UserData\. The discs are remembered in
UserData\discs.txt. The launcher's "Prepare again" (or play.cmd -Rebuild) builds
everything again; play.cmd -Game RKDP01 plays the European disc without the launcher.

New versions: when one is out, the launcher offers "Update to vX". It downloads the new
package from GitHub and puts it over this folder; UserData stays. Then the game is prepared
again, once, and the files the new version no longer has are removed. The same happens when
you unzip a new package over this folder yourself. "Look for new versions" in Options turns
this off.

If the game stops, the window says why. Please report that message and the newest file
in UserData\Logs (the launcher's "Open the newest log").

Controls: with no real Wii Remote, the game gets an emulated Wii Remote with a Nunchuk.
The mouse is the pointer, left click A, right click B. In the launcher's Options choose
how you play: mouse only (click a tool to pick it), mouse and keys, or mouse and a
controller; its Controls screen changes the keys and buttons. "WII REMOTE" uses a real
one, which the Controls screen pairs with Windows.

Snapdragon X laptops: update the graphics driver first (Snapdragon Control Panel in the
Microsoft Store, or your laptop maker's support app). The game uses Direct3D 12 by default.


Trauma Center: Second Opinion - versión nativa para PC (Windows)
================================================================

Este paquete no trae el juego. Lo compila en tu computadora desde tu propio disco
(RKDEEB, la versión de Estados Unidos, o RKDP01, la europea), con el runtime de WiiCompiled y
sin emulador. Puedes tener los dos discos y cambiar entre ellos en el launcher. Solo el disco
europeo trae otros idiomas (español, francés, alemán, italiano); las Opciones del launcher los
muestran cuando se juega ese disco. Con el disco europeo el juego corre, por ahora, sin los
mods de arranque del port.

ESTA ES UNA VERSIÓN DE PRUEBA. Puede tener detalles.

Qué necesitas
-------------
- Tu imagen del disco (.rvz, .iso, .wbfs, .wia, .ciso o .gcz), la misma con la que juegas en
  Dolphin. También sirve una carpeta que ya hayas extraído con Dolphin (la que tiene
  sys\main.dol, sys\fst.bin y files\).
- Unos 6 GB libres por disco: el disco extraído y la compilación.
- Una carpeta corta para este paquete, como C:\TCSO: la compilación crea nombres de
  archivo largos. Que no sea una carpeta que OneDrive sincroniza.

Cómo jugar
----------
1. Descomprime el paquete en C:\TCSO (u otra carpeta corta).
2. Doble clic en play.cmd (o en Launcher.exe): se abre el launcher.
3. Elige tu disco con "Buscar disco..." (o suéltalo sobre la ventana).
4. Extrae el disco (una sola vez, unos minutos), traduce el juego (menos de un minuto) y lo
   compila (un rato la primera vez; mucho menos después). Luego presiona Jugar.

Para jugar el otro disco, presiona "Cambiar de disco" y elígelo. Cada disco se compila en su
propia carpeta (Game\USA, Game\Europe), así que cuando los dos están preparados, cambiar es
instantáneo.

La configuración, las partidas y los registros están en UserData\. Los discos se recuerdan
en UserData\discs.txt. "Volver a preparar" del launcher (o play.cmd -Rebuild) compila todo
otra vez; play.cmd -Game RKDP01 juega el disco europeo sin el launcher.

Versiones nuevas: cuando sale una, el launcher ofrece "Actualizar a la vX". Baja el paquete
nuevo de GitHub y lo pone encima de esta carpeta; UserData se queda. Después el juego se
prepara otra vez, una sola vez, y se borran los archivos que la versión nueva ya no trae. Lo
mismo pasa si tú descomprimes un paquete nuevo encima de esta carpeta. "Buscar versiones
nuevas" en Opciones lo apaga.

Si el juego se detiene, la ventana dice por qué. Reporta ese mensaje y el archivo más nuevo
de UserData\Logs ("Abrir el registro más nuevo" en el launcher).

Controles: sin un Wii Remote real, el juego recibe un Wii Remote con Nunchuk emulado. El
mouse es el puntero, clic izquierdo A, clic derecho B. En las Opciones del launcher eliges
cómo se juega: solo mouse (clic en una herramienta para elegirla), mouse y teclas, o mouse y
control; su pantalla de Controles cambia las teclas y los botones. "WII REMOTE" usa uno real,
que la pantalla de Controles empareja con Windows.

Laptops Snapdragon X: primero actualiza el controlador gráfico (Snapdragon Control Panel en
la Microsoft Store, o la app de soporte del fabricante). El juego usa Direct3D 12.
