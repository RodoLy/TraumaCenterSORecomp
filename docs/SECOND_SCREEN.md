# Segunda pantalla / Second screen

## Español

El juego de DS, Trauma Center: Under the Knife, tenía dos pantallas. Esta función acomoda Second
Opinion igual, y cambia sola según lo que muestra el juego:

| Momento | Pantalla de arriba | Pantalla de abajo |
|---|---|---|
| Operación | la barra (signos vitales, tiempo, puntaje), quien habla y el diálogo | la operación y las herramientas; aquí apunta el puntero |
| Historia, menús | la escena completa; aquí apunta el puntero | el mapa del juego cuando aparece; si no, negro |

Las dos mitades son 4:3, como las pantallas de una DS.

**No es un mod.** Es para consolas con dos pantallas (como la AYN Thor) y no aparece en el launcher ni
en F10; el juego empieza como el original. Para probarla en una PC, en `UserData/Config.toml`:

```toml
[video]
second_screen = true
```

Por ahora, mientras se prueba el acomodo, también hay un interruptor en F10 → Graphics → "Second
screen (DS layout, test)" que guarda esa misma línea; se quita cuando el acomodo esté terminado.

La ventana se divide en dos, una mitad arriba de la otra. Mientras está encendida, la pantalla ancha
espera (sus opciones se ven grises en F10).

### Cómo funciona

El juego tiene una lista de tareas; cada una tiene un nombre, una prioridad y una función que corre
una vez por cuadro. Las de prioridad 0x800 a 0xBFF dibujan la imagen, una parte cada una, y su nombre
dice cuál:

| Nombre | Qué dibuja |
|---|---|
| `opeProcDraw` | la operación |
| `itfOpeDraw` | la barra de la operación |
| `BustupDraw` | quien habla |
| `MsgDraw` | el diálogo |
| `LMapDraw` | el mapa |

El port envuelve la función que corre cada tarea (USA 0x8000C8B0, Europa 0x8010740C). Una parte
elegida dibuja en una segunda imagen (`GXBeginSecondScreen` / `GXEndSecondScreen` de aurora), y al
mostrar el cuadro aurora pone cada imagen en su mitad. Mientras `opeProcDraw` dibuja, se usa el
acomodo de la operación (la segunda imagen arriba); si no, el de la historia (la segunda imagen
abajo). Como se elige por nombre, funciona igual con los dos discos. El registro (`[mod]`) anota cada
parte una vez, con su nombre, para encontrar las que falten.

Parches: `aurora-second-screen.patch` (la segunda imagen), `aurora-second-screen-sides.patch` (qué
mitad toma cada imagen) y `trauma-center-second-screen.patch` (las partes, la opción y el puntero).

## English

The DS game, Trauma Center: Under the Knife, had two screens. This lays Second Opinion out the same
way, and it changes by itself with what the game shows:

| Moment | Screen above | Screen below |
|---|---|---|
| Operation | the bar (vital signs, time, score), the person who speaks and the dialogue | the operation and the tools; the pointer aims here |
| Story, menus | the whole scene; the pointer aims here | the game's map when it shows; black otherwise |

Both halves are 4:3, like a DS's screens.

**It is not a mod.** It is meant for handhelds with two screens (like the AYN Thor) and is not shown in
the launcher or F10; the game starts as the original. To try it on a PC, in `UserData/Config.toml`:

```toml
[video]
second_screen = true
```

For now, while the layout is tested, there is also a switch in F10 → Graphics → "Second screen
(DS layout, test)" that saves that same line; it goes away once the layout is finished.

The window is split in two, one half above the other. While it is on, the wide picture waits (its
choices are greyed out in F10).

### How it works

The game keeps a list of tasks; each has a name, a priority and a function that runs once a frame.
Those of priority 0x800 to 0xBFF draw the picture, one part each, and their names say which:

| Name | What it draws |
|---|---|
| `opeProcDraw` | the operation |
| `itfOpeDraw` | the operation's bar |
| `BustupDraw` | the person who speaks |
| `MsgDraw` | the dialogue |
| `LMapDraw` | the map |

The port wraps the function that runs each task (USA 0x8000C8B0, Europe 0x8010740C). A chosen part
draws on a second picture (aurora's `GXBeginSecondScreen` / `GXEndSecondScreen`), and when the frame
is shown aurora puts each picture in its half. While `opeProcDraw` draws, the operation's layout is
used (the second picture above); otherwise the story's (the second picture below). Since parts are
chosen by name, both discs work the same. The log (`[mod]`) notes each part once, with its name, to
find any that are missing.

Patches: `aurora-second-screen.patch` (the second picture), `aurora-second-screen-sides.patch` (which
half each picture takes) and `trauma-center-second-screen.patch` (the parts, the setting and the
pointer).
