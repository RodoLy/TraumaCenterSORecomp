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
window.

**Options and controls.** Every option is a line of `UserData\Config.toml`, the same ones F10
changes inside the game; they all start as the original game. The keys go to
`UserData\keyboard_bindings.dat` and the controller buttons to `[controller]` in `Config.toml`
(the formats are described in `host/launcher.cpp`). The game language only shows with the European
disc, the only one that has other languages.

**Wii Remote.** *How you play: WII REMOTE* turns on real Wii Remotes (`[controller] wii_remotes`);
the controls screen then pairs one with Windows the way the game does (Bluetooth inquiry, the PIN
the remote expects, its HID service turned on). Paired with the red SYNC button, Windows keeps it.

**Open the game directly.** With that option on, `Launcher.exe` checks the game and starts it
without showing its window; the window shows when the game needs preparing, when something fails,
or when Shift is held as it opens. F10 > Graphics inside the game turns it off.

**Try the page in a browser.** Open `web/index.html`: without the program around it the page
pretends to prepare and to pair, so the design can be looked at and clicked through.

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
disco sobre la ventana.

**Opciones y controles.** Cada opción es una línea de `UserData\Config.toml`, las mismas que cambia
F10 dentro del juego; todas empiezan como el juego original. Las teclas van a
`UserData\keyboard_bindings.dat` y los botones del control a `[controller]` en `Config.toml`. El
idioma del juego solo aparece con el disco europeo, el único que trae otros idiomas.

**Wii Remote.** *Cómo se juega: WII REMOTE* activa los Wii Remote reales; la pantalla de controles
empareja uno con Windows como lo hace el juego. Emparejado con el botón rojo SYNC, Windows lo
recuerda.

**Abrir el juego directo.** Con esa opción, `Launcher.exe` revisa el juego y lo abre sin mostrar su
ventana; la ventana aparece cuando hay que preparar el juego, cuando algo falla o si mantienes Shift
al abrirlo. Se quita dentro del juego en F10 > Graphics.

**Probar la página en un navegador.** Abre `web/index.html`: sin el programa alrededor, la página
finge que prepara y que empareja, para poder ver el diseño y probarlo.

**Compilar.** En CI, el workflow del paquete corre `build.ps1 -Package <carpeta>`. A mano, desde un
paquete: `powershell -File launcher\build.ps1 -Package C:\TCSO`.
