# El disco europeo / The European disc

[Español](#español) · [English](#english)

## Español

`RKDP01`, revisión 0, SHA-1 del `main.dol` `7700acf2e73fbd5be907a0313ab70b8b204a2f79`. Es la única
versión con la traducción oficial al español (también trae inglés, francés, alemán e italiano). Este
documento junta lo que se sabe para jugarla en el port. El repositorio no trae nada del disco: ni
textos, ni imágenes, ni la fuente.

### Qué trae el disco

- **Textos por idioma.** Cada idioma tiene sus propios `operation/msg_ope_xx.pak`, `msg_evt_xx.pak` y
  `msg_cnf_xx.pak` (`en`, `fr`, `ge`, `it`, `sp`) y `storyflow/msg/explanation_xx.bm2`.
- **Imágenes por idioma.** Carpetas `EN`, `FR`, `GE`, `IT` y `SP` en `title`, `pause`, `result`,
  `operation` y en `sprite/` (`bg`, `karte`, `lmap`, `ope`, `pointer`, `saveload`, `storyflow`).
- **El video del final por idioma** (`movie/ed_sp.thp` y los demás).
- **Una fuente con acentos.** La del disco de EE. UU. está en Shift-JIS (codificación 2 de RFNT, 1.4 MB,
  con japonés) y no tiene letras acentuadas. La europea está en Windows-1252 (codificación 3, 81 KB) y
  los textos `_sp` usan esa misma codificación (á, é, í, ó, ú, ñ, ¿, ¡).
- **Parte del texto va dentro de `main.dol`**, ya traducido.

Por eso el español necesita el ejecutable europeo: el de EE. UU. no conoce las carpetas por idioma, ni
su fuente tiene acentos, ni trae el texto que va dentro del ejecutable.

### Qué cambia en el ejecutable

- **Se compiló de otra forma, con más optimización.** Guarda registros con `stmw` en vez de llamar a
  `_savegpr`, convierte llamadas finales en saltos y deja funciones pequeñas sin marco de pila. Por eso
  las direcciones no se pueden correr una cantidad fija.
- **Algunas estructuras cambiaron de tamaño.** Los registros del streaming de sonido miden 0xE0 bytes
  por canal en vez de 0xD8, y campos como la marca de terminado se movieron.
- **La tarea del título tiene dos pasos más** (su tabla de saltos va de 32 a 34 casos), así que sus
  números de paso no son los mismos.

### Emparejar las funciones

`tools/match_functions.py` empareja las funciones de los dos ejecutables por su código, sus llamadas,
las funciones que se pasan por dirección y su lugar entre funciones ya emparejadas. Con eso pasa
direcciones de código y de variables de uno a otro. Empareja 5271 de las 7802 funciones del de EE. UU.
y le pone a `config/RKDP01/symbols.txt` los nombres que ya tenía el de EE. UU.

Una variable que solo una función alcanza se da marcada para revisarla a mano: el ejecutable europeo a
veces arma dos direcciones en el otro orden y quedan cruzadas (pasó con los registros y los pedidos del
streaming). `tests/test_match_functions.py` comprueba con los dos discos las direcciones revisadas.

### Direcciones de los mods

Las que usan los parches `trauma-center-*`. ✓ = revisada a mano leyendo las dos versiones.

| EE. UU. / USA | Europa / Europe | Qué es / What it is | Cómo / How | ✓ |
|---|---|---|---|---|
| `0x8000D6E4` | `0x80108184` | crea una tarea / creates a task | same calls, built differently | ✓ |
| `0x80018FFC` | `0x80105608` | cuadro que muestra el video / frame the movie shows | same calls, built differently |  |
| `0x80019238` | `0x801057F4` | cuadros del video de apertura / opening movie frame count | same calls, built differently | ✓ |
| `0x801215AC` | `0x800C411C` | tarea del título ("TTL DRAW PROC") / title task ("TTL DRAW PROC") | pointed to, built differently | ✓ |
| `0x80121AB4` | `0x800C46C0` | regreso de la llamada anterior en el paso del video / return of that call in the movie step | pointed to, after the same call | ✓ |
| `0x80287320` | `0x8038AD30` | estado del reproductor de video / movie player state | 320  0x8038AD30  3 functions agree | ✓ |
| `0x803A7430` | `0x80460A98` | lista de tareas / task list | 5 functions agree |  |
| `0x803A743C` | `0x80460AA4` | lista de tareas / task list | 60AA4  6 functions agree |  |
| `0x803A7448` | `0x80460AB0` | lista de tareas / task list | 5 functions agree |  |
| `0x8000A574` | `0x800FD90C` | detiene el ciclo principal / stops the main loop | same code |  |
| `0x8000A5D4` | `0x800FD96C` | lo reanuda en 5 cuadros / resumes it in 5 frames | same calls |  |
| `0x8000BCDC` | `0x800FA028` | carga un archivo (cadFile.cpp) / loads a file (cadFile.cpp) | same calls, built differently |  |
| `0x8000BE60` | `0x800FA19C` | empieza una lectura / starts a read | same calls, built differently |  |
| `0x8000C354` | `0x800FE414` | reserva memoria / allocates memory | same calls, built differently | ✓ |
| `0x8000C444` | `0x800FE478` | libera memoria / frees memory | same calls, built differently |  |
| `0x8000DD4C` | `0x801087B0` | busca una tarea por nombre / finds a task by name | same calls, built differently |  |
| `0x8000E9B4` | `0x80106D58` | pone un fundido / sets a fade | same calls, built differently |  |
| `0x8000E9DC` | `0x80106D74` | quita el fundido / stops the fade | same calls, built differently |  |
| `0x80016A08` | `0x80109540` | arranca el hilo de sonido / starts the sound thread | same calls, built differently |  |
| `0x80018034` | `0x80104A94` | decodificador de video / movie decoder | same calls, built differently |  |
| `0x8003E588` | `0x800C7E80` | escena del título / title scene | same place, built differently |  |
| `0x8003E5AC` | `0x800C7EA4` | regreso dentro de la escena del título / return inside the title scene | same place, after the same call |  |
| `0x8006F8B0` | `0x800B2848` | hilo de streaming de sonido / sound streaming thread | pointed to, built differently | ✓ |
| `0x80094A58` | `0x8001F928` | registra archivo y línea / records file and line | same calls |  |
| `0x8011A7E8` | `0x800B2144` | busca un archivo ya cargado / finds a loaded file | same calls, built differently |  |
| `0x80134C9C` | `0x8012BFA8` | PPCMfhid2 / PPCMfhid2 | same code |  |
| `0x80144418` | `0x8018D060` | VIWaitForRetrace / VIWaitForRetrace | same code |  |
| `0x8016A828` | `0x8019282C` | WPADGetStatus / WPADGetStatus | same calls |  |
| `0x80177328` | `0x80171588` | ciclo de KPADInit / KPADInit loop | same calls, after the same call |  |
| `0x801FE570` | `0x80255928` | paso del streaming / streaming step | same calls, built differently |  |
| `0x802284D8` | `0x80288058` | texto "cadFile.cpp" / "cadFile.cpp" text | 2284D8  0x80288058  2 functions agree | ✓ |
| `0x80228A48` | `0x80288238` | texto "NandProc" / "NandProc" text | 5 functions agree | ✓ |
| `0x80282E98` | `0x8038D868` | tabla de escenas 3D / 3D scene table | 4 functions agree |  |
| `0x802B1490` | `0x8037FD80` | registros de streaming / streaming records | a mano / by hand | ✓ |
| `0x802B1728` | `0x80380030` | pedidos de streaming / streaming requests | a mano / by hand | ✓ |
| `0x8031BE28` | `0x8041F608` | estado de Bluetooth / Bluetooth status | 608  6 functions agree |  |
| `0x803A6740` | `0x8045FB70` | contador de pausa / pause counter | 3A6740  0x8045FB70  3 functions agree |  |
| `0x803A6850` | `0x80280258` | texto "slCheck" / "slCheck" text | same text | ✓ |
| `0x803A73F8` | `0x80460A18` | base del tiempo de cuadro / frame time base | 2 functions agree | ✓ |
| `0x803A73FC` | `0x80460A1C` | banderas del ciclo principal / main loop flags | 73FC  0x80460A1C  7 functions agree |  |
| `0x803A7404` | `0x80460A24` | fundido pendiente / fade pending | 5 functions agree |  |
| `0x803A7408` | `0x80460A28` | valor del fundido / fade value | 5 functions agree |  |
| `0x803A740C` | `0x80460A2C` | valor del fundido / fade value | 5 functions agree |  |
| `0x803A7458` | `0x804609D0` | tiempo de cuadro / frame time | 1 function, checked by hand | ✓ |
| `0x803A7488` | `0x80460A00` | puntero a la partida / save data pointer | 17 functions agree |  |
| `0x803A7688` | `0x80460A14` | cargador del menú HOME / HOME menu loader | 460A14  4 functions agree |  |
| `0x803A76A0` | `0x80460868` | estado de cada canal / channel states | 1 function, checked by hand | ✓ |
| `0x803A76E0` | `0x80460870` | marca de streaming / streaming mark | 11 functions agree |  |
| `0x803A76E4` | `0x80460874` | marca de streaming / streaming mark | 76E4  0x80460874  7 functions agree |  |
| `0x803A76E8` | `0x80460878` | marca de streaming / streaming mark | 5 functions agree |  |
| `0x803A788C` | `0x80460914` | tarea de guardado / save task | 460914  4 functions agree |  |
| `0x8000E79C` | `0x80106B58` | puntero X / pointer X | same calls, built differently |  |
| `0x8000E8A4` | `0x80106C54` | puntero Y / pointer Y | same calls, built differently |  |
| `0x80281578` | `0x8038B368` | muestras de KPAD / KPAD samples | 20 functions agree, 1 not |  |
| `0x80282B58` | `0x8038D508` | escala del puntero / pointer scale | 11 functions agree |  |
| `0x80096B38` | `0x8001E070` | número de episodio / episode number | same calls, built differently |  |
| `0x80015CFC` | `0x800FA33C` | lee un bit de progreso / reads a progress bit | same calls, built differently |  |
| `0x80015D1C` | `0x800FA35C` | pone un bit de progreso / sets a progress bit | same calls, built differently |  |
| `0x8001CEBC` | `0x80105F98` | guarda en la NAND / NAND write task | same code |  |
| `0x800204C8` | `0x8010A33C` | menú del título, opción 2 / title menu, item 2 | same calls, built differently |  |
| `0x8000F120` | `0x800F77F4` | fin de cada cuadro / end of each frame | same calls, built differently | ✓ |

### Qué falta para jugarla

1. Las tablas del SDK para el runtime (`wiicompiled/RKDP01-*-addresses.txt`, con
   `tools/port_addresses.py`), el manifiesto `wiicompiled/RKDP01.yml` y su mapa.
2. Que `play.ps1`, el empaquetado y el runtime acepten `RKDP01` además de `RKDEEB`.
3. El idioma: el runtime ya contesta `SCGetLanguage` desde `[console] language` (se hizo para Animal
   Parade); falta conectarlo en la dirección del ejecutable europeo.
4. 60 Hz: que el juego europeo corra a 60 Hz como el de EE. UU.
5. Los mods: los números de paso del título, el parche de esperas (estructuras de otro tamaño) y los
   textos de controles en español, en los archivos y posiciones del disco europeo.

## English

`RKDP01`, revision 0, `main.dol` SHA-1 `7700acf2e73fbd5be907a0313ab70b8b204a2f79`. It is the only
version with the official Spanish translation (it also has English, French, German and Italian). This
document gathers what is known to play it in the port. The repository holds nothing from the disc: no
text, no pictures, no font.

### What the disc has

- **Text per language.** Each language has its own `operation/msg_ope_xx.pak`, `msg_evt_xx.pak` and
  `msg_cnf_xx.pak` (`en`, `fr`, `ge`, `it`, `sp`) and `storyflow/msg/explanation_xx.bm2`.
- **Pictures per language.** `EN`, `FR`, `GE`, `IT` and `SP` folders in `title`, `pause`, `result`,
  `operation` and under `sprite/` (`bg`, `karte`, `lmap`, `ope`, `pointer`, `saveload`, `storyflow`).
- **The ending movie per language** (`movie/ed_sp.thp` and the others).
- **A font with accents.** The USA disc's is Shift-JIS (RFNT encoding 2, 1.4 MB, with Japanese) and has
  no accented letters. The European one is Windows-1252 (encoding 3, 81 KB), and the `_sp` text uses the
  same encoding (á, é, í, ó, ú, ñ, ¿, ¡).
- **Some text sits inside `main.dol`**, already translated.

So Spanish needs the European executable: the USA one does not know the per-language folders, its font
has no accents, and it lacks the text that lives in the executable.

### What changes in the executable

- **It was built differently, with more optimization.** It saves registers with `stmw` instead of
  calling `_savegpr`, turns final calls into jumps and leaves small functions without a stack frame. So
  addresses cannot be shifted by a fixed amount.
- **Some structures changed size.** The sound streaming records are 0xE0 bytes per channel instead of
  0xD8, and fields such as the done mark moved.
- **The title task has two more steps** (its jump table goes from 32 to 34 cases), so its step numbers
  are not the same.

### Pairing the functions

`tools/match_functions.py` pairs the two executables' functions by their code, their calls, the
functions handed around by address and their place between functions already paired. With that it
carries code and variable addresses from one to the other. It pairs 5271 of the USA build's 7802
functions and gives `config/RKDP01/symbols.txt` the names the USA one already had.

A variable only one function reaches is given marked for a person to check: the European build
sometimes puts two addresses together in the other order, which lines them up crossed (it happened with
the streaming records and requests). `tests/test_match_functions.py` checks the confirmed addresses
against both discs.

### The mods' addresses

The bilingual table in the Spanish section lists the addresses the `trauma-center-*` patches use.
✓ = checked by hand, reading both builds.

### What is left to play it

1. The SDK tables for the runtime (`wiicompiled/RKDP01-*-addresses.txt`, with
   `tools/port_addresses.py`), the `wiicompiled/RKDP01.yml` manifest and its map.
2. `play.ps1`, the packaging and the runtime accepting `RKDP01` as well as `RKDEEB`.
3. The language: the runtime already answers `SCGetLanguage` from `[console] language` (done for Animal
   Parade); it needs hooking at the European executable's address.
4. 60 Hz: the European game running at 60 Hz like the USA one.
5. The mods: the title's step numbers, the waits patch (structures of another size) and the control
   texts in Spanish, in the European disc's files and positions.
