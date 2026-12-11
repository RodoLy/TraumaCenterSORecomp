# Segunda pantalla / Second screen

## Español

El juego de DS, Trauma Center: Under the Knife, tenía dos pantallas. Esta función acomoda Second
Opinion igual, y cambia sola según lo que muestra el juego:

| Momento | Pantalla de arriba | Pantalla de abajo |
|---|---|---|
| Operación | el tiempo y el puntaje (los del juego, más grandes, en un panel arriba a la izquierda), quien habla (más grande, a la derecha) y el diálogo (en un panel abajo) | la operación, los signos vitales y las herramientas; aquí apunta el puntero |
| Historia, menús | la escena completa (el lugar, quien habla, el diálogo); aquí apunta el puntero | el mapa de la ciudad con sus marcas (el nombre del lugar, el punto) |

El juego muestra el mapa solo de vez en cuando; la pantalla de abajo se queda con el último mapa que
mostró, como en la DS (antes del primero, sale el panel).

Las dos mitades son 4:3, como las pantallas de una DS. Detrás de lo que el juego dibuja en la segunda
pantalla hay un fondo como el del launcher del port: blanco a la izquierda, aqua a la derecha, con la
cuadrícula de hexágonos y las líneas de luz. En la operación lleva dos paneles oscuros, como la barra de
título del launcher, detrás del tiempo y del puntaje y detrás del diálogo, para que las letras claras del
juego se lean; cada panel sale solo mientras hay algo que mostrar en él. Lo dibuja el código del port; no viene
de ningún juego. Los gráficos del tiempo, del puntaje y de los signos vitales siguen siendo los del juego.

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
| `itfOpeDraw` | la barra de la operación (signos vitales a la izquierda; tiempo y puntaje a la derecha) |
| `BustupDraw` | quien habla |
| `MsgDraw` | el diálogo |
| `BackGroundDraw` | el fondo de la historia (también el mapa de la ciudad) |
| `LMapDraw` | las marcas del mapa (el nombre del lugar, el punto) |

El port envuelve la función que corre cada tarea (USA 0x8000C8B0, Europa 0x8010740C). Una parte
elegida dibuja en una segunda imagen (`GXBeginSecondScreen` / `GXEndSecondScreen` de aurora), y al
mostrar el cuadro aurora pone cada imagen en su mitad. En la segunda imagen, una parte también puede
ir en otro lugar y con otro tamaño (`GXBeginSecondScreenPlaced`): así la enfermera crece y el diálogo
se mueve. La barra de la operación se dibuja dos veces: su parte izquierda (los signos vitales) en la
imagen del juego, y su esquina derecha (tiempo y puntaje) en el panel de arriba; cada vez solo se deja
ver esa parte (`GXSetPictureClip`). Mientras `opeProcDraw` dibuja, se usa el acomodo de la operación (la segunda imagen arriba).
Para saber si el fondo es el mapa de la ciudad, el port envuelve la función que carga las imágenes
(USA 0x80050B70, Europa 0x800C0518) y, para los fondos (`./sprite/bg/`), anota qué lugares guardan
un mapa (`map%02d.tpx`) y cuáles un sitio (`bg%03d.tpx`). Cuando `BackGroundDraw` muestra un mapa, el
mapa y sus marcas (`LMapDraw`) se dibujan en la segunda imagen, abajo, y aurora se queda con una copia
(`AuroraKeepSecondScreen`); en los cuadros sin mapa, abajo sale esa copia
(`AuroraShowKeptSecondScreen`). Como se elige por nombre, funciona igual con los dos discos. El registro (`[mod]`) anota cada
parte una vez, con su nombre, para encontrar las que falten.

Parches: `aurora-second-screen.patch` (la segunda imagen), `aurora-second-screen-sides.patch` (qué
mitad toma cada imagen), `aurora-second-screen-placement.patch` (mover y cambiar el tamaño de una
parte), `aurora-second-screen-panel.patch` (el panel de fondo), `aurora-second-screen-keep.patch` (guardar
el mapa), `aurora-second-screen-clip.patch` (dibujar solo una parte), `aurora-second-screen-launcher-look.patch`
(el fondo como el launcher), `aurora-second-screen-picture-seen.patch` (las posiciones en fracciones
de la imagen que se ve, y los paneles solo detrás de lo que se dibuja) y `trauma-center-second-screen.patch`
(las partes, el mapa, la opción y el puntero).

La segunda pantalla muestra la misma parte de su imagen que el juego muestra de la suya: el cuadro del
juego puede ser más alto que lo que se ve (640x528 con una imagen de 640x456). Por eso las posiciones se
dan en fracciones de la imagen que se ve.

## English

The DS game, Trauma Center: Under the Knife, had two screens. This lays Second Opinion out the same
way, and it changes by itself with what the game shows:

| Moment | Screen above | Screen below |
|---|---|---|
| Operation | the time and the score (the game's own, larger, in a panel at the top left), the person who speaks (larger, at the right) and the dialogue (in a panel at the bottom) | the operation, the vital signs and the tools; the pointer aims here |
| Story, menus | the whole scene (the place, the person who speaks, the dialogue); the pointer aims here | the city map with its marks (the place's name, the marker) |

The game shows the map only now and then; the screen below keeps the last map it showed, like the DS
(before the first one, the panel shows).

Both halves are 4:3, like a DS's screens. Behind what the game draws on the second screen there is a
background like the port's launcher: white at the left, aqua at the right, with the hexagon grid and the
light streaks. In an operation it has two dark panels, like the launcher's title bar, so the game's light
letters stay readable: one behind the time and score, one behind the dialogue, each shown only while
there is something on it. The port's own code draws it; it does not come from any game. The time, score
and vital signs graphics are still the game's own.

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
| `itfOpeDraw` | the operation's bar (vital signs at the left; time and score at the right) |
| `BustupDraw` | the person who speaks |
| `MsgDraw` | the dialogue |
| `BackGroundDraw` | the story's background (the city map too) |
| `LMapDraw` | the map's marks (the place's name, the marker) |

The port wraps the function that runs each task (USA 0x8000C8B0, Europe 0x8010740C). A chosen part
draws on a second picture (aurora's `GXBeginSecondScreen` / `GXEndSecondScreen`), and when the frame
is shown aurora puts each picture in its half. On the second picture a part can also go elsewhere and
at another size (`GXBeginSecondScreenPlaced`): that is how the nurse grows and the dialogue moves.
The operation's bar is drawn twice: its left part (the vital signs) on the game's picture, and its right
corner (time and score) in the panel above; each time only that part shows (`GXSetPictureClip`).
While `opeProcDraw` draws, the operation's layout is used (the second picture above). To know whether
the background is the city map, the port wraps the function that loads pictures (USA 0x80050B70,
Europe 0x800C0518) and, for backgrounds (`./sprite/bg/`), notes which slots hold a map (`map%02d.tpx`)
and which a place (`bg%03d.tpx`). When `BackGroundDraw` shows a map, the map and its marks
(`LMapDraw`) draw on the second picture, below, and aurora keeps a copy (`AuroraKeepSecondScreen`);
frames without the map show that copy below (`AuroraShowKeptSecondScreen`). Since parts are
chosen by name, both discs work the same. The log (`[mod]`) notes each part once, with its name, to
find any that are missing.

Patches: `aurora-second-screen.patch` (the second picture), `aurora-second-screen-sides.patch` (which
half each picture takes), `aurora-second-screen-placement.patch` (moving and resizing a part),
`aurora-second-screen-panel.patch` (the background panel), `aurora-second-screen-keep.patch` (keeping
the map), `aurora-second-screen-clip.patch` (drawing only a part), `aurora-second-screen-launcher-look.patch`
(the launcher-like background), `aurora-second-screen-picture-seen.patch` (positions in fractions of
the picture seen, and panels only behind what is drawn) and `trauma-center-second-screen.patch` (the
parts, the map, the setting and the pointer).

The second screen shows the same part of its picture that the game shows of its own: the game's frame
can be taller than what is seen (640x528 holding a 640x456 picture). That is why positions are given in
fractions of the picture seen.
