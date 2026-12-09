"""Find where the game's control instructions sit, for the control texts mod.

Some tutorial lines name the Wii Remote's buttons ("(A and B Buttons)", "(Z Button)") or tell the
player to move it ("move the paddles toward the patient", "pull it toward you"). The port rewrites
those lines for the control mode the player chose (mouse, mouse and keyboard, mouse and controller);
see runtime/src/hle/game_mods/trauma_center_control_texts.cpp. This tool finds each of those lines on
the disc and prints, for the C++ table, where the line starts in its file, how long it is and a hash
of it, so the port can check it rewrites the right bytes. The game's own text is never copied: the
table holds positions, lengths and hashes, and only our new lines are written out.

A new line replaces an old one in place and may not be longer than it; a shorter one is padded with
spaces. That keeps every file exactly the size it was.

Usage:
    python tools/control_texts.py <USA disc>/files <European disc>/files

The USA disc (RKDEEB) is English only: operation/msg_ope.pak (operation dialogue, a pack of MSG2
files) and storyflow/msg/explanation_eng.bm2 (one MSG2 file). The European disc (RKDP01) has the same
files once per language, operation/msg_ope_xx.pak and storyflow/msg/explanation_xx.bm2 for en, fr,
ge, it and sp, in Windows-1252 (docs/EUROPEAN_DISC.md). Its lines are written in Windows-1252 too.

MSG2 layout, as far as this tool needs it (big-endian):
    0x04  'MSG2'
    0x28  number of messages
    0x2C  where the message table starts (0x30, or later when a table of speaker names comes first)
    table one 0x40-byte entry per message: name (0x24 bytes), size, offset from the file's start
Inside a message, each line of text is a run of printable characters ending in a zero byte; the
commands between lines start with 0xFF. Lines are counted from 0 in the order they appear.

A .pak is a row of files, each with a 0x100-byte header (name in the first 0xFC bytes, then the size
as a little-endian 32-bit number) and its data, every file starting on a 0x40-byte boundary.
"""

from __future__ import annotations

import re
import struct
import sys
from pathlib import Path

OPE = "operation/msg_ope.pak"
EXPLANATION = "storyflow/msg/explanation_eng.bm2"

# (file, message, line) -> what a line says on each control mode: (mouse, mouse and keyboard, mouse
# and controller). None keeps the original line. Line numbers count the message's lines from 0.
# The Wii's motions (the defibrillator's push, turning and pulling) have no motion of their own on the
# controller: the mouse still does them, so mouse and controller share those lines.
ENGLISH = [
    # Forceps: "...by pressing with / both fingers (A and B Buttons)."
    (OPE, "MSG_OPE101_SELECT_FORCEPS", 0,
     "Grip the glass fragments by holding down", "Grip the glass fragments by holding down", None),
    (OPE, "MSG_OPE101_SELECT_FORCEPS", 1,
     "the left button for a moment.", "Space, or the left button.", None),
    # Ultrasound: "...by pressing / the B Button." (the European disc says the A Button: see EUROPE)
    (OPE, "MSG_OPE102_SELECT_ULTRASOUND", 0,
     "You can activate the ultrasound with the", "You can activate the ultrasound with", None),
    (OPE, "MSG_OPE102_SELECT_ULTRASOUND", 1,
     "right button.", "Left Shift.", None),
    # Magnifier: "press the A Button to activate it."
    (OPE, "MSG_OPE105_SELECT_MAGNIFICATION", 1,
     "click to activate it.", "click to activate it.", None),
    # Defibrillator, the paddles: "First, move the paddles toward the patient / and place them on his
    # chest." (pushing the Wii Remote and Nunchuk toward the screen), said before the tutorial and in it.
    (OPE, "MSG_OPE108_START_OPE", 5,
     "Hold both mouse buttons and push the mouse", "First, press R to move the paddles toward",
     "Hold both mouse buttons and push the mouse"),
    (OPE, "MSG_OPE108_START_OPE", 6,
     "away from you, to his chest.", "the patient, onto his chest.", "away from you, to his chest."),
    (OPE, "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 2,
     "Hold both mouse buttons and push the mouse", "First, press R to move the paddles toward",
     "Hold both mouse buttons and push the mouse"),
    (OPE, "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 3,
     "away from you, to his chest.", "the patient, onto his chest.", "away from you, to his chest."),
    # Defibrillator, the shock: "...press / the B Button and Z Button simultaneously." and "You apply
    # the shock by pressing both buttons".
    (OPE, "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 17,
     "and hold the right mouse button down.", "Left Shift and Q at the same time.",
     "the B Button and LT (L2) together."),
    (OPE, "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 19,
     "You apply the shock with the right button", "You apply the shock with Left Shift and Q",
     "You apply the shock with B and LT (L2)"),
    # Healing Touch: Z first ("tensed my index finger (Z Button)"), then B, then a star.
    (OPE, "MSG_OPE203_START_OPE", 4,
     "Let's see... I think I held down", None, None),
    (OPE, "MSG_OPE203_START_OPE", 5,
     "the right button...", "index finger...(Q key)", "index finger...(LT / L2)"),
    (OPE, "MSG_OPE203_KEEP_Z", 1,
     "Kept it held down... (right button)", "Tense my other hand... (Left Shift)", None),
    (OPE, "MSG_OPE203_CAUTION_Z_RELEASE", 1, "(hold it)", "(Q key)", "(LT / L2)"),
    (OPE, "MSG_OPE203_CAUTION_Z_RELEASE", 3, "(hold it)", "(Q key)", "(LT / L2)"),
    (OPE, "MSG_OPE203_CAUTION_B_RELEASE", 2, "(hold it)", "(L. Shift)", None),
    # The bomb's screws (3-6): "Try using your scalpel to turn and remove / the screws." (turning the
    # Wii Remote in the hand).
    (OPE, "MSG_OPE306_START_OPE", 6,
     "Hold left click on a screw, then turn the", "Scalpel on a screw: hold Space, and turn",
     "Hold left click on a screw, then turn the"),
    (OPE, "MSG_OPE306_START_OPE", 7, "mouse wheel", "with Z/X.", "mouse wheel"),
    # The bomb's plugs (3-6): "Grab a plug and pull it toward you." and "...then you just push it back
    # in somewhere / else." (pulling the Wii Remote toward the player, then pushing it).
    (OPE, "MSG_OPE306_STAGE2_PLUG_GRIP", 0,
     "Hold left click on a plug, then the", "Hold Space on a plug and press F.",
     "Hold left click on a plug, then the"),
    (OPE, "MSG_OPE306_STAGE2_PLUG_GRIP", 1,
     "right too, pull mouse back.", None, "right too, pull mouse back."),
    (OPE, "MSG_OPE306_STAGE2_PLUG_UNPLUG", 0,
     "...then over another socket, hold both", "...then hold it over a socket and press R.",
     "...then over another socket, hold both"),
    (OPE, "MSG_OPE306_STAGE2_PLUG_UNPLUG", 1,
     "buttons and push the mouse.", "It isn't complicated.", "buttons and push the mouse."),
    # Bone fragments ("From Overseas"): "I might need to rotate these pieces / before they'll fit
    # properly..." (turning the Wii Remote in the hand).
    (OPE, "MSG_OPEs01_STEP_BONE_FORCEPS_EN", 3,
     "(hold click, turn mouse wheel)", "(hold Space, turn with Z/X)", "(hold click, turn mouse wheel)"),
    # Episode menu: "You can also select your difficulty / mode with the Z or C Buttons."
    (EXPLANATION, "LABEL01", 2,
     "Middle or side mouse button changes", None, None),
    (EXPLANATION, "LABEL01", 3,
     "the difficulty mode.", "mode with the Q or E keys.", "mode with LT or RT (L2/R2)."),
]

USA = ENGLISH


def european_english() -> list:
    """The European disc's English: the USA lines, in its own files, but its ultrasound takes A."""
    lines = []
    for file, message, line, *texts in ENGLISH:
        file = file.replace("msg_ope.pak", "msg_ope_en.pak").replace("explanation_eng", "explanation_en")
        if message == "MSG_OPE102_SELECT_ULTRASOUND":
            texts = {0: ["You can activate the ultrasound with a"] * 2 + [None],
                     1: ["click."] * 2 + [None]}[line]
        lines.append((file, message, line, *texts))
    return lines


def ope(language: str) -> str:
    return f"operation/msg_ope_{language}.pak"


def explanation(language: str) -> str:
    return f"storyflow/msg/explanation_{language}.bm2"


SPANISH = [
    (ope("sp"), "MSG_OPE101_SELECT_FORCEPS", 0,
     "Coja los trozos manteniendo pulsado", "Coja los trozos manteniendo pulsado", None),
    (ope("sp"), "MSG_OPE101_SELECT_FORCEPS", 1,
     "el botón izquierdo del ratón.", "Espacio o el botón izquierdo.", None),
    (ope("sp"), "MSG_OPE102_SELECT_ULTRASOUND", 0,
     "Puede activar el ultrasonido haciendo", "Puede activar el ultrasonido haciendo", None),
    (ope("sp"), "MSG_OPE102_SELECT_ULTRASOUND", 1, "un clic.", "un clic.", None),
    (ope("sp"), "MSG_OPE105_SELECT_MAGNIFICATION", 1,
     "haga clic para activar la lente.", "haga clic para activar la lente.", None),
    (ope("sp"), "MSG_OPE108_START_OPE", 3,
     "Mantén los dos botones del ratón y", "Primero, pulsa R para mover las placas",
     "Mantén los dos botones del ratón y"),
    (ope("sp"), "MSG_OPE108_START_OPE", 4,
     "empújalo lejos de ti, hasta el pecho.", "hacia el pecho del paciente.",
     "empújalo lejos de ti, hasta el pecho."),
    (ope("sp"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 1,
     "Mantén los dos botones del ratón y", "Primero, pulsa R para mover las placas",
     "Mantén los dos botones del ratón y"),
    (ope("sp"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 2,
     "empújalo lejos de ti, hasta el pecho.", "hacia el pecho del paciente.",
     "empújalo lejos de ti, hasta el pecho."),
    (ope("sp"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 16,
     "mantén pulsado el botón derecho.", "pulsa a la vez Mayús izq. y Q.", "pulsa a la vez B y LT (L2)."),
    (ope("sp"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 18,
     "La descarga se aplica con el botón", "La descarga se aplica pulsando Mayús",
     "La descarga se aplica pulsando B y LT"),
    (ope("sp"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 19,
     "derecho cuando las placas están colocadas.", "izq. y Q con las placas colocadas.",
     "(L2) cuando las placas están colocadas."),
    (ope("sp"), "MSG_OPE203_START_OPE", 4, "Eso es... Creo que mantuve el", None, None),
    (ope("sp"), "MSG_OPE203_START_OPE", 5, "botón derecho...", "índice... (tecla Q)", "índice... (LT / L2)"),
    (ope("sp"), "MSG_OPE203_KEEP_Z", 1, "Sin soltarlo (botón derecho)", "de la otra mano (Mayús izq.)", None),
    (ope("sp"), "MSG_OPE203_CAUTION_Z_RELEASE", 1, "(mantén)", "(tecla Q)", "(LT / L2)"),
    (ope("sp"), "MSG_OPE203_CAUTION_Z_RELEASE", 3, "(mantén)", "(tecla Q)", "(LT / L2)"),
    (ope("sp"), "MSG_OPE203_CAUTION_B_RELEASE", 3, "(mantén)", "(Mayús)", None),
    (ope("sp"), "MSG_OPE306_START_OPE", 6,
     "Mantén clic izq. en un tornillo, gira", "Mantén clic izq. en un tornillo, gira",
     "Mantén clic izq. en un tornillo, gira"),
    (ope("sp"), "MSG_OPE306_START_OPE", 7, "la rueda del ratón.", "Espacio, gira con Z/X.", "la rueda del ratón."),
    (ope("sp"), "MSG_OPE306_STAGE2_PLUG_GRIP", 0,
     "Clic izq. sostenido en una,", "Con Espacio en una clavija,", "Clic izq. sostenido en una,"),
    (ope("sp"), "MSG_OPE306_STAGE2_PLUG_GRIP", 1,
     "y el derecho; ratón atrás.", "pulsa F para sacarla.", "y el derecho; ratón atrás."),
    (ope("sp"), "MSG_OPE306_STAGE2_PLUG_UNPLUG", 0,
     "Luego, sobre otro orificio, mantén los dos", "Ahora ponla sobre otro orificio y pulsa R.",
     "Luego, sobre otro orificio, mantén los dos"),
    (ope("sp"), "MSG_OPE306_STAGE2_PLUG_UNPLUG", 1,
     "botones y empuja el ratón.", None, "botones y empuja el ratón."),
    (ope("sp"), "MSG_OPEs01_STEP_BONE_FORCEPS_EN", 3,
     "que girarlos (sin soltar, rueda del ratón).", "que girarlos: sin soltar Espacio, Z o X.",
     "que girarlos (sin soltar, rueda del ratón)."),
    (explanation("sp"), "LABEL01", 2, "Botón central o lateral del ratón:", None, None),
    (explanation("sp"), "LABEL01", 3,
     "cambia el nivel de dificultad.", "dificultad con las teclas Q o E.", "dificultad con LT o RT (L2/R2)."),
]

FRENCH = [
    (ope("fr"), "MSG_OPE101_SELECT_FORCEPS", 0,
     "Attrapez les morceaux de verre en gardant", "Attrapez les morceaux de verre en gardant", None),
    (ope("fr"), "MSG_OPE101_SELECT_FORCEPS", 1,
     "le bouton gauche enfoncé, puis", "Espace ou le bouton gauche enfoncé, puis", None),
    (ope("fr"), "MSG_OPE102_SELECT_ULTRASOUND", 1, "vous suffit de cliquer.", "vous suffit de cliquer.", None),
    (ope("fr"), "MSG_OPE105_SELECT_MAGNIFICATION", 0,
     "Sélectionnez la zone à grossir puis cliquez", "Sélectionnez la zone à grossir puis cliquez", None),
    (ope("fr"), "MSG_OPE105_SELECT_MAGNIFICATION", 1,
     "pour activer la loupe.", "pour activer la loupe.", None),
    (ope("fr"), "MSG_OPE108_START_OPE", 5,
     "Gardez les deux boutons enfoncés et poussez", "Appuyez sur R pour placer les palettes",
     "Gardez les deux boutons enfoncés et poussez"),
    (ope("fr"), "MSG_OPE108_START_OPE", 6, "la souris vers l'avant.", None, "la souris vers l'avant."),
    (ope("fr"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 2,
     "Gardez les deux boutons enfoncés et poussez", "Appuyez sur R pour placer les palettes",
     "Gardez les deux boutons enfoncés et poussez"),
    (ope("fr"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 3, "la souris vers l'avant.", None, "la souris vers l'avant."),
    (ope("fr"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 17,
     "patient, gardez le bouton droit de la", "patient, appuyez simultanément sur", None),
    (ope("fr"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 18,
     "souris enfoncé. C'est compris?", "Maj gauche et Q. C'est compris?", "bouton B et LT (L2). C'est compris?"),
    (ope("fr"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 19,
     "Gardez le bouton droit quand les palettes", "Pressez Maj gauche et Q quand les palettes",
     "Pressez B et LT (L2) quand les palettes"),
    (ope("fr"), "MSG_OPE203_START_OPE", 4, "Voyons voir... Je crois que j'ai tenu", None, None),
    (ope("fr"), "MSG_OPE203_START_OPE", 5,
     "le bouton droit enfoncé...", "servi de mon index (touche Q)...", "servi de mon index (LT / L2)..."),
    (ope("fr"), "MSG_OPE203_KEEP_Z", 1, "sans le relâcher (bouton droit)", "l'autre main (Maj gauche) aussi", None),
    (ope("fr"), "MSG_OPE203_CAUTION_Z_RELEASE", 1, "(tenez-le)", "(touche Q)", "(LT / L2)"),
    (ope("fr"), "MSG_OPE203_CAUTION_Z_RELEASE", 3, "(tenez-le)", "(touche Q)", "(LT / L2)"),
    (ope("fr"), "MSG_OPE203_CAUTION_B_RELEASE", 2, "(tenez-le)", "(Maj g.)", None),
    (ope("fr"), "MSG_OPE306_START_OPE", 6,
     "Scalpel sur une vis, garde le clic", "Scalpel sur une vis, garde Espace", "Scalpel sur une vis, garde le clic"),
    (ope("fr"), "MSG_OPE306_START_OPE", 7, "et tourne la molette.", "et tourne avec Z ou X.", "et tourne la molette."),
    (ope("fr"), "MSG_OPE306_STAGE2_PLUG_GRIP", 0,
     "Attrape une fiche, puis clic droit et", "Espace sur une fiche, puis appuie sur",
     "Attrape une fiche, puis clic droit et"),
    (ope("fr"), "MSG_OPE306_STAGE2_PLUG_GRIP", 1, "tire la souris.", "F, et elle sort.", "tire la souris."),
    (ope("fr"), "MSG_OPE306_STAGE2_PLUG_UNPLUG", 1,
     "emplacement: clic droit et pousse.", "emplacement et appuie sur R.", "emplacement: clic droit et pousse."),
    (ope("fr"), "MSG_OPEs01_STEP_BONE_FORCEPS_EN", 3,
     "(garder le clic, tourner la molette)", "(garder Espace, tourner avec Z ou X)",
     "(garder le clic, tourner la molette)"),
    (explanation("fr"), "LABEL01", 2,
     "Les boutons du milieu ou latéraux", "Les touches Q ou E permettent aussi", "LT ou RT (L2/R2) permettent aussi"),
    (explanation("fr"), "LABEL01", 3, "de la souris changent la difficulté.", None, None),
]

GERMAN = [
    (ope("ge"), "MSG_OPE101_SELECT_FORCEPS", 0,
     "Halten Sie die linke Taste,", "Halten Sie die Leertaste,", None),
    (ope("ge"), "MSG_OPE102_SELECT_ULTRASOUND", 1, "indem Sie klicken.", "indem Sie klicken.", None),
    (ope("ge"), "MSG_OPE105_SELECT_MAGNIFICATION", 2, "Klicken Sie, um in", "Klicken Sie, um in", None),
    (ope("ge"), "MSG_OPE108_START_OPE", 6,
     "Halten Sie beide Maustasten", "Mit R legen Sie die Paddles", "Halten Sie beide Maustasten"),
    (ope("ge"), "MSG_OPE108_START_OPE", 7,
     "und schieben Sie die Maus vor.", "auf die Brust des Patienten.", "und schieben Sie die Maus vor."),
    (ope("ge"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 2,
     "Halten Sie beide Maustasten", "Mit R legen Sie die Paddles", "Halten Sie beide Maustasten"),
    (ope("ge"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 3,
     "und schieben Sie die Maus vor.", "auf die Brust des Patienten.", "und schieben Sie die Maus vor."),
    (ope("ge"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 16,
     "Halten Sie die rechte Taste,", "Drücken Sie gleichzeitig Q und", "Drücken Sie gleichzeitig B und"),
    (ope("ge"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 17,
     "um Strom zu geben!", "Shift links, um Strom zu geben!", "LT (L2), um Strom zu geben!"),
    (ope("ge"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 19,
     "Halten Sie die rechte Taste,", "Drücken Sie Shift links und Q,", "Drücken Sie B und LT (L2),"),
    (ope("ge"), "MSG_OPE203_START_OPE", 4, "Also... ich hielt wohl die", None, None),
    (ope("ge"), "MSG_OPE203_START_OPE", 5,
     "rechte Taste gedrückt...", "Zeigefinger gekrümmt... (Taste Q)", "Zeigefinger gekrümmt... (LT / L2)"),
    (ope("ge"), "MSG_OPE203_KEEP_Z", 1, "Weiter gehalten... (rechts)", "Zeigefinger auch... (Shift)", None),
    (ope("ge"), "MSG_OPE203_CAUTION_Z_RELEASE", 1, "(halten)", "(Taste Q)", "(LT / L2)"),
    (ope("ge"), "MSG_OPE203_CAUTION_Z_RELEASE", 3, "(halten)", "(Taste Q)", "(LT / L2)"),
    (ope("ge"), "MSG_OPE203_CAUTION_B_RELEASE", 3, "(halten)", "(Shift)", None),
    (ope("ge"), "MSG_OPE306_START_OPE", 6,
     "Skalpell auf eine Schraube, Klick halten", "Skalpell auf eine Schraube, Leertaste",
     "Skalpell auf eine Schraube, Klick halten"),
    (ope("ge"), "MSG_OPE306_START_OPE", 7,
     "und das Mausrad drehen.", "halten und mit Z oder X drehen.", "und das Mausrad drehen."),
    (ope("ge"), "MSG_OPE306_STAGE2_PLUG_GRIP", 0,
     "Stift greifen, rechte Taste dazu", "Leertaste auf einem Stift halten", "Stift greifen, rechte Taste dazu"),
    (ope("ge"), "MSG_OPE306_STAGE2_PLUG_GRIP", 1,
     "und die Maus zurückziehen.", "und F drücken.", "und die Maus zurückziehen."),
    (ope("ge"), "MSG_OPE306_STAGE2_PLUG_UNPLUG", 1,
     "eine andere: Rechtsklick, Maus vor", "eine andere und drücken R.", "eine andere: Rechtsklick, Maus vor"),
    (ope("ge"), "MSG_OPEs01_STEP_BONE_FORCEPS_EN", 3,
     "(Klick halten, Mausrad drehen)", "(Leertaste halten, Z oder X)", "(Klick halten, Mausrad drehen)"),
    (explanation("ge"), "LABEL01", 4,
     "mit der Mitteltaste der Maus ändern.", "mit den Tasten Q und E ändern.", "mit LT und RT (L2/R2) ändern."),
]

ITALIAN = [
    (ope("it"), "MSG_OPE101_SELECT_FORCEPS", 0,
     "Afferrali tenendo premuto il", "Afferrali tenendo premuto", None),
    (ope("it"), "MSG_OPE101_SELECT_FORCEPS", 1,
     "tasto sinistro del mouse.", "Spazio o il tasto sinistro.", None),
    (ope("it"), "MSG_OPE102_SELECT_ULTRASOUND", 0,
     "Puoi usare gli ultrasuoni con un", "Puoi usare gli ultrasuoni con un", None),
    (ope("it"), "MSG_OPE102_SELECT_ULTRASOUND", 1, "clic.", "clic.", None),
    (ope("it"), "MSG_OPE105_SELECT_MAGNIFICATION", 1,
     "e faccia clic per attivarlo.", "e faccia clic per attivarlo.", None),
    (ope("it"), "MSG_OPE108_START_OPE", 5,
     "Tenga premuti i due tasti e sposti", "Innanzi tutto, prema R per mettere", "Tenga premuti i due tasti e sposti"),
    (ope("it"), "MSG_OPE108_START_OPE", 6, "il mouse in avanti.", "le piastre sul petto.", "il mouse in avanti."),
    (ope("it"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 2,
     "Tenga premuti i due tasti e sposti", "Innanzi tutto, prema R per mettere", "Tenga premuti i due tasti e sposti"),
    (ope("it"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 3, "il mouse in avanti.", "le piastre sul petto.", "il mouse in avanti."),
    (ope("it"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 17,
     "poi tenga premuto il tasto destro.", "poi prema insieme Maiusc sin. e Q.", "poi prema insieme B e LT (L2)."),
    (ope("it"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 19,
     "La defibrillazione avviene tenendo premuto", "La defibrillazione avviene premendo",
     "La defibrillazione avviene premendo"),
    (ope("it"), "MSG_OPE108_STEP_1ST_DEFIBRILLAT", 20,
     "il tasto destro con le piastre a posto.", "Maiusc sin. e Q, piastre in posizione.",
     "B e LT (L2), piastre in posizione."),
    (ope("it"), "MSG_OPE203_START_OPE", 4, "Vediamo... Credo di aver tenuto", None, None),
    (ope("it"), "MSG_OPE203_START_OPE", 5, "premuto il tasto destro...", "dito indice (tasto Q)...", "dito indice (LT / L2)..."),
    (ope("it"), "MSG_OPE203_KEEP_Z", 1,
     "L'ho tenuto premuto... (tasto destro)", "Ho usato anche l'altro indice (Maiusc sin.)", None),
    (ope("it"), "MSG_OPE203_CAUTION_Z_RELEASE", 1, "posizione (non lasci).", "posizione (tasto Q).", "posizione (LT / L2)."),
    (ope("it"), "MSG_OPE203_CAUTION_Z_RELEASE", 3, "(non lasci)...", "(tasto Q)...", "(LT / L2)..."),
    (ope("it"), "MSG_OPE203_CAUTION_B_RELEASE", 2, "(non lasci).", "(Maiusc).", None),
    (ope("it"), "MSG_OPE306_START_OPE", 6,
     "Tienilo su una vite, gira la rotella.", "Spazio su una vite e gira con Z o X.",
     "Tienilo su una vite, gira la rotella."),
    (ope("it"), "MSG_OPE306_STAGE2_PLUG_GRIP", 0,
     "Afferra uno spinotto, aggiungi il destro", "Tieni Spazio su uno spinotto e premi F.",
     "Afferra uno spinotto, aggiungi il destro"),
    (ope("it"), "MSG_OPE306_STAGE2_PLUG_GRIP", 1, "e tira il mouse indietro.", None, "e tira il mouse indietro."),
    (ope("it"), "MSG_OPE306_STAGE2_PLUG_UNPLUG", 0,
     "Poi inseriscilo altrove: tasto destro", "Poi su un'altra presa premi R.",
     "Poi inseriscilo altrove: tasto destro"),
    (ope("it"), "MSG_OPE306_STAGE2_PLUG_UNPLUG", 1, "e mouse avanti.", None, "e mouse avanti."),
    (ope("it"), "MSG_OPEs01_STEP_BONE_FORCEPS_EN", 2,
     "Dovrò ruotarli tenendo il clic e", "Dovrò ruotarli tenendo Spazio e", "Dovrò ruotarli tenendo il clic e"),
    (ope("it"), "MSG_OPEs01_STEP_BONE_FORCEPS_EN", 3, "girando la rotella.", "premendo Z o X.", "girando la rotella."),
    (explanation("it"), "LABEL01", 3, "col tasto centrale.", "con i tasti Q o E.", "con LT o RT (L2/R2)."),
]

EUROPE = european_english() + SPANISH + FRENCH + GERMAN + ITALIAN

# Printable text: ASCII, and the upper half of Windows-1252 (accented letters, the ellipsis...).
# 0xFF starts a command.
LINE = re.compile(rb"[\x20-\x7e\x80-\xfe]{2,}(?=\x00)")


def fnv1a(data: bytes) -> int:
    value = 0x811C9DC5
    for byte in data:
        value = ((value ^ byte) * 0x01000193) & 0xFFFFFFFF
    return value


def pak_files(data: bytes):
    """(name, start, size) for every file in a .pak."""
    position = 0
    while position + 0x100 <= len(data):
        name = data[position:position + 0xFC].split(b"\0")[0].decode()
        if not name:
            return
        size = struct.unpack_from("<I", data, position + 0xFC)[0]
        yield name, position + 0x100, size
        position = (position + 0x100 + size + 0x3F) & ~0x3F


def messages(data: bytes, start: int):
    """(name, start, size) for every message of the MSG2 file at `start`."""
    if data[start + 4:start + 8] != b"MSG2":
        raise ValueError("not an MSG2 file")
    count, table = struct.unpack_from(">II", data, start + 0x28)
    for index in range(count):
        entry = start + table + index * 0x40
        name = data[entry:entry + 0x24].split(b"\0")[0].decode("ascii", "replace")
        size, offset = struct.unpack_from(">II", data, entry + 0x24)
        yield name, start + offset, size


def find_line(data: bytes, message: str, line: int) -> tuple[int, int]:
    """Where a message's line starts in the file, and its length."""
    starts = [start for _, start, _ in pak_files(data)] if data[4:8] != b"MSG2" else [0]
    # Names longer than the entry's 0x24 bytes are cut short, so one name can stand for a few
    # messages in a row; their lines are counted together, in order.
    lines = []
    for file_start in starts:
        for name, start, size in messages(data, file_start):
            if name == message:
                lines += list(LINE.finditer(data, start, start + size))
    if line >= len(lines):
        raise KeyError(f"{message} line {line}")
    found = lines[line]
    return found.start(), found.end() - found.start()


def c_string(text: str) -> str:
    """A C++ string literal of the line in Windows-1252: other bytes as octal escapes, which never run
    on into the next character the way a hex escape can."""
    out = []
    for byte in text.encode("cp1252"):
        if byte in (0x22, 0x5C):
            out.append("\\" + chr(byte))
        elif 0x20 <= byte < 0x7F:
            out.append(chr(byte))
        else:
            out.append(f"\\{byte:03o}")
    return '"' + "".join(out) + '"'


def table(root: Path, rewrites: list) -> None:
    cache: dict[str, bytes] = {}
    for file, message, line, *texts in rewrites:
        data = cache.setdefault(file, (root / file).read_bytes())
        offset, length = find_line(data, message, line)
        for text in texts:
            if text is not None and len(text.encode("cp1252")) > length:
                raise SystemExit(f"{file} {message} line {line}: '{text}' is longer than the {length} it replaces")
        quoted = ", ".join("nullptr" if text is None else c_string(text) for text in texts)
        hashed = fnv1a(data[offset:offset + length])
        print(f'    {{"{Path(file).name}", {offset}, {length}, 0x{hashed:08X}u, {{{quoted}}}}}, '
              f"// {message} line {line}")


def main() -> None:
    print("// Generated by tools/control_texts.py: file, offset, length, FNV-1a of the original line,")
    print("// then the line for mouse, for mouse and keyboard, and for mouse and controller.")
    print("// The USA disc (RKDEEB).")
    table(Path(sys.argv[1]), USA)
    if len(sys.argv) > 2:
        print("// The European disc (RKDP01), in Windows-1252.")
        table(Path(sys.argv[2]), EUROPE)


if __name__ == "__main__":
    main()
