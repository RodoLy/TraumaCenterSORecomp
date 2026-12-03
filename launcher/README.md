# Launcher

[Español abajo](#español)

The window the package opens: choose your disc (the USA one, the European one, or both), prepare the
game (extract, translate, compile) and play, with the game's options, the controls and the Wii
Remote pairing in their own screens. Its look is the *Launcher de TCSO Recomp* design: a hospital
screen in the style of the game's own menus.

```
launcher/
  web/                the page: index.html, launcher.css, launcher.js
    fonts/            Noto Serif Display, Michroma, Barlow Semi Condensed (SIL Open Font License,
                      the OFL-*.txt next to them), cut down to the Latin letters the page uses
  host/launcher.cpp   the program: a window with Microsoft Edge WebView2 that shows the page
  host/launcher.rc    its icon (packaging/windows/TraumaCenterSO.ico)
  third_party/        OpenWebView2Loader (ISC) and the WebView2 headers (Microsoft, BSD-style)
  build.ps1           compiles Launcher.exe with the package's compiler and copies the page
```

It started as the launcher of the
[*Harvest Moon: Animal Parade* port](https://github.com/RodoLy/HarvestMoonAnimalParadeRecomp): the
same program around a new page, with the discs, the options and the Wii Remote of this game.

**How it works.** `Launcher.exe` opens `Launcher\index.html` in a WebView2 window (WebView2 comes
with Windows 10 and 11). The page sends messages (`play`, `chooseDisc`, `setOption`, …) and the
program answers with the game's state; the list of messages is at the top of `web/launcher.js` and
of `host/launcher.cpp`. To prepare the game the program runs `play.ps1 -NoStart`, the same script
`play.cmd` always ran, hidden, and turns its lines into the three steps on the page.

**The discs.** Both discs can be kept. `play.ps1` extracts each to `Disc\RKDEEB` or `Disc\RKDP01`
and builds it into `Game\USA` or `Game\Europe`; `UserData\discs.txt` remembers them and which one
plays. *Change disc* shows both: clicking the other one makes it the one that plays, and if it was
prepared before it opens at once, with nothing to compile. A disc image can also be dropped on the
window: the page takes the drop and sends the file with its message
(`postMessageWithAdditionalObjects`), and the program reads its path. Left to WebView2, a dropped
.rvz or .iso became a download.

**Options and controls.** Every option is a line of `UserData\Config.toml`, the same ones F10
changes inside the game; they all start as the original game. The keys go to
`UserData\keyboard_bindings.dat` and the controller buttons to `[controller]` in `Config.toml`
(the formats are described in `host/launcher.cpp`). The game language only shows with the European
disc, the only one that has other languages.

**Mods.** Their own screen: the start-up skips and the story ones, on both discs,
the same switches as F10 > Mods inside the game ([docs/QUALITY_OF_LIFE.md](../docs/QUALITY_OF_LIFE.md)).
All start off.

**Wii Remote.** *How you play: WII REMOTE* turns on real Wii Remotes (`[controller] wii_remotes`);
the controls screen then pairs one with Windows the way the game does (Bluetooth inquiry, the PIN
the remote expects, its HID service turned on). Paired with the red SYNC button, Windows keeps it.

**Open the game directly.** With that option on, `Launcher.exe` checks the game and starts it
without showing its window; the window shows when the game needs preparing, when something fails,
or when Shift is held as it opens. F10 > Graphics inside the game turns it off.

**New versions.** When the launcher opens, the page asks GitHub for the newest release
(`api.github.com/repos/RodoLy/TraumaCenterSORecomp/releases/latest`). If it is newer than
`version.txt`, the ready screen offers *Update to vX*. Chosen, the program runs
`update.ps1 -Version X`, which downloads this computer's package of that version (x64 or arm64, as
`Launcher.exe` is) to `.update\`, checks it and says `apply`; the launcher closes, the script copies
the package over the folder with `robocopy` and opens the launcher again (its log is
`UserData\Logs\update.log`). `UserData` is not in the package, so saves and settings stay, and
`build.txt` changes, so the game is prepared again. The first time the new version opens, a window
shows its notes: the bullets under `### What's new` (or `### Qué hay de nuevo`) of its release.
`[launcher] notes_seen` in `Config.toml` remembers which version's notes were shown. *Look for new
versions* in Options (`[launcher] check_updates`) turns all of it off; under RecompLauncher, which
updates the game itself, the launcher does not look.

**Try the page in a browser.** Open `web/index.html`: without the program around it the page
pretends to prepare and to pair, so the design can be looked at and clicked through.
`web/index.html#update` pretends a newer version is out, and choosing it shows the notes window.

**Build.** In CI the package workflow runs `build.ps1 -Package <package folder>`. By hand, from a
package: `powershell -File launcher\build.ps1 -Package C:\TCSO`.

---

## Español

La ventana que abre el paquete: eliges tu disco (el de EE. UU., el europeo o los dos), preparas el
juego (extraer, traducir, compilar) y juegas, con las opciones del juego, los controles y el
emparejamiento del Wii Remote en sus propias pantallas. Su aspecto es el diseño *Launcher de TCSO
Recomp*: una pantalla de hospital al estilo de los menús del juego.

Empezó como el launcher del port de *Harvest Moon: Animal Parade*: el mismo programa con una página
nueva, con los discos, las opciones y el Wii Remote de este juego.

**Cómo funciona.** `Launcher.exe` abre `Launcher\index.html` en una ventana de WebView2 (viene con
Windows 10 y 11). La página manda mensajes y el programa le contesta con el estado del juego; la
lista está al principio de `web/launcher.js` y de `host/launcher.cpp`. Para preparar el juego, el
programa corre `play.ps1 -NoStart`, oculto, y convierte sus líneas en los tres pasos de la página.

**Los discos.** Se pueden tener los dos. `play.ps1` extrae cada uno a `Disc\RKDEEB` o `Disc\RKDP01`
y lo compila en `Game\USA` o `Game\Europe`; `UserData\discs.txt` los recuerda junto con el que se
juega. *Cambiar de disco* muestra los dos: al hacer clic en el otro pasa a ser el que se juega, y si
ya estaba preparado se abre enseguida, sin compilar nada. También se puede soltar una imagen del
disco sobre la ventana: la página recibe el archivo y lo manda con su mensaje
(`postMessageWithAdditionalObjects`), y el programa lee su ruta. Si se dejaba a WebView2, un .rvz o
.iso soltado se volvía una descarga.

**Opciones y controles.** Cada opción es una línea de `UserData\Config.toml`, las mismas que cambia
F10 dentro del juego; todas empiezan como el juego original. Las teclas van a
`UserData\keyboard_bindings.dat` y los botones del control a `[controller]` en `Config.toml`. El
idioma del juego solo aparece con el disco europeo, el único que trae otros idiomas.

**Mods.** Tienen su propia pantalla: los saltos del arranque y los de la historia, en los
dos discos, las mismas casillas que F10 > Mods dentro del juego. Todos empiezan
apagados.

**Wii Remote.** *Cómo se juega: WII REMOTE* activa los Wii Remote reales; la pantalla de controles
empareja uno con Windows como lo hace el juego. Emparejado con el botón rojo SYNC, Windows lo
recuerda.

**Abrir el juego directo.** Con esa opción, `Launcher.exe` revisa el juego y lo abre sin mostrar su
ventana; la ventana aparece cuando hay que preparar el juego, cuando algo falla o si mantienes Shift
al abrirlo. Se quita dentro del juego en F10 > Graphics.

**Versiones nuevas.** Al abrir, la página pregunta a GitHub por el release más nuevo. Si es más
nuevo que `version.txt`, la pantalla de jugar ofrece *Actualizar a la vX*. Al elegirlo, el programa
corre `update.ps1 -Version X`, que baja el paquete de esa versión para esta computadora (x64 o
arm64, como `Launcher.exe`) a `.update\`, lo revisa y dice `apply`; el launcher se cierra, el
script copia el paquete encima de la carpeta con `robocopy` y abre el launcher otra vez (su registro
es `UserData\Logs\update.log`). `UserData` no viene en el paquete, así que las partidas y los
ajustes se quedan, y `build.txt` cambia, así que el juego se prepara otra vez. La primera vez que
abre la versión nueva, una ventana muestra sus novedades: las viñetas bajo `### What's new` (o
`### Qué hay de nuevo`) de su release. `[launcher] notes_seen` en `Config.toml` recuerda de qué
versión ya se mostraron. *Buscar versiones nuevas* en Opciones (`[launcher] check_updates`) lo apaga
todo; con RecompLauncher, que actualiza el juego por su cuenta, el launcher no busca.

**Probar la página en un navegador.** Abre `web/index.html`: sin el programa alrededor, la página
finge que prepara y que empareja, para poder ver el diseño y probarlo. `web/index.html#update`
finge que salió una versión nueva, y al elegirla muestra la ventana de novedades.

**Compilar.** En CI, el workflow del paquete corre `build.ps1 -Package <carpeta>`. A mano, desde un
paquete: `powershell -File launcher\build.ps1 -Package C:\TCSO`.
