# How the game is put together / Cómo está armado el juego

[Español](#español) · [English](#english)

---

## Español

Notas para quien quiera hacer mods o seguir investigando el juego. Es lo que se sabe hasta ahora, con
las direcciones de los dos discos: EE. UU. (`RKDEEB`) y Europa (`RKDP01`). Los nombres de funciones
están en `config/RKDEEB/symbols.txt` y `config/RKDP01/symbols.txt`; cómo se hizo ese mapa está en
[FUNCTION_MAP.md](FUNCTION_MAP.md), y cómo se pasan las direcciones de un disco al otro en
[EUROPEAN_DISC.md](EUROPEAN_DISC.md).

### Las tareas

Casi todo el juego corre como **tareas**: pequeñas funciones que se registran con un nombre y una
prioridad, y que el juego llama una vez por cuadro, de la prioridad más baja a la más alta. Cada
pantalla (la historia, el mapa, una operación, la pausa) es un grupo de tareas: una que calcula
(`...Calc`) y otra que dibuja (`...Draw`).

| | EE. UU. | Europa |
|---|---|---|
| Registrar una tarea (r3 nombre, r4 prioridad, r7 función principal) | 0x8000D6E4 | 0x80108184 |
| Correr una tarea (r3 la tarea, r4 si el juego está en pausa) | 0x8000C8B0 | 0x8010740C |

Una tarea en memoria guarda su nombre al principio (+0x00, hasta 0x17 letras), su prioridad en +0x20 y
su área de trabajo en +0x38. Los nombres se pueden leer desde un mod para saber qué está corriendo,
sin depender de direcciones, así que funcionan igual en los dos discos.

Las prioridades van por rangos:

| Prioridad | Qué hay ahí |
|---|---|
| 0x000–0x3FF | sistema: sonido (`SoundProc`, 0x2), la memoria del Wii (`NandProc`, 0x1) |
| 0x400–0x7FF | los cálculos de cada pantalla (`StoryFlowCalc` 0x405, `BackGroundCalc` 0x407, `LMapCalc` 0x408, `itfOpeCalc` 0x40F...) |
| 0x800–0xBFF | los dibujos (`BackGroundDraw` 0x806, `LMapDraw` 0x807, `BustupDraw` 0x816, `itfOpeDraw` 0x81A, `PauseProc` 0x81E...) |
| 0xC00–0xFFF | modelos 3D (`mdlManager` 0xC01) |
| 0x1000 en adelante | el puntero y el menú de inicio (`SysPointer`, `StartMenu`) |

**La pausa:** con el juego en pausa, la función que corre las tareas se salta las de 0x400 a 0x7FF y
las de 0xC00 a 0xFFF. Por eso un mod que se engancha a una tarea de cálculo deja de correr solo en la
pausa, sin tener que revisarla.

Para ver todas las tareas de un disco, con su prioridad y su función:

```sh
python3 tools/list_tasks.py orig/RKDEEB/sys/main.dol
python3 tools/list_tasks.py orig/RKDP01/sys/main.dol
```

Algunas que sirven para mods:

| Tarea | Prioridad | EE. UU. | Europa | Qué hace |
|---|---|---|---|---|
| `itfOpeCalc` | 0x40F | 0x8006728C | 0x800D52C0 | la interfaz de la operación; la crea la pantalla de título y corre siempre |
| `itfToolPointerCalc` | 0x40F | 0x8003C294 | 0x800F608C | el puntero de las herramientas; solo existe mientras están fuera, en una operación |
| `itfOpeDraw` | 0x81A | 0x80068238 | 0x800D608C | dibuja la barra de la operación |
| `StoryFlowCalc` | 0x405 | 0x8005AE64 | 0x800DFA0C | el avance de la historia |
| `BackGroundCalc` | 0x407 | 0x8005330C | 0x800BADB8 | el fondo de la historia |
| `LMapCalc` / `LMapDraw` | 0x408 / 0x807 | 0x80064FD4 / 0x800654D8 | 0x800CDA30 / 0x800CDE5C | el mapa de la ciudad |
| `BustupCalc` / `BustupDraw` | 0x40D / 0x816 | 0x80051A98 / 0x8005209C | 0x800BC050 / 0x800BC434 | la persona que habla |
| `PauseProc` | 0x81E | 0x8007403C | 0x800A2F48 | el menú de pausa |
| `TTL DRAW PROC` | 0x804 | 0x801215AC | 0x800C411C | la pantalla de título |

Cualquier otra función se encuentra por nombre en `config/RKDP01/symbols.txt` o con
`tools/match_functions.py` (ver abajo).

### Herramientas de la operación

Hay una tarea más de la operación, sin nombre en el disco, que maneja las herramientas
(EE. UU. 0x800308DC, Europa 0x800EC8A0; aquí se le llama `itfToolsCalc`). Su área de trabajo está en
EE. UU. 0x80299030 (Europa 0x80383C88). Todavía no se sabe con certeza qué guarda cada campo:
+0xA0 parece ser la herramienta elegida y +0x84 otro valor de la herramienta.

### Los tumores de Deftera (6-7)

Cuando Deftera saca un tumor nuevo (EE. UU. 0x800F530C, Europa 0x800847A0, dentro de 0x800F3CC4 /
0x800831D0), el juego elige un punto al azar en la imagen de 640x480 hasta que cae en las zonas
permitidas (0x80112504) y sobre el órgano (0x801128B0 / 0x80023D0C, el contorno del órgano proyectado
a la imagen). Ese ciclo no tiene salida: si ningún punto cumple las dos cosas, el juego se congela
(issue #18). `trauma-center-deftera-guard.patch` hace que, tras 4096 fallos seguidos en ese ciclo, la
prueba del órgano diga que sí, y lo anota en el log.

El juego tiene 16 ciclos de ese tipo en cada disco (un salto hacia atrás justo después de una de esas
pruebas, con rand en el cuerpo): también usan 0x80112924 / 0x80023D84 y 0x80024BE0 / 0x80013DF4 (el
contorno directamente), y uno (0x800FAD04 / 0x80089CF0) busca un punto fuera del órgano.
`trauma-center-spot-guard.patch` lleva la misma salida a los 16 (los fallos solo cuentan si llegan sin una pausa de más de 20 ms, como en un ciclo atorado); la lista está en
`trauma_center_deftera_guard.cpp`, y la línea del log empieza con "No spot fits".

### Fondos e imágenes

La función que carga una imagen (EE. UU. 0x80050B70, Europa 0x800C0518) recibe la carpeta en r5 y el
archivo en r6, y devuelve en r3 el lugar donde quedó. Los fondos de la historia están en
`./sprite/bg/`: los lugares son `bg%03d.tpx` y los mapas de la ciudad `map%02d.tpx`. La tarea del fondo
tiene tres lugares (0 a 2), y el que se ve ahora está en +0x26C de su área de trabajo.

### Texto

| | EE. UU. | Europa |
|---|---|---|
| Texto rápido del juego activo (palabra) | 0x803A753C | 0x8046093C |
| Esta parte de la historia no permite texto rápido (bit 0) | 0x803A7538 | 0x80460938 |
| Cuántos mensajes hay en pantalla | 0x802983A8 | 0x80382F30 |
| Botones del Wii Remote en este cuadro | 0x80281578 | 0x8038B368 |
| Los episodios (0x18 bytes cada uno, el capítulo en la primera palabra) | 0x80249778 | 0x802A8DB0 |

### Cómo se hace un mod

Los mods de este port son parches a WiiCompiled (`patches/wiicompiled/`, en el orden de
`series.txt`). Lo más sencillo es envolver una función del juego:

```cpp
extern "C" void MiMod(CpuContext* ctx) {
    // antes: ctx->gpr[3], ctx->gpr[4]... son los argumentos
    GuestFunctions::BaseTranslation(0x8003C294u)(ctx);  // la función original
    // después: ctx->gpr[3] es lo que devolvió
}
FOREIGN_GAME_WRAPPER(RKDEEB, 8003C294, MiMod);
```

y lo mismo con la dirección europea para `RKDP01`. Un ejemplo corto y completo es
`trauma-center-operation-by-tools.patch`, que envuelve `itfToolPointerCalc` para saber si se está operando. Para
encontrar la dirección europea de una función:

```sh
python3 tools/match_functions.py --target-dol orig/RKDP01/sys/main.dol \
    --target-symbols config/RKDP01/symbols.txt 0x8003C294
```

Los mods nuevos van apagados por defecto: el juego tiene que empezar igual que el original.

---

## English

Notes for anyone who wants to make mods or keep looking into the game. It is what is known so far,
with the addresses of both discs: USA (`RKDEEB`) and Europe (`RKDP01`). Function names are in
`config/RKDEEB/symbols.txt` and `config/RKDP01/symbols.txt`; how that map was made is in
[FUNCTION_MAP.md](FUNCTION_MAP.md), and how addresses go from one disc to the other in
[EUROPEAN_DISC.md](EUROPEAN_DISC.md).

### Tasks

Almost all of the game runs as **tasks**: small functions registered with a name and a priority,
which the game calls once a frame, from the lowest priority to the highest. Each screen (the story,
the map, an operation, the pause) is a group of tasks: one that works things out (`...Calc`) and one
that draws (`...Draw`).

| | USA | Europe |
|---|---|---|
| Register a task (r3 name, r4 priority, r7 main function) | 0x8000D6E4 | 0x80108184 |
| Run a task (r3 the task, r4 whether the game is paused) | 0x8000C8B0 | 0x8010740C |

A task in memory keeps its name at the start (+0x00, up to 0x17 letters), its priority at +0x20 and
its work area at +0x38. A mod can read the names to know what is running without relying on
addresses, so it works the same on both discs.

Priorities come in ranges:

| Priority | What is there |
|---|---|
| 0x000–0x3FF | system: sound (`SoundProc`, 0x2), the Wii's memory (`NandProc`, 0x1) |
| 0x400–0x7FF | each screen's calculations (`StoryFlowCalc` 0x405, `BackGroundCalc` 0x407, `LMapCalc` 0x408, `itfOpeCalc` 0x40F...) |
| 0x800–0xBFF | drawing (`BackGroundDraw` 0x806, `LMapDraw` 0x807, `BustupDraw` 0x816, `itfOpeDraw` 0x81A, `PauseProc` 0x81E...) |
| 0xC00–0xFFF | 3D models (`mdlManager` 0xC01) |
| 0x1000 and up | the pointer and the start menu (`SysPointer`, `StartMenu`) |

**Pausing:** while the game is paused, the function that runs tasks skips those from 0x400 to 0x7FF
and from 0xC00 to 0xFFF. So a mod hooked to a calculation task stops by itself during the pause,
without checking for it.

To see every task of a disc, with its priority and function:

```sh
python3 tools/list_tasks.py orig/RKDEEB/sys/main.dol
python3 tools/list_tasks.py orig/RKDP01/sys/main.dol
```

Some that are useful for mods:

| Task | Priority | USA | Europe | What it does |
|---|---|---|---|---|
| `itfOpeCalc` | 0x40F | 0x8006728C | 0x800D52C0 | the operation's interface; the title screen adds it and it runs all the time |
| `itfToolPointerCalc` | 0x40F | 0x8003C294 | 0x800F608C | the tool pointer; only there while the tools are out, in an operation |
| `itfOpeDraw` | 0x81A | 0x80068238 | 0x800D608C | draws the operation's bar |
| `StoryFlowCalc` | 0x405 | 0x8005AE64 | 0x800DFA0C | the story going forward |
| `BackGroundCalc` | 0x407 | 0x8005330C | 0x800BADB8 | the story's background |
| `LMapCalc` / `LMapDraw` | 0x408 / 0x807 | 0x80064FD4 / 0x800654D8 | 0x800CDA30 / 0x800CDE5C | the city map |
| `BustupCalc` / `BustupDraw` | 0x40D / 0x816 | 0x80051A98 / 0x8005209C | 0x800BC050 / 0x800BC434 | the person who speaks |
| `PauseProc` | 0x81E | 0x8007403C | 0x800A2F48 | the pause menu |
| `TTL DRAW PROC` | 0x804 | 0x801215AC | 0x800C411C | the title screen |

Any other function is found by name in `config/RKDP01/symbols.txt` or with
`tools/match_functions.py` (see below).

### The operation's tools

There is one more operation task, with no name on the disc, that handles the tools (USA 0x800308DC,
Europe 0x800EC8A0; called `itfToolsCalc` here). Its work area is at USA 0x80299030 (Europe
0x80383C88). What each field holds is not known for sure yet: +0xA0 looks like the chosen tool and
+0x84 another tool value.

### Deftera's tumors (6-7)

When Deftera puts out a new tumor (USA 0x800F530C, Europe 0x800847A0, inside 0x800F3CC4 /
0x800831D0), the game picks a random spot on the 640x480 picture until it falls inside the allowed
places (0x80112504) and on the organ (0x801128B0 / 0x80023D0C, the organ's outline projected to the
picture). That loop has no way out: if no spot is both, the game freezes (issue #18).
`trauma-center-deftera-guard.patch` makes the organ test say yes after 4096 misses in a row in that
loop, and writes it to the log.

The game has 16 loops of that kind on each disc (a backward branch right after one of those tests,
with rand in its body): they also use 0x80112924 / 0x80023D84 and 0x80024BE0 / 0x80013DF4 (the
outline itself), and one (0x800FAD04 / 0x80089CF0) looks for a spot off the organ.
`trauma-center-spot-guard.patch` gives all 16 the same way out (misses only count when they come without a pause of more than 20 ms, as in a stuck loop); the list is in
`trauma_center_deftera_guard.cpp`, and the log line starts with "No spot fits".

### Backgrounds and pictures

The function that loads a picture (USA 0x80050B70, Europe 0x800C0518) gets the folder in r5 and the
file in r6, and returns in r3 the slot it went into. The story's backgrounds are in `./sprite/bg/`:
places are `bg%03d.tpx` and city maps `map%02d.tpx`. The background task has three slots (0 to 2),
and the one shown now is at +0x26C of its work area.

### Text

| | USA | Europe |
|---|---|---|
| The game's fast text is on (word) | 0x803A753C | 0x8046093C |
| This part of the story does not allow fast text (bit 0) | 0x803A7538 | 0x80460938 |
| How many messages are on screen | 0x802983A8 | 0x80382F30 |
| The Wii Remote's buttons this frame | 0x80281578 | 0x8038B368 |
| The episodes (0x18 bytes each, the chapter in the first word) | 0x80249778 | 0x802A8DB0 |

### Making a mod

This port's mods are patches to WiiCompiled (`patches/wiicompiled/`, in the order of `series.txt`).
The simplest kind wraps a game function:

```cpp
extern "C" void MyMod(CpuContext* ctx) {
    // before: ctx->gpr[3], ctx->gpr[4]... are the arguments
    GuestFunctions::BaseTranslation(0x8003C294u)(ctx);  // the original function
    // after: ctx->gpr[3] is what it returned
}
FOREIGN_GAME_WRAPPER(RKDEEB, 8003C294, MyMod);
```

and the same with the European address for `RKDP01`. A short, complete example is
`trauma-center-operation-by-tools.patch`, which wraps `itfToolPointerCalc` to know whether an operation is on.
To find a function's European address:

```sh
python3 tools/match_functions.py --target-dol orig/RKDP01/sys/main.dol \
    --target-symbols config/RKDP01/symbols.txt 0x8003C294
```

New mods are off by default: the game has to start like the original.
