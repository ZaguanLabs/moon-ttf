from fontTools.misc.transform import Transform

from drawing import (
    ASC,
    BAR_L,
    DESC,
    OVER,
    PathBuilder,
    SERIF_H,
    STEM_L,
    XH,
    calligraphic_stroke,
    current_style,
    diagonal_bar,
    ellipse,
    h_rect,
    modulated_ring,
    recording,
    segment,
    serif_stem,
    transformed,
)
from glyphs_latin import _s_curve, _side_bowl


def _stem_match_rx(width):
    """Return calligraphic_stroke rx that matches serif_stem half-width in both Regular & Bold."""
    style = current_style()
    if style.bold:
        ws = 1.24 if width <= 72 else style.stem_scale
        eff_half = (width * ws) / 2.0
        base_half = width / 2.0
        rxs = 1.24 if base_half <= 32 else style.stroke_rx_scale
        return eff_half / rxs
    return width / 2.0


def _cursive_exit_tail(pen, cx, width=STEM_L, reach=102, y_join=136):
    """Fluid upturned italic exit hook flowing seamlessly from a vertical stem at `cx`."""
    rx = _stem_match_rx(width)
    cubics = [
        ((cx, y_join), (cx, 46), (cx + reach * 0.34, 12), (cx + reach * 0.62, 14)),
        ((cx + reach * 0.62, 14), (cx + reach * 0.80, 16), (cx + reach * 0.92, 38), (cx + reach, 74)),
    ]
    calligraphic_stroke(pen, cubics, rx=rx, ry=22, width_fn=lambda s: 1.0 - 0.34 * s, samples_per_seg=8)


def _italic_stem(pen, cx, y0, y1, width=STEM_L, top_l=88, bot_hook=True, bot_reach=102, top_slope=34):
    """Cursive italic vertical stem with angled calligraphic top-left flag and optional upturned tail."""
    if bot_hook:
        serif_stem(pen, cx, y0 + 114, y1, width=width, top_l=top_l, top_flag_slope=top_slope)
        _cursive_exit_tail(pen, cx, width=width, reach=bot_reach, y_join=y0 + 136)
    else:
        serif_stem(pen, cx, y0, y1, width=width, top_l=top_l, top_flag_slope=top_slope)


def _italic_arch_branch(
    pen,
    x_left,
    x_right,
    y_top=XH + OVER,
    w_stem=STEM_L,
    w_arch=42,
    y_join=312,
    bot_hook=True,
    bot_reach=96,
):
    """Seamless cursive italic arch branching from left stem and sweeping into an upturned exit tail."""
    style = current_style()
    w_eff = w_stem * ((1.24 if w_stem <= 72 else style.stem_scale) if style.bold else 1.0)
    arch_eff = w_arch * (style.bar_scale if style.bold else 1.0)
    half = w_eff / 2.0
    xr_out = x_right + half
    xr_in = x_right - half
    x_start = x_left + half * 0.30
    x_apex = x_left + (x_right - x_left) * 0.58
    y_curve_end = 280.0
    y_in_top = y_top - arch_eff
    y_end = 114.0 if bot_hook else 0.0

    pb = PathBuilder(pen)
    pb.move(x_start, y_join + 24)
    pb.curve(
        (x_start + (x_apex - x_start) * 0.24, y_top),
        (x_apex - (x_apex - x_start) * 0.34, y_top),
        (x_apex, y_top),
    )
    pb.curve(
        (x_apex + (xr_out - x_apex) * 0.62, y_top),
        (xr_out, y_top - (y_top - y_curve_end) * 0.36),
        (xr_out, y_curve_end),
    )
    pb.line(xr_out, y_end)
    pb.line(xr_in, y_end)
    pb.line(xr_in, y_curve_end)
    pb.curve(
        (xr_in, y_in_top - (y_in_top - y_curve_end) * 0.34),
        (x_apex + (xr_in - x_apex) * 0.54, y_in_top),
        (x_apex - 10, y_in_top),
    )
    pb.curve(
        (x_apex - (x_apex - x_start) * 0.42, y_in_top),
        (x_start + (x_apex - x_start) * 0.26, y_join - 24),
        (x_start, y_join - 24),
    )
    pb.close(clockwise=True)

    if bot_hook:
        _cursive_exit_tail(pen, x_right, width=w_stem, reach=bot_reach, y_join=136)


def build_italic_lowercase():
    """Hand-crafted true cursive serif italic lowercase a-z (in upright pre-shear coordinates)."""
    style = current_style()
    g = {}

    # a — TRUE single-story cursive italic `a` with teardrop bowl & upturned exit tail
    p = recording()
    _side_bowl(p, 428, -OVER, XH + OVER, 88, side="left", w_vert=76, w_horiz=44, pinch=0.80)
    serif_stem(p, 428, 114, XH - 4, width=STEM_L)
    _cursive_exit_tail(p, 428, width=STEM_L, reach=102, y_join=136)
    g["a"] = p

    # b — angled ascender flag + fluid cursive bowl (no stiff foot serif)
    p = recording()
    serif_stem(p, 148, 0, ASC, width=STEM_L, top_l=74, top_flag_slope=34)
    _side_bowl(p, 148, -OVER, XH + OVER, 524, side="right", w_vert=78, w_horiz=44, pinch=0.78)
    g["b"] = p

    # c — open calligraphic italic `c` with teardrop finial (no stiff vertical slab)
    p = recording()
    cubics = [
        ((476, 424), (446, 480), (382, 492), (312, 492)),
        ((312, 492), (176, 492), (110, 396), (110, 250)),
        ((110, 250), (110, 96), (182, 10), (314, 10)),
        ((314, 10), (404, 10), (464, 44), (500, 104)),
    ]
    calligraphic_stroke(p, cubics, rx=40, ry=23, samples_per_seg=10)
    ellipse(p, 472, 422, 36, 36)
    g["c"] = p

    # d — graceful teardrop bowl + tall ascender with upturned cursive exit tail
    p = recording()
    _side_bowl(p, 452, -OVER, XH + OVER, 78, side="left", w_vert=78, w_horiz=44, pinch=0.78)
    _italic_stem(p, 452, 0, ASC, width=STEM_L, top_l=76, bot_hook=True, bot_reach=96, top_slope=34)
    g["d"] = p

    # e — open calligraphic italic `e` with razor-flush crossbar
    p = recording()
    cubics = [
        ((480, 260), (480, 412), (412, 490), (304, 490)),
        ((304, 490), (178, 490), (114, 396), (114, 250)),
        ((114, 250), (114, 92), (186, 10), (314, 10)),
        ((314, 10), (404, 10), (464, 44), (504, 106)),
    ]
    calligraphic_stroke(p, cubics, rx=40, ry=23, samples_per_seg=10)
    e_right = 480 + (40 * style.stroke_rx_scale if style.bold else 40)
    h_rect(p, 116, 258, e_right, 302)
    g["e"] = p

    # f — TRUE descending cursive italic `f` with matching upper & lower ball terminals!
    p = recording()
    serif_stem(p, 296, -78, 560, width=STEM_L)
    cubics_top = [
        ((296, 540), (296, 672), (350, 728), (434, 728)),
        ((434, 728), (470, 728), (490, 708), (494, 682)),
    ]
    calligraphic_stroke(p, cubics_top, rx=39, ry=23, width_fn=lambda s: 1.0 - 0.22 * s, samples_per_seg=10)
    ellipse(p, 486, 676, 33, 33)
    cubics_bot = [
        ((296, -56), (296, -158), (254, -210), (184, -210)),
        ((184, -210), (154, -210), (138, -194), (134, -172)),
    ]
    calligraphic_stroke(p, cubics_bot, rx=39, ry=23, width_fn=lambda s: 1.0 - 0.22 * s, samples_per_seg=10)
    ellipse(p, 144, -172, 33, 33)
    h_rect(p, 134, 454, 468, 498)
    g["f"] = p

    # g — TRUE single-story cursive italic `g` with open bowl & sweeping descender hook!
    p = recording()
    _side_bowl(p, 444, 6, XH + OVER, 94, side="left", w_vert=76, w_horiz=44, pinch=0.80)
    serif_stem(p, 444, 16, XH - 4, width=STEM_L)
    cubics_tail = [
        ((444, 34), (444, -142), (382, -214), (272, -214)),
        ((272, -214), (200, -214), (160, -192), (148, -162)),
    ]
    calligraphic_stroke(p, cubics_tail, rx=_stem_match_rx(STEM_L), ry=23, width_fn=lambda s: 1.0 - 0.18 * s, samples_per_seg=10)
    ellipse(p, 158, -160, 35, 35)
    g["g"] = p

    # h — angled top-left flag + cursive arch branch finishing in upturned tail
    p = recording()
    serif_stem(p, 152, 0, ASC, width=STEM_L, top_l=74, top_flag_slope=34)
    _italic_arch_branch(p, 152, 442, XH + OVER, w_stem=STEM_L, w_arch=42, y_join=312, bot_hook=True, bot_reach=98)
    g["h"] = p

    # i — angled calligraphic entry flag + fluid upturned exit tail
    p = recording()
    _italic_stem(p, 294, 0, XH, width=STEM_L, top_l=96, bot_hook=True, bot_reach=114, top_slope=34)
    ellipse(p, 300, 646, 48, 50)
    g["i"] = p

    # j — angled calligraphic entry flag + sweeping descender hook
    p = recording()
    serif_stem(p, 372, 0, XH, width=STEM_L, top_l=96, top_flag_slope=34)
    cubics = [
        ((372, 16), (372, -146), (320, -214), (218, -214)),
        ((218, -214), (166, -214), (140, -194), (134, -168)),
    ]
    calligraphic_stroke(p, cubics, rx=_stem_match_rx(STEM_L), ry=23, width_fn=lambda s: 1.0 - 0.16 * s)
    ellipse(p, 144, -168, 35, 35)
    ellipse(p, 376, 646, 48, 50)
    g["j"] = p

    # k — TRUE cursive italic `k` with curved upper arm & sweeping exit leg!
    p = recording()
    serif_stem(p, 150, 0, ASC, width=STEM_L, top_l=74, top_flag_slope=34)
    cubics_arm = [
        ((438, 458), (464, 412), (384, 304), (186, 224)),
    ]
    calligraphic_stroke(p, cubics_arm, rx=30, ry=22, width_fn=lambda s: 0.85 + 0.15 * s, samples_per_seg=10)
    ellipse(p, 434, 456, 33, 33)
    cubics_leg = [
        ((244, 276), (324, 178), (376, 28), (424, 14)),
        ((424, 14), (456, 6), (484, 28), (508, 68)),
    ]
    calligraphic_stroke(p, cubics_leg, rx=38, ry=22, width_fn=lambda s: 1.0 - 0.28 * s, samples_per_seg=10)
    g["k"] = p

    # l — tall cursive ascender with angled top-left flag & upturned exit tail
    p = recording()
    _italic_stem(p, 294, 0, ASC, width=STEM_L, top_l=96, bot_hook=True, bot_reach=114, top_slope=34)
    g["l"] = p

    # m — 3 graceful cursive arches with entry flag & upturned exit tail
    p = recording()
    wm = 70
    serif_stem(p, 98, 0, XH, width=wm, top_l=56, top_flag_slope=32)
    _italic_arch_branch(p, 98, 296, XH + OVER, w_stem=wm, w_arch=40, y_join=318, bot_hook=False)
    _italic_arch_branch(p, 296, 490, XH + OVER, w_stem=wm, w_arch=40, y_join=318, bot_hook=True, bot_reach=82)
    g["m"] = p

    # n — angled entry flag + cursive arch branch finishing in upturned tail
    p = recording()
    serif_stem(p, 152, 0, XH, width=STEM_L, top_l=72, top_flag_slope=34)
    _italic_arch_branch(p, 152, 444, XH + OVER, w_stem=STEM_L, w_arch=42, y_join=312, bot_hook=True, bot_reach=98)
    g["n"] = p

    # o — refined italic oval
    p = recording()
    modulated_ring(p, 78, -OVER, 522, XH + OVER, w_vert=78, w_horiz=44, k_out=0.60, k_in=0.57)
    g["o"] = p

    # p — angled entry flag + descending stem + fluid cursive bowl
    p = recording()
    serif_stem(p, 148, DESC, XH, width=STEM_L, top_l=74, bot_l=56, bot_r=72, top_flag_slope=34)
    _side_bowl(p, 148, -OVER, XH + OVER, 524, side="right", w_vert=78, w_horiz=44, pinch=0.78)
    g["p"] = p

    # q — fluid cursive left bowl + descending stem
    p = recording()
    _side_bowl(p, 452, -OVER, XH + OVER, 78, side="left", w_vert=78, w_horiz=44, pinch=0.78)
    serif_stem(p, 452, DESC, XH - 4, width=STEM_L, bot_l=72, bot_r=56)
    g["q"] = p

    # r — angled entry flag + sweeping cursive branch & teardrop finial
    p = recording()
    serif_stem(p, 198, 0, XH, width=STEM_L, top_l=78, bot_l=48, bot_r=64, top_flag_slope=34)
    cubics = [
        ((216, 326), (252, 442), (324, 490), (412, 490)),
        ((412, 490), (450, 490), (470, 474), (474, 448)),
    ]
    calligraphic_stroke(p, cubics, rx=35, ry=23, width_fn=lambda s: 0.78 + 0.22 * s)
    ellipse(p, 466, 446, 40, 40)
    g["r"] = p

    # s — graceful slightly narrower italic `s`
    p = recording()
    _s_curve(p, 96, 504, -OVER, XH + OVER, w_spine=76, w_arch=43, upper_inset=12)
    g["s"] = p

    # t — beveled stem + sweeping upturned cursive foot
    p = recording()
    t_half = 51 if style.bold else 39
    t_cx = 264
    pb = PathBuilder(p)
    pb.move(t_cx + t_half - 10, 650)
    pb.line(t_cx + t_half, 650)
    pb.line(t_cx + t_half, 120)
    pb.line(t_cx - t_half, 120)
    pb.line(t_cx - t_half, 514)
    pb.qcurve((t_cx - t_half + 22, 560), (t_cx + t_half - 10, 650))
    pb.close(clockwise=True)
    h_rect(p, 114, 454, 486, 498)
    cubics = [
        ((t_cx, 140), (t_cx, 44), (t_cx + 46, 12), (t_cx + 120, 12)),
        ((t_cx + 120, 12), (t_cx + 172, 12), (t_cx + 206, 36), (t_cx + 228, 76)),
    ]
    calligraphic_stroke(p, cubics, rx=39, ry=23, width_fn=lambda s: 1.0 - 0.28 * s)
    g["t"] = p

    # u — angled entry flag curving under into right stem with upturned exit tail
    p = recording()
    u_left = recording()
    _italic_arch_branch(u_left, 152, 444, XH + OVER, w_stem=STEM_L, w_arch=42, y_join=312, bot_hook=False)
    transformed(u_left, Transform(-1, 0, 0, -1, 600, XH)).replay(p)
    # Add angled entry flag at top-left of left stem (x = 600 - 444 = 156)
    serif_stem(p, 156, 260, XH, width=STEM_L, top_l=72, top_flag_slope=34)
    serif_stem(p, 448, 114, XH, width=STEM_L)
    _cursive_exit_tail(p, 448, width=STEM_L, reach=96, y_join=136)
    g["u"] = p

    # v — TRUE cursive italic `v` with bowed downstroke & curving right upstroke + teardrop finial
    p = recording()
    cubics_l = [
        ((86, 442), (118, 490), (148, 486), (172, 424)),
        ((172, 424), (206, 330), (242, 152), (274, 14)),
    ]
    calligraphic_stroke(p, cubics_l, rx=38, ry=22, width_fn=lambda s: 0.72 + 0.28 * min(1.0, s * 3.5), samples_per_seg=10)
    cubics_r = [
        ((274, 14), (360, 110), (476, 304), (474, 434)),
        ((474, 434), (474, 470), (456, 488), (434, 484)),
    ]
    calligraphic_stroke(p, cubics_r, rx=28, ry=22, width_fn=lambda s: 0.85 + 0.15 * s, samples_per_seg=10)
    ellipse(p, 440, 466, 34, 34)
    g["v"] = p

    # w — TRUE cursive double-bowl italic `w`
    p = recording()
    cubics_1 = [
        ((44, 444), (72, 490), (98, 484), (116, 420)),
        ((116, 420), (140, 326), (160, 146), (186, 14)),
    ]
    calligraphic_stroke(p, cubics_1, rx=34, ry=21, width_fn=lambda s: 0.74 + 0.26 * min(1.0, s * 3.5), samples_per_seg=8)
    cubics_2 = [
        ((186, 14), (238, 120), (282, 294), (298, 464)),
    ]
    calligraphic_stroke(p, cubics_2, rx=25, ry=21, samples_per_seg=8)
    cubics_3 = [
        ((298, 464), (324, 304), (350, 134), (378, 14)),
    ]
    calligraphic_stroke(p, cubics_3, rx=33, ry=21, samples_per_seg=8)
    cubics_4 = [
        ((378, 14), (446, 114), (528, 304), (526, 434)),
        ((526, 434), (526, 470), (508, 488), (488, 484)),
    ]
    calligraphic_stroke(p, cubics_4, rx=26, ry=21, samples_per_seg=8)
    ellipse(p, 492, 466, 32, 32)
    g["w"] = p

    # x — sweeping cursive S-inflected primary diagonal + counter-diagonal
    p = recording()
    cubics_main = [
        ((118, 456), (164, 494), (218, 472), (272, 336)),
        ((272, 336), (326, 200), (384, 24), (434, 14)),
        ((434, 14), (464, 8), (492, 26), (512, 58)),
    ]
    calligraphic_stroke(p, cubics_main, rx=39, ry=22, cap_start="round", cap_end="round", samples_per_seg=8)
    cubics_cross = [
        ((484, 480), (442, 490), (392, 434), (300, 260)),
        ((300, 260), (208, 86), (156, 16), (114, 28)),
    ]
    calligraphic_stroke(p, cubics_cross, rx=26, ry=21, cap_start="round", cap_end="round", samples_per_seg=8)
    g["x"] = p

    # y — TRUE cursive italic `y` matching cursive `v` with sweeping descender hook
    p = recording()
    cubics_l = [
        ((88, 442), (120, 490), (150, 486), (176, 424)),
        ((176, 424), (212, 330), (254, 160), (294, 34)),
    ]
    calligraphic_stroke(p, cubics_l, rx=38, ry=22, width_fn=lambda s: 0.72 + 0.28 * min(1.0, s * 3.5), samples_per_seg=10)
    cubics_r = [
        ((482, 476), (424, 324), (350, 152), (288, -4)),
        ((288, -4), (240, -134), (206, -210), (148, -196)),
    ]
    calligraphic_stroke(p, cubics_r, rx=28, ry=23, samples_per_seg=10)
    ellipse(p, 150, -192, 36, 35)
    g["y"] = p

    # z — TRUE cursive italic `z` with subtle calligraphic wave arms
    p = recording()
    cubics_top = [
        ((118, 444), (168, 498), (282, 474), (484, 484)),
    ]
    calligraphic_stroke(p, cubics_top, rx=24, ry=23, cap_start="round", cap_end="round", samples_per_seg=8)
    diagonal_bar(p, 444, 476, 156, 24, 74)
    cubics_bot = [
        ((110, 20), (296, 32), (414, 4), (492, 62)),
    ]
    calligraphic_stroke(p, cubics_bot, rx=24, ry=23, cap_start="round", cap_end="round", samples_per_seg=8)
    g["z"] = p

    return g


def build_italic_special_core(base_glyphs):
    """Cursive italic overrides for core European/IPA special letters matching cursive a-z."""
    style = current_style()
    g = {}

    # Dotless i & j (U+0131, U+0237)
    p = recording()
    _italic_stem(p, 294, 0, XH, width=STEM_L, top_l=96, bot_hook=True, bot_reach=114, top_slope=34)
    g["\u0131"] = p

    p = recording()
    serif_stem(p, 372, 0, XH, width=STEM_L, top_l=96, top_flag_slope=34)
    cubics = [
        ((372, 16), (372, -146), (320, -214), (218, -214)),
        ((218, -214), (166, -214), (140, -194), (134, -168)),
    ]
    calligraphic_stroke(p, cubics, rx=_stem_match_rx(STEM_L), ry=23, width_fn=lambda s: 1.0 - 0.16 * s)
    ellipse(p, 144, -168, 35, 35)
    g["\u0237"] = p

    # Norwegian/Danish cursive italic æ (single-story cursive a fused with e!)
    p = recording()
    _side_bowl(p, 306, -OVER, XH + OVER, 62, side="left", w_vert=64, w_horiz=42, pinch=0.78)
    cubics_e = [
        ((522, 260), (522, 410), (476, 490), (414, 490)),
        ((414, 490), (344, 490), (306, 394), (306, 250)),
        ((306, 250), (306, 94), (350, 10), (426, 10)),
        ((426, 10), (484, 10), (518, 44), (542, 102)),
    ]
    calligraphic_stroke(p, cubics_e, rx=34, ry=22, samples_per_seg=10)
    ae_right = 522 + (34 * style.stroke_rx_scale if style.bold else 34)
    h_rect(p, 306, 258, ae_right, 302)
    g["\u00e6"] = p

    # Descending cursive italic long s ſ (U+017F)
    p = recording()
    serif_stem(p, 296, -78, 560, width=STEM_L)
    cubics_top = [
        ((296, 540), (296, 672), (350, 728), (434, 728)),
        ((434, 728), (470, 728), (490, 708), (494, 682)),
    ]
    calligraphic_stroke(p, cubics_top, rx=39, ry=23, width_fn=lambda s: 1.0 - 0.22 * s, samples_per_seg=10)
    ellipse(p, 486, 676, 33, 33)
    cubics_bot = [
        ((296, -56), (296, -158), (254, -210), (184, -210)),
        ((184, -210), (154, -210), (138, -194), (134, -172)),
    ]
    calligraphic_stroke(p, cubics_bot, rx=39, ry=23, width_fn=lambda s: 1.0 - 0.22 * s, samples_per_seg=10)
    ellipse(p, 144, -172, 33, 33)
    h_rect(p, 134, 454, 304, 498)
    g["\u017f"] = p

    # Cursive eng ŋ (U+014B)
    p = recording()
    serif_stem(p, 152, 0, XH, width=STEM_L, top_l=72, top_flag_slope=34)
    _italic_arch_branch(p, 152, 444, XH + OVER, w_stem=STEM_L, w_arch=42, y_join=312, bot_hook=False)
    cubics = [((444, 16), (444, -162), (390, -214), (304, -214))]
    calligraphic_stroke(p, cubics, rx=_stem_match_rx(STEM_L), ry=23, width_fn=lambda s: 1.0 - 0.16 * s)
    ellipse(p, 306, -190, 35, 34)
    g["\u014b"] = p

    # Re-derive ø, ł, đ, ħ from our cursive italic o, l, d, h
    p = recording()
    base_glyphs["o"].replay(p)
    segment(p, (124, -46), (476, 546), 44)
    g["\u00f8"] = p

    p = recording()
    base_glyphs["l"].replay(p)
    segment(p, (164, 276), (446, 456), 44)
    g["\u0142"] = p

    p = recording()
    base_glyphs["d"].replay(p)
    h_rect(p, 326, 566, 548, 612)
    g["\u0111"] = p

    p = recording()
    base_glyphs["h"].replay(p)
    h_rect(p, 58, 574, 344, 620)
    g["\u0127"] = p

    return g
