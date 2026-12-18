# Comodidades / Quality of life

Cambios que no alteran el juego, solo lo hacen más cómodo en PC. Cada uno vive en su propio parche
dentro de `patches/wiicompiled/`, viene apagado para que el juego arranque como el original, y se
enciende desde F10 o desde `UserData/Config.toml`.

Changes that leave the game itself alone and only make it more comfortable on a PC. Each one lives
in its own patch in `patches/wiicompiled/`, starts off so the game starts like the original, and can
be turned on in F10 or in `UserData/Config.toml`.

## Adelantar el texto / Hurrying text along

**Español.** Mantener presionada una tecla hace que todo el juego corra hasta cuatro veces más
rápido; sirve para pasar los diálogos largos. Viene apagado, como el juego original. Se enciende en
F10 > Controls > "Hold to fast-forward" (la tecla empieza como Tab y se puede cambiar, igual que un
botón del control).

**English.** Holding a key runs the whole game up to four times faster, which hurries long dialogue
along. It starts off, like the original game. Turn it on in F10 > Controls > "Hold to fast-forward"
(the key starts as Tab and can be changed, and so can a controller button).

```toml
[speed]
hold_to_fast_forward = true   # para encenderlo / to turn it on
```

## Pausa con la ventana en segundo plano / Pause in the background

**Español.** Si se enciende, cuando la ventana pierde el foco (Alt+Tab, otra ventana encima) el
juego se pausa igual que con su propia pausa, y sigue unos cuadros después de volver. Viene apagado,
como el original; se enciende en F10 > Controls con "Pause when the window is in the background" o
con `[controls] pause_when_unfocused = true`.

**English.** When on, the game pauses the same way its own pause does whenever the window loses
focus (Alt+Tab, another window on top), and carries on a few frames after the window comes back. It
starts off, like the original; turn it on in F10 > Controls with "Pause when the window is in the
background" or with `[controls] pause_when_unfocused = true`.

| Parche / Patch | Qué cambia / What it changes |
|---|---|
| `trauma-center-pause-in-background.patch` | `trauma_center_waits.cpp`: revisa el foco una vez por retrace y usa el contador de pausa del juego (0x803A6740) y su bandera 0x2 (0x803A73FC). / Checks the focus once per retrace and uses the game's pause counter (0x803A6740) and its flag 0x2 (0x803A73FC). |

## Saltar el arranque / Skipping the start-up

**Español.** Dos casillas en F10 > Mods > Trauma Center, apagadas al principio, para los dos discos:
"Skip the start-up screens" hace que la advertencia de salud, el recordatorio de la correa y los logos
pasen de inmediato (el disco europeo tiene un logo más);
"Skip the opening movie once seen" salta el video de apertura después de la primera vez que se vio.

**English.** Two checkboxes in F10 > Mods > Trauma Center, off at first, on both discs: "Skip the
start-up screens" makes the health warning, the strap reminder and the logos go by at once (the
European disc has one logo more); "Skip the opening movie once seen" skips the opening movie after
the first time it was seen.

| Parche / Patch | Qué cambia / What it changes |
|---|---|
| `trauma-center-skip-intro.patch` | Nuevo `trauma_center_comfort.cpp`. La tarea del título ("TTL DRAW PROC", 0x801215AC) guarda su paso en +0 y un contador en +0x18; en los pasos 2, 4 y 6 el contador se pone en su último cuadro. El paso 8 (el video) para el video cuando 0x80019238 responde 1. / New `trauma_center_comfort.cpp`. The title's task keeps its step at +0 and a counter at +0x18; in steps 2, 4 and 6 the counter is set to its last frame. Step 8 (the movie) stops the movie when 0x80019238 answers 1. |
| `trauma-center-european-start-up.patch` | Lo mismo en el disco europeo: la tarea del título es 0x800C411C, con el mismo área de trabajo; sus pasos son la advertencia 2, la correa 4, los logos 6 y 8 y el video 10, y el número de cuadros del video es 0x801057F4, preguntado desde 0x800C46C0. / The same on the European disc: the title's task is 0x800C411C, with the same work area; its steps are the warning 2, the strap 4, the logos 6 and 8 and the movie 10, and the movie's frame count is 0x801057F4, asked from 0x800C46C0. |

```toml
[mods]
trauma_center_skip_start_screens = true   # para encenderlo / to turn it on
trauma_center_skip_seen_opening = true    # para encenderlo / to turn it on
trauma_center_opening_seen = true         # lo escribe el juego / written by the game
```

## La historia / The story

**Español.** Tres casillas más en F10 > Mods > Trauma Center (y en la pantalla Mods del launcher),
apagadas al principio, para los dos discos:

- "Ask to skip the story always" ("Pregunta de saltar historia" en el launcher): el juego ya pregunta si saltar la historia e ir directo
  a la explicación de la operación, pero solo al elegir un episodio ya jugado. Con esto, la misma
  pregunta sale también después de confirmar que empiezas un episodio nuevo. Es la función del
  propio juego, no una copia: si dices que sí, la historia de ese episodio se salta igual que al
  repetirlo.
- "Fast text with −" ("Texto rápido con −"): el juego ya tiene un texto rápido (cada línea sale completa y la siguiente
  pasa sola), que se prende y se apaga con cada toque de −. Con esto funciona mientras se mantiene −,
  como en las entregas posteriores, y además A se aprieta sola, así que los cuadros de texto pasan
  uno tras otro (con un Wii Remote de verdad solo queda el texto rápido). La tecla o el botón de − se cambian en Controles, donde − dice
  "Texto rápido". El mismo mod tiene otra forma, "Tocar" (issue #15): cada toque de − lo prende o lo
  apaga y se queda así, y A y B ya no lo apagan; en los cuadros de la historia también pasan solos,
  nunca en una operación ni en las preguntas del juego. En el launcher y en F10 se elige "Mantener" o
  "Tocar" al lado del mod.
- "Hold the click to read on" ("Mantener el clic para leer"): con el clic sostenido sobre el texto de
  la historia, cada línea sale a la velocidad normal del juego, espera un momento al estar completa
  (un poco más de una décima de segundo y algo más por cada letra, hasta 1.2 segundos) y pasa sola a la
  siguiente, hasta soltar el clic. Un clic corto funciona igual que siempre. Ahí el botón central es −
  en vez de Z, para el texto rápido. Nunca hace clic solo en una operación, en las preguntas del
  juego ni con un clic que ya venía sostenido de antes, y al acabarse el texto el clic sostenido no
  cuenta como uno nuevo. Lo pidió RedDude en el issue #12.

**English.** Three more checkboxes in F10 > Mods > Trauma Center (and on the launcher's Mods screen),
off at first, for both discs:

- "Ask to skip the story always": the game already asks whether to skip the story and go
  straight to the operation briefing, but only when you pick an episode you have played before. With
  this, the same question also comes after you confirm starting a new episode. It is the game's own
  feature, not a copy of it: answering yes skips that episode's story the same way a replay does.
- "Fast text with −": the game already has fast text (each line shows at once and the next one
  follows by itself), turned on and off by each press of −. With this it works while − is held, as in
  the later games, and A also clicks by itself, so the text boxes go by one after another (with a
  real Wii Remote only the fast text is left). The key or button of − is changed in Controls, where − now says "Fast text". The same mod has a second way, "Toggle" (issue #15): each press of −
  turns it on or off and it stays so, and A and B no longer turn it off; in the story's boxes they
  also go by themselves, never in an operation or at the game's questions. The launcher and F10 show
  "Hold" or "Toggle" beside the mod.
- "Hold the click to read on": with the click held over the story's text, each line comes out at the
  game's normal speed, waits a moment once it is all there (a little over a tenth of a second and a
  little more for each letter, up to 1.2 seconds) and goes on to the next by itself, until the click is let go.
  A short click works as always. There the middle button is − instead of Z, for the fast text. It
  never clicks by itself in an operation, on the game's questions or with a click held from before,
  and when the text is over the held click does not count as a new one. Asked for by RedDude in
  issue #12.

| Parche / Patch | Qué cambia / What it changes |
|---|---|
| `trauma-center-story.patch` | Nuevo `trauma_center_story.cpp`. La pantalla de episodios es una lista de pasos (tabla en 0x80249F98): el paso 0xA lee la respuesta a "¿empezar este episodio?" y con "sí" va al paso 0x11, que lo empieza; con el mod va al paso 0xF, el mismo que pregunta por la historia al elegir un episodio ya jugado (y que pone la bandera 0x90B del juego). El texto: después de cada cuadro de MsgCalc (0x80027DE4), el texto rápido del juego (0x803A753C) sigue a − (0x1000 en los botones de 0x80281578), salvo donde el juego no lo permite (bit 0 de 0x803A7538). En el disco europeo: 0x800DD514, 0x800D1930, 0x8046093C, 0x80460938 y 0x8038B368. / New `trauma_center_story.cpp`. The episode screen is a list of steps (table at 0x80249F98): step 0xA reads the answer to whether to start the episode and on yes goes to step 0x11, which starts it; with the mod it goes to step 0xF, the one that asks about the story for an episode played before (and sets the game's flag 0x90B). The text: after each frame of MsgCalc (0x80027DE4), the game's fast text (0x803A753C) follows − (0x1000 in the buttons at 0x80281578), except where the game does not allow it (bit 0 of 0x803A7538). On the European disc: 0x800DD514, 0x800D1930, 0x8046093C, 0x80460938 and 0x8038B368. |
| `trauma-center-click-through-text.patch` | Mientras se mantiene − sobre el texto (hay mensajes en 0x802983A8), el Wii Remote emulado aprieta y suelta A cada 45 ms, como al hacer clic en cada cuadro; el texto rápido sigue tanto al − del juego como al del Wii Remote emulado. / While − is held over the text (there are messages at 0x802983A8), the emulated Wii Remote presses and lets go of A every 45 ms, like clicking each box; the fast text follows both the game's − and the emulated Wii Remote's. |
| `trauma-center-hold-click-to-read-on.patch` | Nuevo `trauma_center_reading.h` (cuándo baja A, con sus pruebas en `runtime/tests/reading_tests.cpp`). La charla de la historia (0x8011792C; r4 + 4 es su ventana de mensaje) corre una vez por cuadro mientras los personajes hablan; las ventanas siguen a la cuenta de 0x802983A8, 0x64 bytes cada una, y MsgCalc pone +0x60 en 1 cuando la página está completa (estado 3 en +8). Las letras se cuentan en las listas de +0x48. En el disco europeo: 0x8009EB4C y 0x80382F30. / New `trauma_center_reading.h` (when A goes down, tested in `runtime/tests/reading_tests.cpp`). The story's talk (0x8011792C; r4 + 4 is its message window) runs once a frame while the characters talk; the windows follow the count at 0x802983A8, 0x64 bytes each, and MsgCalc sets +0x60 to 1 once the page is all there (state 3 at +8). The letters are counted in the lists at +0x48. On the European disc: 0x8009EB4C and 0x80382F30. |
| `trauma-center-defibrillator-push.patch` | El desfibrilador con el mouse: con los dos botones apretados y el mouse movido hacia adelante, el Wii Remote y el Nunchuk emulados leen un empujón hacia la pantalla (acelerómetros y cámara), en los dos discos (`docs/STYLUS_MODE.md`). / The defibrillator with the mouse: with both buttons held and the mouse moved forward, the emulated Wii Remote and Nunchuk read a push toward the screen (accelerometers and camera), on both discs (`docs/STYLUS_MODE.md`). |
| `trauma-center-discord-presence-off.patch` | Discord ya no muestra el juego por su cuenta: Rich Presence viene apagado, como en la consola, y ya no usa la aplicación de Discord de WiiCompiled, que salía como "Wiicompiled" con el icono de Mario Kart Wii. Solo se enciende con `[discord] enabled = true` y el `client_id` de una aplicación de Discord con el nombre del juego; entonces dice "Trauma Center: Second Opinion". / Discord no longer shows the game on its own: Rich Presence is off, as on the console, and WiiCompiled's Discord application, which showed as "Wiicompiled" with the Mario Kart Wii icon, is no longer used. It only turns on with `[discord] enabled = true` and the `client_id` of a Discord application named after the game; then it says "Trauma Center: Second Opinion". |
| `trauma-center-bone-twist.patch` | Los fragmentos de hueso se giran con la rueda del mouse (o con Z y X, si los ajustes del control no las usan) mientras se sostienen: el Wii Remote emulado se gira en la mano (la cámara y el acelerómetro), hasta 80° a cada lado, y vuelve a quedar derecho al soltar. / Bone fragments turn with the mouse wheel (or Z and X, unless the controller settings use them) while they are held: the emulated Wii Remote turns in the hand (its camera and accelerometer), up to 80° each way, and is straight again when let go. |
| `trauma-center-pull.patch` | Con los dos botones del mouse apretados, mover el mouse hacia atrás jala el Wii Remote y el Nunchuk emulados hacia el jugador (el empujón del desfibrilador al revés), para sacar los enchufes de la bomba en 3-6. Si el clic izquierdo ya sostenía algo con las pinzas desde antes, lo sigue sosteniendo. Con el teclado, R empuja y F jala, sin tocar ningún botón (si los ajustes del control no usan esas teclas). / With both mouse buttons held, moving the mouse back pulls the emulated Wii Remote and Nunchuk toward the player (the defibrillator's push the other way round), to take the bomb's plugs out in 3-6. If the left click was already holding something with the forceps, it keeps holding it. On the keyboard, R pushes and F pulls, touching no button (unless the controller settings use those keys). |
| `trauma-center-toggle-fast-text.patch` | La forma "Tocar" de "Texto rápido con −" (issue #15): cada toque de − prende o apaga el texto rápido del juego y se queda así; en el original A o B lo volvían a apagar, así que en una operación cada clic regresaba el texto lento. Mientras está prendido, después de cada cuadro de MsgCalc se vuelve a poner en 0x803A753C (donde el juego lo permite). En los cuadros de la historia el Wii Remote emulado además hace clic solo, nunca en una operación (`trauma_center_operation.h`) ni donde el juego no permite su texto rápido (sus preguntas). `trauma-center-one-fast-text-mod.patch` lo junta con "Mantener" en un solo mod: `trauma_center_toggle_fast_text` elige la forma y solo cuenta con `trauma_center_hold_to_skip_text` prendido. / The "Toggle" way of "Fast text with −" (issue #15): each press of − turns the game's fast text on or off and it stays so; in the original A or B turned it off again, so in an operation every click brought the slow text back. While it is on, after each frame of MsgCalc it is put back at 0x803A753C (where the game allows it). In the story's boxes the emulated Wii Remote also clicks by itself, never in an operation (`trauma_center_operation.h`) nor where the game does not allow its fast text (its questions). `trauma-center-one-fast-text-mod.patch` joins it with "Hold" in one mod: `trauma_center_toggle_fast_text` picks the way and only counts with `trauma_center_hold_to_skip_text` on. |
| `trauma-center-motion-keys.patch` | Las teclas de empujar, jalar y girar (R, F, Z y X de inicio) se leen de `Config.toml` [controls] `push_key`, `pull_key`, `turn_left_key` y `turn_right_key`, que el launcher cambia en *Controles > Movimientos*. / The push, pull and turn keys (R, F, Z and X to begin with) are read from `Config.toml` [controls] `push_key`, `pull_key`, `turn_left_key` and `turn_right_key`, which the launcher changes in *Controls > Motions*. |

```toml
[mods]
trauma_center_skip_story_first_time = true   # para encenderlo / to turn it on
trauma_center_hold_to_skip_text = true       # para encenderlo / to turn it on
trauma_center_toggle_fast_text = true        # la forma "Tocar" / the "Toggle" way
trauma_center_hold_click_to_read_on = true   # para encenderlo / to turn it on
```

## Reintentar / Retrying

**Español.** El juego ya tiene "RETRY" en su menú de pausa (botón + o P), junto con "Episode
Select" y "PRACTICE", así que no hizo falta agregar nada.

**English.** The game already has "RETRY" in its pause menu (the + button or P), next to
"Episode Select" and "PRACTICE", so nothing had to be added.

## Imagen nítida / Sharp picture

**Español.** El Wii pasa cada copia de la imagen por un filtro vertical hecho para suavizarla en una
tele. Trauma Center lo deja puesto también para sus copias de textura. Solo las usa en un lugar
(0x80083D4C, un efecto que ondula la imagen con senos), mucho menos que Animal Parade, que hace 23
por cuadro, pero esas copias salían más borrosas que en Dolphin. *Disable copy filter*
(F10 > Graphics, encendido de inicio como en Dolphin) ahora se aplica también a esas copias, no solo
a la imagen final. Es el mismo arreglo que se hizo en el port de Harvest Moon: Animal Parade.

**English.** The Wii runs every copy of the picture through a vertical filter made to soften it on a
TV. Trauma Center leaves it on for its texture copies too. It makes them in one place only
(0x80083D4C, an effect that waves the picture with sines), far less than Animal Parade's 23 a
frame, but those copies came out blurrier than in Dolphin. *Disable copy filter* (F10 > Graphics, on
from the start as in Dolphin) now applies to those copies as well, not only to the final picture. It
is the same fix made in the Harvest Moon: Animal Parade port.

| Parche / Patch | Qué cambia / What it changes |
|---|---|
| `aurora-copy-filter.patch` | `GXFrameBuffer.cpp`: `copy_tex` usa el mismo filtro que `copy_disp`. / `copy_tex` uses the same filter as `copy_disp`. |
