# Stylus mode / Modo stylus

[Español](#español) · [English](#english)

---

## Español

### Qué es

Trauma Center: Second Opinion es la versión para Wii de *Trauma Center: Under the Knife* de DS. En DS
todo se hacía con el stylus: tocar un ícono para cambiar de herramienta, arrastrar para cortar o
suturar, tocar para el láser y dibujar una estrella para el Healing Touch. En Wii, el stick del Nunchuk
elige la herramienta en un menú circular de ocho direcciones y el Wii Remote la usa, con algunas
acciones nuevas que piden mover los controles.

El **modo stylus** devuelve el juego a la forma del DS en una PC: **todo se hace con el puntero del
mouse y el clic**, sin stick y sin gestos. Los textos que explican los controles del Wii se cambian por
otros que explican el mouse.

El port tendrá dos modos, elegibles en F10 y en `UserData\Config.toml`:

| Modo (F10 → Controller settings → Controls, o `[controls] mode` en Config.toml) | Controles |
|---|---|
| **Solo mouse** (`mouse`) | Como el stylus de DS: clic en una herramienta para elegirla, clic sostenido para agarrar, clic derecho sostenido para el Healing Touch |
| **Mouse y teclado** (`mouse_keys`) | El mouse apunta y hace clic; las teclas 1 a 8 eligen herramientas (en el sentido del reloj desde la de arriba), Espacio agarra, Shift izquierdo es B y Q es Z (las dos juntas: el Healing Touch) |
| **Mouse y control** (`mouse_controller`) | El mouse apunta y hace clic; el stick del control elige herramientas y sus botones hacen lo demás, como el Nunchuk |

En los tres, lo del mouse funciona siempre; el modo agrega las teclas y decide qué instrucciones
muestra el juego (cuando estén los textos).

### Cada acción del Wii y su equivalente en modo stylus

| Acción en el Wii | Cómo se hace en el Wii | Modo stylus | Estado |
|---|---|---|---|
| Elegir herramienta | Stick del Nunchuk hacia una de las 8 direcciones | Clic sobre su hexágono del menú (como tocar el ícono en DS) | Hecho |
| Bisturí, sutura, gel, drenaje, láser, jeringa (aplicar) | Apuntar y apretar o mantener A | Clic o clic sostenido y arrastrar | Hecho (es el A de siempre) |
| Pinzas (agarrar) | Apretar A y B a la vez, como pellizcando | Mantener el clic: en una operación B se suma al instante (a los dos cuadros si el juego pregunta algo); fuera de ellas, a la décima de segundo | Hecho (issues #16 y #17) |
| Healing Touch | Mantener Z y B y dibujar una estrella | Mantener el clic derecho y dibujar la estrella (a los 0.3 s se suma Z) | Hecho, por probar |
| Desfibrilador | Empujar el Wii Remote y el Nunchuk hacia la pantalla; luego B y Z cuando el medidor llega al nivel | Los dos botones apretados y el mouse movido hacia adelante colocan las paletas (se simula el empujón); luego mantener el clic derecho descarga (B + Z) | Hecho, por probar en el juego |
| Girar fragmentos de hueso | Girar el Wii Remote en la mano | Mantener el clic izquierdo sobre el fragmento y girar la rueda: 15° por paso, hasta 80° a cada lado; al soltar, el control vuelve a quedar derecho. Con el teclado, Z y X lo giran a 120° por segundo, si los ajustes del control no usan esas teclas. Hay que seguir sosteniendo: soltar un fragmento lo regresa a su lugar y cuenta como fallo | Hecho; con esto se terminó "From Overseas" (issue #7) |
| Jalar hacia ti (enchufes de la bomba, 3-6) | Jalar el Wii Remote hacia el jugador con las pinzas cerradas | Mantener el clic izquierdo sobre el enchufe, luego también el derecho, y mover el mouse 30 hacia atrás: el clic izquierdo sigue sosteniendo con las pinzas. Con el teclado, F (y R empuja, para el desfibrilador) | Hecho, por probar en el juego |
| Pausa | Botón + | Botón lateral del mouse, o Esc | Hecho (botón lateral) |
| Menús, diálogos | Apuntar y A | Clic | Hecho |

Las acciones «por hacer» se confirman jugando: hay que ver en qué operación aparece cada una y qué lee
el juego exactamente (botones, acelerómetro o la cámara del Wii Remote) antes de simularla.

### Cómo se simula cada cosa

Todo vive en el Wii Remote virtual de WiiCompiled (`emulated_remote_host.cpp`), que ya traduce el mouse
a un Wii Remote con Nunchuk. El modo stylus solo cambia **qué** le manda al juego:

- **Herramientas:** el menú circular está siempre en el mismo lugar (centro en (100, 387) de la imagen
  de 640×480). Un clic sobre un hexágono empuja el stick hacia él en lugar de apretar A.
- **Pellizco:** un clic sostenido suma B a A. Fuera de las operaciones B llega a la décima de segundo,
  así un clic rápido sigue siendo solo A y los menús no cambian. Dentro de una operación (mientras las
  herramientas están fuera: corre la tarea itfToolPointerCalc del juego, `trauma-center-forceps-at-once.patch`
  y `trauma-center-operation-by-tools.patch`) B llega junto con A, como al apretar los dos en un Wii Remote:
  cualquier espera hacía que las pinzas se cerraran tarde sobre lo que se mueve, como los pedazos de Triti
  o los cristales (issue #16). Solo mientras el juego pregunta algo (su caja de preguntas, Y_DialogProc, o
  la pantalla de la operación fallida, OpeDirectFailed; `trauma-center-pinch-at-once.patch`) B espera dos
  cuadros, que bastan para que la pregunta tome el clic como A y no como el "no" de B (issue #17).
- **Regreso del empujón y del jalón:** al soltar, cada empujón o jalón (mouse o teclas R y F) hace el
  movimiento contrario, así el control vuelve a donde estaba; mientras regresa no empieza otro
  (`trauma-center-pull-comes-back.patch`). Antes, jalar varias veces seguidas iba sumando y el enchufe de
  la 3-6 podía salirse de la pantalla (issue #14).
- **Gestos de movimiento:** el Wii Remote virtual envía acelerómetro fijo («en reposo»). Para el
  desfibrilador (`trauma-center-defibrillator-push.patch`, `runtime/include/trauma_center_push.h`),
  con los dos botones apretados y el mouse movido 30 unidades hacia adelante, los dos controles leen
  un empujón: 0.1 s acelerando hacia la pantalla (−2.2 g en el eje Y de los dos acelerómetros) y
  0.1 s frenando (+2.2 g), con los ejes y signos del Wii Remote emulado de Dolphin; y la cámara ve
  las dos luces de la barra hasta 1.5 veces más separadas, como un control que se acerca. Mientras
  los dos botones están apretados no son A ni B y el puntero se queda donde estaba. Para los fragmentos de hueso (`trauma-center-bone-twist.patch`, `runtime/include/trauma_center_twist.h`),
  la rueda gira el Wii Remote emulado en la mano mientras el clic izquierdo sostiene el fragmento:
  la cámara ve las dos luces de la barra girar al revés alrededor de su centro (así el puntero no se
  mueve) y en el acelerómetro la gravedad pasa de Z a X, como en el Wii Remote emulado de Dolphin.
  Se gira hasta 80° a cada lado, a 360° por segundo, y vuelve a quedar derecho al soltar. Z y X
  lo giran también (a 120° por segundo); una tecla que los ajustes del control usen para otra cosa
  no gira nada, así que el teclado juega igual que antes.
- **Puntero exacto:** el puntero se calcula sobre la imagen 4:3 y no sobre toda la ventana. La
  corrección fina sale de comparar en el registro la posición que se manda con la que calcula el juego.

### Los textos

Las líneas de los tutoriales que nombran botones del Wii Remote, o que piden moverlo, se cambian
según el modo elegido cuando el juego las lee del disco (`trauma-center-control-texts.patch`,
`trauma-center-more-control-texts.patch`,
`runtime/src/hle/game_mods/trauma_center_control_texts.cpp`). Los botones:

| Dónde | Qué dice el juego | Solo mouse | Mouse y teclado | Mouse y control |
|---|---|---|---|---|
| Pinzas (operación 1-1) | A y B | mantener el clic izquierdo | Espacio o el clic izquierdo | sin cambio |
| Ultrasonido (1-2) | B | clic derecho | Shift izquierdo | sin cambio |
| Lupa (1-5) | A | clic | clic | sin cambio |
| Desfibrilador (1-8) | B y Z juntos | mantener el clic derecho | Shift izquierdo y Q | B y LT (L2) |
| Healing Touch (2-3) | Z, luego B | mantener el clic derecho | Q, luego Shift izquierdo | LT (L2), luego B |
| Menú de episodios | Z o C para la dificultad | botón de en medio o lateral | Q o E | LT o RT (L2/R2) |

Los movimientos del Wii (con el control, el mouse los sigue haciendo, así que dice lo mismo que con el
mouse):

| Dónde | Qué dice el juego | Solo mouse y mouse y control | Mouse y teclado |
|---|---|---|---|
| Desfibrilador (1-8), las paletas | moverlas hacia el paciente | los dos botones y el mouse hacia adelante | R |
| Desfibrilador, la descarga | los dos botones | el botón derecho | Shift izquierdo y Q (con control: B y LT) |
| Tornillos de la bomba (3-6) | girarlos con el bisturí | clic sostenido y la rueda | Espacio, y Z o X |
| Enchufes de la bomba (3-6) | jalarlos hacia ti y meterlos en otro lado | agarrar, sumar el botón derecho y el mouse hacia atrás; meterlo con el mouse hacia adelante | Espacio y F; R para meterlo |
| Fragmentos de hueso ("From Overseas") | girarlos | sin soltar, la rueda | Espacio, y Z o X |

Con los dos discos: el de EE. UU. (inglés) y el europeo, en sus cinco idiomas (inglés, francés,
alemán, italiano y español, en `msg_ope_xx.pak` y `explanation_xx.bm2`, escritos en Windows-1252 como
su texto). En el disco europeo el ultrasonido se activa con A, así que ahí la línea dice "clic".
La herramienta lee los dos discos: `python tools/control_texts.py <EE. UU.>/files <Europa>/files`.

Cada línea nueva es igual o más corta que la original (se rellena con espacios), así que los archivos
no cambian de tamaño. El texto del juego no está en el repositorio: la tabla guarda la posición, el
largo y un hash de cada línea, y antes de cambiarla se revisa ese hash contra el disco.
`tools/control_texts.py` vuelve a generar la tabla desde el disco. Los textos se leen al iniciar el
juego, así que un cambio de modo se ve en ellos después de reiniciar.

Falta: la imagen de ayuda de controles de la pausa (`pause/i_allcon_help01.tpx`) es una textura, no
texto.

### Con un Wii Remote real

WiiCompiled ya sabe conectar Wii Remotes reales por Bluetooth y pasárselos al juego tal cual, como en
un Wii, con su Nunchuk. El juego los lee igual que en la consola.

1. F10 > Controller settings > "Wii Remote setup (Bluetooth)": marcar "Use Wii Remotes" y reiniciar
   el juego.
2. "Pair a Wii Remote" y presionar el botón rojo SYNC (o 1 y 2). Si el menú pide emparejarlo desde
   Windows, se hace en la configuración de Bluetooth del sistema y luego se presiona cualquier botón.
3. Para el puntero hace falta una barra de sensores: la del Wii conectada a la corriente, una USB o
   una DolphinBar. En el mismo menú se elige si está arriba o abajo de la pantalla y la sensibilidad.

Conviene conectarlo antes de abrir el juego: mientras no hay un Wii Remote real, el primer jugador
usa el control emulado (el mouse), y un Wii Remote que llega con el juego ya abierto espera a que se
libere un lugar. Si al iniciar el juego hay un Wii Remote real en el primer jugador, los textos de
los tutoriales se quedan como los originales, porque ya nombran sus botones
(`trauma-center-real-wii-remote-texts.patch`).

Un Wii Remote real juega solo: mientras está en el primer jugador, el mouse, el teclado y el control
no se usan, porque son del Wii Remote emulado. En F10, la opción "Controls" se apaga y lo explica, y
debajo de "Use Wii Remotes" se avisa (`trauma-center-real-wii-remote-plays-alone.patch`).

## English

### What it is

Trauma Center: Second Opinion is the Wii version of the DS game *Trauma Center: Under the Knife*. On
the DS everything was done with the stylus: tap an icon to switch tools, drag to cut or stitch, tap for
the laser and draw a star for the Healing Touch. On the Wii, the Nunchuk's stick picks the tool from an
eight-way radial menu and the Wii Remote wields it, with a few new actions that ask you to move the
controllers.

**Stylus mode** brings the game back to the DS's way on a PC: **everything with the mouse pointer and
the click**, with no stick and no gestures. The lines that explain the Wii's controls are replaced
with ones that explain the mouse.

The port will have two modes, chosen in F10 and in `UserData\Config.toml`:

| Mode (F10 → Controller settings → Controls, or `[controls] mode` in Config.toml) | Controls |
|---|---|
| **Mouse only** (`mouse`) | Like the DS stylus: click a tool to pick it, hold the click to grab, hold the right button for the Healing Touch |
| **Mouse and keyboard** (`mouse_keys`) | The mouse points and clicks; keys 1 to 8 pick tools (clockwise from the top one), Space grabs, Left Shift is B and Q is Z (both held: the Healing Touch) |
| **Mouse and controller** (`mouse_controller`) | The mouse points and clicks; the controller's stick picks tools and its buttons do the rest, like the Nunchuk |

In all three, the mouse always works; the mode adds the keys and decides which instructions the game
shows (once the texts are in).

### Every Wii action and its stylus-mode equivalent

| Action on the Wii | How it is done on the Wii | Stylus mode | Status |
|---|---|---|---|
| Pick a tool | Nunchuk stick toward one of 8 directions | Click its hexagon in the menu (like tapping the DS icon) | Done |
| Scalpel, sutures, gel, drain, laser, syringe (apply) | Point and press or hold A | Click, or hold the click and drag | Done (plain A) |
| Forceps (grab) | Press A and B together, a pinch | Hold the click: in an operation B joins A at once (after two frames while the game asks something); outside them, after a tenth of a second | Done (issues #16 and #17) |
| Healing Touch | Hold Z and B and draw a star | Hold the right button and draw the star (after 0.3 s Z joins B) | Done, to be tested |
| Defibrillator | Push the Wii Remote and Nunchuk toward the screen, then B and Z when the gauge reaches the mark | Both buttons held and the mouse moved forward place the paddles (the push is faked); then holding the right click shocks (B + Z) | Done, to be tried in the game |
| Turn bone fragments | Turn the Wii Remote in the hand | Hold the left click on the fragment and turn the wheel: 15° a notch, up to 80° each way; let go and the remote is straight again. On the keyboard, Z and X turn it 120° a second, if the controller settings do not use those keys. Keep holding: letting go of a fragment puts it back and counts as a miss | Done; "From Overseas" was finished with it (issue #7) |
| Pull toward you (the bomb's plugs, 3-6) | Pull the Wii Remote toward the player with the forceps closed | Hold the left click on the plug, then the right one too, and move the mouse 30 back: the left click keeps holding with the forceps. On the keyboard, F (and R pushes, for the defibrillator) | Done, to be tried in the game |
| Pause | + button | Mouse side button, or Esc | Done (side button) |
| Menus, dialogue | Point and A | Click | Done |

The "to do" actions are confirmed by playing: first see where each one appears and what exactly the
game reads (buttons, accelerometer or the Wii Remote's camera), then fake that.

### How each one is faked

Everything lives in WiiCompiled's emulated Wii Remote (`emulated_remote_host.cpp`), which already turns
the mouse into a Wii Remote with a Nunchuk. Stylus mode only changes **what** it sends the game:

- **Tools:** the radial menu always sits in the same place (center at (100, 387) of the 640×480
  picture). A click on a hexagon pushes the stick toward it instead of pressing A.
- **Pinch:** a held click adds B to A. Outside operations B comes after a tenth of a second, so a
  quick click is still A alone and menus are not affected. Inside an operation (while the tools are
  out: the game's itfToolPointerCalc task runs, `trauma-center-forceps-at-once.patch` and
  `trauma-center-operation-by-tools.patch`) B comes with A at once, as when both are pressed on a Wii
  Remote: any wait made the forceps close late on moving things, like Triti's pieces or the crystals
  (issue #16). Only while the game asks something (its question box, Y_DialogProc, or the failed
  operation's screen, OpeDirectFailed; `trauma-center-pinch-at-once.patch`) B waits two frames, enough
  for the question to take the click as A and not as B's "no" (issue #17).
- **Pushes and pulls come back:** when let go, each push or pull (the mouse, or the R and F keys)
  makes the opposite motion, so the remote ends where it was; while it comes back no new one starts
  (`trauma-center-pull-comes-back.patch`). Before, pulling several times in a row added up and the
  3-6 plug could leave the screen (issue #14).
- **Motion gestures:** the emulated remote sends a fixed accelerometer ("at rest"). For the
  defibrillator (`trauma-center-defibrillator-push.patch`, `runtime/include/trauma_center_push.h`),
  with both buttons held and the mouse moved 30 units forward, both controllers read a push: 0.1 s
  speeding up toward the screen (−2.2 g on both accelerometers' Y axis) and 0.1 s stopping
  (+2.2 g), with the axes and signs of Dolphin's emulated remote; and the camera sees the sensor
  bar's two lights up to 1.5 times further apart, like a remote coming nearer. While both buttons are
  held they are not A or B, and the pointer stays where it was. For bone fragments (`trauma-center-bone-twist.patch`, `runtime/include/trauma_center_twist.h`),
  the wheel turns the emulated Wii Remote in the hand while the left click holds the fragment: the
  camera sees the sensor bar's two lights turn the other way round its middle (so the pointer stays
  put) and on the accelerometer gravity moves from Z to X, as with Dolphin's emulated remote. It
  turns up to 80° each way, at 360° a second, and is straight again when let go. Z and X turn it
  too (120° a second); a key the controller settings use for anything else turns nothing, so the
  keyboard plays as before.
- **Exact pointer:** the pointer is computed over the 4:3 picture, not the whole window. The fine
  correction comes from comparing, in the log, the position sent with the one the game works out.

### The text

The tutorial lines that name the Wii Remote's buttons, or ask to move it, are swapped for the chosen
mode as the game reads them from the disc (`trauma-center-control-texts.patch`,
`trauma-center-more-control-texts.patch`,
`runtime/src/hle/game_mods/trauma_center_control_texts.cpp`). The buttons:

| Where | What the game says | Mouse only | Mouse and keyboard | Mouse and controller |
|---|---|---|---|---|
| Forceps (operation 1-1) | A and B | hold the left button | Space or the left button | unchanged |
| Ultrasound (1-2) | B | right button | Left Shift | unchanged |
| Magnifier (1-5) | A | click | click | unchanged |
| Defibrillator (1-8) | B and Z together | hold the right button | Left Shift and Q | B and LT (L2) |
| Healing Touch (2-3) | Z, then B | hold the right button | Q, then Left Shift | LT (L2), then B |
| Episode menu | Z or C for the difficulty | middle or side button | Q or E | LT or RT (L2/R2) |

The Wii's motions (with the controller the mouse still does them, so it says the same as the mouse):

| Where | What the game says | Mouse only, and mouse and controller | Mouse and keyboard |
|---|---|---|---|
| Defibrillator (1-8), the paddles | move them toward the patient | both buttons and the mouse forward | R |
| Defibrillator, the shock | both buttons | the right button | Left Shift and Q (with a controller: B and LT) |
| The bomb's screws (3-6) | turn them with the scalpel | hold the click and turn the wheel | Space, and Z or X |
| The bomb's plugs (3-6) | pull them toward you, push them in elsewhere | grab, add the right button and move the mouse back; forward to push it in | Space and F; R to push it in |
| Bone fragments ("From Overseas") | turn them | keep holding, turn the wheel | Space, and Z or X |

On both discs: the USA one (English) and the European one, in its five languages (English, French,
German, Italian and Spanish, in `msg_ope_xx.pak` and `explanation_xx.bm2`, written in Windows-1252
like its text). On the European disc the ultrasound is switched on with A, so there its line says
"click". The tool reads both discs: `python tools/control_texts.py <USA>/files <Europe>/files`.

Every new line is as long as the original or shorter (padded with spaces), so the files keep their
size. The game's text is not in the repository: the table keeps each line's position, length and a
hash, and the hash is checked against the disc before the line is changed. `tools/control_texts.py`
regenerates the table from the disc. The texts are read when the game starts, so a new mode shows in
them after a restart.

Still to do: the pause menu's controls help (`pause/i_allcon_help01.tpx`) is a picture, not text.

### With a real Wii Remote

WiiCompiled already connects real Wii Remotes over Bluetooth and hands them to the game as they are,
like a Wii does, Nunchuk included. The game reads them just as on the console.

1. F10 > Controller settings > "Wii Remote setup (Bluetooth)": tick "Use Wii Remotes" and restart the
   game.
2. "Pair a Wii Remote" and press the red SYNC button (or 1 and 2). If the menu asks to pair it in
   Windows, do it in the system's Bluetooth settings, then press any button on it.
3. The pointer needs a sensor bar: the Wii's own, plugged into power, a USB one or a DolphinBar. The
   same menu says whether it sits above or below the screen, and sets the sensitivity.

Connect it before starting the game: while no real Wii Remote is there, the first player uses the
emulated one (the mouse), and a Wii Remote that arrives with the game already running waits until a
place frees up. When the game starts with a real Wii Remote on the first player, the tutorial lines
stay the game's own, since they already name its buttons (`trauma-center-real-wii-remote-texts.patch`).

A real Wii Remote plays alone: while it is on the first player, the mouse, the keyboard and the
controller are not used, since they belong to the emulated Wii Remote. In F10 the "Controls" choice
is greyed out and says so, and a line under "Use Wii Remotes" warns about it
(`trauma-center-real-wii-remote-plays-alone.patch`).
