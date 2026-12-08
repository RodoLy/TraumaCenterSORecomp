# Native runtime / Runtime nativo

[Español](#español) · [English](#english)

---

## Español

El camino para que el juego corra nativo en Windows (x64 y ARM64), sin
Dolphin: el mismo que tomó el
[port de Animal Parade](https://github.com/RodoLy/HarvestMoonAnimalParadeRecomp/blob/main/docs/NATIVE_RUNTIME.md),
con [WiiCompiled](https://github.com/patchzyy/wiicompiled). Su traductor
convierte el código del juego en C++ y su runtime reemplaza partes del SDK de
Nintendo (sistema, gráficos, video, disco, audio) por código nativo.

Ese código nativo busca funciones y variables del SDK en las direcciones de
*Mario Kart Wii*. Para cada una, este juego necesita la suya: eso son las
tablas `wiicompiled/RKDEEB-*-addresses.txt`.

### Cómo se llenaron

`tools/port_addresses.py` toma las tablas del port de Animal Parade, que ya
tienen cada dirección con su evidencia, y busca lo mismo aquí:

1. una función, por su nombre; si la base de firmas no la nombró, por su
   código (así se nombraron cinco funciones más en `symbols.txt`);
2. una variable, por el orden en que la alcanza la función de la evidencia;
3. si esa función no existe aquí o se compiló distinto, por cualquier otra
   función que alcance la variable, y todas tienen que coincidir.

`tests/test_wiicompiled_addresses.py` vuelve a comprobar cada fila contra
`main.dol` (con `TC_SO_DOL` apuntando a tu `orig/RKDEEB/sys/main.dol`).

### Cómo quedaron

Las 143 filas están completas y comprobadas. La herramienta pasó 108; las
otras 35 se encontraron leyendo el código, porque *Second Opinion* salió con
el Wii en 2006 y trae un SDK más viejo que Animal Parade o Mario Kart Wii
(2008). Las tablas ya no se regeneran con la herramienta: se mantienen a mano.

Lo que se aprendió en el camino:

- **El audio sí encaja.** El microcódigo de AX de este juego tiene el checksum
  `0xFA450138`, el AX viejo de los primeros juegos de Wii, y el mezclador de
  WiiCompiled ya lo conoce (es la variante que Dolphin llama "old AXWii"). Lo
  que cambia es la DRAM de la tarea: 0x2000 bytes en la dirección 0 del DSP,
  donde Mario Kart Wii usa 0x40 bytes en 0xCD2. WiiCompiled escribe los
  valores de Mario Kart Wii; hay que revisar al probarlo si eso importa.
- **La reverb estándar** (`AXFXReverbStd`) no existe aquí; el juego usa
  `AXFXReverbHi`, que corre traducida. Esas filas quedan en "-".
- **El juego nunca arma listas de comandos de GX** (no enlaza
  `GXBeginDisplayList`), así que esas variables tampoco existen.
- **VI** guarda sus variables en otro orden: cada una se encontró por lo que
  hace el código con ella.

### La capa del juego

- `wiicompiled/RKDEEB.yml`: el manifiesto para el traductor.
- `wiicompiled/RKDEEB-MAP.txt`: las 7838 funciones, de `tools/export_wiicompiled_map.py`.
- `tools/export_wiicompiled_layer.py` coloca 260 de las 582 funciones nativas
  de WiiCompiled en las direcciones de este juego (Animal Parade: 302). Las que
  faltan son funciones del SDK que este juego no tiene o que todavía no tienen
  nombre; esas corren traducidas. Hay que correrla sobre un clon de
  WiiCompiled con los parches de `patches/wiicompiled/` ya aplicados: algunas
  nativas (por ejemplo `C_MTXPerspective`) solo existen después del parche. Sin
  ellas el ejecutable se detiene al arrancar con «Stale generated indirect
  dispatch winner».
- `tools/name_from_reference_game.py` nombró 83 funciones del SDK copiando los
  nombres de Animal Parade donde el código es idéntico.
- El IOS es el 9, como dice el TMD del disco; el `OSInit` de este juego no se
  detiene si no coincide.

### Primera prueba

El paquete tradujo y compiló el juego, pero el ejecutable se cerraba al
instante (código `0xC0000409`, sin registros). WiiCompiled busca algunas
direcciones al arrancar, antes de `main`; cinco de ellas no existen en este
juego (las listas de comandos de GX y la reverb estándar), y una dirección que
falta lo detiene. `patches/wiicompiled/foreign-game-lazy-constants.patch` hace
que esas cinco se busquen solo cuando se usan, y este juego nunca las usa.

La segunda prueba llegó mucho más lejos: el sistema, el disco, el video, los
gráficos y el audio nativo arrancaron, y el código del juego empezó a correr.
Luego se congeló en el primer cuadro. El hilo de streaming de sonido
(0x8006F8B0) revisa tres variables para siempre sin esperar nunca: en el Wii el
sistema le quita el procesador cuando otro hilo está listo, pero en WiiCompiled
los hilos solo cambian cuando uno espera, así que ese hilo se quedaba con todo.
La carga de archivos (0x8000BCDC) espera igual, dando vueltas sobre una
bandera. `patches/wiicompiled/trauma-center-waits.patch` reemplaza esas dos
funciones por nativas que hacen lo mismo y esperan el siguiente retrace donde
el juego daba vueltas.

### Logros

`patches/wiicompiled/runtime-recomp-achievements.patch` añade los logros de
RecompLauncher ([Recomp Achievements](https://github.com/elripalda/RecompAchievements),
no RetroAchievements) con su biblioteca, copiada en
`third_party/RecompAchievements` (`sdk/` sin sus pruebas, y su LICENSE; el
commit está en `VERSION.txt`). `tools/apply_wiicompiled_patches.py` la copia a
`runtime/third_party/RecompAchievements` antes de los parches, y el parche la
compila desde su código en cada computadora, fuera del archivo precompilado del
runtime, sin la parte de RetroAchievements. `runtime/src/recomp_achievements.cpp`
llama a `rl_ach_init("wii", …)` al arrancar (`main.cpp`), a `rl_ach_frame()` en
cada retrazo de VI (`vi.cpp`, `AdvanceRetrace`) y a `rl_ach_save_loaded()`
cuando el juego lee su partida (`title/00010000/524b4445/data/save.dat`, o
`524b4450` con el disco europeo, en `nand_isfs.cpp` y `nand_api.cpp`). La
memoria se lee como la ordena rcheevos para Wii: MEM1 en
`0x00000000`–`0x017FFFFF` (`0x80000000` en la consola) y los primeros 64 MB de
MEM2 en `0x10000000`–`0x13FFFFFF` (`0x90000000`), en big-endian. Este juego no
tiene trucos, así que nada llama hoy a `rl_ach_casual()`; un truco futuro
llamaría a `RecompAchievements::NoteCheat("cheats")`. Solo funciona si
RecompLauncher abrió el juego (`RL_SESSION`); para probarlo sin él,
`RL_ACH_TEST=1` (o la ruta de una lista) escribe cada mensaje en
`rl_achievements_test.log`.

---

## English

The path to running the game natively on Windows (x64 and ARM64), without
Dolphin: the one the
[Animal Parade port](https://github.com/RodoLy/HarvestMoonAnimalParadeRecomp/blob/main/docs/NATIVE_RUNTIME.md)
took, with [WiiCompiled](https://github.com/patchzyy/wiicompiled). Its
translator turns the game's code into C++, and its runtime replaces parts of
Nintendo's SDK (system, graphics, video, disc, audio) with native code.

That native code looks for SDK functions and variables at *Mario Kart Wii*'s
addresses. This game needs its own address for each one: those are the
`wiicompiled/RKDEEB-*-addresses.txt` tables.

### How they were filled in

`tools/port_addresses.py` takes the Animal Parade port's tables, which already
hold each address with its evidence, and looks for the same thing here:

1. a function, by its name; when the signature database did not name it, by
   its code (that is how five more functions got their names in
   `symbols.txt`);
2. a variable, by the order in which the evidence function reaches it;
3. when that function is missing here or was built differently, through every
   other function that reaches the variable, which must all agree.

`tests/test_wiicompiled_addresses.py` checks every row again against
`main.dol` (with `TC_SO_DOL` pointing at your `orig/RKDEEB/sys/main.dol`).

### How they ended up

All 143 rows are filled in and checked. The tool carried over 108; the other
35 were found by reading the code, because *Second Opinion* launched with the
Wii in 2006 and carries an older SDK than Animal Parade or Mario Kart Wii
(2008). The tables are no longer regenerated with the tool: they are kept by
hand.

What was learned on the way:

- **The audio does fit.** This game's AX microcode has the checksum
  `0xFA450138`, the old AX of the first Wii games, and WiiCompiled's mixer
  already knows it (the variant Dolphin calls "old AXWii"). What differs is
  the task's DRAM: 0x2000 bytes at DSP address 0, where Mario Kart Wii uses
  0x40 bytes at 0xCD2. WiiCompiled writes Mario Kart Wii's values; whether
  that matters is to be seen when testing.
- **The standard reverb** (`AXFXReverbStd`) is not here; the game uses
  `AXFXReverbHi`, which runs translated. Those rows are "-".
- **The game never builds GX display lists** (it does not link
  `GXBeginDisplayList`), so those variables do not exist either.
- **VI** keeps its variables in another order: each was found by what the
  code does with it.

### The game layer

- `wiicompiled/RKDEEB.yml`: the manifest for the translator.
- `wiicompiled/RKDEEB-MAP.txt`: the 7838 functions, from `tools/export_wiicompiled_map.py`.
- `tools/export_wiicompiled_layer.py` places 260 of WiiCompiled's 582 natives
  at this game's addresses (Animal Parade: 302). The rest are SDK functions this
  game does not have or that are not named yet; those run translated. Run it on
  a WiiCompiled clone with the patches in `patches/wiicompiled/` already
  applied: some natives (for example `C_MTXPerspective`) only exist after the
  patch. Without them the executable stops at startup with "Stale generated
  indirect dispatch winner".
- `tools/name_from_reference_game.py` named 83 SDK functions by copying Animal
  Parade's names where the code is identical.
- The IOS is 9, as the disc's TMD says; this game's `OSInit` does not stop when
  it differs.

### First test

The package translated and compiled the game, but the program closed at once
(code `0xC0000409`, no logs). WiiCompiled looks up some addresses at start-up,
before `main`; five of them do not exist in this game (the GX display lists and
the standard reverb), and a missing address stops it.
`patches/wiicompiled/foreign-game-lazy-constants.patch` makes those five be
looked up only when used, and this game never uses them.

The second test went much further: the system, the disc, video, graphics and
the native audio started, and the game's own code began to run. Then it froze
on its first frame. The sound streaming thread (0x8006F8B0) checks three
variables forever and never waits: on the Wii the OS takes the processor away
when another thread is ready, but WiiCompiled's threads only switch when one
waits, so that thread kept everything. Loading a file (0x8000BCDC) waits the
same way, spinning on a flag. `patches/wiicompiled/trauma-center-waits.patch`
replaces both with natives that do the same and wait for the next retrace
where the game spun.

### Achievements

`patches/wiicompiled/runtime-recomp-achievements.patch` adds RecompLauncher's
achievements ([Recomp Achievements](https://github.com/elripalda/RecompAchievements),
not RetroAchievements) with its library, vendored in
`third_party/RecompAchievements` (`sdk/` without its tests, and its LICENSE;
the commit is in `VERSION.txt`). `tools/apply_wiicompiled_patches.py` copies it
to `runtime/third_party/RecompAchievements` before the patches, and the patch
compiles it from source on every computer, outside the precompiled runtime
archive, without the RetroAchievements part. `runtime/src/recomp_achievements.cpp`
calls `rl_ach_init("wii", …)` at start (`main.cpp`), `rl_ach_frame()` on every
VI retrace (`vi.cpp`, `AdvanceRetrace`) and `rl_ach_save_loaded()` when the
game reads its save (`title/00010000/524b4445/data/save.dat`, or `524b4450`
with the European disc, in `nand_isfs.cpp` and `nand_api.cpp`). Memory is read
the way rcheevos lays out a Wii: MEM1 at `0x00000000`–`0x017FFFFF`
(`0x80000000` on the console) and MEM2's first 64 MB at
`0x10000000`–`0x13FFFFFF` (`0x90000000`), big-endian. This game has no cheats,
so nothing calls `rl_ach_casual()` today; a future cheat would call
`RecompAchievements::NoteCheat("cheats")`. It only works when RecompLauncher
started the game (`RL_SESSION`); to test it without, `RL_ACH_TEST=1` (or the
path of a list) writes every message to `rl_achievements_test.log`.
