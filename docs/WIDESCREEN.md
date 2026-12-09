# Pantalla ancha / Widescreen

## Español

Trauma Center: Second Opinion está hecho para 4:3. El port distingue dos tipos de cuadro y cada uno
tiene su propia opción en F10 → Graphics. Las dos vienen en "Original (4:3)", como el juego.

| Opción | Valores | En `Config.toml` |
|---|---|---|
| Operations (3D) | Original (4:3) · Wide (se ve más a los lados) | `[video] widescreen = false / true` |
| Drawn scenes (story, menus) | Original (4:3) · Zoom to fill · Stretch to fill | `[video] drawn_scenes = "bars" / "zoom" / "stretch"` |

El zoom y el estirado no se recomiendan (el menú lo dice): el zoom corta arriba y abajo de algunas
pantallas, y el estirado hace más anchos a los personajes y el texto. La pantalla de título tiene un
modelo 3D, así que sigue la opción de las operaciones.

Si una de las dos opciones no es "Original", la imagen de la ventana se hace ancha; el otro tipo de
cuadro, si está en "Original", se recorta a su imagen 4:3 en medio, entre barras.
Parches: `aurora-wide-picture-shapes.patch` (AuroraSetWidePictureShapes) y
`trauma-center-picture-choices.patch` (las dos opciones en F10).

### Cuadros con modelos 3D (las operaciones), en "Wide"

- **La cámara 3D se abre.** El juego conserva su cámara 4:3 para sus cálculos (dónde van la herida,
  las suturas y las líneas guía), y solo la copia que va a la tarjeta de video se hace ancha. Así el
  cuerpo y las marcas coinciden, y a los lados se ve más del quirófano.
  Parche: `trauma-center-wide-camera.patch`.
- **Lo que cubre toda la imagen** (el fondo borroso, los velos sobre la escena) se amplía parejo hasta
  llenar la pantalla: no se deforma, solo pierde un poco arriba y abajo.
  Parche: `aurora-wide-picture-whole-pictures.patch`.
- **Las franjas que cruzan la imagen** (el panel oscuro y la línea de abajo) se estiran a lo ancho.
  Parche: `aurora-wide-picture-bands.patch`.
- **Las franjas hechas de varios pedazos** (las rayas de arriba: extremo izquierdo, centro, extremo
  derecho): cada extremo se jala hasta la orilla de la pantalla y su otro lado se queda pegado al
  centro. Parche: `aurora-wide-picture-band-ends.patch`.
- **Lo que solo toca la orilla no es un extremo de franja.** Un extremo de franja es largo y delgado
  (al menos tres veces más ancho que alto). Una figura que solo toca la orilla, como el hexágono grande
  con la herramienta elegida a la izquierda del anillo de herramientas, se queda con su forma en medio
  como lo demás. Antes se estiraba hacia la orilla, mucho más en pantallas ultra anchas.
  Parche: `aurora-wide-picture-shapes-at-edges.patch`.
- **Las franjas que se reconocen enteras, de orilla a orilla.** Unos dibujos planos seguidos, a la
  misma altura, cada uno empezando donde acaba el anterior y que juntos van de la orilla izquierda de
  la imagen a la derecha, son una franja. Si una de sus piezas ya cruza casi toda la imagen (cada raya
  de la pantalla de "Begin Operation": un pedacito en la orilla izquierda y uno largo hasta más allá
  de la derecha), toda la franja se estira hasta los lados. Si no (el panel de arriba en una
  operación), sus extremos se jalan a las orillas aunque no sean largos y delgados, y el centro se
  queda con su forma. La franja se aprende en un cuadro y se usa desde el siguiente. Antes, esas
  piezas se quedaban en 4:3 y se veía una orilla recta donde termina la imagen 4:3. Las filas de una
  imagen hecha de mosaicos, una pegada encima de otra, siguen siendo imagen. Un panel que cubre la
  imagen de arriba abajo en un lado (el panel oscuro detrás de "Begin Operation") también se jala a
  la orilla: una figura como el hexágono nunca cubre toda la altura.
  Parche: `aurora-wide-picture-band-pieces.patch`.
- **La escena copiada para un efecto.** El juego copia la escena completa en un solo lugar (el efecto
  que ondula la imagen) y la vuelve a dibujar encima. Esa copia ya es tan ancha como la pantalla, así
  que se pone encima tal cual, sin encogerla al centro ni ampliarla, y lo que se dibuja antes de
  copiarla se queda ancho como siempre. Antes, desde el segundo cuadro del efecto, lo plano de la
  escena (las marcas, la herramienta) se abría hacia los lados y el puntero dejaba de coincidir con lo
  que se veía (reportado con el Healing Touch del 2-1). Parche: `aurora-wide-picture-scene-copies.patch`.
- **Todo lo demás** (números, hexágono de herramientas, enfermera, texto) se queda en 4:3, en su lugar.

### Cuadros sin modelos 3D (título, historia, menús, avisos)

Son imágenes planas pintadas a 4:3 que pueden traer texto en cualquier parte. En "Original" se
muestran como en el juego, entre barras, y lo que el juego dibuja fuera de la imagen no se ve
(`aurora-wide-picture-flat-frames.patch`). Con "Zoom to fill" todo el cuadro se amplía parejo hasta
los lados; con "Stretch to fill" se estira a lo ancho. Los recortes (scissor) de esos cuadros se
amplían o estiran con ellos, y el mouse también: el puntero sigue quedando justo debajo de él
(`trauma-center-mouse-follows-scenes.patch`, que pregunta a aurora con `AuroraGetFrameShape` cómo
se ve el cuadro en pantalla). Con un Wii Remote real el puntero lo dibuja el juego, así que se amplía
o se estira junto con la imagen.

Un cuadro cuenta como 3D si el cuadro anterior dibujó al menos un modelo en perspectiva de más de
20 vértices; un cuadro no puede saber de antemano qué va a traer.

### Diagnóstico

Con F9, además del trazo de GX, el registro trae una línea `draw-extent:` por dibujo: si es plano o
3D, cuántos vértices tiene y de qué orilla a qué orilla llega en la imagen 4:3 (-1 a 1).
Parches: `aurora-draw-extents-log.patch` y `gx-draw-extents-log.patch`.

### Pendiente

- Lados difuminados para las escenas planas: en vez de barras negras, la misma imagen ampliada y
  borrosa.

## English

Trauma Center: Second Opinion is made for 4:3. The port tells two kinds of frame apart and each has
its own choice in F10 → Graphics. Both start at "Original (4:3)", like the game.

| Choice | Values | In `Config.toml` |
|---|---|---|
| Operations (3D) | Original (4:3) · Wide (shows more at the sides) | `[video] widescreen = false / true` |
| Drawn scenes (story, menus) | Original (4:3) · Zoom to fill · Stretch to fill | `[video] drawn_scenes = "bars" / "zoom" / "stretch"` |

Zoom and stretch are not recommended (the menu says so): zoom cuts the top and bottom of some
screens, and stretch makes the characters and the text wider. The title screen has a 3D model, so it
follows the operations choice.

When either choice is not "Original", the window's frame becomes wide; the other kind of frame, if it
is on "Original", is cut to its 4:3 picture in the middle, between bars.
Patches: `aurora-wide-picture-shapes.patch` (AuroraSetWidePictureShapes) and
`trauma-center-picture-choices.patch` (the two choices in F10).

### Frames with 3D models (the operations), on "Wide"

- **The 3D camera opens up.** The game keeps its 4:3 camera for its own work (where the wound, the
  sutures and the guide lines go), and only the GPU's copy is made wide. The body and the marks line
  up, and the sides show more of the operating room. Patch: `trauma-center-wide-camera.patch`.
- **Draws that cover the whole picture** (the blurred backdrop, tints over the scene) are enlarged
  evenly until they fill the frame: nothing is stretched, a little of the top and bottom is cut.
  Patch: `aurora-wide-picture-whole-pictures.patch`.
- **Bands across the picture** (the dark panel and the line at the bottom) are stretched sideways.
  Patch: `aurora-wide-picture-bands.patch`.
- **Bands built from several pieces** (the stripes at the top: left end, middle, right end): each end
  is pulled out to the frame's edge while its other side stays against the middle.
  Patch: `aurora-wide-picture-band-ends.patch`.
- **What only touches the edge is not a band's end.** A band's end piece is long and thin (at least
  three times as wide as tall). A shape that only touches the edge, such as the big hexagon with the
  chosen tool at the left of the tool ring, keeps its shape in the middle like everything else. It
  used to be stretched toward the edge, much more on ultrawide screens.
  Patch: `aurora-wide-picture-shapes-at-edges.patch`.
- **Bands seen whole, from edge to edge.** Flat draws made one right after another, at the same
  height, each starting where the one before ends and together going from the picture's left edge to
  its right one, are a band. When one of its pieces already crosses nearly the whole picture (each
  scan line of the "Begin Operation" screen: a small piece at the left edge and a long one to past the
  right edge), the whole band is stretched to the sides. Otherwise (the panel at the top of an
  operation), its end pieces are pulled out to the edges even when they are not long and thin, and
  the middle keeps its shape. A band is learnt in one frame and used from the next. Before, those
  pieces stayed 4:3 and a straight edge showed where the 4:3 picture ends. The rows of a picture made
  of tiles, one right on top of the next, are still a picture. A panel that covers the picture from
  top to bottom at one side (the dark panel behind "Begin Operation") is pulled out to the edge too:
  a shape like the hexagon never covers the whole height.
  Patch: `aurora-wide-picture-band-pieces.patch`.
- **The scene copied for an effect.** The game copies the whole scene in one place (the effect that
  waves the picture) and draws it again over the frame. That copy is already as wide as the frame, so
  it is laid over it as it is, neither shrunk to the middle nor enlarged, and what is drawn before the
  copy stays wide as usual. Before, from the effect's second frame on, the flat parts of the scene (the
  marks, the tool) spread out to the sides and the pointer no longer matched what was shown (reported
  with the Healing Touch in 2-1). Patch: `aurora-wide-picture-scene-copies.patch`.
- **Everything else** (numbers, the tool hexagon, the nurse, the text) stays 4:3, in place.

### Frames without 3D models (title, story, menus, notices)

These are flat pictures painted at 4:3 that may carry text anywhere. On "Original" they are shown as
in the game, between bars, and anything the game draws past the picture's edges stays hidden
(`aurora-wide-picture-flat-frames.patch`). With "Zoom to fill" the whole frame is enlarged evenly to
the sides; with "Stretch to fill" it is stretched sideways. The frames' scissors grow or stretch with
them, and so does the mouse: the pointer still sits right under it
(`trauma-center-mouse-follows-scenes.patch`, which asks aurora with `AuroraGetFrameShape` how the
frame on screen looks). With a real Wii Remote the game draws the pointer itself, so it is enlarged or
stretched along with the picture.

A frame counts as 3D when the frame before drew at least one perspective model of more than 20
vertices; a frame cannot know in advance what it will hold.

### Diagnostics

With F9, besides the GX trace, the log gets one `draw-extent:` line per draw: flat or 3D, how many
vertices, and from which edge to which it reaches in the 4:3 picture (-1 to 1).
Patches: `aurora-draw-extents-log.patch` and `gx-draw-extents-log.patch`.

### To do

- Blurred sides for flat scenes: instead of black bars, the same picture enlarged and blurred.
