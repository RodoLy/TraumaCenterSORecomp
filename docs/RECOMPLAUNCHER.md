# RecompLauncher

[Español abajo](#español)

[RecompLauncher](https://recomplauncher.com) installs and starts PC ports from their GitHub
releases. The Windows package carries a `recomplauncher.json` (from `packaging/windows/`), the file
RecompLauncher reads to know how to start the game and which settings to show on its page. Its
format is RecompLauncher's own: `docs/DEVELOPERS.md` and `docs/recomplauncher.schema.json` in
[its repository](https://github.com/elripalda/RecompLauncher). There the port is called
**Trauma Center: Second Recompinion**.

What it says:

- **Start:** Play opens `Launcher.exe`. The game is built on the player's PC from their disc, so the
  launcher has to run first: it asks for the disc, prepares the game (and builds again after an
  update) and starts it. There is no `game` part: the launcher finds the disc itself.
- **Waiting for the game:** RecompLauncher sets `RECOMPLAUNCHER=1` for the program it starts. Then
  the launcher hides after starting the game and closes when the game does, because RecompLauncher
  takes the end of the program for the end of the game and backs up the saves at that moment.
- **Settings:** how you play (`[controls] mode`), pausing in the background, the start-up mods, the
  wide operations, the drawn scenes and the game's language, each a line of
  `UserData\Config.toml`. The launcher, the F10 menu and RecompLauncher read and write the same
  lines, so each one shows what the others changed. They all start as the original game.
- **Saves:** both discs', `UserData\NAND\title\00010000\524b4445\data` (USA, RKDE) and
  `...\524b4450\data` (Europe, RKDP). Logs: `UserData\Logs`, with a button to open them.

It follows the file of the Animal Parade port, which was checked against RecompLauncher's code; this
one has not been tried in RecompLauncher itself yet. Its Developer tools (Settings > Developers, then
"Add a build" with the package folder) check it.

---

## Español

[RecompLauncher](https://recomplauncher.com) instala y abre ports de PC desde sus releases de
GitHub. El paquete de Windows trae un `recomplauncher.json` (de `packaging/windows/`), el archivo
que RecompLauncher lee para saber cómo abrir el juego y qué ajustes mostrar en su página. El formato
es el de RecompLauncher: `docs/DEVELOPERS.md` y `docs/recomplauncher.schema.json` en
[su repositorio](https://github.com/elripalda/RecompLauncher). Ahí el port se llama
**Trauma Center: Second Recompinion**.

Lo que dice:

- **Abrir:** Jugar abre `Launcher.exe`. El juego se compila en la PC de cada quien desde su disco,
  así que primero tiene que correr el launcher: pide el disco, prepara el juego (y lo vuelve a
  compilar después de una actualización) y lo abre. No tiene la parte `game`: el launcher encuentra
  el disco solo.
- **Esperar al juego:** RecompLauncher pone `RECOMPLAUNCHER=1` al programa que abre. Entonces el
  launcher se oculta al abrir el juego y se cierra cuando el juego se cierra, porque RecompLauncher
  toma el final del programa como el final del juego y en ese momento respalda las partidas.
- **Ajustes:** cómo se juega (`[controls] mode`), pausar en segundo plano, los mods de arranque, las
  operaciones anchas, las escenas dibujadas y el idioma del juego, cada uno una línea de
  `UserData\Config.toml`. El launcher, el menú F10 y RecompLauncher leen y escriben las mismas
  líneas, así que cada uno muestra lo que cambiaron los otros. Todos empiezan como el juego original.
- **Partidas:** las de los dos discos, `UserData\NAND\title\00010000\524b4445\data` (EE. UU., RKDE)
  y `...\524b4450\data` (Europa, RKDP). Registros: `UserData\Logs`, con un botón para abrirlos.

Sigue el archivo del port de Animal Parade, que se revisó contra el código de RecompLauncher; este
todavía no se probó dentro de RecompLauncher. Sus herramientas de desarrollador (Settings >
Developers, luego "Add a build" con la carpeta del paquete) lo revisan.
