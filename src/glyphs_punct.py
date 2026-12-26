from math import cos, pi, sin

from fontTools.misc.transform import Transform

from drawing import (
    ASC,
    AXIS,
    BAR_L,
    BAR_U,
    CAP,
    DESC,
    OVER,
    PathBuilder,
    SERIF_H,
    STEM_L,
    STEM_U,
    XH,
    calligraphic_stroke,
    chevron,
    current_style,
    diagonal_bar,
    ellipse,
    h_rect,
    horiz_serif,
    merged,
    modulated_ring,
    polygon,
    polyline,
    recording,
    rectangle,
    ring,
    segment,
    serif_bar,
    serif_stem,
    superellipse,
    transformed,
    v_rect,
    vertical_terminal,
)


def _comma_shape(pen, cx, cy, r=54, tail_dx=-94, tail_dy=-196):
    """Draw a refined classical serif dot + tapering curved comma tail."""
    ellipse(pen, cx, cy, r, r)
    cubics = [
        ((cx + r * 0.45, cy - r * 0.12), (cx + r * 0.65, cy - 86), (cx - 10, cy + tail_dy * 0.78), (cx + tail_dx, cy + tail_dy)),
    ]
    calligraphic_stroke(pen, cubics, rx=26, ry=18, width_fn=lambda s: 1.0 - 0.56 * s)


def build_ascii_punctuation(latin_glyphs):
    style = current_style()
    g = {}

    # Space (empty)
    g[" "] = recording()

    # !
    p = recording()
    top_hw = 54 if style.bold else 42
    bot_hw = 34 if style.bold else 26
    pb = PathBuilder(p)
    pb.move(300 - top_hw, 720)
    pb.line(300 + top_hw, 720)
    pb.line(300 + bot_hw, 200)
    pb.line(300 - bot_hw, 200)
    pb.close(clockwise=True)
    ellipse(p, 300, 58, 56, 56)
    g["!"] = p

    # "
    p = recording()
    qt_top = 44 if style.bold else 34
    qt_bot = 29 if style.bold else 22
    for cx in (202, 398):
        pb = PathBuilder(p)
        pb.move(cx - qt_top, 720)
        pb.line(cx + qt_top, 720)
        pb.line(cx + qt_bot, 474)
        pb.line(cx - qt_bot, 474)
        pb.close(clockwise=True)
    g['"'] = p

    # #
    p = recording()
    diagonal_bar(p, 246, 686, 174, 14, 56)
    diagonal_bar(p, 426, 686, 354, 14, 56)
    h_rect(p, 78, 434, 536, 488)
    h_rect(p, 64, 212, 522, 266)
    g["#"] = p

    # $
    p = recording()
    # Clean S scaled gently between y=46..654 + full vertical stem
    s_scaled = transformed(latin_glyphs["S"], Transform(0.94, 0, 0, 0.84, 18, 56))
    s_scaled.replay(p)
    v_rect(p, 276, -54, 324, 754)
    g["$"] = p

    # %
    p = recording()
    modulated_ring(p, 68, 420, 264, 704, w_vert=48, w_horiz=36, k_out=0.58, k_in=0.55)
    modulated_ring(p, 336, -4, 532, 280, w_vert=48, w_horiz=36, k_out=0.58, k_in=0.55)
    diagonal_bar(p, 444, 704, 156, -4, 48)
    g["%"] = p

    # & (classical Sun 12x22 serif ampersand!)
    p = recording()
    cubics = [
        ((536, 32), (492, 16), (456, 44), (398, 128)),
        ((398, 128), (322, 240), (190, 410), (190, 548)),
        ((190, 548), (190, 648), (242, 692), (312, 692)),
        ((312, 692), (382, 692), (424, 640), (424, 566)),
        ((424, 566), (424, 466), (324, 404), (218, 330)),
        ((218, 330), (132, 268), (104, 206), (104, 134)),
        ((104, 134), (104, 44), (168, 10), (254, 10)),
        ((254, 10), (344, 10), (420, 74), (476, 266)),
    ]
    calligraphic_stroke(p, cubics, rx=39, ry=24, samples_per_seg=10)
    horiz_serif(p, 474, 286, 48, 54, h=38, up=False)
    g["&"] = p

    # ' (Sun 12x22 classic curved apostrophe)
    p = recording()
    _comma_shape(p, 308, 666, r=52, tail_dx=-84, tail_dy=-190)
    g["'"] = p

    # (
    p = recording()
    cubics = [
        ((396, 738), (250, 616), (206, 468), (206, AXIS)),
        ((206, AXIS), (206, 132), (250, -16), (396, -138)),
    ]
    calligraphic_stroke(
        p, cubics, rx=38, ry=24,
        width_fn=lambda s: 0.72 + 0.34 * sin(pi * s),
        samples_per_seg=10,
    )
    g["("] = p

    # )
    g[")"] = transformed(g["("], Transform(-1, 0, 0, 1, 600, 0))

    # * (crisp 6-pointed flared Sun 12x22 serif asterisk!)
    p = recording()
    cx, cy = 300.0, 340.0
    arm_len = 216.0
    for idx in range(6):
        ang = pi / 2.0 + idx * (pi / 3.0)
        dx, dy = cos(ang), sin(ang)
        nx, ny = -dy, dx
        w_in = 19.0 if style.bold else 14.0
        w_out = 45.0 if style.bold else 36.0
        polygon(
            p,
            [
                (cx + nx * w_in, cy + ny * w_in),
                (cx + dx * arm_len + nx * w_out, cy + dy * arm_len + ny * w_out),
                (cx + dx * (arm_len + 12), cy + dy * (arm_len + 12)),
                (cx + dx * arm_len - nx * w_out, cy + dy * arm_len - ny * w_out),
                (cx - nx * w_in, cy - ny * w_in),
            ],
            clockwise=True,
        )
    ellipse(p, cx, cy, 34, 34)
    g["*"] = p

    # +
    p = recording()
    h_rect(p, 82, AXIS - 28, 518, AXIS + 28, scale=style.line_scale)
    v_rect(p, 272, AXIS - 218, 328, AXIS + 218)
    g["+"] = p

    # ,
    p = recording()
    _comma_shape(p, 306, 62, r=54, tail_dx=-90, tail_dy=-196)
    g[","] = p

    # -
    p = recording()
    h_rect(p, 92, AXIS - 28, 508, AXIS + 28, scale=style.line_scale)
    g["-"] = p

    # .
    p = recording()
    ellipse(p, 300, 58, 58, 58)
    g["."] = p

    # /
    p = recording()
    diagonal_bar(p, 466, 730, 134, -130, 58)
    g["/"] = p

    # :
    p = recording()
    ellipse(p, 300, 58, 56, 56)
    ellipse(p, 300, 426, 56, 56)
    g[":"] = p

    # ;
    p = recording()
    ellipse(p, 300, 426, 56, 56)
    _comma_shape(p, 304, 62, r=54, tail_dx=-90, tail_dy=-196)
    g[";"] = p

    # <
    p = recording()
    polyline(p, [(492, AXIS + 206), (108, AXIS), (492, AXIS - 206)], 54)
    g["<"] = p

    # =
    p = recording()
    h_rect(p, 82, AXIS + 66, 518, AXIS + 120, scale=style.line_scale)
    h_rect(p, 82, AXIS - 120, 518, AXIS - 66, scale=style.line_scale)
    g["="] = p

    # >
    g[">"] = transformed(g["<"], Transform(-1, 0, 0, 1, 600, 0))

    # ?
    p = recording()
    cubics = [
        ((152, 574), (174, 666), (232, 692), (304, 692)),
        ((304, 692), (404, 692), (464, 632), (464, 542)),
        ((464, 542), (464, 444), (376, 386), (324, 336)),
        ((324, 336), (300, 312), (298, 276), (300, 206)),
    ]
    calligraphic_stroke(p, cubics, rx=41, ry=25, width_fn=lambda s: 1.0 - 0.16 * s, samples_per_seg=10)
    ellipse(p, 156, 568, 42, 42)
    ellipse(p, 300, 58, 56, 56)
    g["?"] = p

    # @ (crisp, airy, unmistakable Sun 12x22 @!)
    p = recording()
    cubics_outer = [
        ((444, -32), (384, -68), (320, -76), (258, -64)),
        ((258, -64), (126, -40), (68, 86), (68, 272)),
        ((68, 272), (68, 486), (164, 646), (316, 646)),
        ((316, 646), (458, 646), (536, 532), (536, 368)),
        ((536, 368), (536, 204), (490, 108), (426, 108)),
        ((426, 108), (386, 108), (374, 144), (382, 212)),
    ]
    calligraphic_stroke(p, cubics_outer, rx=30, ry=22, samples_per_seg=10)
    modulated_ring(p, 168, 110, 396, 464, w_vert=52, w_horiz=34, k_out=0.58, k_in=0.55)
    diagonal_bar(p, 404, 460, 372, 128, 52)
    g["@"] = p

    # [
    p = recording()
    v_rect(p, 202, -140, 266, 740, anchor="left")
    h_rect(p, 202, 686, 424, 740, anchor="top")
    h_rect(p, 202, -140, 424, -86, anchor="bottom")
    g["["] = p

    # \
    g["\\"] = transformed(g["/"], Transform(-1, 0, 0, 1, 600, 0))

    # ]
    g["]"] = transformed(g["["], Transform(-1, 0, 0, 1, 600, 0))

    # ^
    p = recording()
    polyline(p, [(124, 444), (300, 712), (476, 444)], 52)
    g["^"] = p

    # _ (full cell width so consecutive underscores form a crisp rule!)
    p = recording()
    h_rect(p, 0, -172, 600, -118, scale=style.line_scale)
    g["_"] = p

    # ` (classic Sun 12x22 opening grave quote mirroring ')
    p = recording()
    _comma_shape(p, 294, 536, r=52, tail_dx=84, tail_dy=182)
    g["`"] = p

    # { (graceful calligraphic curly brace!)
    p = recording()
    cubics = [
        ((428, 728), (310, 726), (274, 676), (274, 570)),
        ((274, 570), (274, 468), (274, 404), (254, 360)),
        ((254, 360), (236, 322), (196, 304), (144, AXIS)),
    ]
    calligraphic_stroke(p, cubics, rx=34, ry=22, samples_per_seg=10)
    cubics_bot = [
        ((144, AXIS), (196, 296), (236, 278), (254, 240)),
        ((254, 240), (274, 196), (274, 132), (274, 30)),
        ((274, 30), (274, -76), (310, -126), (428, -128)),
    ]
    calligraphic_stroke(p, cubics_bot, rx=34, ry=22, samples_per_seg=10)
    g["{"] = p

    # |
    p = recording()
    v_rect(p, 271, -170, 329, 760)
    g["|"] = p

    # }
    g["}"] = transformed(g["{"], Transform(-1, 0, 0, 1, 600, 0))

    # ~ (lush, smooth calligraphic Sun 12x22 wave!)
    p = recording()
    cubics = [
        ((80, AXIS - 26), (130, AXIS + 82), (206, AXIS + 84), (300, AXIS)),
        ((300, AXIS), (394, AXIS - 84), (470, AXIS - 82), (520, AXIS + 26)),
    ]
    calligraphic_stroke(p, cubics, rx=32, ry=30, angle=-0.35, width_fn=lambda s: 0.72 + 0.36 * sin(pi * s), samples_per_seg=10)
    g["~"] = p

    return g


def build_latin1_punctuation(glyphs):
    """Hand-crafted Latin-1 Supplement punctuation, currency, and math symbols."""
    g = {}

    # U+00A0 NO-BREAK SPACE
    g["\u00a0"] = recording()

    # U+00A1 ¡ INVERTED EXCLAMATION MARK
    g["\u00a1"] = transformed(glyphs["!"], Transform(1, 0, 0, -1, 0, 560))

    # U+00A2 ¢ CENT SIGN
    p = recording()
    glyphs["c"].replay(p)
    v_rect(p, 278, -96, 322, 600)
    g["\u00a2"] = p

    # U+00A3 £ POUND SIGN
    p = recording()
    cubics = [
        ((470, 586), (448, 666), (396, 692), (324, 692)),
        ((324, 692), (222, 692), (176, 616), (176, 488)),
        ((176, 488), (176, 324), (176, 174), (110, 34)),
    ]
    calligraphic_stroke(p, cubics, rx=40, ry=24, samples_per_seg=10)
    ellipse(p, 464, 582, 40, 40)
    h_rect(p, 96, 336, 424, 384)
    serif_bar(p, 92, 514, 28, thick=52, right_up=86, tip_w=36)
    g["\u00a3"] = p

    # U+00A4 ¤ CURRENCY SIGN
    p = recording()
    modulated_ring(p, 134, 144, 466, 476, w_vert=50, w_horiz=50, k_out=0.56, k_in=0.55)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        segment(p, (300 + sx * 124, 310 + sy * 124), (300 + sx * 218, 310 + sy * 218), 46)
    g["\u00a4"] = p

    # U+00A5 ¥ YEN SIGN
    p = recording()
    glyphs["Y"].replay(p)
    h_rect(p, 114, 296, 486, 342)
    h_rect(p, 114, 178, 486, 224)
    g["\u00a5"] = p

    # U+00A6 ¦ BROKEN BAR
    p = recording()
    v_rect(p, 271, 356, 329, 750)
    v_rect(p, 271, -160, 329, 244)
    g["\u00a6"] = p

    # U+00A7 § SECTION SIGN (classic double-S serif section sign!)
    p = recording()
    cubics_top = [
        ((456, 616), (434, 680), (376, 704), (304, 704)),
        ((304, 704), (206, 704), (154, 646), (154, 566)),
        ((154, 566), (154, 488), (222, 446), (344, 398)),
        ((344, 398), (446, 358), (484, 304), (484, 232)),
        ((484, 232), (484, 150), (416, 100), (324, 96)),
    ]
    calligraphic_stroke(p, cubics_top, rx=34, ry=22, samples_per_seg=10)
    cubics_bot = [
        ((276, 504), (184, 500), (116, 450), (116, 368)),
        ((116, 368), (116, 296), (154, 242), (256, 202)),
        ((256, 202), (378, 154), (446, 112), (446, 34)),
        ((446, 34), (446, -46), (394, -104), (296, -104)),
        ((296, -104), (224, -104), (166, -80), (144, -16)),
    ]
    calligraphic_stroke(p, cubics_bot, rx=34, ry=22, samples_per_seg=10)
    ellipse(p, 452, 610, 34, 34)
    ellipse(p, 148, -10, 34, 34)
    g["\u00a7"] = p

    # U+00A9 © COPYRIGHT SIGN
    p = recording()
    modulated_ring(p, 56, 46, 544, 644, w_vert=44, w_horiz=40, k_out=0.58, k_in=0.56)
    transformed(glyphs["C"], Transform(0.56, 0, 0, 0.56, 134, 148)).replay(p)
    g["\u00a9"] = p

    # U+00AA ª FEMININE ORDINAL INDICATOR
    p = recording()
    transformed(glyphs["a"], Transform(0.62, 0, 0, 0.62, 114, 378)).replay(p)
    rectangle(p, 148, 296, 452, 336)
    g["\u00aa"] = p

    # U+00AB « LEFT-POINTING DOUBLE ANGLE QUOTATION MARK
    p = recording()
    polyline(p, [(296, 424), (112, 266), (296, 108)], 46)
    polyline(p, [(484, 424), (300, 266), (484, 108)], 46)
    g["\u00ab"] = p

    # U+00AC ¬ NOT SIGN
    p = recording()
    h_rect(p, 84, 346, 516, 400, anchor="top")
    v_rect(p, 462, 176, 516, 400, anchor="right")
    g["\u00ac"] = p

    # U+00AD SOFT HYPHEN
    g["\u00ad"] = glyphs["-"]

    # U+00AE ® REGISTERED SIGN
    p = recording()
    modulated_ring(p, 56, 46, 544, 644, w_vert=44, w_horiz=40, k_out=0.58, k_in=0.56)
    transformed(glyphs["R"], Transform(0.54, 0, 0, 0.54, 138, 156)).replay(p)
    g["\u00ae"] = p

    # U+00B0 ° DEGREE SIGN
    p = recording()
    modulated_ring(p, 168, 460, 432, 720, w_vert=46, w_horiz=44, k_out=0.56, k_in=0.55)
    g["\u00b0"] = p

    # U+00B1 ± PLUS-MINUS SIGN
    p = recording()
    h_rect(p, 88, 368, 512, 422)
    v_rect(p, 273, 182, 327, 608)
    h_rect(p, 88, 62, 512, 116)
    g["\u00b1"] = p

    # U+00B2 ², U+00B3 ³, U+00B9 ¹
    g["\u00b2"] = transformed(glyphs["2"], Transform(0.56, 0, 0, 0.56, 132, 336))
    g["\u00b3"] = transformed(glyphs["3"], Transform(0.56, 0, 0, 0.56, 132, 336))
    g["\u00b9"] = transformed(glyphs["1"], Transform(0.56, 0, 0, 0.56, 132, 336))

    # U+00B5 µ MICRO SIGN
    p = recording()
    serif_stem(p, 148, -220, XH, width=76, top_l=64, bot_l=68, bot_r=68)
    serif_stem(p, 452, 0, XH, width=76, top_l=60, bot_r=66)
    cubics = [
        ((148, 175), (148, 56), (206, 12), (288, 12)),
        ((288, 12), (362, 12), (416, 60), (434, 138)),
    ]
    calligraphic_stroke(p, cubics, rx=38, ry=23)
    g["\u00b5"] = p

    # U+00B6 ¶ PILCROW SIGN
    p = recording()
    serif_stem(p, 320, -100, CAP, width=64, bot_l=48, bot_r=48)
    serif_stem(p, 446, -100, CAP, width=64, top_r=56, bot_l=48, bot_r=56)
    rectangle(p, 240, 650, 502, CAP)
    # Filled left D-bowl of pilcrow
    pb = PathBuilder(p)
    pb.move(320, CAP)
    pb.line(266, CAP)
    pb.curve((136, CAP), (86, 620), (86, 514))
    pb.curve((86, 408), (136, 328), (266, 328))
    pb.line(320, 328)
    pb.close(clockwise=True)
    g["\u00b6"] = p

    # U+00B7 · MIDDLE DOT
    p = recording()
    ellipse(p, 300, AXIS, 60, 60)
    g["\u00b7"] = p

    # U+00BA º MASCULINE ORDINAL INDICATOR
    p = recording()
    transformed(glyphs["o"], Transform(0.62, 0, 0, 0.62, 114, 378)).replay(p)
    rectangle(p, 148, 296, 452, 336)
    g["\u00ba"] = p

    # U+00BB » RIGHT-POINTING DOUBLE ANGLE QUOTATION MARK
    g["\u00bb"] = transformed(g["\u00ab"], Transform(-1, 0, 0, 1, 600, 0))

    # Fractions ¼ ½ ¾
    for cp, num, den in [(0x00BC, "1", "4"), (0x00BD, "1", "2"), (0x00BE, "3", "4")]:
        p = recording()
        transformed(glyphs[num], Transform(0.52, 0, 0, 0.52, 12, 344)).replay(p)
        transformed(glyphs[den], Transform(0.52, 0, 0, 0.52, 286, -4)).replay(p)
        diagonal_bar(p, 456, 686, 164, 14, 44)
        g[chr(cp)] = p

    # U+00BF ¿ INVERTED QUESTION MARK
    g["\u00bf"] = transformed(glyphs["?"], Transform(-1, 0, 0, -1, 600, 560))

    # U+00D7 × MULTIPLICATION SIGN
    p = recording()
    segment(p, (124, AXIS - 176), (476, AXIS + 176), 54)
    segment(p, (124, AXIS + 176), (476, AXIS - 176), 54)
    g["\u00d7"] = p

    # U+00F7 ÷ DIVISION SIGN
    p = recording()
    h_rect(p, 88, AXIS - 27, 512, AXIS + 27)
    ellipse(p, 300, AXIS + 168, 56, 56)
    ellipse(p, 300, AXIS - 168, 56, 56)
    g["\u00f7"] = p

    return g
