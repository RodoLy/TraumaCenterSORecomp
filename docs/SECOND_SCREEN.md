# Segunda pantalla / Second screen

## Español

El juego de DS, Trauma Center: Under the Knife, tenía dos pantallas: la de arriba con los diálogos y
la de abajo con la operación. Esta opción acomoda Second Opinion igual: la ventana se divide en dos,
la interfaz arriba y la imagen del juego abajo. Está apagada al principio; se enciende en
F10 → Graphics → "Second screen (DS layout)".

Es la primera parte de un plan más grande (una consola Android de dos pantallas, como la AYN Thor).
Por ahora todo pasa en una sola ventana de PC.

| Opción | En `Config.toml` |
|---|---|
| Second screen (DS layout) | `[mods] trauma_center_second_screen = false / true` |
| Lo que va arriba, por dibujo | `[mods] trauma_center_top_<nombre> = true / false` |

- **Las dos mitades son 4:3**, como las pantallas de una DS, así que mientras está encendida la
  pantalla ancha espera (sus opciones se ven grises en F10).
- **El puntero apunta en la mitad de abajo**, la del juego.
- **Qué va arriba.** El juego dibuja la parte plana de la imagen en pedazos con nombre ("MsgDraw" es
  el texto, "BloodDraw" la sangre, "TelopDraw" los letreros...). Al principio solo "MsgDraw" va
  arriba. Con la opción encendida, F10 → Graphics → "What goes on the screen above" muestra los
  dibujos de los últimos segundos, con una casilla cada uno para mandarlo arriba o dejarlo abajo; la
  elección se guarda por nombre. El registro (`[mod]`) anota cada dibujo nuevo una vez, con su nombre.
- Mientras nada se dibuja arriba, la mitad de arriba se queda negra.

### Cómo funciona

El juego tiene una lista de tareas; cada una tiene un nombre, una prioridad y una función que corre
una vez por cuadro. Las de prioridad 0x800 a 0xBFF dibujan la parte plana. El port envuelve la
función que corre cada tarea (USA 0x8000C8B0, Europa 0x8010740C): si la tarea va arriba, lo que
dibuja cae en una segunda imagen (`GXBeginSecondScreen` / `GXEndSecondScreen` de aurora), y al
mostrar el cuadro aurora pone esa imagen en la mitad de arriba. Como se elige por nombre, funciona
igual con los dos discos.

Parches: `aurora-second-screen.patch` (la segunda imagen y la ventana dividida) y
`trauma-center-second-screen.patch` (las tareas, F10 y el puntero).

## English

The DS game, Trauma Center: Under the Knife, had two screens: dialogue on top and the operation below.
This option lays Second Opinion out the same way: the window is split in two, the interface above and
the game's picture below. It starts off; turn it on in F10 → Graphics → "Second screen (DS layout)".

It is the first part of a bigger plan (an Android handheld with two screens, like the AYN Thor). For
now everything happens in one PC window.

| Option | In `Config.toml` |
|---|---|
| Second screen (DS layout) | `[mods] trauma_center_second_screen = false / true` |
| What goes above, per drawing | `[mods] trauma_center_top_<name> = true / false` |

- **Both halves are 4:3**, like a DS's screens, so the wide picture waits while it is on (its choices
  are greyed out in F10).
- **The pointer aims in the bottom half**, the game's.
- **What goes above.** The game draws the picture's flat part in named pieces ("MsgDraw" is the text,
  "BloodDraw" the blood, "TelopDraw" the captions...). At first only "MsgDraw" goes above. With the
  option on, F10 → Graphics → "What goes on the screen above" lists the drawings of the last few
  seconds, each with a box to send it above or keep it below; the choice is saved by name. The log
  (`[mod]`) notes each new drawing once, with its name.
- While nothing is drawn above, the top half stays black.

### How it works

The game keeps a list of tasks; each has a name, a priority and a function that runs once a frame.
Those of priority 0x800 to 0xBFF draw the flat part. The port wraps the function that runs each task
(USA 0x8000C8B0, Europe 0x8010740C): when the task goes above, what it draws lands on a second picture
(aurora's `GXBeginSecondScreen` / `GXEndSecondScreen`), and when the frame is shown aurora puts that
picture in the top half. Since the choice is by name, it works the same with both discs.

Patches: `aurora-second-screen.patch` (the second picture and the split window) and
`trauma-center-second-screen.patch` (the tasks, F10 and the pointer).
