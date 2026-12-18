// The launcher's page: its screens, its words in English and Spanish, and the messages to and from
// the program around it (host/launcher.cpp). Opened in a browser on its own, it runs with a pretend
// program (see "Without the program" at the end), which is how the design can be looked at and tried.
//
// La página del launcher: sus pantallas, sus textos en inglés y español, y los mensajes con el
// programa que la muestra (host/launcher.cpp). Abierta sola en un navegador, finge ese programa.
//
// Messages to the program:
//   { cmd: 'hello' }                         send the state
//   { cmd: 'chooseDisc' }                    ask for a disc image, remember it and prepare it
//   { cmd: 'selectDisc', id }                play the other remembered disc from now on (RKDEEB, RKDP01)
//   { cmd: 'play' } | { cmd: 'prepare' }     prepare (quick when nothing changed); play also starts it
//   { cmd: 'rebuild' }                       prepare everything again (play.ps1 -Rebuild)
//   { cmd: 'cancel' }                        stop the preparation
//   { cmd: 'setOption', key, value }         one setting of Config.toml (OPTION_KEYS below)
//   { cmd: 'resetOptions' }                  every setting back to the original game
//   { cmd: 'setKey', action, scancode }      a keyboard key for a button, or for a motion (push, pull,
//                                            turnLeft, turnRight)
//   { cmd: 'setPad', action, value }         a controller button for a button
//   { cmd: 'resetControls' }                 the keys and buttons the game starts with
//   { cmd: 'pairWii' }                       look for a Wii Remote in pairing mode and pair it
//   { cmd: 'openFolder' } | { cmd: 'openLog' }
//   { cmd: 'setUiLanguage', value } | { cmd: 'minimize' } | { cmd: 'drag' } | { cmd: 'exit' }
//   { cmd: 'update', version }               download that version and put it over this one (update.ps1)
//   { cmd: 'seenWhatsNew', version }         that version's notes were shown: not again
//   { cmd: 'droppedDisc' } + the dropped file  a file dropped on the window (its path goes with it)
// Messages from the program:
//   { type: 'state', ... }                   everything the page shows about the game (onState)
//   { type: 'progress', stage, fraction }    the preparation: 0 extract, 1 translate, 2 compile
//   { type: 'finished', ok, cancelled, error }
//   { type: 'wii', state, message }          the pairing: 'searching', 'connected', 'idle', 'failed'
//   { type: 'toast', key }                   a line at the bottom (a key of STRINGS)
//   { type: 'update', fraction, error }      how far the download of a new version is, or why it failed

'use strict';

// ---------------------------------------------------------------------------------------------
// Words.

const STRINGS = {
  en: {
    tagline: 'PC PORT', language: 'Language', minimize: 'Minimize', close: 'Close',
    stepLabel: 'Step', stepDisc: 'Disc', stepPrepare: 'Prepare', stepPlay: 'Play',
    options: 'Options', optionsCaps: 'OPTIONS', controls: 'Controls', controlsCaps: 'CONTROLS', mods: 'Mods', modsCaps: 'MODS',
    sideNote: 'The same options are inside the game, on F10.',
    discTitle: 'Choose your disc',
    discBody: 'Use your own copy of Trauma Center: Second Opinion for Wii. The port builds the game from it and ships nothing from the disc.',
    dropHere: 'Drop your .rvz or .iso file here', browse: 'Find disc…', orDrop: 'or drop it on this plate',
    yourDiscs: 'Your discs: click one to play it.',
    discUsa: 'Trauma Center: Second Opinion (USA)', discEurope: 'Trauma Center: Second Opinion (Europe)',
    discUsaShort: 'USA', discEuropeShort: 'Europe', notAdded: 'Not added yet', playing: 'PLAYS NOW', built: 'PREPARED', notBuilt: 'NOT PREPARED',
    compatible: 'Supported: the USA disc (RKDEEB) and the European one (RKDP01). Only the European disc has other languages; both can be kept.',
    private: 'Your disc never leaves your computer.', back: 'Back',
    prepTitle: 'Preparing the game', ghostProgress: 'Progress',
    prepLine1: 'The first time takes several minutes.', prepLine2: 'After that the game opens straight away.',
    running: 'RUNNING', done: 'DONE', waiting: 'WAITING',
    stageExtract: 'Extracting the disc', stageTranslate: 'Translating the game code', stageCompile: 'Compiling',
    cancel: 'Cancel', tryAgain: 'Try again', failedTitle: 'It did not finish', cancelled: 'The preparation was cancelled.',
    readyTitle: 'Ready to operate', play: 'Play', playCaps: 'OPERATION READY', prepareCaps: 'PREPARE AND PLAY',
    f10: 'The options can also be changed inside the game with F10. They all start like the original game.',
    openFolder: 'Open settings folder', openLog: 'Open the newest log', rebuild: 'Prepare again', changeDisc: 'Change disc',
    doneButton: 'Done', opening: 'Opening the game…', noLog: 'There are no logs yet.',
    groupControls: 'CONTROLS', setKeys: 'SET KEYS ›', controlMode: 'How you play',
    modeMouse: 'MOUSE', modeKeys: 'MOUSE + KEYS', modePad: 'MOUSE + PAD', modeWii: 'WII REMOTE',
    modeWiiHint: 'Only the Wii Remote plays; pair it in Controls. If none is on when the game opens, the mouse plays.',
    pause: 'Pause in the background', fastForward: 'Fast-forward with Tab',
    groupStart: 'START-UP',
    skipLauncher: 'Open the game directly', skipLauncherHint: 'Hold Shift while opening to show it. Turn it off in the game with F10.',
    checkUpdates: 'Look for new versions', checkUpdatesHint: 'Asks GitHub when the launcher opens.',
    groupLauncher: 'LAUNCHER',
    modsFooter: 'They all start off, so the game plays like the original, and apply at once. Also in the game: F10 > Mods.',
    modsOn: (on, all) => on + ' OF ' + all + ' ON', modOn: 'ON', modOff: 'OFF', groupStory: 'STORY',
    groupPicture: 'PICTURE', operations: 'Operations (3D)', scenes: 'Drawn scenes (story, menus)',
    resolution: 'Internal resolution', display: 'Display', showFps: 'Frames per second',
    off: 'OFF', on: 'ON', original: 'ORIGINAL', wide: 'WIDE', zoom: 'ZOOM', stretch: 'STRETCH', windowRes: 'WINDOW',
    window: 'WINDOW', fullscreen: 'FULL SCREEN', show: 'SHOW', hide: 'HIDE',
    noteOriginal: '4:3, like the Wii.', noteWide: 'Fills your screen, ultrawide ones too: the operations show more at the sides.',
    noteBars: 'Like the game, with bars at the sides.', noteZoom: 'Not recommended: cuts the top and bottom of some screens.',
    noteStretch: 'Not recommended: makes the characters and the text wider.',
    groupGame: 'GAME', gameLanguage: 'Game language', previous: 'Previous', next: 'Next',
    optionsFooter: 'They all start like the original game. Saved to Config.toml and applied when the game opens.', reset: 'Reset to original',
    device: 'Device', keyboard: 'KEYBOARD', controller: 'CONTROLLER', motions: 'MOTIONS',
    motionPush: 'Push', motionPull: 'Pull', motionTurnLeft: 'Turn \u21ba', motionTurnRight: 'Turn \u21bb',
    rolePush: 'Defibrillator', rolePull: 'The bomb\u2019s plugs', roleTurn: 'Bones, screws',
    motionsFooter: 'Click a key to change it. If the new one is in use, the two swap. The mouse\u2019s way always works too.',
    keysCaps: 'KEYS', capBothForward: 'L+R \u2191', capBothBack: 'L+R \u2193', capWheel: 'WHEEL',
    hintMotions: 'The Wii Remote pushed, pulled or turned. The mouse does it in every mode; these keys too. A key already in use swaps.',
    wiiRemoteCaps: 'WII REMOTE', nunchukCaps: 'NUNCHUK', mouseCaps: 'MOUSE', dpad: 'D-pad', stick: 'Stick', pointer: 'Pointer',
    roleA: 'Use the tool', roleB: 'Healing Touch (+ Z)', roleZ: 'Healing Touch (+ B)', roleStick: 'Pick a tool', rolePlus: 'Pause',
    roleMinus: 'Fast text',
    rolePointer: 'Aim', roleClickA: 'Hold to grab', roleClickB: 'Hold: Healing Touch',
    capMouse: 'MOUSE', capLeftClick: 'L CLICK', capRightClick: 'R CLICK', capLeftStick: 'LEFT STICK',
    press: 'PRESS…', none: '—',
    hintMouse: 'How you play: MOUSE. Click a tool to pick it, like the DS stylus.',
    hintKeys: 'How you play: MOUSE + KEYS. Keys 1 to 8 also pick tools, clockwise from the top.',
    hintPad: 'How you play: MOUSE + PAD. The stick picks tools, like the Nunchuk.',
    hintWii: 'How you play: WII REMOTE. While it plays, the keys, the controller and the mouse are not used.',
    pairWii: 'Pair a Wii Remote', pairNote: 'Searches for a few seconds. Paired with SYNC, Windows remembers it: next time just press a button on it.',
    autoPair: 'Look for Wii Remotes on their own', sensorBarCaps: 'SENSOR BAR', sensorBar: 'Where it sits', below: 'BELOW THE TV', above: 'ABOVE THE TV',
    irSensitivity: 'Pointer sensitivity', sensorNote: 'The pointer needs a sensor bar: the Wii\u2019s own plugged into power, a USB one or a DolphinBar.',
    wiiIdle: 'NOT CONNECTED', wiiSearching: 'SEARCHING…', wiiConnected: 'CONNECTED', wiiFailed: 'NOT FOUND',
    detailIdle: 'Paired before? Just press any button on it.', detailSearching: 'Press the red SYNC button (or 1 and 2) on the Wii Remote.',
    detailConnected: 'A Wii Remote is paired. It plays when the game opens.', detailNoBluetooth: 'This computer has no Bluetooth.',
    detailFailed: 'No Wii Remote answered. Press its red SYNC button and try again.',
    wiiFooter: 'The same settings are in the game: F10 > Controller > Wii Remote setup.',
    ctlFooter: 'Click a key to change it. If the new one is in use, the two swap. Also in the game: F10 > Controller.',
    listenKey: 'Press the new key for {name}. Esc cancels.', listenPad: 'Press a button on the controller for {name}. Esc cancels.',
    reserved: 'F10 opens the game\u2019s menu; choose another key.', ctlReset: 'Default keys', changeTo: 'Change {name}, now {key}',
    wrongDisc: 'That file is not a Trauma Center: Second Opinion disc.',
    updateNew: 'NEW VERSION', updateTo: (v) => 'Update to v' + v, updating: 'UPDATING…',
    updateLine: (from, to) => 'v' + from + '  →  v' + to,
    updateHint: (v) => 'v' + v + ' is out. It is downloaded from GitHub and put over this one: your saves and settings stay. Then the game is prepared again.',
    updatingHint: 'Downloading the new version. When it is done, the launcher closes for a moment, puts it in place and opens again.',
    updateFailed: (e) => 'The update failed: ' + e + ' You can download it by hand from the GitHub page.',
    whatsNew: (v) => 'WHAT\u2019S NEW IN V' + v, whatsNewClose: 'Let\u2019s operate!'
  },
  es: {
    tagline: 'PORT PARA PC', language: 'Idioma', minimize: 'Minimizar', close: 'Cerrar',
    stepLabel: 'Paso', stepDisc: 'Disco', stepPrepare: 'Preparar', stepPlay: 'Jugar',
    options: 'Opciones', optionsCaps: 'OPCIONES', controls: 'Controles', controlsCaps: 'CONTROLES', mods: 'Mods', modsCaps: 'MODS',
    sideNote: 'Las mismas opciones están dentro del juego, en F10.',
    discTitle: 'Elige tu disco',
    discBody: 'Usa tu propia copia de Trauma Center: Second Opinion para Wii. El port arma el juego a partir de ella y no trae nada del disco.',
    dropHere: 'Arrastra aquí el archivo .rvz o .iso', browse: 'Buscar disco…', orDrop: 'o suéltalo sobre esta placa',
    yourDiscs: 'Tus discos: haz clic en uno para jugarlo.',
    discUsa: 'Trauma Center: Second Opinion (EE. UU.)', discEurope: 'Trauma Center: Second Opinion (Europa)',
    discUsaShort: 'EE. UU.', discEuropeShort: 'Europa', notAdded: 'Todavía no está', playing: 'SE JUEGA', built: 'PREPARADO', notBuilt: 'SIN PREPARAR',
    compatible: 'Compatibles: el disco de EE. UU. (RKDEEB) y el europeo (RKDP01). Solo el europeo trae otros idiomas; se pueden tener los dos.',
    private: 'Tu disco no sale de tu computadora.', back: 'Volver',
    prepTitle: 'Preparando el juego', ghostProgress: 'Progreso',
    prepLine1: 'La primera vez tarda varios minutos.', prepLine2: 'Después el juego se abre directo.',
    running: 'EN CURSO', done: 'LISTO', waiting: 'EN ESPERA',
    stageExtract: 'Extrayendo el disco', stageTranslate: 'Traduciendo el código del juego', stageCompile: 'Compilando',
    cancel: 'Cancelar', tryAgain: 'Intentar de nuevo', failedTitle: 'No terminó', cancelled: 'Se canceló la preparación.',
    readyTitle: 'Listo para operar', play: 'Jugar', playCaps: 'OPERACIÓN LISTA', prepareCaps: 'PREPARAR Y JUGAR',
    f10: 'Las opciones también se cambian dentro del juego con F10. Todas empiezan como el juego original.',
    openFolder: 'Abrir carpeta de configuración', openLog: 'Abrir el registro más nuevo', rebuild: 'Volver a preparar', changeDisc: 'Cambiar de disco',
    doneButton: 'Listo', opening: 'Abriendo el juego…', noLog: 'Todavía no hay registros.',
    groupControls: 'CONTROLES', setKeys: 'CONFIGURAR ›', controlMode: 'Cómo se juega',
    modeMouse: 'MOUSE', modeKeys: 'MOUSE + TECLAS', modePad: 'MOUSE + CONTROL', modeWii: 'WII REMOTE',
    modeWiiHint: 'Solo juega el Wii Remote; se empareja en Controles. Si no hay uno al abrir el juego, juega el mouse.',
    pause: 'Pausar en segundo plano', fastForward: 'Adelantar con Tab',
    groupStart: 'ARRANQUE',
    skipLauncher: 'Abrir el juego directo', skipLauncherHint: 'Mantén Shift al abrir para verlo. Se quita dentro del juego con F10.',
    checkUpdates: 'Buscar versiones nuevas', checkUpdatesHint: 'Pregunta a GitHub al abrir el launcher.',
    groupLauncher: 'LAUNCHER',
    modsFooter: 'Todos empiezan apagados, así que se juega como el original, y se aplican al momento. También en el juego: F10 > Mods.',
    modsOn: (on, all) => on + ' DE ' + all + ' ACTIVADOS', modOn: 'SÍ', modOff: 'NO', groupStory: 'HISTORIA',
    groupPicture: 'IMAGEN', operations: 'Operaciones (3D)', scenes: 'Escenas dibujadas (historia, menús)',
    resolution: 'Resolución interna', display: 'Pantalla', showFps: 'Cuadros por segundo',
    off: 'NO', on: 'SÍ', original: 'ORIGINAL', wide: 'ANCHA', zoom: 'ZOOM', stretch: 'ESTIRAR', windowRes: 'VENTANA',
    window: 'VENTANA', fullscreen: 'COMPLETA', show: 'MOSTRAR', hide: 'OCULTAR',
    noteOriginal: '4:3, como en el Wii.', noteWide: 'Llena tu pantalla, también las ultrapanorámicas: las operaciones muestran más a los lados.',
    noteBars: 'Como el juego, con barras a los lados.', noteZoom: 'No recomendado: corta arriba y abajo de algunas pantallas.',
    noteStretch: 'No recomendado: hace más anchos a los personajes y el texto.',
    groupGame: 'JUEGO', gameLanguage: 'Idioma del juego', previous: 'Anterior', next: 'Siguiente',
    optionsFooter: 'Todas empiezan como el juego original. Se guardan en Config.toml y se aplican al abrir el juego.', reset: 'Restablecer a original',
    device: 'Dispositivo', keyboard: 'TECLADO', controller: 'CONTROL', motions: 'MOVIMIENTOS',
    motionPush: 'Empujar', motionPull: 'Jalar', motionTurnLeft: 'Girar \u21ba', motionTurnRight: 'Girar \u21bb',
    rolePush: 'Desfibrilador', rolePull: 'Enchufes de la bomba', roleTurn: 'Huesos, tornillos',
    motionsFooter: 'Haz clic en una tecla para cambiarla. Si la nueva ya se usa, las dos se intercambian. La forma del mouse siempre funciona también.',
    keysCaps: 'TECLAS', capBothForward: 'IZQ+DER \u2191', capBothBack: 'IZQ+DER \u2193', capWheel: 'RUEDA',
    hintMotions: 'El Wii Remote empujado, jalado o girado. El mouse lo hace en todos los modos; estas teclas también. Una tecla ya usada se intercambia.',
    wiiRemoteCaps: 'WII REMOTE', nunchukCaps: 'NUNCHUK', mouseCaps: 'MOUSE', dpad: 'Cruz', stick: 'Palanca', pointer: 'Puntero',
    roleA: 'Usar la herramienta', roleB: 'Healing Touch (+ Z)', roleZ: 'Healing Touch (+ B)', roleStick: 'Elegir herramienta', rolePlus: 'Pausa',
    roleMinus: 'Texto rápido',
    rolePointer: 'Apuntar', roleClickA: 'Mantén para agarrar', roleClickB: 'Mantén: Healing Touch',
    capMouse: 'MOUSE', capLeftClick: 'CLIC IZQ', capRightClick: 'CLIC DER', capLeftStick: 'PALANCA IZQ',
    press: 'PRESIONA…', none: '—',
    hintMouse: 'Cómo se juega: MOUSE. Haz clic en una herramienta para elegirla, como con el stylus del DS.',
    hintKeys: 'Cómo se juega: MOUSE + TECLAS. Las teclas 1 a 8 también eligen herramientas, en el sentido del reloj desde arriba.',
    hintPad: 'Cómo se juega: MOUSE + CONTROL. La palanca elige herramientas, como el Nunchuk.',
    hintWii: 'Cómo se juega: WII REMOTE. Mientras juega él, no se usan las teclas, el control ni el mouse.',
    pairWii: 'Emparejar un Wii Remote', pairNote: 'Busca unos segundos. Si lo emparejas con SYNC, Windows lo recuerda: la próxima vez basta con presionar un botón.',
    autoPair: 'Buscar Wii Remotes solo', sensorBarCaps: 'BARRA DE SENSORES', sensorBar: 'Dónde está', below: 'ABAJO DE LA TELE', above: 'ARRIBA DE LA TELE',
    irSensitivity: 'Sensibilidad del puntero', sensorNote: 'El puntero necesita una barra de sensores: la del Wii conectada a la corriente, una USB o una DolphinBar.',
    wiiIdle: 'SIN CONECTAR', wiiSearching: 'BUSCANDO…', wiiConnected: 'CONECTADO', wiiFailed: 'NO SE ENCONTRÓ',
    detailIdle: '¿Ya lo emparejaste antes? Solo presiona cualquier botón.', detailSearching: 'Presiona el botón rojo SYNC (o 1 y 2) en el Wii Remote.',
    detailConnected: 'Hay un Wii Remote emparejado. Juega al abrir el juego.', detailNoBluetooth: 'Esta computadora no tiene Bluetooth.',
    detailFailed: 'Ningún Wii Remote contestó. Presiona su botón rojo SYNC e inténtalo otra vez.',
    wiiFooter: 'Lo mismo está en el juego: F10 > Controller > Wii Remote setup.',
    ctlFooter: 'Haz clic en una tecla para cambiarla. Si la nueva ya se usa, las dos se intercambian. También en el juego: F10 > Controller.',
    listenKey: 'Presiona la nueva tecla para {name}. Esc cancela.', listenPad: 'Presiona un botón del control para {name}. Esc cancela.',
    reserved: 'F10 abre el menú del juego; elige otra tecla.', ctlReset: 'Teclas de inicio', changeTo: 'Cambiar {name}, ahora {key}',
    wrongDisc: 'Ese archivo no es un disco de Trauma Center: Second Opinion.',
    updateNew: 'VERSIÓN NUEVA', updateTo: (v) => 'Actualizar a la v' + v, updating: 'ACTUALIZANDO…',
    updateLine: (from, to) => 'v' + from + '  →  v' + to,
    updateHint: (v) => 'Ya salió la v' + v + '. Se baja de GitHub y se pone encima de esta: tus partidas y ajustes se quedan. Después el juego se prepara otra vez.',
    updatingHint: 'Bajando la versión nueva. Al terminar, el launcher se cierra un momento, la pone en su lugar y se vuelve a abrir.',
    updateFailed: (e) => 'No se pudo actualizar: ' + e + ' Puedes bajarla a mano de la página de GitHub.',
    whatsNew: (v) => 'NOVEDADES DE LA V' + v, whatsNewClose: '¡A operar!'
  }
};

// The two discs the package builds (packaging/windows/play.ps1 $supportedDiscs).
const DISCS = [
  { id: 'RKDEEB', name: 'discUsa', short: 'discUsaShort' },
  { id: 'RKDP01', name: 'discEurope', short: 'discEuropeShort' }
];

// The European disc's five languages, each written in its own language so a player can find theirs.
// The USA disc only has English, so the page only offers this with the European one.
const GAME_LANGUAGES = [
  ['english', 'ENGLISH'], ['spanish', 'ESPAÑOL'], ['french', 'FRANÇAIS'], ['german', 'DEUTSCH'], ['italian', 'ITALIANO']
];

// What every option is when the game is as the original (host/launcher.cpp kOptions has the same).
const ORIGINAL = {
  controlMode: 'mouse', pause: false, fastForward: false,
  skipScreens: false, skipOpening: false, skipLauncher: false, skipStory: false, holdText: false, toggleText: false, readOn: false,
  operations: 'original', scenes: 'bars', resolution: '1', display: 'window', showFps: false,
  gameLanguage: 'english', wiiAutoPair: true, sensorBar: 'below', irSensitivity: '3',
  // Not a change to the game: the launcher asking GitHub for a newer version, on unless turned off.
  checkUpdates: true
};

// Keys: the browser's name for each key (KeyboardEvent.code), the game's number for it (an SDL
// scancode, the USB key number) and how it shows.
const KEYS = [];
'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('').forEach((c, i) => KEYS.push(['Key' + c, 4 + i, c]));
'1234567890'.split('').forEach((c, i) => KEYS.push(['Digit' + c, 30 + i, c]));
for (let i = 1; i <= 12; ++i) KEYS.push(['F' + i, 57 + i, 'F' + i]);
'123456789'.split('').forEach((c, i) => KEYS.push(['Numpad' + c, 89 + i, 'NUM ' + c]));
KEYS.push(['Enter', 40, 'ENTER'], ['Escape', 41, 'ESC'], ['Backspace', 42, 'BACKSPACE'], ['Tab', 43, 'TAB'], ['Space', 44, 'SPACE'],
  ['Minus', 45, '-'], ['Equal', 46, '='], ['BracketLeft', 47, '['], ['BracketRight', 48, ']'], ['Backslash', 49, '\\'],
  ['Semicolon', 51, ';'], ['Quote', 52, "'"], ['Backquote', 53, '`'], ['Comma', 54, ','], ['Period', 55, '.'], ['Slash', 56, '/'],
  ['CapsLock', 57, 'CAPS LOCK'], ['Insert', 73, 'INSERT'], ['Home', 74, 'HOME'], ['PageUp', 75, 'PAGE UP'], ['Delete', 76, 'DELETE'],
  ['End', 77, 'END'], ['PageDown', 78, 'PAGE DOWN'], ['ArrowRight', 79, '→'], ['ArrowLeft', 80, '←'], ['ArrowDown', 81, '↓'], ['ArrowUp', 82, '↑'],
  ['NumpadDivide', 84, 'NUM /'], ['NumpadMultiply', 85, 'NUM *'], ['NumpadSubtract', 86, 'NUM -'], ['NumpadAdd', 87, 'NUM +'],
  ['NumpadEnter', 88, 'NUM ENTER'], ['Numpad0', 98, 'NUM 0'], ['NumpadDecimal', 99, 'NUM .'], ['IntlBackslash', 100, '<'],
  ['ControlLeft', 224, 'L CTRL'], ['ShiftLeft', 225, 'L SHIFT'], ['AltLeft', 226, 'L ALT'],
  ['ControlRight', 228, 'R CTRL'], ['ShiftRight', 229, 'R SHIFT'], ['AltRight', 230, 'R ALT']);
const KEY_NUMBER = Object.fromEntries(KEYS.map((k) => [k[0], k[1]]));
const KEY_LABEL = Object.fromEntries(KEYS.map((k) => [k[1], k[2]]));
const KEY_LABEL_ES = { 44: 'ESPACIO', 225: 'SHIFT IZQ', 229: 'SHIFT DER', 224: 'CTRL IZQ', 228: 'CTRL DER', 226: 'ALT IZQ', 230: 'ALT DER',
  42: 'RETROCESO', 57: 'BLOQ MAYÚS', 76: 'SUPR' };
const F10 = 67;

// Controller buttons: the standard layout's button numbers (the Gamepad API) as the game's names
// ([controller] in Config.toml), and how each shows (Xbox names, the most common).
const PAD_BUTTONS = ['south', 'east', 'west', 'north', 'left_shoulder', 'right_shoulder', 'left_trigger', 'right_trigger',
  'back', 'start', 'left_stick', 'right_stick', 'dpad_up', 'dpad_down', 'dpad_left', 'dpad_right', 'guide'];
const PAD_LABEL = { south: 'A', east: 'B', west: 'X', north: 'Y', left_shoulder: 'LB', right_shoulder: 'RB', left_trigger: 'LT',
  right_trigger: 'RT', back: 'VIEW', start: 'MENU', guide: 'GUIDE', left_stick: 'LS', right_stick: 'RS',
  dpad_up: 'D-PAD ↑', dpad_down: 'D-PAD ↓', dpad_left: 'D-PAD ←', dpad_right: 'D-PAD →', disabled: '—', unmapped: '—' };

// The rows of the controls screen: the Wii Remote and Nunchuk buttons. "id" is the game's own button
// (host/launcher.cpp kButtonNames: the GameCube buttons the emulated Wii Remote is made from).
const REMOTE_BINDS = [
  { id: 'a', wii: 'A', role: 'roleA' }, { id: 'b', wii: 'B', role: 'roleB' },
  { id: 'x', wii: '1' }, { id: 'y', wii: '2' }, { id: 'start', wii: '+', role: 'rolePlus' }, { id: 'z', wii: '−', role: 'roleMinus' },
  { id: 'up', wii: 'dpad ↑' }, { id: 'down', wii: 'dpad ↓' }, { id: 'left', wii: 'dpad ←' }, { id: 'right', wii: 'dpad →' }
];
const STICK_BINDS = [
  { id: 'stickUp', wii: 'stick ↑', role: 'roleStick' }, { id: 'stickDown', wii: 'stick ↓' },
  { id: 'stickLeft', wii: 'stick ←' }, { id: 'stickRight', wii: 'stick →' }
];
const NUNCHUK_BINDS = [{ id: 'l', wii: 'Z', role: 'roleZ' }, { id: 'r', wii: 'C' }];
// Trauma Center's motions on the keyboard: not Wii buttons but the Wii Remote pushed, pulled or turned
// (host/launcher.cpp kMotionKeys, Config.toml [controls] push_key...). "label" names them in words.
const MOTION_BINDS = [
  { id: 'push', label: 'motionPush', role: 'rolePush' }, { id: 'pull', label: 'motionPull', role: 'rolePull' },
  { id: 'turnLeft', label: 'motionTurnLeft', role: 'roleTurn' }, { id: 'turnRight', label: 'motionTurnRight', role: 'roleTurn' }
];
const ALL_BINDS = REMOTE_BINDS.concat(STICK_BINDS, NUNCHUK_BINDS, MOTION_BINDS);

function bindName(bind) {
  return bind.label ? t()[bind.label] : wiiLabel(bind.wii);
}

// The game's mods, as in the other ports' launchers: a list of cards (a switch, the name and one line),
// and the chosen one told in full beside it. Each is an option of Config.toml [mods] (host/launcher.cpp
// Options) made inside the game (WiiCompiled's runtime/src/hle/game_mods), off until turned on, and the
// same as F10 > Mods > Trauma Center. "group" is the title it is listed under.
const MOD_GROUPS = { startUp: 'groupStart', story: 'groupStory' };
const MODS = [
  { key: 'skipScreens', group: 'startUp',
    en: 'Skip warning, strap and logos', es: 'Saltar advertencia y logos',
    summary: { en: 'The start-up screens go by at once.', es: 'El inicio pasa de inmediato.' },
    hint: { en: 'The health and safety warning, the Wii Remote strap reminder and the logos go by at once, so the title comes up sooner. Nothing else changes.',
      es: 'La advertencia de salud, el recordatorio de la correa del Wii Remote y los logos pasan de inmediato, así que el título sale antes. Nada más cambia.' } },
  { key: 'skipOpening', group: 'startUp',
    en: 'Skip the opening once seen', es: 'Saltar la apertura ya vista',
    summary: { en: 'Seen once, the title comes right away.', es: 'Ya vista, el título sale enseguida.' },
    hint: { en: 'The opening movie plays the first time, as in the original. From then on it is skipped and the title comes up right after the logos. A still stops it any time, as always.',
      es: 'El video de apertura sale la primera vez, como en el original. Desde entonces se salta y el título sale justo después de los logos. A lo sigue parando cuando quieras, como siempre.' } },
  { key: 'skipStory', group: 'story',
    en: 'Ask to skip the story always', es: 'Pregunta de saltar historia',
    summary: { en: 'The game\u2019s question, new episodes too.', es: 'La del juego, también en los nuevos.' },
    hint: { en: 'For an episode played before, the game asks whether to skip its story and go straight to the operation briefing; for a new one it only asks whether to start. With this mod that question also follows the start of a new episode, and yes skips its story as in a replay. Where the original never asks, it still does not.',
      es: 'Con un episodio ya jugado, el juego pregunta si saltar su historia e ir directo a la explicación de la operación; con uno nuevo solo pregunta si empezar. Con este mod esa pregunta también sigue al empezar un episodio nuevo, y con un sí su historia se salta como al repetirlo. Donde el original nunca pregunta, sigue sin preguntar.' } },
  { key: 'holdText', group: 'story',
    en: 'Fast text', es: 'Texto rápido',
    // {key} is the key or button that does it the way you play (fastTextKey below); the summary
    // follows the way chosen. / {key} es la tecla o el botón que lo hace según cómo juegas; la línea
    // de abajo sigue a la forma elegida.
    summary: () => state.options.toggleText
      ? { en: 'Press {key}: fast text on or off.', es: 'Toca {key}: prende o apaga.' }
      : { en: 'Hold {key}: the text flies by.', es: 'Mantén {key}: el texto pasa volando.' },
    // The two ways it works, chosen beside it while it is on (Config.toml trauma_center_toggle_fast_text).
    // Las dos formas en que funciona, que se eligen al lado mientras está prendido.
    ways: { key: 'toggleText', list: [[false, { en: 'Hold', es: 'Mantener' }], [true, { en: 'Toggle', es: 'Tocar' }]] },
    hint: { en: 'The game\u2019s own fast text, on {key}, in one of two ways. Hold: while {key} is held over the text, each box shows whole and goes on to the next by itself, and it stops when you let go, as in the later games. Toggle: each press of {key} turns it on or off and it stays that way; in the original, A or B turned it off again, so in an operation every click brought the slow text back, and now they do not. It never goes on by itself in an operation or at one of the game\u2019s questions. The key or button is changed in Controls, on the row that says \u201cFast text\u201d (the Wii Remote\u2019s \u2212 button).',
      es: 'El texto rápido del propio juego, con {key}, de una de dos formas. Mantener: mientras mantienes {key} sobre el texto, cada cuadro sale completo y pasa solo al siguiente, y se detiene al soltarlo, como en las entregas posteriores. Tocar: cada toque de {key} lo prende o lo apaga y se queda así; en el original, A o B lo volvían a apagar, así que en una operación cada clic regresaba el texto lento, y ahora ya no. Nunca pasa solo en una operación ni en las preguntas del juego. La tecla o el botón se cambian en Controles, en la fila que dice \u201cTexto rápido\u201d (el botón \u2212 del Wii Remote).' } },
  { key: 'readOn', group: 'story',
    en: 'Hold the click to read on', es: 'Mantener el clic para leer',
    summary: { en: 'To read: the text goes on by itself.', es: 'Para leer: el texto pasa solo.' },
    hint: { en: 'With the click held over the story\u2019s text, each line comes out at the game\u2019s normal speed, waits a moment once it is all there (longer for a longer line) and goes on to the next by itself, until you let go. A short click works as always. The middle button is \u2212 there, for the fast text. It never clicks by itself in an operation or on one of the game\u2019s questions.',
      es: 'Con el clic sostenido sobre el texto de la historia, cada línea sale a la velocidad normal del juego, espera un momento al estar completa (más si es más larga) y pasa sola a la siguiente, hasta que sueltas. Un clic corto funciona como siempre. Ahí el botón central es \u2212, para el texto rápido. Nunca hace clic solo en una operación ni en las preguntas del juego.' } }
];

// ---------------------------------------------------------------------------------------------
// What the page knows. The program sends the game's part in a 'state' message.

const state = {
  lang: 'en', screen: null, previous: 'ready', version: '',
  status: 'notPrepared',  // 'ready' | 'notPrepared' | 'preparing'
  discs: { RKDEEB: null, RKDP01: null }, current: null,
  stage: 0, fraction: 0, error: '', failed: false,
  options: Object.assign({}, ORIGINAL),
  controls: { keys: {}, pad: {} },
  device: 'keys', listening: null,
  wii: { state: 'idle', bluetooth: true, paired: false },
  dropping: false,
  modSel: 0,  // the mod told in full on the Mods screen
  // Started by RecompLauncher, which updates the game itself: then the page does not look for updates.
  recompLauncher: false,
  // A newer release: { version, status: 'available' | 'downloading' | 'failed', fraction, error }.
  update: null,
  // After an update the program says which version's notes to show (whatsNewFor); the page reads
  // them from GitHub (whatsNew: { version, notes }) and shows them until they are closed.
  whatsNewFor: null, whatsNew: null
};

let send = () => {};
const t = () => STRINGS[state.lang];
const esc = (text) => String(text).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
// An on/off option: the page keeps true and false, the program sends "true" and "false".
const isOn = (key) => String(state.options[key]) === 'true';

// The screen shown: the one chosen, or the one the state asks for.
function screen() {
  if (state.status === 'preparing' || state.failed) return 'preparing';
  if (state.screen) return state.screen;
  return state.current ? 'ready' : 'disc';
}

function go(name) {
  state.screen = name;
  stopListening();
  render();
}

// ---------------------------------------------------------------------------------------------
// The side panel: the three steps, Options, Controls and Mods.

function renderSide() {
  const w = t(), now = screen();
  const stage = { disc: 0, preparing: 1, ready: 2, options: 3, controls: 3, mods: 3 }[now];
  const names = [w.stepDisc, w.stepPrepare, w.stepPlay];
  const steps = names.map((label, i) => {
    const done = i < stage && !(stage === 3 && i === 2);
    const cls = i === stage ? 'active' : (done ? 'done' : '');
    return '<div class="step ' + cls + '"><span class="dot"></span><span class="label">' + label + '</span>' +
      (done ? '<svg aria-hidden="true" width="14" height="14" viewBox="0 0 14 14"><polyline points="2,7.5 5.5,11 12,3" fill="none" stroke="#7BE05E" stroke-width="2.2"/></svg>' : '') + '</div>';
  }).join('');
  const current = now === 'options' ? w.options : now === 'controls' ? w.controls : now === 'mods' ? w.mods : names[stage];
  const gear = '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 20 20"><circle cx="10" cy="10" r="3" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M10 1.8 v2.6 M10 15.6 v2.6 M1.8 10 h2.6 M15.6 10 h2.6 M4.2 4.2 l1.8 1.8 M14 14 l1.8 1.8 M4.2 15.8 l1.8 -1.8 M14 6 l1.8 -1.8" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>';
  const pad = '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 20 20"><rect x="1.5" y="5" width="17" height="10" rx="5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M6 8 v4 M4 10 h4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><circle cx="13.5" cy="9" r="1.2" fill="currentColor"/><circle cx="15.5" cy="11.5" r="1.2" fill="currentColor"/></svg>';
  const flask = '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 20 20"><path d="M7.5 2 h5 M8.5 2 v5.5 L3.5 16 a1.4 1.4 0 0 0 1.2 2 h10.6 a1.4 1.4 0 0 0 1.2 -2 L11.5 7.5 V2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M5.6 12.5 h8.8" stroke="currentColor" stroke-width="1.6"/></svg>';
  document.getElementById('side').innerHTML =
    (stage < 3 ? '<div class="numeral" aria-hidden="true">' + (stage + 1) + '</div>' : '') +
    '<div class="step-title"><span>' + w.stepLabel + '</span><span class="current">' + current + '</span></div>' +
    '<div class="rule"></div><div class="steps">' + steps + '</div>' +
    '<button class="nav' + (now === 'options' ? ' on' : '') + '" data-go="options">' + gear + w.options + '</button>' +
    '<button class="nav' + (now === 'controls' ? ' on' : '') + '" data-go="controls">' + pad + w.controls + '</button>' +
    '<button class="nav' + (now === 'mods' ? ' on' : '') + '" data-go="mods">' + flask + w.mods + '</button>' +
    '<div class="grow"></div><div class="side-note">' + w.sideNote + '</div>';
}

// ---------------------------------------------------------------------------------------------
// The screens.

function discName(id) {
  const disc = DISCS.find((d) => d.id === id);
  return disc ? t()[disc.name] : '';
}

function renderDisc() {
  const w = t();
  const cards = DISCS.map((disc) => {
    const known = state.discs[disc.id];
    if (!known) {
      return '<div class="disc-card missing"><span class="code">' + disc.id + '</span><span class="name">' + w[disc.name] + '</span>' +
        '<span class="path">' + w.notAdded + '</span></div>';
    }
    const current = state.current === disc.id;
    const badge = current ? w.playing : (known.built ? w.built : w.notBuilt);
    return '<button class="disc-card' + (current ? ' current' : '') + '" data-disc="' + disc.id + '" title="' + esc(known.path) + '">' +
      '<span class="code">' + disc.id + ' · <span class="badge">' + badge + '</span></span>' +
      '<span class="name">' + w[disc.name] + '</span><span class="path">' + esc(known.path) + '</span></button>';
  }).join('');
  const anyKnown = DISCS.some((d) => state.discs[d.id]);
  const back = state.current ? '<button class="ring-button" data-go="ready">' + w.back + '</button>' : '';
  return '<div class="stack' + (anyKnown ? ' compact' : '') + '">' +
    '<div class="head-row"><h1>' + w.discTitle + '</h1>' + back + '</div><p class="body-text">' + w.discBody + '</p>' +
    '<div class="plate' + (state.dropping ? ' drop-target' : '') + '" id="dropPlate" style="max-width:600px"><div class="inner disc-plate">' +
    '<svg aria-hidden="true" width="64" height="64" viewBox="0 0 72 72" style="flex-shrink:0"><path d="M36 4 L64 20 L64 52 L36 68 L8 52 L8 20 Z" fill="#C8FCFB" stroke="#141418" stroke-width="2.5"/><circle cx="36" cy="36" r="14" fill="none" stroke="#141418" stroke-width="2.5"/><circle cx="36" cy="36" r="3.5" fill="#141418"/></svg>' +
    '<div style="display:flex;flex-direction:column;gap:10px"><div class="title">' + w.dropHere + '</div>' +
    '<div class="actions"><button class="ring-button big" data-cmd="chooseDisc">' + w.browse + '</button><span class="or">' + w.orDrop + '</span></div></div></div></div>' +
    (anyKnown ? '<div class="notes"><span>' + w.yourDiscs + '</span></div><div class="disc-list">' + cards + '</div>' : '') +
    '<div class="notes"><div><b>:</b> ' + w.compatible + '</div><div><b>:</b> ' + w.private + '</div></div>' +
    '</div>';
}

function renderPreparing() {
  const w = t();
  const labels = [w.stageExtract, w.stageTranslate, w.stageCompile];
  const preparing = state.status === 'preparing';
  const stages = labels.map((label, i) => {
    const cls = i < state.stage ? 'done' : (i === state.stage && preparing ? 'running' : '');
    const word = cls === 'done' ? w.done : (cls === 'running' ? w.running : w.waiting);
    return '<div class="stage ' + cls + '"><span class="state">' + word + '</span>' + label + '</div>';
  }).join('');
  const total = Math.min(1, (state.stage + state.fraction) / 3);
  const info = state.failed
    ? '<div class="info error">' + esc(state.error || w.failedTitle) + '</div>'
    : '<div class="info"><div>: ' + w.prepLine1 + '</div><div>: ' + w.prepLine2 + '</div></div>';
  const buttons = state.failed
    ? '<button class="ring-button" data-cmd="play">' + w.tryAgain + '</button><button class="ring-button" data-go-disc="1">' + w.changeDisc + '</button>' +
      '<button class="link-button" data-cmd="openLog">' + w.openLog + '</button>'
    : '<button class="ring-button" data-cmd="cancel">' + w.cancel + '</button>';
  return '<div class="stack">' +
    '<h1>' + (state.failed ? w.failedTitle : w.prepTitle) + '</h1>' +
    '<div class="monitor"><div class="ghost" aria-hidden="true">' + w.ghostProgress + '</div>' +
    '<div class="bar-row"><svg aria-hidden="true" width="20" height="18" viewBox="0 0 20 18"><path d="M10 17 L2 9 A4.6 4.6 0 0 1 10 3 A4.6 4.6 0 0 1 18 9 Z" fill="#FFFFFF"/></svg>' +
    '<div class="bar"><div class="fill" style="width:' + (total * 100).toFixed(1) + '%"></div>' +
    '<svg aria-hidden="true" width="100%" height="20" viewBox="0 0 400 20" preserveAspectRatio="none"><polyline points="0,12 60,12 70,12 76,4 84,17 92,1 100,14 106,12 170,12 180,12 185,6 191,16 197,12 264,12" fill="none" stroke="#FFFFFF" stroke-width="1.6"/></svg></div>' +
    '<span class="count">' + Math.min(3, state.stage + 1) + '/3</span></div>' +
    '<div class="stages">' + stages + '</div></div>' + info +
    '<div style="display:flex;align-items:center;gap:22px">' + buttons + '</div></div>';
}

function renderReady() {
  const w = t();
  const known = state.discs[state.current];
  const built = known && known.built;
  const actions = [
    ['changeDisc', 'data-go-disc="1"'], ['rebuild', 'data-cmd="rebuild"'],
    ['openFolder', 'data-cmd="openFolder"'], ['openLog', 'data-cmd="openLog"']
  ].map(([label, attribute]) => '<div class="action-frame"><button class="action" ' + attribute + '>' + w[label] + '</button></div>').join('');
  // While a new version downloads, the game is not prepared or started: the launcher closes soon.
  const busy = state.update && state.update.status === 'downloading' ? ' aria-disabled="true"' : '';
  return '<div class="stack">' +
    '<h1>' + w.readyTitle + '</h1>' +
    '<div class="play-frame"><button class="play" data-cmd="play"' + busy + '><span class="word">' + w.play + '</span>' +
    '<span style="display:flex;flex-direction:column;gap:2px"><span class="caps">' + (built ? w.playCaps : w.prepareCaps) + '</span>' +
    '<span class="disc">' + discName(state.current) + '</span></span>' +
    '<span class="arrow" aria-hidden="true"><svg width="34" height="38" viewBox="0 0 34 38" style="margin-left:34px"><path d="M6 3 L31 19 L6 35 Z" fill="#F6E6C8"/></svg></span></button></div>' +
    renderUpdate() +
    '<div class="info" style="max-width:600px;font-size:16px;padding:10px 16px">: ' + w.f10 + '</div>' +
    '<div class="actions-grid">' + actions + '</div></div>';
}

// The row that offers a newer version (lookForUpdate), then shows its download.
function renderUpdate() {
  const w = t(), u = state.update;
  if (!u) return '';
  const downloading = u.status === 'downloading';
  const percent = Math.round(Math.max(0, Math.min(1, u.fraction)) * 100);
  const head = '<div class="update-head"><span class="update-badge">' + (downloading ? w.updating : w.updateNew) + '</span>' +
    '<span class="update-line">' + esc(w.updateLine(bareVersion(), u.version)) + '</span>' +
    (downloading ? '' : '<button class="ring-button small" data-update="1">' + esc(w.updateTo(u.version)) + '</button>') + '</div>';
  const body = downloading
    ? '<div class="bar-row"><div class="bar"><div class="fill" style="width:' + percent + '%"></div></div><span class="count">' + percent + '%</span></div>' +
      '<div class="update-text">' + w.updatingHint + '</div>'
    : '<div class="update-text">' + esc(u.status === 'failed' ? w.updateFailed(u.error) : w.updateHint(u.version)) + '</div>';
  return '<div class="update' + (u.status === 'failed' ? ' failed' : '') + '" role="status">' + head + body + '</div>';
}

// A choice written out like the game's own settings (OFF ON): the picked one dark with a glow.
function choices(key, list) {
  return '<div class="choices" role="group">' + list.map(([value, label]) =>
    '<button class="choice" aria-pressed="' + (String(state.options[key]) === String(value)) + '" data-option="' + key + '" data-value="' + value + '">' + label + '</button>').join('') + '</div>';
}

function row(key, label, list, extra = {}) {
  const note = extra.note ? '<span class="note' + (extra.warn ? ' warn' : '') + '">' + extra.note + '</span>' : '';
  const hint = extra.hint ? '<span class="hint">' + extra.hint + '</span>' : '';
  return '<div class="row' + (extra.disabled ? ' disabled' : '') + '"><span class="label">' + label + '</span>' + choices(key, list) + hint + note + '</div>';
}

function toggle(key, label, extra = {}) {
  const w = t();
  const hint = extra.hint ? '<span class="hint">' + extra.hint + '</span>' : '';
  return '<div class="row inline' + (extra.disabled ? ' disabled' : '') + '"><div class="label-box"><span class="label">' + label + '</span>' + hint + '</div>' +
    choices(key, [[false, w.off], [true, w.on]]) + '</div>';
}

function renderOptions() {
  const w = t(), o = state.options;
  const europe = state.current === 'RKDP01';
  const sceneNote = o.scenes === 'zoom' ? w.noteZoom : (o.scenes === 'stretch' ? w.noteStretch : w.noteBars);
  const language = GAME_LANGUAGES.find((l) => l[0] === o.gameLanguage) || GAME_LANGUAGES[0];
  const left =
    '<div class="group-row"><span class="group">' + w.groupControls + '</span><button class="small-link" data-go="controls">' + w.setKeys + '</button></div>' +
    row('controlMode', w.controlMode, [['mouse', w.modeMouse], ['keys', w.modeKeys], ['pad', w.modePad], ['wii', w.modeWii]],
      { hint: o.controlMode === 'wii' ? w.modeWiiHint : '' }) +
    toggle('pause', w.pause) + toggle('fastForward', w.fastForward) +
    '<div class="group spaced">' + w.groupLauncher + '</div>' +
    toggle('skipLauncher', w.skipLauncher, { hint: w.skipLauncherHint }) +
    (state.recompLauncher ? '' : toggle('checkUpdates', w.checkUpdates, { hint: w.checkUpdatesHint }));
  const right =
    '<div class="group">' + w.groupPicture + '</div>' +
    row('operations', w.operations, [['original', w.original], ['wide', w.wide]], { note: o.operations === 'wide' ? w.noteWide : w.noteOriginal }) +
    row('scenes', w.scenes, [['bars', w.original], ['zoom', w.zoom], ['stretch', w.stretch]], { note: sceneNote, warn: o.scenes !== 'bars' }) +
    row('resolution', w.resolution, [['1', '×1'], ['2', '×2'], ['3', '×3'], ['4', '×4'], ['0', w.windowRes]]) +
    row('display', w.display, [['window', w.window], ['fullscreen', w.fullscreen]]) +
    toggle('showFps', w.showFps) +
    (europe
      ? '<div class="group spaced">' + w.groupGame + '</div><div class="row inline"><div class="label-box"><span class="label">' + w.gameLanguage + '</span></div>' +
        '<div class="stepper" role="group"><button aria-label="' + w.previous + '" data-language="-1">‹</button><span class="value" aria-live="polite">' + language[1] +
        '</span><button aria-label="' + w.next + '" data-language="1">›</button></div></div>'
      : '');
  return '<div class="stack tight">' +
    '<div class="head-row"><h1 class="caps">' + w.optionsCaps + '</h1><button class="ring-button" data-go="back">' + w.doneButton + '</button></div>' +
    '<div class="plate small"><div class="inner columns"><div class="column">' + left + '</div><div class="column" style="gap:7px">' + right + '</div></div></div>' +
    '<div class="footer"><span class="text">: ' + w.optionsFooter + '</span><button class="ring-button small" data-cmd="resetOptions">' + w.reset + '</button></div></div>';
}

// The Mods screen: the cards on the left, grouped, and the chosen mod in full on the right.
function modSwitch(on, i) {
  return '<button class="mod-switch" role="switch" aria-checked="' + on + '" aria-label="' + esc(MODS[i][state.lang]) + '" data-mod-toggle="' + i + '">' +
    '<span class="knob"></span></button>';
}

// The key or button that is the Wii Remote's − (the fast text) the way you play: a controller button
// with MOUSE + PAD, the Wii Remote's own − with a real one, and otherwise the keyboard's key.
// La tecla o el botón que hace de − del Wii Remote (el texto rápido) según cómo juegas.
function fastTextKey() {
  const mode = state.options.controlMode;
  if (mode === 'wii') return '\u2212';
  if (mode === 'pad') {
    const button = state.controls.pad && state.controls.pad.z;
    return PAD_LABEL[button] || button || t().none;
  }
  return keyName(state.controls.keys && state.controls.keys.z);
}

// A mod's line or description in the page's language, with {key} filled in.
function modWords(words) {
  const text = (typeof words === 'function' ? words() : words)[state.lang];
  return text.split('{key}').join(fastTextKey());
}

function modCard(m, i) {
  const on = isOn(m.key), chosen = i === state.modSel;
  return '<div class="mod-card' + (chosen ? ' chosen' : '') + (on ? ' on' : '') + '" data-mod-select="' + i + '">' + modSwitch(on, i) +
    '<span class="mod-text"><span class="mod-name">' + esc(m[state.lang]) + '</span><span class="mod-summary">' + esc(modWords(m.summary)) + '</span></span></div>';
}

function renderMods() {
  const w = t();
  state.modSel = Math.max(0, Math.min(MODS.length - 1, state.modSel));
  let cards = '';
  MODS.forEach((m, i) => {
    if (i === 0 || MODS[i - 1].group !== m.group) cards += '<div class="group' + (i ? ' spaced' : '') + '">' + w[MOD_GROUPS[m.group]] + '</div>';
    cards += modCard(m, i);
  });
  const m = MODS[state.modSel], on = isOn(m.key);
  const details = '<div class="mod-details"><div class="mod-title"><span>' + esc(m[state.lang]) + '</span>' +
    '<span class="mod-chip' + (on ? ' on' : '') + '">' + (on ? w.modOn : w.modOff) + '</span></div>' +
    '<svg aria-hidden="true" width="100%" height="16" viewBox="0 0 300 16" preserveAspectRatio="none"><polyline points="0,8 170,8 178,8 184,1 191,15 198,0 205,11 211,8 300,8" fill="none" stroke="#3CCFCB" stroke-width="1.6"/></svg>' +
    (m.ways && on ? '<div class="mod-ways">' + choices(m.ways.key, m.ways.list.map(([value, label]) => [value, esc(label[state.lang])])) + '</div>' : '') +
    '<p class="mod-hint">' + esc(modWords(m.hint)) + '</p></div>';
  const count = MODS.filter((x) => isOn(x.key)).length;
  return '<div class="stack tight">' +
    '<div class="head-row"><h1 class="caps">' + w.modsCaps + '</h1><span class="mods-count">' + w.modsOn(count, MODS.length) + '</span>' +
    '<span style="flex:1"></span><button class="ring-button" data-go="back">' + w.doneButton + '</button></div>' +
    '<div class="plate small"><div class="inner mods"><div class="mod-list">' + cards + '</div>' + details + '</div></div>' +
    '<div class="footer"><span class="text">: ' + w.modsFooter + '</span></div></div>';
}

function toggleMod(i) {
  state.modSel = i;
  setOption(MODS[i].key, !isOn(MODS[i].key));
}

function keyName(scancode) {
  if (scancode == null || scancode < 0) return t().none;
  if (state.lang === 'es' && KEY_LABEL_ES[scancode]) return KEY_LABEL_ES[scancode];
  return KEY_LABEL[scancode] || ('#' + scancode);
}

function wiiLabel(text) {
  const w = t();
  return text.replace('dpad', w.dpad).replace('stick', w.stick);
}

function bindRow(bind, device = state.device) {
  const w = t();
  const value = device === 'keys' ? state.controls.keys[bind.id] : state.controls.pad[bind.id];
  const listening = state.listening && state.listening.device === device && state.listening.id === bind.id;
  const cap = listening ? w.press : (device === 'keys' ? keyName(value) : (PAD_LABEL[value] || value || w.none));
  const name = bindName(bind);
  return '<div class="bind"><span class="wii">' + name + '</span><span class="role">' + (bind.role ? w[bind.role] : '') + '</span>' +
    '<button class="cap' + (listening ? ' listening' : '') + '" aria-pressed="' + !!listening + '" aria-label="' +
    esc(w.changeTo.replace('{name}', name).replace('{key}', cap)) + '" data-bind="' + bind.id + '">' + esc(cap) + '</button></div>';
}

function fixedRow(wii, role, cap) {
  return '<div class="bind"><span class="wii">' + wii + '</span><span class="role">' + role + '</span><span class="cap fixed">' + cap + '</span></div>';
}

function renderControls() {
  const w = t(), o = state.options;
  const wiiPlays = o.controlMode === 'wii';
  const hint = { mouse: w.hintMouse, keys: w.hintKeys, pad: w.hintPad, wii: w.hintWii }[o.controlMode];
  const waiting = state.listening;
  let footer = wiiPlays ? w.wiiFooter : state.device === 'motions' ? w.motionsFooter : w.ctlFooter;
  if (waiting) {
    const name = bindName(ALL_BINDS.find((b) => b.id === waiting.id));
    footer = (waiting.device === 'keys' ? w.listenKey : w.listenPad).replace('{name}', name);
  }
  let panel;
  if (wiiPlays) {
    const wii = state.wii;
    const stateWord = { idle: w.wiiIdle, searching: w.wiiSearching, connected: w.wiiConnected, failed: w.wiiFailed }[wii.state];
    const detail = !wii.bluetooth ? w.detailNoBluetooth
      : { idle: w.detailIdle, searching: w.detailSearching, connected: w.detailConnected, failed: w.detailFailed }[wii.state];
    const led = wii.state === 'connected' ? '#3CCFCB' : '#8C8C96';
    panel = '<div class="column" style="gap:9px"><div class="group">' + w.wiiRemoteCaps + '</div>' +
      '<div class="wii-status"><svg aria-hidden="true" width="26" height="66" viewBox="0 0 26 66" style="flex-shrink:0"><rect x="2" y="2" width="22" height="62" rx="7" fill="#FFFFFF" stroke="#141418" stroke-width="2"/><path d="M13 9 v10 M8 14 h10" stroke="#141418" stroke-width="3" stroke-linecap="round"/><circle cx="13" cy="28" r="4" fill="none" stroke="#141418" stroke-width="2"/><circle cx="13" cy="46" r="2" fill="#141418"/><circle cx="13" cy="53" r="2" fill="#141418"/><circle cx="9" cy="59" r="1" fill="' + led + '"/><circle cx="13" cy="59" r="1" fill="#8C8C96"/><circle cx="17" cy="59" r="1" fill="#8C8C96"/></svg>' +
      '<div style="display:flex;flex-direction:column;gap:4px;min-width:0"><span class="state ' + wii.state + '">' + stateWord + '</span><span class="detail">' + detail + '</span></div></div>' +
      '<div><button class="ring-button" data-cmd="pairWii" aria-disabled="' + (wii.state === 'searching' || !wii.bluetooth) + '">' + w.pairWii + '</button></div>' +
      '<span class="small-note">' + w.pairNote + '</span>' + toggle('wiiAutoPair', w.autoPair) + '</div>' +
      '<div class="column" style="gap:7px"><div class="group">' + w.sensorBarCaps + '</div>' +
      row('sensorBar', w.sensorBar, [['below', w.below], ['above', w.above]]) +
      row('irSensitivity', w.irSensitivity, [['1', '1'], ['2', '2'], ['3', '3'], ['4', '4'], ['5', '5']]) +
      '<span class="small-note" style="font-size:13px;margin-top:4px">' + w.sensorNote + '</span></div>';
  } else if (state.device === 'motions') {
    // The keys on the left, the mouse's way on the right: both always work.
    panel = '<div class="column" style="gap:0"><div class="group">' + w.keysCaps + '</div>' + MOTION_BINDS.map((b) => bindRow(b, 'keys')).join('') + '</div>' +
      '<div class="column" style="gap:0"><div class="group">' + w.mouseCaps + '</div>' +
      fixedRow(w.motionPush, w.rolePush, w.capBothForward) + fixedRow(w.motionPull, w.rolePull, w.capBothBack) +
      fixedRow(w.motionTurnLeft.replace(' \u21ba', ''), w.roleTurn, w.capWheel) + '</div>';
  } else {
    const onKeys = state.device === 'keys';
    // The mouse rows go only with the way of playing they belong to: MOUSE + PAD shows them with
    // the controller, MOUSE and MOUSE + KEYS with the keyboard.
    // Las filas del mouse salen solo con la forma de jugar a la que pertenecen: MOUSE + CONTROL las
    // muestra con el control, MOUSE y MOUSE + TECLAS con el teclado.
    const mouseHere = onKeys ? o.controlMode !== 'pad' : o.controlMode === 'pad';
    const right = (onKeys ? STICK_BINDS.map((b) => bindRow(b)).join('') : fixedRow(w.stick, w.roleStick, w.capLeftStick)) +
      NUNCHUK_BINDS.map((b) => bindRow(b)).join('') +
      (mouseHere ? '<div class="group spaced">' + w.mouseCaps + '</div>' +
        fixedRow(w.pointer, w.rolePointer, w.capMouse) + fixedRow('A', w.roleClickA, w.capLeftClick) + fixedRow('B', w.roleClickB, w.capRightClick) : '');
    panel = '<div class="column" style="gap:0"><div class="group">' + w.wiiRemoteCaps + '</div>' + REMOTE_BINDS.map((b) => bindRow(b)).join('') + '</div>' +
      '<div class="column" style="gap:0"><div class="group">' + w.nunchukCaps + '</div>' + right + '</div>';
  }
  const deviceRow = wiiPlays ? '<span class="mode-hint">' + hint + '</span>'
    : '<div style="display:flex;align-items:center;gap:22px"><div class="choices" role="group" style="gap:16px;flex-shrink:0">' +
      [['keys', w.keyboard], ['pad', w.controller], ['motions', w.motions]].map(([value, label]) =>
        '<button class="choice" aria-pressed="' + (state.device === value) + '" data-device="' + value + '">' + label + '</button>').join('') +
      '</div><span class="mode-hint" style="flex:1 1 auto;min-width:0">' + (state.device === 'motions' ? w.hintMotions : hint) + '</span></div>';
  return '<div class="stack tight">' +
    '<div class="head-row"><h1 class="caps">' + w.controlsCaps + '</h1><button class="ring-button" data-go="back">' + w.doneButton + '</button></div>' +
    deviceRow +
    '<div class="plate small"><div class="inner columns">' + panel + '</div></div>' +
    '<div class="footer"><span class="text' + (waiting ? ' waiting' : '') + '">: ' + footer + '</span>' +
    (wiiPlays ? '' : '<button class="ring-button small" data-cmd="resetControls">' + w.ctlReset + '</button>') + '</div></div>';
}

function render() {
  const w = t();
  document.documentElement.lang = state.lang;
  document.getElementById('tagline').textContent = w.tagline + (state.version ? ' · ' + state.version.toUpperCase() : '');
  document.querySelectorAll('[data-ui-language]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.uiLanguage === state.lang)));
  document.getElementById('uiLanguage').setAttribute('aria-label', w.language);
  document.getElementById('minimize').setAttribute('aria-label', w.minimize);
  document.getElementById('close').setAttribute('aria-label', w.close);
  renderSide();
  const now = screen();
  const html = { disc: renderDisc, preparing: renderPreparing, ready: renderReady, options: renderOptions, controls: renderControls, mods: renderMods }[now]();
  document.getElementById('screen').innerHTML = html;
  const news = document.getElementById('whatsNew');
  news.hidden = !state.whatsNew;
  news.innerHTML = state.whatsNew ? whatsNewWindow() : '';
}

let toastTimer = 0;
function toast(text) {
  const box = document.getElementById('toast');
  box.textContent = text;
  box.classList.add('shown');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => box.classList.remove('shown'), 3500);
}

// ---------------------------------------------------------------------------------------------
// What the page does.

function setOption(key, value) {
  state.options[key] = value;
  send({ cmd: 'setOption', key, value });
  render();
}

function stopListening() {
  if (padTimer) clearInterval(padTimer);
  padTimer = 0;
  state.listening = null;
}

// A key or button already used by another button swaps with it, so no button is left without one.
function bind(device, id, value) {
  const binds = state.controls[device === 'keys' ? 'keys' : 'pad'];
  const other = Object.keys(binds).find((k) => k !== id && binds[k] === value);
  if (other) {
    binds[other] = binds[id];
    send(device === 'keys' ? { cmd: 'setKey', action: other, scancode: binds[other] } : { cmd: 'setPad', action: other, value: binds[other] });
  }
  binds[id] = value;
  send(device === 'keys' ? { cmd: 'setKey', action: id, scancode: value } : { cmd: 'setPad', action: id, value });
  stopListening();
  render();
}

// For the controller, the first button pressed after the click, ignoring the ones already held.
let padTimer = 0;
function startPadWatch() {
  const pads = () => { try { return Array.from(navigator.getGamepads ? navigator.getGamepads() : []).filter(Boolean); } catch (e) { return []; } };
  const held = new Set();
  pads().forEach((pad) => pad.buttons.forEach((b, i) => b.pressed && held.add(pad.index + ':' + i)));
  padTimer = setInterval(() => {
    for (const pad of pads()) {
      pad.buttons.forEach((b, i) => {
        const key = pad.index + ':' + i;
        if (!b.pressed) held.delete(key);
        else if (!held.has(key) && state.listening && PAD_BUTTONS[i]) bind('pad', state.listening.id, PAD_BUTTONS[i]);
      });
    }
  }, 50);
}

function listen(id) {
  const device = state.device === 'motions' ? 'keys' : state.device;
  if (state.listening && state.listening.id === id && state.listening.device === device) {
    stopListening();
  } else {
    stopListening();
    state.listening = { device, id };
    if (device === 'pad') startPadWatch();
  }
  render();
}

document.addEventListener('click', (event) => {
  const target = event.target.closest('button');
  // A mod's card (not its switch) only chooses it, to be told in full.
  const card = event.target.closest('[data-mod-select]');
  if (!target && card) {
    state.modSel = Number(card.dataset.modSelect);
    render();
    return;
  }
  if (!target || target.getAttribute('aria-disabled') === 'true') return;
  const d = target.dataset;
  if (d.uiLanguage) {
    state.lang = d.uiLanguage;
    send({ cmd: 'setUiLanguage', value: state.lang });
    render();
  } else if (d.go) {
    if (d.go === 'back') go(state.previous || 'ready');
    else {
      const now = screen();
      if (now !== 'options' && now !== 'controls' && now !== 'mods') state.previous = now;
      go(d.go);
    }
  } else if (d.goDisc) {
    state.failed = false;
    go('disc');
  } else if (d.disc) {
    if (d.disc !== state.current) send({ cmd: 'selectDisc', id: d.disc });
    state.current = d.disc;
    go('ready');
  } else if (d.option) {
    let value = d.value;
    if (value === 'true' || value === 'false') value = value === 'true';
    setOption(d.option, value);
  } else if (d.language) {
    const at = GAME_LANGUAGES.findIndex((l) => l[0] === state.options.gameLanguage);
    const next = GAME_LANGUAGES[(Math.max(0, at) + Number(d.language) + GAME_LANGUAGES.length) % GAME_LANGUAGES.length][0];
    setOption('gameLanguage', next);
  } else if (d.device) {
    stopListening();
    state.device = d.device;
    render();
  } else if (d.bind) {
    listen(d.bind);
  } else if (d.modToggle !== undefined) {
    toggleMod(Number(d.modToggle));
  } else if (d.update) {
    startUpdate();
  } else if (d.closeNews) {
    closeWhatsNew();
  } else if (d.cmd) {
    const cmd = d.cmd;
    if (cmd === 'play' || cmd === 'rebuild' || cmd === 'prepare') { state.failed = false; state.error = ''; }
    if (cmd === 'resetOptions') { state.options = Object.assign({}, ORIGINAL, { gameLanguage: state.options.gameLanguage }); render(); }
    if (cmd === 'pairWii') { state.wii.state = 'searching'; render(); }
    send({ cmd });
  } else if (target.id === 'minimize') {
    send({ cmd: 'minimize' });
  } else if (target.id === 'close') {
    send({ cmd: 'exit' });
  }
});

// While a key waits for its new value, every key press goes to it: Esc cancels, F10 stays the game's
// menu key. The key up is swallowed too, so Space or Enter doesn't press the button again.
let swallowKeyUp = false;
window.addEventListener('keydown', (event) => {
  const waiting = state.listening;
  if (!waiting) return;
  event.preventDefault();
  event.stopPropagation();
  swallowKeyUp = true;
  if (event.code === 'Escape') { stopListening(); render(); return; }
  if (waiting.device !== 'keys') return;
  const scancode = KEY_NUMBER[event.code];
  if (scancode === F10) { toast(t().reserved); return; }
  if (scancode != null) bind('keys', waiting.id, scancode);
}, true);
window.addEventListener('keyup', (event) => {
  if (!swallowKeyUp) return;
  event.preventDefault();
  event.stopPropagation();
  swallowKeyUp = false;
}, true);

// On the Mods screen, ↑ and ↓ choose a mod and Enter turns it on or off.
window.addEventListener('keydown', (event) => {
  if (screen() !== 'mods' || state.whatsNew) return;
  if (event.key === 'ArrowUp' || event.key === 'ArrowDown') {
    event.preventDefault();
    state.modSel = Math.max(0, Math.min(MODS.length - 1, state.modSel + (event.key === 'ArrowUp' ? -1 : 1)));
    render();
  } else if (event.key === 'Enter' && !(document.activeElement && document.activeElement.closest('button'))) {
    event.preventDefault();
    toggleMod(state.modSel);
  }
});

// The new version's notes close with Enter or Esc too.
window.addEventListener('keydown', (event) => {
  if (state.whatsNew && (event.key === 'Enter' || event.key === 'Escape')) {
    event.preventDefault();
    closeWhatsNew();
  }
});

// The title bar moves the window, like a normal one.
document.getElementById('titlebar').addEventListener('mousedown', (event) => {
  if (event.button === 0 && !event.target.closest('button')) send({ cmd: 'drag' });
});

// A disc image dropped on the page. The page takes the drop and sends the file to the program with
// a message, and the program reads its path. Left to WebView2, a dropped .rvz or .iso became a
// download. A WebView2 too old to send files keeps the old way: it opens the dropped file and the
// program catches that. The plate only lights up meanwhile.
const canSendFiles = !!(window.chrome && window.chrome.webview && window.chrome.webview.postMessageWithAdditionalObjects);
document.addEventListener('dragenter', () => { if (screen() === 'disc' && !state.dropping) { state.dropping = true; render(); } });
document.addEventListener('dragleave', (event) => { if (!event.relatedTarget && state.dropping) { state.dropping = false; render(); } });
document.addEventListener('dragover', (event) => {
  if (!canSendFiles) return;
  event.preventDefault();
  event.dataTransfer.dropEffect = 'copy';
});
document.addEventListener('drop', (event) => {
  if (state.dropping) { state.dropping = false; render(); }
  if (!canSendFiles) return;
  event.preventDefault();
  const files = event.dataTransfer ? event.dataTransfer.files : null;
  if (files && files.length > 0) window.chrome.webview.postMessageWithAdditionalObjects({ cmd: 'droppedDisc' }, files);
});

// ---------------------------------------------------------------------------------------------
// The program's messages.

function onState(message) {
  if (message.uiLanguage && !state.languageChosen) state.lang = message.uiLanguage === 'es' ? 'es' : 'en';
  state.languageChosen = true;
  state.version = message.version || '';
  state.recompLauncher = !!message.recompLauncher;
  state.whatsNewFor = message.whatsNewFor || null;
  const wasPreparing = state.status === 'preparing';
  state.status = message.status;
  state.discs = message.discs || state.discs;
  state.current = message.current || null;
  if (message.options) state.options = Object.assign({}, ORIGINAL, message.options);
  if (message.controls) state.controls = message.controls;
  if (message.wii) {
    state.wii.bluetooth = message.wii.bluetooth;
    state.wii.paired = message.wii.paired;
    if (state.wii.state !== 'searching') state.wii.state = message.wii.paired ? 'connected' : (state.wii.state === 'failed' ? 'failed' : 'idle');
  }
  if (state.status === 'preparing' && !wasPreparing) { state.stage = 0; state.fraction = 0; }
  if (!state.listening) render();
}

function onMessage(message) {
  if (message.type === 'state') {
    onState(message);
    lookForUpdate();
    lookForNotes();
  } else if (message.type === 'update') {
    if (!state.update) return;
    if (message.error) Object.assign(state.update, { status: 'failed', error: message.error });
    else Object.assign(state.update, { status: 'downloading', fraction: message.fraction });
    render();
  } else if (message.type === 'progress') {
    state.status = 'preparing';
    state.stage = message.stage;
    state.fraction = message.fraction;
    render();
  } else if (message.type === 'finished') {
    if (message.ok) {
      state.failed = false;
      state.screen = 'ready';
    } else if (message.cancelled) {
      state.failed = false;
      toast(t().cancelled);
    } else {
      state.failed = true;
      state.error = message.error;
    }
    render();
  } else if (message.type === 'wii') {
    state.wii.state = message.state;
    render();
  } else if (message.type === 'toast') {
    toast(t()[message.key] || message.key);
  }
}

// ---------------------------------------------------------------------------------------------
// New versions, as in the Animal Parade port. Once, when the launcher opens, the page asks GitHub
// for the newest release (the public list the Releases page shows) and offers it on the ready
// screen when it is newer than this one. The program does the rest (host/launcher.cpp StartUpdate):
// update.ps1 downloads this computer's package, and after the launcher closes puts it over this
// folder and opens the launcher again. Without internet nothing shows.
//
// Versiones nuevas, como en el port de Animal Parade: al abrir, la página pregunta a GitHub por el
// release más nuevo y lo ofrece; el programa lo baja y lo pone encima. Después de actualizar, salen
// una vez las novedades de esa versión (el texto de su release).

const RELEASES = 'https://api.github.com/repos/RodoLy/TraumaCenterSORecomp/releases/';
const isVersion = (text) => /^\d+(\.\d+)+$/.test(text);
// version.txt says "v0.1.2"; GitHub's tags too, and the comparisons use the numbers alone.
const bareVersion = () => String(state.version || '').replace(/^v/, '').split(' ')[0];

// "0.1.10" is newer than "0.1.9": each part as a number.
function newer(a, b) {
  const x = a.split('.').map(Number), y = b.split('.').map(Number);
  for (let i = 0; i < Math.max(x.length, y.length); i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) > (y[i] || 0);
  return false;
}

// A release from GitHub ('latest' or 'tags/v0.1.2'), or null. The pretend program at the end of
// this file answers this itself.
let getRelease = (which) => fetch(RELEASES + which, { headers: { Accept: 'application/vnd.github+json' } })
  .then((answer) => (answer.ok ? answer.json() : null)).catch(() => null);

let lookedForUpdate = false;
function lookForUpdate() {
  if (lookedForUpdate || !isOn('checkUpdates') || state.recompLauncher || !isVersion(bareVersion())) return;
  lookedForUpdate = true;
  getRelease('latest').then((release) => {
    const version = release && !release.draft && String(release.tag_name || '').replace(/^v/, '');
    if (version && isVersion(version) && newer(version, bareVersion())) {
      state.update = { version, status: 'available', fraction: 0, error: '' };
      render();
    }
  });
}

function startUpdate() {
  const u = state.update;
  if (!u || u.status === 'downloading' || state.status === 'preparing') return;
  Object.assign(u, { status: 'downloading', fraction: 0, error: '' });
  send({ cmd: 'update', version: u.version });
  render();
}

// This version's notes, once, after an update. Without internet they show the next time the
// launcher opens with internet.
let lookedForNotes = false;
function lookForNotes() {
  const version = state.whatsNewFor;
  if (lookedForNotes || !version || !isVersion(version) || !isOn('checkUpdates')) return;
  lookedForNotes = true;
  getRelease('tags/v' + version).then((release) => {
    if (release && release.body && newsItems(release.body, 'en').length) {
      state.whatsNew = { version, notes: release.body };
      render();
    }
  });
}

// The "What's new" list of the release notes (docs/releases/vX.md, the release's text): the bullets
// under "### What's new" in the English part, or under "### Qué hay de nuevo" in the Spanish one
// (which starts at "### Español").
function newsItems(notes, lang) {
  const spanish = notes.indexOf('### Español');
  const part = lang === 'es' && spanish >= 0 ? notes.slice(spanish) : notes.slice(0, spanish >= 0 ? spanish : undefined);
  const lines = part.split(/\r?\n/);
  const start = lines.findIndex((line) => /^(#+\s*)?(What's new|Qué hay de nuevo)/i.test(line.trim()));
  if (start < 0) return [];
  const items = [];
  for (const line of lines.slice(start + 1)) {
    if (/^\s*[-*]\s+/.test(line)) items.push(line.replace(/^\s*[-*]\s+/, ''));
    else if (items.length && /^\s{2,}\S/.test(line)) items[items.length - 1] += ' ' + line.trim();
    else if (items.length && line.trim()) break;
  }
  return items;
}

// The little Markdown the notes use: **bold**, *italics*, `code` and [links](...) (shown as their text).
function inlineMarkdown(text) {
  return esc(text).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\*(.+?)\*/g, '<i>$1</i>')
    .replace(/`(.+?)`/g, '<code>$1</code>').replace(/\[([^\]]+)\]\([^)]*\)/g, '$1');
}

function whatsNewWindow() {
  const w = t(), items = newsItems(state.whatsNew.notes || '', state.lang);
  return '<div class="plate news" role="dialog" aria-modal="true" aria-labelledby="newsTitle"><div class="inner">' +
    '<h1 class="caps" id="newsTitle">' + esc(w.whatsNew(state.whatsNew.version)) + '</h1>' +
    '<svg aria-hidden="true" width="100%" height="22" viewBox="0 0 560 22" preserveAspectRatio="none"><polyline points="0,11 330,11 342,11 350,2 360,20 370,0 380,15 388,11 560,11" fill="none" stroke="#3CCFCB" stroke-width="2"/></svg>' +
    '<div class="news-list">' + items.map((item) => '<div class="news-item"><span class="dot"></span><span>' + inlineMarkdown(item) + '</span></div>').join('') + '</div>' +
    '<div class="news-foot"><button class="ring-button big" data-close-news="1">' + esc(w.whatsNewClose) + '</button></div></div></div>';
}

// Closed: the program remembers this version's notes were seen, so they show only once. The game
// was built by the version before, so it is prepared now, as after choosing a disc.
function closeWhatsNew() {
  if (!state.whatsNew) return;
  send({ cmd: 'seenWhatsNew', version: state.whatsNew.version });
  state.whatsNew = null;
  const known = state.current && state.discs[state.current];
  if (known && !known.built && state.status !== 'preparing') send({ cmd: 'prepare' });
  render();
}

// ---------------------------------------------------------------------------------------------
// The program around the page, or, without it, a pretend one.

if (window.chrome && window.chrome.webview) {
  window.chrome.webview.addEventListener('message', (event) => onMessage(event.data));
  send = (message) => window.chrome.webview.postMessage(message);
} else {
  // Without the program: a disc, a preparation that takes a few seconds, a Wii Remote that answers.
  // index.html#update pretends a newer version is out; choosing it shows that version's notes.
  const updated = location.hash === '#news';
  const pretend = {
    status: 'notPrepared', version: updated ? 'v0.1.2' : 'v0.1.1', whatsNewFor: updated ? '0.1.2' : null, uiLanguage: navigator.language.startsWith('es') ? 'es' : 'en',
    discs: { RKDEEB: null, RKDP01: null }, current: null, options: Object.assign({}, ORIGINAL),
    controls: {
      keys: { a: 44, b: 225, x: 30, y: 31, start: 19, z: 224, l: 20, r: 8, up: 82, down: 81, left: 80, right: 79,
        stickUp: 26, stickDown: 22, stickLeft: 4, stickRight: 7 },
      pad: { a: 'south', b: 'east', x: 'west', y: 'north', start: 'start', z: 'right_shoulder', l: 'left_trigger', r: 'right_trigger',
        up: 'dpad_up', down: 'dpad_down', left: 'dpad_left', right: 'dpad_right' }
    },
    wii: { bluetooth: true, paired: false }
  };
  const reply = (message) => setTimeout(() => onMessage(message), 30);
  const notes = [
    '## Trauma Center: Second Opinion port v0.1.2', '', '### What\'s new', '',
    '- **Pretend notes:** this list is what the release on GitHub says under "What\'s new".',
    '- A second line, long enough to wrap, to see how the list looks when an item takes more than one line in the window.',
    '- A third one.', '', '### Español', '', '### Qué hay de nuevo', '',
    '- **Notas de prueba:** esta lista es lo que dice el release de GitHub en "Qué hay de nuevo".',
    '- Una segunda línea, lo bastante larga para ocupar dos renglones y ver cómo se ve la lista en la ventana.',
    '- Una tercera.'
  ].join('\n');
  getRelease = (which) => Promise.resolve(
    which === 'latest' ? (location.hash === '#update' ? { tag_name: 'v0.1.2', draft: false } : null)
      : which === 'tags/v0.1.2' ? { tag_name: 'v0.1.2', body: notes } : null);
  const sendState = () => reply(Object.assign({ type: 'state' }, JSON.parse(JSON.stringify(pretend))));
  let timer = 0;
  const prepare = (start) => {
    pretend.status = 'preparing';
    sendState();
    let at = 0;
    clearInterval(timer);
    timer = setInterval(() => {
      at += 0.08;
      if (at >= 3) {
        clearInterval(timer);
        pretend.status = 'ready';
        if (pretend.current) pretend.discs[pretend.current].built = true;
        sendState();
        reply({ type: 'finished', ok: true, cancelled: false, error: '' });
        if (start) reply({ type: 'toast', key: 'opening' });
        return;
      }
      reply({ type: 'progress', stage: Math.floor(at), fraction: at % 1 });
    }, 120);
  };
  send = (message) => {
    switch (message.cmd) {
      case 'hello': sendState(); break;
      case 'chooseDisc': {
        const id = pretend.discs.RKDEEB ? 'RKDP01' : 'RKDEEB';
        pretend.discs[id] = { path: id === 'RKDEEB' ? 'C:\\Games\\Trauma Center - Second Opinion (USA).rvz' : 'C:\\Games\\Trauma Center - Second Opinion (Europe).rvz', built: false };
        pretend.current = id;
        prepare(false);
        break;
      }
      case 'selectDisc': pretend.current = message.id; sendState(); break;
      case 'play': if (pretend.discs[pretend.current] && pretend.discs[pretend.current].built) reply({ type: 'toast', key: 'opening' }); else prepare(true); break;
      case 'rebuild': case 'prepare': prepare(false); break;
      case 'cancel':
        clearInterval(timer); pretend.status = pretend.current && pretend.discs[pretend.current].built ? 'ready' : 'notPrepared';
        sendState(); reply({ type: 'finished', ok: false, cancelled: true, error: '' }); break;
      case 'setOption': pretend.options[message.key] = message.value; break;
      case 'resetOptions': Object.assign(pretend.options, ORIGINAL); sendState(); break;
      case 'pairWii':
        reply({ type: 'wii', state: 'searching' });
        setTimeout(() => { pretend.wii.paired = true; reply({ type: 'wii', state: 'connected' }); }, 3000);
        break;
      case 'openLog': reply({ type: 'toast', key: 'noLog' }); break;
      case 'update': {
        // The download, then the launcher "opens again" with the new version.
        let at = 0;
        const download = setInterval(() => {
          at = Math.min(1, at + 0.07);
          reply({ type: 'update', fraction: at, error: '' });
          if (at >= 1) { clearInterval(download); setTimeout(() => { location.hash = 'news'; location.reload(); }, 600); }
        }, 150);
        break;
      }
      case 'seenWhatsNew': pretend.whatsNewFor = null; break;
      default: break;
    }
  };
}

// The page is drawn at 960 x 600. A window made smaller to fit a small screen shows it smaller.
function fit() {
  const scale = Math.min(1, window.innerWidth / 960, window.innerHeight / 600);
  document.getElementById('app').style.transform = scale < 1 ? 'scale(' + scale + ')' : '';
}
window.addEventListener('resize', fit);
fit();

render();
send({ cmd: 'hello' });
