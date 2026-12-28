#!/usr/bin/env python3
import argparse
import hashlib
import json
import re
import unicodedata
from math import pi, sin
from pathlib import Path

from fontTools.agl import UV2AGL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.misc.transform import Transform
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

from drawing import (
    ADVANCE,
    ALL_STYLES,
    CAP,
    PathBuilder,
    REGULAR_STYLE,
    UPM,
    XH,
    arrow,
    calligraphic_stroke,
    current_style,
    ellipse,
    h_rect,
    italic_shear,
    merged,
    polygon,
    polyline,
    recording,
    rectangle,
    ring,
    segment,
    set_style,
    transformed,
    v_rect,
)
from glyphs_cp437 import build_all_cp437
from glyphs_latin import build_all_latin
from glyphs_ligatures import LIGATURES, ligature_glyph
from glyphs_punct import build_ascii_punctuation, build_latin1_punctuation
from glyphs_typo_ligatures import (
    ALL_TYPO_LIGATURES,
    DISCRETIONARY_LIGATURES,
    HISTORICAL_LIGATURES,
    TYPO_LIGA_SEQUENCES,
    build_unicode_presentation_ligatures,
    typo_ligature_glyph,
)

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "reference" / "font_sun12x22.c"
DIST_DIR = ROOT / "dist"
OUTPUT = DIST_DIR / "Moon-Regular.ttf"
VERSION = "1.510"
FONT_REVISION = 1.51
ASCENT = 1100
DESCENT = -300
CAP_HEIGHT = CAP
X_HEIGHT = XH
ROW_RE = re.compile(
    r"0x([0-9a-fA-F]{2}), 0x([0-9a-fA-F]{2}), /\* [01]{12} \*/"
)

COMBINING_MARKS = list(range(0x0300, 0x0370))
TALL_LOWERCASE = set("bdfhklt\u0111\u0127\u0142\u00fe\u017f\u00df")
# Box drawing, block elements, shades, Braille patterns, and geometric UI cells stay upright in Italic
UPRIGHT_CODEPOINTS = (set(range(0x2500, 0x25E0)) - {0x25CC}) | set(range(0x2800, 0x2900))


def glyph_name(codepoint):
    return UV2AGL.get(codepoint, f"uni{codepoint:04X}")


def read_bitmap_rows():
    matches = ROW_RE.findall(REFERENCE.read_text())
    if len(matches) != 256 * 22:
        raise ValueError(f"Expected 5632 bitmap rows, found {len(matches)}")
    return [((int(high, 16) << 8) | int(low, 16)) >> 4 for high, low in matches]


def _wedge_accent(pen, x0, y0, x1, y1, w_start=34, w_end=66):
    """Tapered calligraphic wedge for acute/grave/double-acute/double-grave."""
    style = current_style()
    if style.bold:
        w_start = w_start * 1.22
        w_end = w_end * 1.22
    dx, dy = x1 - x0, y1 - y0
    length = (dx * dx + dy * dy) ** 0.5 or 1.0
    nx, ny = -dy / length, dx / length
    hs, he = w_start / 2.0, w_end / 2.0
    polygon(
        pen,
        [
            (x0 + nx * hs, y0 + ny * hs),
            (x1 + nx * he, y1 + ny * he),
            (x1 - nx * he, y1 - ny * he),
            (x0 - nx * hs, y0 - ny * hs),
        ],
        clockwise=True,
    )


def accent_shape(
    mark,
    center=300,
    above=True,
    level=0,
    uppercase=False,
    base_top=None,
    glyphs=None,
    base_override=None,
):
    pen = recording()
    if above:
        if base_override is not None:
            base = base_override
        elif base_top is not None:
            base = base_top + 54
        else:
            base = 762 if uppercase else 558
        if base_override is None:
            step = 144 if (uppercase or (base_top is not None and base_top > 660)) else 156
            base = min(920, base + level * step)
    else:
        base = -62 - level * 116
        base = max(-240, base)
    x = center

    if mark == 0x0300:  # Grave
        _wedge_accent(pen, x + 52, base + 10, x - 60, base + 142, w_start=34, w_end=66)
    elif mark == 0x0301:  # Acute
        _wedge_accent(pen, x - 52, base + 10, x + 60, base + 142, w_start=34, w_end=66)
    elif mark == 0x0302:  # Circumflex
        w_in = 56 if current_style().bold else 70
        w_peak = 25 if current_style().bold else 20
        y_in = base + (80 if current_style().bold else 88)
        polygon(
            pen,
            [
                (x - 126, base + 10),
                (x - w_in, base + 10),
                (x, y_in),
                (x + w_in, base + 10),
                (x + 126, base + 10),
                (x + w_peak, base + 136),
                (x - w_peak, base + 136),
            ],
            clockwise=True,
        )
    elif mark == 0x0303:  # Tilde (lush, smooth, sculptural calligraphic wave!)
        cubics = [
            ((x - 150, base + 32), (x - 106, base + 128), (x - 50, base + 132), (x, base + 76)),
            ((x, base + 76), (x + 50, base + 20), (x + 106, base + 24), (x + 150, base + 120)),
        ]
        calligraphic_stroke(
            pen, cubics, rx=32, ry=31, angle=-0.32,
            width_fn=lambda s: 0.74 + 0.36 * sin(pi * s),
            samples_per_seg=10,
        )
    elif mark in (0x0304, 0x0305):  # Macron / Overline
        h_rect(pen, x - 132, base + 38, x + 132, base + 90)
    elif mark == 0x0306:  # Breve (smooth curved bowl)
        cubics = [
            ((x - 122, base + 124), (x - 94, base + 36), (x - 46, base + 24), (x, base + 24)),
            ((x, base + 24), (x + 46, base + 24), (x + 94, base + 36), (x + 122, base + 124)),
        ]
        calligraphic_stroke(pen, cubics, rx=25, ry=27, samples_per_seg=8)
    elif mark == 0x0307:  # Dot above
        ellipse(pen, x, base + 70, 48, 48)
    elif mark == 0x0308:  # Diaeresis
        ellipse(pen, x - 94, base + 70, 46, 46)
        ellipse(pen, x + 94, base + 70, 46, 46)
    elif mark == 0x0309:  # Hook above (Vietnamese hỏi)
        cubics = [
            ((x - 30, base + 134), (x + 40, base + 144), (x + 76, base + 110), (x + 76, base + 72)),
            ((x + 76, base + 72), (x + 76, base + 34), (x + 30, base + 16), (x - 6, base + 16)),
        ]
        calligraphic_stroke(pen, cubics, rx=26, ry=23, samples_per_seg=8)
        ellipse(pen, x - 26, base + 120, 27, 27)
    elif mark == 0x030A:  # Ring above (Norwegian å / Å)
        ring(pen, x, base + 78, 79, 79, 40)
    elif mark == 0x030B:  # Double acute
        _wedge_accent(pen, x - 94, base + 10, x - 16, base + 140, w_start=28, w_end=56)
        _wedge_accent(pen, x + 16, base + 10, x + 94, base + 140, w_start=28, w_end=56)
    elif mark == 0x030C:  # Caron
        w_in = 56 if current_style().bold else 70
        w_peak = 25 if current_style().bold else 20
        y_in = base + (66 if current_style().bold else 58)
        polygon(
            pen,
            [
                (x - 126, base + 136),
                (x - w_in, base + 136),
                (x, y_in),
                (x + w_in, base + 136),
                (x + 126, base + 136),
                (x + w_peak, base + 10),
                (x - w_peak, base + 10),
            ],
            clockwise=True,
        )
    elif mark == 0x030F:  # Double grave
        _wedge_accent(pen, x - 16, base + 10, x - 94, base + 140, w_start=28, w_end=56)
        _wedge_accent(pen, x + 94, base + 10, x + 16, base + 140, w_start=28, w_end=56)
    elif mark == 0x0311:  # Inverted breve
        cubics = [
            ((x - 122, base + 24), (x - 94, base + 112), (x - 46, base + 124), (x, base + 124)),
            ((x, base + 124), (x + 46, base + 124), (x + 94, base + 112), (x + 122, base + 24)),
        ]
        calligraphic_stroke(pen, cubics, rx=25, ry=27, samples_per_seg=8)
    elif mark == 0x031B:  # Horn (Vietnamese ơ / ư / Ơ / Ư)
        hy = 656 if uppercase else 468
        cubics = [
            ((x + 124, hy - 50), (x + 212, hy - 6), (x + 232, hy + 48), (x + 190, hy + 84)),
        ]
        calligraphic_stroke(pen, cubics, rx=27, ry=24)
        ellipse(pen, x + 192, hy + 78, 29, 29)
    elif mark == 0x0323:  # Dot below
        ellipse(pen, x, base - 50, 46, 46)
    elif mark == 0x0324:  # Diaeresis below
        ellipse(pen, x - 92, base - 50, 44, 44)
        ellipse(pen, x + 92, base - 50, 44, 44)
    elif mark == 0x0325:  # Ring below
        ring(pen, x, base - 58, 69, 69, 36)
    elif mark == 0x0326:  # Comma below
        ellipse(pen, x + 12, base - 38, 40, 40)
        cubics = [((x + 26, base - 44), (x + 28, base - 102), (x - 4, base - 146), (x - 48, base - 166))]
        calligraphic_stroke(pen, cubics, rx=22, ry=17, width_fn=lambda s: 1.0 - 0.50 * s)
    elif mark == 0x0327:  # Cedilla
        cubics = [
            ((x + 6, base + 60), (x + 6, base + 12), (x + 6, base - 12), (x + 22, base - 20)),
            ((x + 22, base - 20), (x + 74, base - 32), (x + 80, base - 86), (x + 34, base - 122)),
            ((x + 34, base - 122), (x - 10, base - 154), (x - 64, base - 144), (x - 86, base - 116)),
        ]
        calligraphic_stroke(pen, cubics, rx=27, ry=22, samples_per_seg=8)
    elif mark == 0x0328:  # Ogonek
        cubics = [
            ((x + 58, base + 64), (x + 18, base + 2), (x + 10, base - 64), (x + 58, base - 108)),
            ((x + 58, base - 108), (x + 94, base - 140), (x + 144, base - 130), (x + 166, base - 98)),
        ]
        calligraphic_stroke(pen, cubics, rx=27, ry=22, samples_per_seg=8)
    elif mark in (0x0331, 0x0332):  # Macron below / Low line
        h_rect(pen, x - 132, base - 72, x + 132, base - 20)
    elif mark in (0x0335, 0x0336):  # Short/Long stroke overlay
        h_rect(pen, x - 134, 258, x + 134, 308)
    elif mark in (0x0337, 0x0338):  # Short/Long solidus overlay
        segment(pen, (x - 132, 60), (x + 132, 580), 48)
    elif mark == 0x034F:  # Combining grapheme joiner (intentionally invisible)
        pass
    elif 0x0363 <= mark <= 0x036F and glyphs is not None:
        letter = chr(ord("a") + mark - 0x0363)
        return transformed(
            glyphs[letter],
            Transform(0.40, 0, 0, 0.40, x - 120, base + 10),
        )
    else:
        name = unicodedata.name(chr(mark), "")
        alias = {
            "GRAVE TONE MARK": 0x0300,
            "ACUTE TONE MARK": 0x0301,
            "GREEK PERISPOMENI": 0x0303,
            "GREEK KORONIS": 0x0313,
        }.get(name.replace("COMBINING ", ""))
        if alias is not None and alias != mark:
            return accent_shape(alias, center, above, level, uppercase, base_top, glyphs, base_override)
        below = "BELOW" in name
        y = base - 50 if below else base + 72
        if "DIALYTIKA TONOS" in name:
            ellipse(pen, x - 86, y, 34)
            ellipse(pen, x + 14, y, 34)
            _wedge_accent(pen, x + 58, y - 38, x + 130, y + 54, w_start=25, w_end=48)
        elif "DOUBLE VERTICAL LINE" in name:
            rectangle(pen, x - 60, y - 58, x - 20, y + 58)
            rectangle(pen, x + 20, y - 58, x + 60, y + 58)
        elif "VERTICAL LINE" in name:
            rectangle(pen, x - 22, y - 62, x + 22, y + 62)
        elif "DOUBLE OVERLINE" in name or "DOUBLE MACRON" in name:
            rectangle(pen, x - 130, y - 48, x + 130, y - 10)
            rectangle(pen, x - 130, y + 10, x + 130, y + 48)
        elif "DOUBLE LOW LINE" in name or "EQUALS SIGN" in name:
            rectangle(pen, x - 118, y - 46, x + 118, y - 10)
            rectangle(pen, x - 118, y + 10, x + 118, y + 46)
        elif "TILDE" in name or "ALMOST EQUAL" in name or "HOMOTHETIC" in name:
            cubics = [
                ((x - 124, y - 18), (x - 82, y + 56), (x - 38, y + 56), (x, y)),
                ((x, y), (x + 38, y - 56), (x + 82, y - 56), (x + 124, y + 18)),
            ]
            calligraphic_stroke(pen, cubics, rx=24, ry=24)
        elif "CARON" in name:
            polyline(pen, [(x - 104, y + 48), (x, y - 44), (x + 104, y + 48)], 45)
        elif "CIRCUMFLEX" in name:
            polyline(pen, [(x - 104, y - 44), (x, y + 48), (x + 104, y - 44)], 45)
        elif "BREVE" in name or "DOUBLE ARCH" in name:
            cubics = [
                ((x - 104, y + 46), (x - 68, y - 36), (x + 68, y - 36), (x + 104, y + 46)),
            ]
            calligraphic_stroke(pen, cubics, rx=22, ry=23)
        elif "X " in name or name.endswith(" X"):
            segment(pen, (x - 70, y - 70), (x + 70, y + 70), 40)
            segment(pen, (x - 70, y + 70), (x + 70, y - 70), 40)
        elif "ASTERISK" in name:
            for dx, dy in ((0, 74), (-68, 42), (68, 42)):
                segment(pen, (x - dx, y - dy), (x + dx, y + dy), 34)
        elif "PLUS SIGN" in name:
            rectangle(pen, x - 76, y - 21, x + 76, y + 21)
            rectangle(pen, x - 21, y - 76, x + 21, y + 76)
        elif "MINUS SIGN" in name:
            rectangle(pen, x - 94, y - 21, x + 94, y + 21)
        elif "DOT" in name:
            ellipse(pen, x + (74 if "RIGHT" in name else 0), y, 38)
        elif "RING" in name or "CANDRABINDU" in name or "FERMATA" in name:
            ring(pen, x, y, 68, 60, 34)
            if "CANDRABINDU" in name or "FERMATA" in name:
                ellipse(pen, x, y, 26)
        elif "SQUARE" in name:
            rectangle(pen, x - 66, y - 56, x + 66, y + 56, clockwise=True)
            rectangle(pen, x - 32, y - 22, x + 32, y + 22, clockwise=False)
        elif "ZIGZAG" in name:
            polyline(pen, [(x - 114, y - 42), (x - 40, y + 42),
                           (x + 40, y - 42), (x + 114, y + 42)], 38)
        elif "ARROW" in name:
            arrow(pen, x - 122, x + 122, y, width=38,
                  left="LEFT RIGHT" in name or "LEFTWARDS" in name,
                  right="UPWARDS" not in name)
        elif "COMMA" in name or "YPOGEGRAMMENI" in name:
            ellipse(pen, x + 10, y + 22, 32, 32)
            cubics = [((x + 22, y + 18), (x + 24, y - 30), (x, y - 60), (x - 34, y - 72))]
            calligraphic_stroke(pen, cubics, rx=20, ry=16, width_fn=lambda s: 1.0 - 0.5 * s)
        elif "TACK" in name or "ANGLE" in name or "SEAGULL" in name:
            polyline(pen, [(x - 84, y + 46), (x, y - 38), (x + 84, y + 46)], 40)
        else:
            polyline(pen, [(x - 92, y + 38), (x, y - 38), (x + 92, y + 38)], 40)
    return pen


def is_uppercase(character):
    return character.upper() == character and character.lower() != character


def _glyph_y_bounds(pen):
    bp = BoundsPen(None)
    pen.replay(bp)
    return (bp.bounds[1], bp.bounds[3]) if bp.bounds else (0, 500)


def _glyph_y_max(pen):
    return _glyph_y_bounds(pen)[1]


def compose_character(character, glyphs):
    decomposition = unicodedata.normalize("NFD", character)
    if len(decomposition) < 2:
        return None
    base = decomposition[0]
    marks = [ord(mark) for mark in decomposition[1:]]
    if base not in glyphs or not all(mark in COMBINING_MARKS for mark in marks):
        return None
    uppercase = is_uppercase(base)
    base_character = base
    if base == "i" and any(mark < 0x320 for mark in marks) and "\u0131" in glyphs:
        base_character = "\u0131"
    elif base == "j" and any(mark < 0x320 for mark in marks) and "\u0237" in glyphs:
        base_character = "\u0237"
    parts = [glyphs[base_character]]
    inherited = unicodedata.normalize("NFD", base)[1:]
    above_level = sum(ord(mark) < 0x320 for mark in inherited)
    below_level = sum(ord(mark) >= 0x320 for mark in inherited)
    total_above = above_level + sum(m < 0x320 and m != 0x31B for m in marks)

    base_top = None
    if not uppercase and base_character in TALL_LOWERCASE:
        base_top = min(736, _glyph_y_max(glyphs[base_character]))

    prev_above_top = None
    for mark in marks:
        if mark == 0x031B:  # Horn attaches to upper-right shoulder without shifting stacked top marks
            parts.append(accent_shape(mark, above=True, level=0, uppercase=uppercase, glyphs=glyphs))
            continue
        above = mark < 0x320
        level = above_level if above else below_level
        if above and level == 0 and uppercase and total_above >= 2:
            # Slightly tighter lower mark on stacked capitals (e.g. Vietnamese Ố/Ổ/Ắ, Ǻ)
            # so both marks stay generously separated below the 1100 ascender ceiling.
            mark_pen = accent_shape(
                mark,
                above=True,
                level=0,
                uppercase=True,
                glyphs=glyphs,
                base_override=746,
            )
        else:
            mark_pen = accent_shape(
                mark,
                above=above,
                level=level,
                uppercase=uppercase,
                base_top=base_top if above else None,
                glyphs=glyphs,
            )
        if above:
            y_min, y_max = _glyph_y_bounds(mark_pen)
            if level >= 1 and prev_above_top is not None:
                desired_gap = 20 if uppercase else 28
                dy = (prev_above_top + desired_gap) - y_min
                max_dy = (1088 - y_max)
                dy = min(dy, max_dy)
                if abs(dy) > 0.5:
                    mark_pen = transformed(mark_pen, Transform(1, 0, 0, 1, 0, dy))
                    y_max += dy
            prev_above_top = y_max
            above_level += 1
        else:
            below_level += 1
        parts.append(mark_pen)
    return merged(*parts)


def bar_overlay(base, y=320, diagonal=False):
    pen = recording()
    if diagonal:
        segment(pen, (140, y - 105), (460, y + 105), 46)
    else:
        h_rect(pen, 118, y - 23, 482, y + 23)
    return merged(base, pen)


def scaled_pair(left, right):
    return merged(
        transformed(left, Transform(0.58, 0, 0, 1, 22, 0)),
        transformed(right, Transform(0.58, 0, 0, 1, 232, 0)),
    )


def filtered_contours(source, predicate):
    result = recording()
    contour = recording()
    for operator, operands in source.value:
        getattr(contour, operator)(*operands)
        if operator not in ("closePath", "endPath"):
            continue
        bounds_pen = BoundsPen(None)
        contour.replay(bounds_pen)
        if bounds_pen.bounds is None or predicate(bounds_pen.bounds):
            contour.replay(result)
        contour = recording()
    return result


def without_low_dot(source):
    return filtered_contours(source, lambda bounds: bounds[1] > 140)


def hook_overlay(base, name):
    pen = recording()
    if any(word in name for word in ("RETROFLEX", "CURL", "TAIL", "LONG LEG")):
        cubics = [((414, 70), (456, -24), (452, -134), (376, -184))]
        calligraphic_stroke(pen, cubics, rx=24, ry=20)
    elif "HOOK" in name or "FISHHOOK" in name:
        y = 670 if "CAPITAL" in name else 490
        cubics = [((390, y), (462, y + 18), (506, y - 26), (484, y - 104))]
        calligraphic_stroke(pen, cubics, rx=24, ry=20)
    if "BELT" in name:
        rectangle(pen, 148, 48, 452, 92)
    if "MIDDLE TILDE" in name:
        cubics = [
            ((124, 286), (186, 354), (246, 354), (300, 300)),
            ((300, 300), (354, 246), (414, 246), (476, 314)),
        ]
        calligraphic_stroke(pen, cubics, rx=22, ry=22)
    return merged(base, pen)


def standalone_accent(glyphs, mark):
    return accent_shape(mark, uppercase=False, glyphs=glyphs)


def add_special_latin(glyphs):
    # Standalone Latin-1 spacing accents
    glyphs["\u00a8"] = standalone_accent(glyphs, 0x0308)
    glyphs["\u00af"] = standalone_accent(glyphs, 0x0304)
    glyphs["\u00b4"] = standalone_accent(glyphs, 0x0301)
    glyphs["\u00b8"] = standalone_accent(glyphs, 0x0327)

    # Digraphs & ligature letters (only when not already custom-drawn)
    for cp, left, right in [
        (0x0132, "I", "J"), (0x0133, "i", "j"), (0x0149, "'", "n"),
        (0x01f1, "D", "Z"), (0x01f2, "D", "z"), (0x01f3, "d", "z"),
        (0x01c4, "D", "Z"), (0x01c5, "D", "z"), (0x01c6, "d", "z"),
        (0x01c7, "L", "J"), (0x01c8, "L", "j"), (0x01c9, "l", "j"),
        (0x01ca, "N", "J"), (0x01cb, "N", "j"), (0x01cc, "n", "j"),
    ]:
        if chr(cp) not in glyphs:
            glyphs[chr(cp)] = scaled_pair(glyphs[left], glyphs[right])

    # Schwa & reversed e/E
    glyphs["\u0259"] = transformed(glyphs["e"], Transform(-1, 0, 0, -1, 600, 500))
    glyphs["\u018f"] = transformed(glyphs["\u0259"], Transform(1, 0, 0, 1.38, 0, 10))
    glyphs["\u01dd"] = glyphs["\u0259"]
    glyphs["\u0258"] = transformed(glyphs["e"], Transform(-1, 0, 0, 1, 600, 0))
    glyphs["\u018e"] = transformed(glyphs["E"], Transform(-1, 0, 0, 1, 600, 0))

    simple_bases = {
        0x0138: "k", 0x0166: "T", 0x0167: "t",
        0x0184: "6", 0x0185: "6", 0x0189: "D", 0x018D: "D",
        0x0194: "Y", 0x0196: "l", 0x01A7: "2", 0x01A8: "2",
        0x01B1: "U", 0x01B7: "3", 0x01B8: "3", 0x01B9: "3",
        0x01BA: "3", 0x01BB: "2", 0x01BC: "5", 0x01BD: "5",
        0x01BF: "p", 0x01C0: "|", 0x01C3: "!",
        0x01F6: "H", 0x01F7: "p", 0x021C: "3", 0x021D: "3",
        0x0241: "?", 0x0242: "?", 0x024A: "q",
        0x0251: "\u03b1", 0x025B: "\u03b5", 0x0261: "g",
        0x0263: "y", 0x0264: "y", 0x0267: "\u014b",
        0x0269: "i", 0x0277: "o", 0x0278: "\u03c6",
        0x0283: "f", 0x0285: "f", 0x0286: "f",
        0x028A: "u", 0x0292: "3", 0x0293: "3",
        0x0294: "?", 0x0295: "?", 0x0296: "?", 0x0297: "c",
        0x029A: "e", 0x1E9F: "\u03b4", 0x1EFC: "V",
        0x1EFD: "v", 0x1EFE: "Y", 0x1EFF: "y",
    }
    for codepoint, base in simple_bases.items():
        character = chr(codepoint)
        if character not in glyphs and base in glyphs:
            glyphs[character] = glyphs[base]

    for codepoint in (0x0166, 0x0167, 0x025F, 0x0284, 0x029D, 0x02A1, 0x02A2):
        character = chr(codepoint)
        base = {0x0166: "T", 0x0167: "t", 0x025F: "\u0237",
                0x0284: "\u0237", 0x029D: "j", 0x02A1: "\u0294",
                0x02A2: "\u0295"}[codepoint]
        if base in glyphs:
            glyphs[character] = bar_overlay(glyphs[base], 300)

    for codepoint, left, right in [
        (0x0195, "h", "v"), (0x01A2, "O", "I"), (0x01A3, "o", "i"),
        (0x01A6, "Y", "R"), (0x0222, "O", "U"), (0x0223, "o", "u"),
        (0x0238, "d", "b"), (0x0239, "q", "p"), (0x026E, "l", "3"),
        (0x0276, "O", "E"), (0x02A3, "d", "z"), (0x02A4, "d", "\u0292"),
        (0x02A5, "d", "z"), (0x02A6, "t", "s"), (0x02A7, "t", "\u0283"),
        (0x02A8, "t", "c"), (0x02A9, "f", "\u014b"),
        (0x02AA, "l", "s"), (0x02AB, "l", "z"),
        (0x02AC, "o", "o"), (0x02AD, "o", "o"),
        (0x1EFA, "L", "L"), (0x1EFB, "l", "l"),
    ]:
        if left in glyphs and right in glyphs:
            glyphs[chr(codepoint)] = scaled_pair(glyphs[left], glyphs[right])

    glyphs["\u013f"] = merged(glyphs["L"], (lambda p: ellipse(p, 475, 290, 42))(recording()))
    glyphs["\u0140"] = merged(glyphs["l"], (lambda p: ellipse(p, 475, 290, 42))(recording()))
    glyphs["\u019b"] = bar_overlay(
        (lambda p: polyline(p, [(140, 0), (300, 680), (460, 0)], 52))(recording()),
        290,
    )
    glyphs["\u01a9"] = glyphs["f"]
    glyphs["\u01aa"] = transformed(glyphs["\u01a9"], Transform(-1, 0, 0, 1, 600, 0))
    glyphs["\u01be"] = bar_overlay(
        transformed(without_low_dot(glyphs["?"]), Transform(-1, 0, 0, 1, 600, 0)),
        300,
    )
    pen = recording()
    for x in (212, 388):
        rectangle(pen, x - 26, 20, x + 26, 680)
    glyphs["\u01c1"] = pen
    glyphs["\u01c2"] = bar_overlay(glyphs["\u01c1"], 340)
    for codepoint in (0x0241, 0x0294):
        glyphs[chr(codepoint)] = without_low_dot(glyphs["?"])
    for codepoint in (0x0242, 0x0295):
        glyphs[chr(codepoint)] = transformed(
            without_low_dot(glyphs["?"]), Transform(-1, 0, 0, 1, 600, 0)
        )
    glyphs["\u0296"] = transformed(glyphs["\u0294"], Transform(-1, 0, 0, -1, 600, 700))
    glyphs["\u0252"] = transformed(glyphs["\u0251"], Transform(-1, 0, 0, -1, 600, 500))
    glyphs["\u0254"] = transformed(glyphs["c"], Transform(-1, 0, 0, 1, 600, 0))
    glyphs["\u025a"] = hook_overlay(glyphs["\u0259"], "HOOK")
    glyphs["\u025c"] = transformed(glyphs["\u025b"], Transform(-1, 0, 0, 1, 600, 0))
    glyphs["\u025d"] = hook_overlay(glyphs["\u025c"], "HOOK")
    glyphs["\u0275"] = bar_overlay(glyphs["o"], 250)
    glyphs["\u0281"] = transformed(glyphs["R"], Transform(-1, 0, 0, 0.72, 600, 0))
    pen = recording()
    ring(pen, 300, 260, 200, 220, 48)
    ellipse(pen, 300, 260, 42, 42)
    glyphs["\u0298"] = pen
    glyphs["\u1e9a"] = merged(
        glyphs["a"],
        (lambda p: polyline(p, [(466, 566), (528, 626), (466, 686)], 36))(recording()),
    )
    glyphs["\u1e9c"] = bar_overlay(glyphs["\u017f"], 300, diagonal=True)
    glyphs["\u1e9d"] = bar_overlay(glyphs["\u017f"], 300)

    for codepoint in (0x0180, 0x0197, 0x019A, 0x019F, 0x01E4, 0x01E5,
                      0x0220, 0x023A, 0x023B, 0x023C, 0x023D, 0x023E,
                      0x0243, 0x0244, 0x0246, 0x0247, 0x0248, 0x0249,
                      0x024A, 0x024B, 0x024C, 0x024D, 0x024E, 0x024F):
        character = chr(codepoint)
        name = unicodedata.name(character, "")
        match = re.search(r"LETTER (?:SMALL CAPITAL |OPEN )?([A-Z])(?: |$)", name)
        if match:
            base_name = match.group(1)
            if "SMALL LETTER" in name:
                base_name = base_name.lower()
            if base_name in glyphs:
                glyphs[character] = bar_overlay(
                    glyphs[base_name],
                    300,
                    "DIAGONAL" in name,
                )


def add_latin_extensions(glyphs):
    add_special_latin(glyphs)
    dotted_circle = recording()
    for x, y in ((300, 520), (434, 464), (490, 300), (434, 136),
                 (300, 80), (166, 136), (110, 300), (166, 464)):
        ellipse(dotted_circle, x, y, 26)
    glyphs["\u25cc"] = dotted_circle

    ranges = [(0x00C0, 0x024F), (0x1E00, 0x1EFF)]
    for _ in range(3):
        for start, end in ranges:
            for codepoint in range(start, end + 1):
                character = chr(codepoint)
                if character in glyphs:
                    continue
                composed = compose_character(character, glyphs)
                if composed is not None:
                    glyphs[character] = composed

    for codepoint in range(0x0180, 0x02B0):
        character = chr(codepoint)
        if character in glyphs:
            continue
        name = unicodedata.name(character, "")
        match = re.search(
            r"LETTER (?:SMALL CAPITAL )?(?:(?:TURNED|REVERSED|OPEN|CLOSED|DOTLESS|SQUAT|SCRIPT|BARRED|INVERTED) )*([A-Z])(?: |$)",
            name,
        )
        if not match:
            continue
        base_name = match.group(1)
        if "SMALL LETTER" in name:
            base_name = base_name.lower()
        if base_name not in glyphs:
            continue
        base = glyphs[base_name]
        if "DOTLESS" in name and base_name == "j":
            base = glyphs["\u0237"]
        if "TURNED" in name:
            base = transformed(base, Transform(-1, 0, 0, -1, 600, 500))
        elif "REVERSED" in name:
            base = transformed(base, Transform(-1, 0, 0, 1, 600, 0))
        if "SMALL CAPITAL" in name:
            base = transformed(base, Transform(0.84, 0, 0, 0.72, 48, 0))
        if "STROKE" in name or " BAR" in name or "BARRED" in name:
            base = bar_overlay(base, 300, "DIAGONAL" in name)
        if any(word in name for word in ("HOOK", "CURL", "TAIL", "LONG LEG", "BELT", "MIDDLE TILDE")):
            base = hook_overlay(base, name)
        glyphs[character] = base

    for _ in range(2):
        for start, end in ranges:
            for codepoint in range(start, end + 1):
                character = chr(codepoint)
                if character not in glyphs:
                    composed = compose_character(character, glyphs)
                    if composed is not None:
                        glyphs[character] = composed


def add_combining_marks(glyphs):
    for mark in COMBINING_MARKS:
        glyphs[chr(mark)] = accent_shape(mark, center=-300, glyphs=glyphs)


def ligature_glyph_name(sequence):
    return "lig." + ".".join(f"{ord(character):02x}" for character in sequence)


def add_ligatures(named_glyphs, char_glyphs):
    # Monospace word texture-healing contextual alternates (every glyph stays exact 600u advance!)
    named_glyphs["l.after_stem"] = transformed(named_glyphs["l"], Transform(1, 0, 0, 1, -24, 0))
    named_glyphs["l.before_i"] = transformed(named_glyphs["l"], Transform(1, 0, 0, 1, 24, 0))
    named_glyphs["l.after_wide"] = transformed(named_glyphs["l"], Transform(1, 0, 0, 1, 24, 0))
    named_glyphs["l.before_wide"] = transformed(named_glyphs["l"], Transform(1, 0, 0, 1, -24, 0))
    named_glyphs["i.after_wide"] = transformed(named_glyphs["i"], Transform(1, 0, 0, 1, 24, 0))
    named_glyphs["i.before_wide"] = transformed(named_glyphs["i"], Transform(1, 0, 0, 1, -24, 0))
    named_glyphs["i.after_narrow"] = transformed(named_glyphs["i"], Transform(1, 0, 0, 1, -22, 0))
    named_glyphs["i.before_narrow"] = transformed(named_glyphs["i"], Transform(1, 0, 0, 1, 22, 0))

    contextual = "\n".join([
        "    # Stem-pair spacing balance (still, tilde, little, illicit)",
        "    sub [i l l.after_stem] l' i by l.after_stem;",
        "    sub l' i by l.before_i;",
        "    sub i l' by l.after_stem;",
        "    sub [l l.after_stem] l' by l.after_stem;",
        "    # Wide-glyph breathing room (window, minimum, always, film)",
        "    sub [m w M W] i' by i.after_wide;",
        "    sub [m w M W] l' by l.after_wide;",
        "    sub i' [m w M W] by i.before_wide;",
        "    sub l' [m w M W] by l.before_wide;",
        "    # Narrow-pair word cohesion (history, write, filter, first)",
        "    sub [t r f] i' [a c d e g h k n o p q s u v x y z] by i.after_narrow;",
        "    sub [a b c d e g h k n o p q s u v x y z] i' [t r f] by i.before_narrow;",
    ])

    # 1. Build all 54 coding ligatures
    coding_rules = []
    for sequence in sorted(LIGATURES, key=lambda value: (-len(value), value)):
        if not all(glyph_name(ord(character)) in named_glyphs for character in sequence):
            continue
        name = ligature_glyph_name(sequence)
        named_glyphs[name] = ligature_glyph(sequence, base_glyphs=char_glyphs)
        coding_rules.append(f"    sub {' '.join(glyph_name(ord(c)) for c in sequence)} by {name};")

    # 2. Build all standard typographic, discretionary, and historical ligatures
    for sequence in ALL_TYPO_LIGATURES:
        if not all(glyph_name(ord(character)) in named_glyphs for character in sequence):
            continue
        name = ligature_glyph_name(sequence)
        named_glyphs[name] = typo_ligature_glyph(sequence, base_glyphs=char_glyphs)

    def rules_for(sequences):
        lines = []
        for seq in sorted(sequences, key=lambda v: (-len(v), v)):
            if all(glyph_name(ord(c)) in named_glyphs for c in seq):
                lines.append(
                    f"    sub {' '.join(glyph_name(ord(c)) for c in seq)} by {ligature_glyph_name(seq)};"
                )
        return "\n".join(lines)

    coding_body = "\n".join(coding_rules)
    typo_liga_body = rules_for(TYPO_LIGA_SEQUENCES)
    dlig_body = rules_for(DISCRETIONARY_LIGATURES)
    hlig_body = rules_for(HISTORICAL_LIGATURES)
    liga_body = "\n".join(part for part in (coding_body, typo_liga_body) if part)

    # Coding ligatures live in both `liga` and `calt` (active by default in editors/terminals).
    # Typographic & historical letter ligatures are opt-in (`dlig` / `hlig`) so words and
    # identifiers like `stig`, `still`, `const`, and `first` stay crisp and unaltered.
    return (
        f"feature dlig {{\n{dlig_body}\n}} dlig;\n"
        f"feature hlig {{\n{hlig_body}\n}} hlig;\n"
        f"feature liga {{\n{liga_body}\n}} liga;\n"
        f"feature calt {{\n{contextual}\n{coding_body}\n}} calt;\n"
    )


def add_canonical_composition(glyphs):
    substitutions = []
    for codepoint in range(0x00C0, 0x1F00):
        character = chr(codepoint)
        name = glyph_name(codepoint)
        if name not in glyphs:
            continue
        decomposition = unicodedata.normalize("NFD", character)
        if len(decomposition) < 2:
            continue
        components = [glyph_name(ord(item)) for item in decomposition]
        if all(component in glyphs for component in components):
            substitutions.append((len(components), components, name))
    substitutions.sort(key=lambda item: (-item[0], item[2]))
    body = "\n".join(
        f"    sub {' '.join(components)} by {name};"
        for _, components, name in substitutions
    )
    return f"feature ccmp {{\n{body}\n}} ccmp;\n"


def make_tt_glyph(pen):
    tt_pen = TTGlyphPen(None)
    cu2qu = Cu2QuPen(tt_pen, max_err=0.5)
    pen.replay(cu2qu)
    return tt_pen.glyph()


def build_style(style=REGULAR_STYLE):
    """Build a single Moon family style (Regular, Bold, Italic, or BoldItalic)."""
    set_style(style)
    try:
        glyphs = {}
        glyphs.update(build_all_latin())
        glyphs.update(build_ascii_punctuation(glyphs))
        glyphs.update(build_latin1_punctuation(glyphs))
        glyphs.update(build_all_cp437(glyphs))
        glyphs.update(build_unicode_presentation_ligatures(glyphs))
        add_latin_extensions(glyphs)
        add_combining_marks(glyphs)

        # Signature crescent-moon .notdef glyph
        notdef = recording()
        ring(notdef, 300, 340, 200, 250, 56)
        ellipse(notdef, 368, 392, 138, 192, clockwise=False, _raw=True)
        glyphs[".notdef"] = notdef

        cmap = {}
        for character in glyphs:
            if len(character) == 1:
                cmap[ord(character)] = glyph_name(ord(character))
        named_glyphs = {glyph_name(ord(character)): pen for character, pen in glyphs.items() if len(character) == 1}
        named_glyphs[".notdef"] = notdef
        feature_text = add_canonical_composition(named_glyphs) + add_ligatures(named_glyphs, glyphs)

        # Apply unified optical italic shear to all non-box-drawing glyphs
        if style.slant_slope:
            upright_names = {".notdef"} | {
                cmap[cp] for cp in UPRIGHT_CODEPOINTS if cp in cmap
            }
            for name, pen in list(named_glyphs.items()):
                if name not in upright_names:
                    named_glyphs[name] = italic_shear(pen, slope=style.slant_slope)

        glyph_order = [".notdef"] + sorted(
            (name for name in named_glyphs if name != ".notdef"),
            key=lambda name: (not name.startswith("uni"), name),
        )
        tt_glyphs = {name: make_tt_glyph(named_glyphs[name]) for name in glyph_order}

        fb = FontBuilder(UPM, isTTF=True)
        fb.setupGlyphOrder(glyph_order)
        fb.setupCharacterMap({cp: name for cp, name in cmap.items() if name is not None})
        fb.setupGlyf(tt_glyphs)
        glyf = fb.font["glyf"]
        metrics = {}
        for name in glyph_order:
            codepoints = [cp for cp, glyph in cmap.items() if glyph == name]
            advance = (0 if any(0x300 <= cp <= 0x36F for cp in codepoints) else
                       ((len(name.split(".")) - 1) * ADVANCE
                        if name.startswith("lig.") else ADVANCE))
            glyph = glyf[name]
            glyph.recalcBounds(glyf)
            lsb = glyph.xMin if glyph.numberOfContours > 0 else 0
            metrics[name] = (advance, lsb)
        fb.setupHorizontalMetrics(metrics)
        fb.setupHorizontalHeader(ascent=ASCENT, descent=DESCENT, lineGap=0)
        fb.font["hhea"].caretSlopeRise = style.caret_rise
        fb.font["hhea"].caretSlopeRun = style.caret_run
        fb.setupNameTable({
            "familyName": "Moon",
            "styleName": style.style_name,
            "uniqueFontIdentifier": f"{style.full_name} {VERSION}",
            "fullName": style.full_name,
            "psName": style.ps_name,
            "version": f"Version {VERSION}",
            "manufacturer": "Spifflemonk",
            "designer": "Moon contributors",
            "description": "A refined serif coding font inspired by Sun 12x22, with international Latin coverage and coding ligatures.",
            "licenseDescription": "GNU General Public License version 2.0; see the accompanying COPYING file.",
            "licenseInfoURL": "https://www.gnu.org/licenses/old-licenses/gpl-2.0.html",
        })
        fb.setupOS2(
            sTypoAscender=ASCENT,
            sTypoDescender=DESCENT,
            sTypoLineGap=0,
            usWinAscent=ASCENT,
            usWinDescent=-DESCENT,
            sxHeight=X_HEIGHT,
            sCapHeight=CAP_HEIGHT,
            achVendID="MOON",
            fsSelection=style.fs_selection,
            usWeightClass=style.weight_class,
            usWidthClass=5,
            fsType=0,
        )
        fb.font["OS/2"].xAvgCharWidth = ADVANCE
        fb.font["OS/2"].panose.bFamilyType = 2
        fb.font["OS/2"].panose.bSerifStyle = 2
        fb.font["OS/2"].panose.bWeight = style.panose_weight
        fb.font["OS/2"].panose.bProportion = 9
        fb.font["OS/2"].panose.bLetterform = style.panose_letterform
        fb.setupPost(isFixedPitch=1)
        fb.font["post"].italicAngle = style.italic_angle
        fb.font["post"].underlinePosition = -140
        fb.font["post"].underlineThickness = 66 if style.bold else 52
        fb.setupMaxp()
        addOpenTypeFeaturesFromString(fb.font, feature_text)
        fb.font["head"].flags |= 0x0002
        fb.font["head"].macStyle = style.mac_style
        fb.font["head"].fontRevision = FONT_REVISION
        fb.font["head"].created = 3786825600
        fb.font["head"].modified = 3786825600
        DIST_DIR.mkdir(parents=True, exist_ok=True)
        out_path = DIST_DIR / style.filename
        fb.save(out_path)
        return fb.font, out_path, feature_text, glyph_order
    finally:
        set_style(REGULAR_STYLE)


def build_font(styles=ALL_STYLES):
    # Validate Sun 12x22 reference data integrity
    read_bitmap_rows()

    built = {}
    regular_data = None
    for style in styles:
        ttfont, out_path, feature_text, glyph_order = build_style(style)
        digest = hashlib.sha256(out_path.read_bytes()).hexdigest()
        built[style.slug] = {
            "file": style.filename,
            "style": style.style_name,
            "weight": style.weight_class,
            "italic": style.italic,
            "glyphs": len(glyph_order),
            "sha256": digest,
        }
        if style == REGULAR_STYLE:
            regular_data = (ttfont, out_path, feature_text, glyph_order, digest)

    if regular_data is None:
        return

    ttfont, out_path, feature_text, glyph_order, digest = regular_data
    supported = set(ttfont.getBestCmap())
    blocks = {}
    for name, start, end in [
        ("ASCII", 0x20, 0x7E),
        ("Latin-1 Supplement (printable)", 0xA0, 0xFF),
        ("Latin Extended-A", 0x100, 0x17F),
        ("Latin Extended-B", 0x180, 0x24F),
        ("IPA Extensions", 0x250, 0x2AF),
        ("Combining Diacritical Marks", 0x300, 0x36F),
        ("Latin Extended Additional", 0x1E00, 0x1EFF),
        ("Box Drawing", 0x2500, 0x257F),
        ("Block Elements", 0x2580, 0x259F),
        ("Braille Patterns", 0x2800, 0x28FF),
    ]:
        present = [cp for cp in range(start, end + 1) if cp in supported]
        blocks[name] = {
            "supported": len(present),
            "total": end - start + 1,
            "missing": [f"U+{cp:04X}" for cp in range(start, end + 1) if cp not in supported],
        }
    report = {
        "font": "Moon",
        "version": VERSION,
        "glyphs": len(glyph_order),
        "unicode_mappings": len(supported),
        "ligatures": len([name for name in glyph_order if name.startswith("lig.")]),
        "coding_ligatures": len(LIGATURES),
        "typographic_ligatures": len(ALL_TYPO_LIGATURES),
        "styles": built,
        "blocks": blocks,
        "sha256": digest,
    }
    (DIST_DIR / "coverage.json").write_text(json.dumps(report, indent=2) + "\n")
    (DIST_DIR / "features.fea").write_text(feature_text)
    print(json.dumps(report, indent=2))


def main():
    parser = argparse.ArgumentParser(description="Build the Moon font family")
    parser.add_argument(
        "--style",
        choices=[s.slug for s in ALL_STYLES],
        help="Build only a single style instead of the full 4-style family",
    )
    args = parser.parse_args()
    styles = tuple(s for s in ALL_STYLES if s.slug == args.style) if args.style else ALL_STYLES
    build_font(styles)


if __name__ == "__main__":
    main()
