from math import hypot

from drawing import (
    ASC,
    AXIS,
    BAR_L,
    BAR_U,
    BRACKET,
    CAP,
    DESC,
    OVER,
    PathBuilder,
    SERIF_EXT,
    SERIF_H,
    STEM_L,
    STEM_U,
    XH,
    calligraphic_stroke,
    current_style,
    diagonal_bar,
    ellipse,
    h_rect,
    horiz_serif,
    merged,
    modulated_ring,
    polygon,
    recording,
    rectangle,
    segment,
    serif_bar,
    serif_stem,
    superellipse,
    transformed,
    v_rect,
)
from fontTools.misc.transform import Transform


def _d_bowl(pen, x_stem, y0, y1, x_right, w_vert=84, w_horiz=50, k=0.60):
    """Draw a modulated D/P right-side bowl joining cleanly into a vertical stem at x_stem."""
    cy = (y0 + y1) / 2.0
    ry = (y1 - y0) / 2.0
    rx = x_right - x_stem
    pb = PathBuilder(pen)
    pb.move(x_stem, y1)
    pb.line(x_stem + rx * 0.28, y1)
    pb.curve(
        (x_stem + rx * (0.28 + 0.72 * k), y1),
        (x_right, cy + ry * k),
        (x_right, cy),
    )
    pb.curve(
        (x_right, cy - ry * k),
        (x_stem + rx * (0.28 + 0.72 * k), y0),
        (x_stem + rx * 0.28, y0),
    )
    pb.line(x_stem, y0)
    pb.close(clockwise=True)

    style = current_style()
    if style.bold:
        w_vert = w_vert * 1.34
        w_horiz = w_horiz * 1.24
    ix0 = x_stem + (46 if style.bold else 32)
    ix1 = x_right - w_vert
    iy0 = y0 + w_horiz
    iy1 = y1 - w_horiz
    if ix1 > ix0 + 10 and iy1 > iy0 + 10:
        irx = ix1 - ix0
        iry = (iy1 - iy0) / 2.0
        icy = (iy0 + iy1) / 2.0
        ki = k - 0.03
        pbi = PathBuilder(pen)
        pbi.move(ix0, iy1)
        pbi.line(ix0 + irx * 0.22, iy1)
        pbi.curve(
            (ix0 + irx * (0.22 + 0.78 * ki), iy1),
            (ix1, icy + iry * ki),
            (ix1, icy),
        )
        pbi.curve(
            (ix1, icy - iry * ki),
            (ix0 + irx * (0.22 + 0.78 * ki), iy0),
            (ix0 + irx * 0.22, iy0),
        )
        pbi.line(ix0, iy0)
        pbi.close(clockwise=False)


def _b_double_bowl(pen, x_stem):
    """Draw ONE unified seamless double-bowl outer contour + two crisp inner counters for B."""
    style = current_style()
    ym = 376.0
    # Outer clockwise contour with crisp waist pinch
    pb = PathBuilder(pen)
    pb.move(x_stem, CAP)
    pb.line(292, CAP)
    pb.curve((422, CAP), (490, 646), (490, 540))
    pb.curve((490, 444), (446, 396), (376, ym + 6))
    pb.line(376, ym - 6)
    pb.curve((466, 360), (526, 304), (526, 192))
    pb.curve((526, 64), (452, 0), (308, 0))
    pb.line(x_stem, 0)
    pb.close(clockwise=True)

    # Upper inner CCW counter
    ix0 = x_stem + (54 if style.bold else 42)
    wh = 58 if style.bold else 48
    u_r = 382 if style.bold else 408
    u_bot = 404 if style.bold else 398
    l_top = 348 if style.bold else 354
    l_r = 412 if style.bold else 440
    pbu = PathBuilder(pen)
    pbu.move(ix0, CAP - wh)
    pbu.line(282, CAP - wh)
    pbu.curve((u_r - 42, CAP - wh), (u_r, 608), (u_r, 530))
    pbu.curve((u_r, 444), (u_r - 42, u_bot), (282, u_bot))
    pbu.line(ix0, u_bot)
    pbu.close(clockwise=False)

    # Lower inner CCW counter
    pbl = PathBuilder(pen)
    pbl.move(ix0, l_top)
    pbl.line(296, l_top)
    pbl.curve((l_r - 48, l_top), (l_r, 296), (l_r, 196))
    pbl.curve((l_r, 96), (l_r - 48, wh), (296, wh))
    pbl.line(ix0, wh)
    pbl.close(clockwise=False)


def _side_bowl(pen, x_stem, y0, y1, x_outer, side="right", w_vert=82, w_horiz=46, pinch=0.72):
    """Draw a lowercase modulated bowl (b/p right-side or d/q left-side) with calligraphic pinch."""
    style = current_style()
    if style.bold:
        w_vert = w_vert * 1.34
        w_horiz = w_horiz * 1.24
    cy = (y0 + y1) / 2.0
    ry = (y1 - y0) / 2.0
    k = 0.59
    stem_in = 40 if style.bold else 28
    if side == "right":
        rx = x_outer - x_stem
        pb = PathBuilder(pen)
        pb.move(x_stem, y1 - 68)
        pb.curve((x_stem + rx * 0.16, y1), (x_stem + rx * 0.36, y1), (x_stem + rx * 0.50, y1))
        pb.curve((x_stem + rx * (0.50 + 0.50 * k), y1), (x_outer, cy + ry * k), (x_outer, cy))
        pb.curve((x_outer, cy - ry * k), (x_stem + rx * (0.50 + 0.50 * k), y0), (x_stem + rx * 0.50, y0))
        pb.curve((x_stem + rx * 0.34, y0), (x_stem + rx * 0.14, y0), (x_stem, y0 + 68))
        pb.close(clockwise=True)

        ix0 = x_stem + stem_in
        ix1 = x_outer - w_vert
        iy0 = y0 + w_horiz
        iy1 = y1 - w_horiz
        irx = ix1 - ix0
        iry = (iy1 - iy0) / 2.0
        icy = (iy0 + iy1) / 2.0
        ki = 0.56
        pbi = PathBuilder(pen)
        pbi.move(ix0, iy1 - 52 * pinch)
        pbi.curve((ix0 + irx * 0.16, iy1), (ix0 + irx * 0.36, iy1), (ix0 + irx * 0.48, iy1))
        pbi.curve((ix0 + irx * (0.48 + 0.52 * ki), iy1), (ix1, icy + iry * ki), (ix1, icy))
        pbi.curve((ix1, icy - iry * ki), (ix0 + irx * (0.48 + 0.52 * ki), iy0), (ix0 + irx * 0.48, iy0))
        pbi.curve((ix0 + irx * 0.34, iy0), (ix0 + irx * 0.14, iy0), (ix0, iy0 + 52 * pinch))
        pbi.close(clockwise=False)
    else:
        rx = x_stem - x_outer
        pb = PathBuilder(pen)
        pb.move(x_stem, y1 - 68)
        pb.curve((x_stem - rx * 0.16, y1), (x_stem - rx * 0.36, y1), (x_stem - rx * 0.50, y1))
        pb.curve((x_stem - rx * (0.50 + 0.50 * k), y1), (x_outer, cy + ry * k), (x_outer, cy))
        pb.curve((x_outer, cy - ry * k), (x_stem - rx * (0.50 + 0.50 * k), y0), (x_stem - rx * 0.50, y0))
        pb.curve((x_stem - rx * 0.34, y0), (x_stem - rx * 0.14, y0), (x_stem, y0 + 68))
        pb.close(clockwise=True)

        ix0 = x_stem - stem_in
        ix1 = x_outer + w_vert
        iy0 = y0 + w_horiz
        iy1 = y1 - w_horiz
        irx = ix0 - ix1
        iry = (iy1 - iy0) / 2.0
        icy = (iy0 + iy1) / 2.0
        ki = 0.56
        pbi = PathBuilder(pen)
        pbi.move(ix0, iy1 - 52 * pinch)
        pbi.curve((ix0 - irx * 0.16, iy1), (ix0 - irx * 0.36, iy1), (ix0 - irx * 0.48, iy1))
        pbi.curve((ix0 - irx * (0.48 + 0.52 * ki), iy1), (ix1, icy + iry * ki), (ix1, icy))
        pbi.curve((ix1, icy - iry * ki), (ix0 - irx * (0.48 + 0.52 * ki), iy0), (ix0 - irx * 0.48, iy0))
        pbi.curve((ix0 - irx * 0.34, iy0), (ix0 - irx * 0.14, iy0), (ix0, iy0 + 52 * pinch))
        pbi.close(clockwise=False)


def _arch_shoulder_with_stem(
    pen,
    x_left_stem,
    x_right_stem,
    y_top,
    w_stem=STEM_L,
    w_arch=44,
    y_join=360,
    bot_l=60,
    bot_r=68,
    sh=SERIF_H,
    br=BRACKET,
):
    """Draw ONE unified seamless shoulder arch flowing into the right vertical stem + bottom serif.

    Eliminates any seam/bulge between the arch and right vertical stem on n, h, m, ŋ.
    """
    style = current_style()
    if style.bold:
        ws = 1.24 if w_stem <= 72 else style.stem_scale
        w_stem = w_stem * ws
        w_arch = w_arch * style.bar_scale
        sh = sh * style.serif_h_scale
        bot_l = bot_l * style.serif_ext_scale
        bot_r = bot_r * style.serif_ext_scale
    half = w_stem / 2.0
    xr_out = x_right_stem + half
    xr_in = x_right_stem - half
    x_start = x_left_stem + half * 0.35
    x_apex = x_left_stem + (x_right_stem - x_left_stem) * 0.55
    y_curve_end = 300.0
    y_in_top = y_top - w_arch

    pb = PathBuilder(pen)
    # Outer contour clockwise from inside left stem up over apex, straight down right stem
    pb.move(x_start, y_join + 24)
    pb.curve(
        (x_start + (x_apex - x_start) * 0.22, y_top),
        (x_apex - (x_apex - x_start) * 0.36, y_top),
        (x_apex, y_top),
    )
    pb.curve(
        (x_apex + (xr_out - x_apex) * 0.64, y_top),
        (xr_out, y_top - (y_top - y_curve_end) * 0.34),
        (xr_out, y_curve_end),
    )

    # Bottom-right bracketed serif
    if bot_r > 0:
        b = min(br, bot_r * 0.75)
        h_tip = sh - 5
        pb.line(xr_out, sh + b)
        pb.qcurve((xr_out, sh), (xr_out + b, sh))
        pb.line(xr_out + bot_r, h_tip)
        pb.line(xr_out + bot_r, 0)
    else:
        pb.line(xr_out, 0)

    # Bottom-left bracketed serif
    if bot_l > 0:
        b = min(br, bot_l * 0.75)
        h_tip = sh - 5
        pb.line(xr_in - bot_l, 0)
        pb.line(xr_in - bot_l, h_tip)
        pb.line(xr_in - b, sh)
        pb.qcurve((xr_in, sh), (xr_in, sh + b))
    else:
        pb.line(xr_in, 0)

    # Inner right stem curving smoothly back under the arch to left stem
    pb.line(xr_in, y_curve_end)
    pb.curve(
        (xr_in, y_in_top - (y_in_top - y_curve_end) * 0.32),
        (x_apex + (xr_in - x_apex) * 0.56, y_in_top),
        (x_apex - 12, y_in_top),
    )
    pb.curve(
        (x_apex - (x_apex - x_start) * 0.42, y_in_top),
        (x_start + (x_apex - x_start) * 0.24, y_join - 24),
        (x_start, y_join - 24),
    )
    pb.close(clockwise=True)


def _s_curve(pen, x0, x1, y0, y1, w_spine=84, w_arch=46, upper_inset=14):
    """Draw a classic modulated serif S/s with integrated crisp vertical serif terminals."""
    style = current_style()
    cx = (x0 + x1) / 2.0
    h = y1 - y0
    ym = y0 + h * 0.52
    rx = w_spine / 2.0
    ry = w_arch / 2.0
    rx_eff = rx * (1.24 if rx <= 32 else style.stroke_rx_scale) if style.bold else rx
    ry_eff = ry * style.stroke_ry_scale if style.bold else ry
    x_top_r = x1 - upper_inset - 18
    x_top_l = x0 + upper_inset + rx_eff * 0.90
    x_bot_r = x1 - rx_eff * 0.90
    x_bot_l = x0 + 20
    y_top = y1 - ry_eff
    y_bot = y0 + ry_eff

    cubics = [
        (
            (x_top_r, y1 - h * 0.16),
            (x_top_r - 22, y_top),
            (cx + (x_top_r - cx) * 0.45, y_top),
            (cx + 4, y_top),
        ),
        (
            (cx + 4, y_top),
            (x_top_l + (cx - x_top_l) * 0.30, y_top),
            (x_top_l, y1 - h * 0.12),
            (x_top_l, y1 - h * 0.25),
        ),
        (
            (x_top_l, y1 - h * 0.25),
            (x_top_l, ym + h * 0.08),
            (x_bot_r, ym - h * 0.05),
            (x_bot_r, y0 + h * 0.25),
        ),
        (
            (x_bot_r, y0 + h * 0.25),
            (x_bot_r, y0 + h * 0.09),
            (cx + (x_bot_r - cx) * 0.34, y_bot),
            (cx - 6, y_bot),
        ),
        (
            (cx - 6, y_bot),
            (x_bot_l + (cx - x_bot_l) * 0.45, y_bot),
            (x_bot_l + 22, y_bot),
            (x_bot_l, y0 + h * 0.16),
        ),
    ]
    calligraphic_stroke(pen, cubics, rx=rx, ry=ry, angle=-0.16, samples_per_seg=10)

    # Seamlessly integrated top-right vertical serif
    sp = 8 if style.bold else 0
    pb = PathBuilder(pen)
    pb.move(x_top_r - 22 - sp, y1 - h * 0.26)
    pb.line(x_top_r + 16, y1 - h * 0.26)
    pb.line(x_top_r + 18, y1 - 8)
    pb.line(x_top_r - 12 - sp, y1 - 8)
    pb.qcurve((x_top_r - 22 - sp, y1 - h * 0.11), (x_top_r - 50 - sp, y1 - h * 0.06))
    pb.line(x_top_r - 28 - sp, y1 - h * 0.18)
    pb.close(clockwise=True)

    # Seamlessly integrated bottom-left vertical serif
    pb2 = PathBuilder(pen)
    pb2.move(x_bot_l - 18, y0 + 8)
    pb2.line(x_bot_l + 12 + sp, y0 + 8)
    pb2.qcurve((x_bot_l + 22 + sp, y0 + h * 0.11), (x_bot_l + 50 + sp, y0 + h * 0.06))
    pb2.line(x_bot_l + 28 + sp, y0 + h * 0.18)
    pb2.line(x_bot_l + 22 + sp, y0 + h * 0.26)
    pb2.line(x_bot_l - 16, y0 + h * 0.26)
    pb2.close(clockwise=True)


def _c_curve(pen, x0, x1, y0, y1, w_spine=84, w_arch=48, top_open=0.22, bot_open=0.19, close_bot_x=None):
    """Draw a classic modulated serif C/c with seamlessly integrated top-right vertical serif."""
    style = current_style()
    h = y1 - y0
    cy = (y0 + y1) / 2.0
    rx = w_spine / 2.0
    ry = w_arch / 2.0
    rx_eff = rx * (1.24 if rx <= 32 else style.stroke_rx_scale) if style.bold else rx
    ry_eff = ry * style.stroke_ry_scale if style.bold else ry
    xl = x0 + rx_eff
    xr = x1 - 24
    cx = (xl + xr) / 2.0 + 14
    yt = y1 - ry_eff
    yb = y0 + ry_eff
    end_x = close_bot_x if close_bot_x is not None else (xr + 8)
    end_y = (y0 + h * 0.12) if close_bot_x is not None else (y0 + h * bot_open)
    cubics = [
        (
            (xr - 4, y1 - h * top_open),
            (xr - 24, yt + 2),
            (cx + (xr - cx) * 0.52, yt),
            (cx, yt),
        ),
        (
            (cx, yt),
            (xl + (cx - xl) * 0.30, yt),
            (xl, cy + h * 0.30),
            (xl, cy),
        ),
        (
            (xl, cy),
            (xl, cy - h * 0.30),
            (xl + (cx - xl) * 0.30, yb),
            (cx, yb),
        ),
        (
            (cx, yb),
            (cx + (end_x - cx) * 0.58, yb),
            (end_x - 24, yb + 12),
            (end_x, end_y),
        ),
    ]
    calligraphic_stroke(
        pen, cubics, rx=rx, ry=ry,
        width_fn=(lambda s: 1.0 - 0.16 * max(0.0, (s - 0.80) / 0.20)) if close_bot_x is None else None,
        samples_per_seg=10,
    )
    # Seamlessly integrated top-right vertical serif spur
    sp = 8 if style.bold else 0
    pb = PathBuilder(pen)
    pb.move(xr - 24 - sp, y1 - h * (top_open + 0.05))
    pb.line(xr + 14, y1 - h * (top_open + 0.05))
    pb.line(xr + 16, y1 - 10)
    pb.line(xr - 14 - sp, y1 - 10)
    pb.qcurve((xr - 24 - sp, y1 - h * 0.10), (xr - 54 - sp, y1 - h * 0.05))
    pb.line(xr - 30 - sp, y1 - h * 0.18)
    pb.close(clockwise=True)


# =====================================================================
# UPPERCASE A-Z (Sun 12x22 inspired serif monospace)
# =====================================================================

def build_uppercase():
    style = current_style()
    g = {}

    # A (crisp chiseled apex, thin left / thick right diagonals, classic serifs)
    p = recording()
    if style.bold:
        polygon(p, [(56, 0), (134, 0), (310, 712), (266, 712)], clockwise=True)
        polygon(p, [(266, 712), (332, 712), (540, 0), (424, 0)], clockwise=True)
    else:
        polygon(p, [(64, 0), (122, 0), (306, 712), (274, 712)], clockwise=True)
        polygon(p, [(274, 712), (322, 712), (530, 0), (444, 0)], clockwise=True)
    h_rect(p, 144, 206, 436, 254)
    horiz_serif(p, 96, 0, 66, 90, h=SERIF_H, up=True)
    horiz_serif(p, 486, 0, 84, 74, h=SERIF_H, up=True)
    g["A"] = p

    # B (seamless unified double-bowl waist!)
    p = recording()
    serif_stem(p, 146, 0, CAP, width=STEM_U, top_l=74, bot_l=74)
    _b_double_bowl(p, 146)
    g["B"] = p

    # C
    p = recording()
    _c_curve(p, 68, 524, -OVER, CAP + OVER, w_spine=86, w_arch=50, top_open=0.22, bot_open=0.19)
    g["C"] = p

    # D
    p = recording()
    serif_stem(p, 142, 0, CAP, width=STEM_U, top_l=74, bot_l=74)
    _d_bowl(p, 142, 0, CAP, 534, w_vert=88, w_horiz=50, k=0.60)
    g["D"] = p

    # E
    p = recording()
    serif_stem(p, 152, 0, CAP, width=STEM_U, top_l=74, bot_l=74)
    serif_bar(p, 152, 514, CAP - BAR_U / 2, thick=BAR_U, right_down=108, tip_w=38)
    serif_bar(p, 152, 452, 372, thick=46, right_up=56, right_down=56, tip_w=34, slant=4)
    serif_bar(p, 152, 526, BAR_U / 2, thick=BAR_U, right_up=112, tip_w=38)
    g["E"] = p

    # F
    p = recording()
    serif_stem(p, 166, 0, CAP, width=STEM_U, top_l=74, bot_l=74, bot_r=86)
    serif_bar(p, 166, 522, CAP - BAR_U / 2, thick=BAR_U, right_down=112, tip_w=38)
    serif_bar(p, 166, 458, 368, thick=46, right_up=58, right_down=58, tip_w=34, slant=4)
    g["F"] = p

    # G (bottom curve flows cleanly into right vertical stem — ZERO dangling spur!)
    p = recording()
    _c_curve(p, 66, 518, -OVER, CAP + OVER, w_spine=86, w_arch=50, top_open=0.21, close_bot_x=472)
    serif_stem(p, 466, 36, 336, width=82, top_l=118, top_r=66, sh=44, br=22)
    g["G"] = p

    # H
    p = recording()
    serif_stem(p, 134, 0, CAP, width=STEM_U, top_l=72, top_r=66, bot_l=72, bot_r=66)
    serif_stem(p, 466, 0, CAP, width=STEM_U, top_l=66, top_r=72, bot_l=66, bot_r=72)
    h_rect(p, 134, 348, 466, 396)
    g["H"] = p

    # I
    p = recording()
    serif_stem(p, 300, 0, CAP, width=86, top_l=122, top_r=122, bot_l=122, bot_r=122)
    g["I"] = p

    # J (optically balanced horizontal position between I and K + smooth hook!)
    p = recording()
    serif_stem(p, 356, 20, CAP, width=84, top_l=112, top_r=96)
    cubics = [
        ((356, 36), (356, -110), (304, -168), (218, -168)),
        ((218, -168), (168, -168), (144, -148), (140, -124)),
    ]
    calligraphic_stroke(p, cubics, rx=42, ry=24, width_fn=lambda s: 1.0 - 0.14 * s)
    ellipse(p, 148, -124, 38, 38)
    g["J"] = p

    # K (cleanly centered upper-right serif!)
    p = recording()
    serif_stem(p, 142, 0, CAP, width=STEM_U, top_l=72, top_r=68, bot_l=72, bot_r=68)
    diagonal_bar(p, 184, 326, 466, CAP, 58)
    horiz_serif(p, 466, CAP, 62, 62, h=SERIF_H, up=False)
    diagonal_bar(p, 244, 412, 488, 0, 88)
    horiz_serif(p, 488, 0, 68, 66, h=SERIF_H, up=True)
    g["K"] = p

    # L
    p = recording()
    serif_stem(p, 158, 0, CAP, width=STEM_U, top_l=76, top_r=82, bot_l=76)
    serif_bar(p, 158, 526, BAR_U / 2, thick=BAR_U, right_up=124, tip_w=38)
    g["L"] = p

    # M (flush top-left & top-right joins, crisp sharp bottom apex!)
    p = recording()
    serif_stem(p, 100, 0, CAP, width=64, top_l=54, bot_l=54, bot_r=58)
    serif_stem(p, 500, 0, CAP, width=82, top_r=54, bot_l=58, bot_r=54)
    if style.bold:
        polygon(p, [(60, CAP), (160, CAP), (322, 12), (274, 12)], clockwise=True)
        polygon(p, [(274, 12), (318, 12), (540, CAP), (464, CAP)], clockwise=True)
    else:
        polygon(p, [(68, CAP), (146, CAP), (316, 12), (280, 12)], clockwise=True)
        polygon(p, [(280, 12), (314, 12), (532, CAP), (476, CAP)], clockwise=True)
    g["M"] = p

    # N (diagonal flush into both stems!)
    p = recording()
    serif_stem(p, 128, 0, CAP, width=62, top_l=64, bot_l=64, bot_r=68)
    serif_stem(p, 472, 0, CAP, width=64, top_l=66, top_r=64)
    if style.bold:
        polygon(p, [(88, CAP), (194, CAP), (512, 0), (416, 0)], clockwise=True)
    else:
        polygon(p, [(97, CAP), (176, CAP), (504, 0), (434, 0)], clockwise=True)
    g["N"] = p

    # O
    p = recording()
    modulated_ring(p, 62, -OVER, 538, CAP + OVER, w_vert=88, w_horiz=50, k_out=0.60, k_in=0.57)
    g["O"] = p

    # P
    p = recording()
    serif_stem(p, 158, 0, CAP, width=STEM_U, top_l=76, bot_l=76, bot_r=88)
    _d_bowl(p, 158, 326, CAP, 518, w_vert=86, w_horiz=50, k=0.60)
    g["P"] = p

    # Q (seamless calligraphic tail emerging gracefully from lower bowl!)
    p = recording()
    modulated_ring(p, 62, -OVER, 538, CAP + OVER, w_vert=88, w_horiz=50, k_out=0.60, k_in=0.57)
    cubics = [
        ((232, 34), (260, -72), (344, -142), (434, -142)),
        ((434, -142), (490, -142), (528, -120), (546, -86)),
    ]
    calligraphic_stroke(p, cubics, rx=38, ry=27, width_fn=lambda s: 0.65 + 0.42 * (1.0 - abs(2 * s - 0.95)))
    g["Q"] = p

    # R (graceful continuous sculptural curved leg emerging cleanly from bowl!)
    p = recording()
    serif_stem(p, 146, 0, CAP, width=STEM_U, top_l=74, bot_l=74, bot_r=78)
    _d_bowl(p, 146, 346, CAP, 496, w_vert=84, w_horiz=48, k=0.59)
    cubics = [
        ((296, 370), (356, 354), (394, 294), (426, 198)),
        ((426, 198), (456, 108), (484, 34), (546, 22)),
    ]
    calligraphic_stroke(
        p, cubics, rx=44, ry=24,
        width_fn=lambda s: 0.86 + 0.18 * (1.0 - abs(2 * s - 0.85)),
        samples_per_seg=10,
    )
    g["R"] = p

    # S
    p = recording()
    _s_curve(p, 82, 518, -OVER, CAP + OVER, w_spine=86, w_arch=48, upper_inset=14)
    g["S"] = p

    # T
    p = recording()
    serif_stem(p, 300, 0, CAP, width=86, bot_l=106, bot_r=106)
    serif_bar(p, 68, 532, CAP - BAR_U / 2, thick=BAR_U, left_down=110, right_down=110, tip_w=38)
    g["T"] = p

    # U
    p = recording()
    serif_stem(p, 132, 225, CAP, width=84, top_l=68, top_r=64)
    serif_stem(p, 468, 225, CAP, width=64, top_l=64, top_r=68)
    cubics = [
        ((132, 245), (132, 85), (196, 12), (300, 12)),
        ((300, 12), (404, 12), (468, 85), (468, 245)),
    ]
    calligraphic_stroke(p, cubics, rx=42, ry=25, width_fn=lambda s: 1.0 - 0.24 * max(0.0, (s - 0.45) / 0.55))
    g["U"] = p

    # V (crisp sharp vertex!)
    p = recording()
    if style.bold:
        polygon(p, [(46, CAP), (160, CAP), (324, -10), (274, -10)], clockwise=True)
        polygon(p, [(274, -10), (320, -10), (544, CAP), (464, CAP)], clockwise=True)
    else:
        polygon(p, [(56, CAP), (144, CAP), (318, -10), (282, -10)], clockwise=True)
        polygon(p, [(282, -10), (314, -10), (534, CAP), (476, CAP)], clockwise=True)
    horiz_serif(p, 100, CAP, 64, 80, h=SERIF_H, up=False)
    horiz_serif(p, 504, CAP, 74, 62, h=SERIF_H, up=False)
    g["V"] = p

    # W (crisp 4-diagonal Sun 12x22 serif W, clean apices!)
    p = recording()
    if style.bold:
        polygon(p, [(32, CAP), (124, CAP), (212, -8), (162, -8)], clockwise=True)
        polygon(p, [(162, -8), (210, -8), (326, CAP), (272, CAP)], clockwise=True)
        polygon(p, [(266, CAP), (348, CAP), (438, -8), (388, -8)], clockwise=True)
        polygon(p, [(388, -8), (434, -8), (566, CAP), (502, CAP)], clockwise=True)
    else:
        polygon(p, [(38, CAP), (110, CAP), (206, -8), (170, -8)], clockwise=True)
        polygon(p, [(170, -8), (204, -8), (320, CAP), (280, CAP)], clockwise=True)
        polygon(p, [(274, CAP), (338, CAP), (432, -8), (396, -8)], clockwise=True)
        polygon(p, [(396, -8), (428, -8), (560, CAP), (510, CAP)], clockwise=True)
    horiz_serif(p, 74, CAP, 48, 56, h=SERIF_H, up=False)
    horiz_serif(p, 304, CAP, 48, 48, h=SERIF_H, up=False)
    horiz_serif(p, 534, CAP, 54, 46, h=SERIF_H, up=False)
    g["W"] = p

    # X
    p = recording()
    diagonal_bar(p, 108, CAP, 492, 0, 86)
    diagonal_bar(p, 492, CAP, 108, 0, 58)
    horiz_serif(p, 108, CAP, 68, 78, h=SERIF_H, up=False)
    horiz_serif(p, 492, CAP, 76, 68, h=SERIF_H, up=False)
    horiz_serif(p, 108, 0, 68, 76, h=SERIF_H, up=True)
    horiz_serif(p, 492, 0, 78, 68, h=SERIF_H, up=True)
    g["X"] = p

    # Y
    p = recording()
    diagonal_bar(p, 104, CAP, 300, 315, 84)
    diagonal_bar(p, 496, CAP, 300, 315, 56)
    serif_stem(p, 300, 0, 340, width=86, bot_l=110, bot_r=110)
    horiz_serif(p, 104, CAP, 66, 80, h=SERIF_H, up=False)
    horiz_serif(p, 496, CAP, 76, 66, h=SERIF_H, up=False)
    g["Y"] = p

    # Z
    p = recording()
    serif_bar(p, 92, 514, CAP - BAR_U / 2, thick=BAR_U, left_down=114, tip_w=38)
    serif_bar(p, 86, 518, BAR_U / 2, thick=BAR_U, right_up=118, tip_w=38)
    diagonal_bar(p, 474, CAP - 16, 126, 16, 88)
    g["Z"] = p

    return g


# =====================================================================
# DIGITS 0-9 (Sun 12x22 tall classical monospace numerals)
# =====================================================================

def build_digits():
    style = current_style()
    g = {}

    # 0 (slender oval + refined center dot)
    p = recording()
    modulated_ring(p, 104, -OVER, 496, CAP + OVER, w_vert=82, w_horiz=48, k_out=0.60, k_in=0.57)
    ellipse(p, 300, 350, 32, 38)
    g["0"] = p

    # 1 (classic Sun 12x22 gently-curved angled beak + bilateral bottom serif)
    p = recording()
    serif_stem(p, 314, 0, CAP, width=84, bot_l=138, bot_r=132)
    xr1 = 372 if style.bold else 356
    xl1 = 256 if style.bold else 272
    pb = PathBuilder(p)
    pb.move(314, CAP)
    pb.line(xr1, CAP)
    pb.line(xr1, 540)
    pb.line(xl1, 540)
    pb.line(xl1, 616 if style.bold else 624)
    pb.qcurve((210 if style.bold else 218, 588 if style.bold else 594), (154 if style.bold else 160, 542 if style.bold else 548))
    pb.line(136 if style.bold else 142, 584 if style.bold else 580)
    pb.qcurve((218 if style.bold else 222, 636 if style.bold else 634), (284 if style.bold else 288, CAP))
    pb.close(clockwise=True)
    g["1"] = p

    # 2 (blended teardrop terminal, smooth diagonal sweep, serifed base!)
    p = recording()
    cubics = [
        ((146, 558), (170, 666), (236, 690), (308, 690)),
        ((308, 690), (412, 690), (464, 622), (464, 536)),
        ((464, 536), (464, 422), (370, 315), (128, 36)),
    ]
    calligraphic_stroke(p, cubics, rx=43, ry=25, width_fn=lambda s: 0.78 + 0.22 * min(1.0, s * 5.0), samples_per_seg=10)
    ellipse(p, 150, 558, 36, 36)
    serif_bar(p, 98, 506, 26, thick=52, right_up=90, tip_w=38)
    g["2"] = p

    # 3 (blended smooth ball terminals!)
    p = recording()
    cubics = [
        ((152, 580), (186, 672), (244, 690), (304, 690)),
        ((304, 690), (398, 690), (452, 632), (452, 542)),
        ((452, 542), (452, 444), (378, 384), (242, 378)),
    ]
    calligraphic_stroke(p, cubics, rx=41, ry=24, width_fn=lambda s: 0.78 + 0.22 * min(1.0, s * 5.0), samples_per_seg=10)
    ellipse(p, 154, 578, 35, 35)
    cubics_bot = [
        ((242, 378), (402, 372), (470, 304), (470, 198)),
        ((470, 198), (470, 74), (398, 12), (294, 12)),
        ((294, 12), (212, 12), (162, 46), (140, 114)),
    ]
    calligraphic_stroke(p, cubics_bot, rx=44, ry=25, width_fn=lambda s: 0.78 + 0.22 * min(1.0, (1.0 - s) * 5.0), samples_per_seg=10)
    ellipse(p, 146, 118, 37, 37)
    g["3"] = p

    # 4 (sharp chiseled top apex meeting right stem cleanly!)
    p = recording()
    serif_stem(p, 394, 0, CAP, width=82, bot_l=82, bot_r=82)
    if style.bold:
        polygon(p, [(338, CAP), (404, CAP), (162, 210), (88, 210)], clockwise=True)
    else:
        polygon(p, [(353, CAP), (402, CAP), (148, 210), (92, 210)], clockwise=True)
    h_rect(p, 92, 190, 514, 240)
    g["4"] = p

    # 5 (flush top-left neck + blended bottom ball terminal!)
    p = recording()
    h_rect(p, 144, CAP - 52, 476, CAP, anchor="top")
    if style.bold:
        polygon(p, [(144, CAP), (210, CAP), (186, 398), (124, 398)], clockwise=True)
    else:
        polygon(p, [(144, CAP), (194, CAP), (174, 398), (128, 398)], clockwise=True)
    cubics = [
        ((148, 410), (198, 456), (256, 466), (316, 466)),
        ((316, 466), (420, 466), (474, 386), (474, 246)),
        ((474, 246), (474, 90), (402, 12), (290, 12)),
        ((290, 12), (210, 12), (160, 48), (140, 116)),
    ]
    calligraphic_stroke(p, cubics, rx=44, ry=25, width_fn=lambda s: 0.78 + 0.22 * min(1.0, (1.0 - s) * 5.0), samples_per_seg=10)
    ellipse(p, 146, 120, 37, 37)
    g["5"] = p

    # 6 (clean inner bowl join + refined upper finial!)
    p = recording()
    cubics = [
        ((446, 686), (332, 694), (144, 594), (144, 260)),
        ((144, 260), (144, 92), (210, 12), (308, 12)),
        ((308, 12), (416, 12), (470, 96), (470, 224)),
        ((470, 224), (470, 344), (406, 412), (312, 412)),
        ((312, 412), (218, 412), (166, 360), (138, 272)),
    ]
    calligraphic_stroke(p, cubics, rx=43, ry=25, width_fn=lambda s: 0.78 + 0.22 * min(1.0, s * 6.0), samples_per_seg=10)
    ellipse(p, 442, 678, 28, 28)
    g["6"] = p

    # 7 (clean baseline horizontal cut!)
    p = recording()
    serif_bar(p, 102, 504, CAP - 27, thick=54, left_down=114, tip_w=38)
    cubics = [
        ((476, CAP - 22), (410, 505), (300, 285), (254, 0)),
    ]
    calligraphic_stroke(p, cubics, rx=43, ry=26, width_fn=lambda s: 0.92 + 0.14 * s)
    g["7"] = p

    # 8 (harmonious optical waist!)
    p = recording()
    modulated_ring(p, 126, 352, 474, CAP + OVER, w_vert=76, w_horiz=44, k_out=0.59, k_in=0.56)
    modulated_ring(p, 98, -OVER, 502, 392, w_vert=84, w_horiz=46, k_out=0.59, k_in=0.56)
    g["8"] = p

    # 9 (refined optical mirror of 6!)
    p = recording()
    cubics = [
        ((154, 14), (268, 6), (456, 106), (456, 440)),
        ((456, 440), (456, 608), (390, 688), (292, 688)),
        ((292, 688), (184, 688), (130, 604), (130, 476)),
        ((130, 476), (130, 356), (194, 288), (288, 288)),
        ((288, 288), (382, 288), (434, 340), (462, 428)),
    ]
    calligraphic_stroke(p, cubics, rx=43, ry=25, width_fn=lambda s: 0.78 + 0.22 * min(1.0, s * 6.0), samples_per_seg=10)
    ellipse(p, 158, 22, 28, 28)
    g["9"] = p

    return g


# =====================================================================
# LOWERCASE a-z (Sun 12x22 inspired serif monospace)
# =====================================================================

def build_lowercase():
    style = current_style()
    g = {}

    # a (classic Sun 12x22 double-story a, blended teardrop terminal, balanced open counter!)
    p = recording()
    cubics = [
        ((160, 398), (186, 472), (242, 490), (310, 490)),
        ((310, 490), (398, 490), (434, 442), (434, 344)),
        ((434, 344), (434, 220), (434, 130), (434, 62)),
        ((434, 62), (434, 22), (466, 10), (520, 34)),
    ]
    calligraphic_stroke(p, cubics, rx=40, ry=23, width_fn=lambda s: 0.78 + 0.22 * min(1.0, s * 5.0), samples_per_seg=10)
    ellipse(p, 160, 396, 36, 36)
    cubics_bowl = [
        ((434, 304), (344, 288), (132, 250), (132, 138)),
        ((132, 138), (132, 52), (186, 10), (264, 10)),
        ((264, 10), (344, 10), (398, 46), (434, 112)),
    ]
    calligraphic_stroke(p, cubics_bowl, rx=40, ry=23, width_fn=lambda s: 0.76 + 0.24 * min(1.0, s * 3.2), samples_per_seg=10)
    g["a"] = p

    # b (clean Sun 12x22 angled top-left ascender flag + pure classical vertical foot + generous bowl!)
    p = recording()
    serif_stem(p, 142, 0, ASC, width=STEM_L, top_l=68, top_flag_slope=26)
    _side_bowl(p, 142, -OVER, XH + OVER, 534, side="right", w_vert=82, w_horiz=46)
    g["b"] = p

    # c
    p = recording()
    _c_curve(p, 74, 522, -OVER, XH + OVER, w_spine=82, w_arch=46, top_open=0.22, bot_open=0.20)
    g["c"] = p

    # d
    p = recording()
    serif_stem(p, 458, 0, ASC, width=STEM_L, top_l=68, bot_r=68, top_flag_slope=26)
    _side_bowl(p, 458, -OVER, XH + OVER, 66, side="left", w_vert=82, w_horiz=46)
    g["d"] = p

    # e (razor-flush horizontal crossbar with ZERO right-edge step!)
    p = recording()
    cubics = [
        ((482, 260), (482, 412), (414, 490), (304, 490)),
        ((304, 490), (178, 490), (114, 396), (114, 250)),
        ((114, 250), (114, 92), (186, 10), (314, 10)),
        ((314, 10), (404, 10), (464, 44), (502, 106)),
    ]
    calligraphic_stroke(p, cubics, rx=41, ry=23, samples_per_seg=10)
    # Crossbar flush with exact outer edge (482 + rx_eff)!
    e_right = 482 + (41 * style.stroke_rx_scale if style.bold else 41)
    h_rect(p, 116, 258, e_right, 302)
    g["e"] = p

    # f (graceful top arch + refined ball terminal + wider Sun 12x22 crossbar + baseline serif)
    p = recording()
    serif_stem(p, 266, 0, 560, width=STEM_L, bot_l=118, bot_r=134)
    cubics = [
        ((266, 540), (266, 672), (324, 728), (414, 728)),
        ((414, 728), (456, 728), (478, 708), (482, 682)),
    ]
    calligraphic_stroke(p, cubics, rx=40, ry=24, width_fn=lambda s: 1.0 - 0.22 * s)
    ellipse(p, 474, 678, 34, 34)
    h_rect(p, 108, 454, 482, 498)
    g["f"] = p

    # g (Iconic Sun 12x22 double-story g — generous proportions matching Sun 12x22!)
    p = recording()
    modulated_ring(p, 106, 184, 456, 514, w_vert=72, w_horiz=42, k_out=0.59, k_in=0.56)
    cubics_ear = [
        ((418, 466), (452, 494), (492, 504), (526, 496)),
    ]
    calligraphic_stroke(p, cubics_ear, rx=20, ry=20)
    ellipse(p, 520, 494, 24, 24)
    cubics_link = [
        ((202, 200), (138, 168), (112, 126), (112, 86)),
        ((112, 86), (112, 42), (160, 22), (268, 22)),
    ]
    calligraphic_stroke(p, cubics_link, rx=29, ry=22, samples_per_seg=8)
    modulated_ring(p, 68, -242, 532, 46, w_vert=76, w_horiz=46, k_out=0.60, k_in=0.57)
    g["g"] = p

    # h (seamless arch-to-stem contour!)
    p = recording()
    serif_stem(p, 150, 0, ASC, width=STEM_L, top_l=64, bot_l=60, bot_r=58, top_flag_slope=26)
    _arch_shoulder_with_stem(p, 150, 450, XH + OVER, w_stem=STEM_L, w_arch=44, y_join=364, bot_l=58, bot_r=60)
    g["h"] = p

    # i (full Sun 12x22 serif span 140..460 for balanced word rhythm!)
    p = recording()
    serif_stem(p, 300, 0, XH, width=STEM_L, top_l=108, bot_l=118, bot_r=118)
    ellipse(p, 300, 646, 50, 52)
    g["i"] = p

    # j (optically centered hook & stem matching Sun 12x22!)
    p = recording()
    serif_stem(p, 376, 0, XH, width=STEM_L, top_l=108)
    cubics = [
        ((376, 16), (376, -146), (324, -214), (222, -214)),
        ((222, -214), (170, -214), (144, -194), (138, -168)),
    ]
    calligraphic_stroke(p, cubics, rx=40, ry=23, width_fn=lambda s: 1.0 - 0.16 * s)
    ellipse(p, 148, -168, 36, 36)
    ellipse(p, 376, 646, 50, 52)
    g["j"] = p

    # k (cleanly centered upper-right serif!)
    p = recording()
    serif_stem(p, 144, 0, ASC, width=STEM_L, top_l=72, bot_l=68, bot_r=64, top_flag_slope=26)
    diagonal_bar(p, 182, 224, 456, XH, 56)
    horiz_serif(p, 456, XH, 58, 58, h=40, up=False)
    diagonal_bar(p, 248, 294, 480, 0, 82)
    horiz_serif(p, 480, 0, 66, 62, h=40, up=True)
    g["k"] = p

    # l (full Sun 12x22 serif span 140..460 for balanced word rhythm!)
    p = recording()
    serif_stem(p, 300, 0, ASC, width=STEM_L, top_l=110, bot_l=118, bot_r=118)
    g["l"] = p

    # m (3 evenly spaced stems with seamless arch-to-stem contours & balanced weight!)
    p = recording()
    wm = 72
    serif_stem(p, 98, 0, XH, width=wm, top_l=54, bot_l=54, bot_r=44)
    _arch_shoulder_with_stem(p, 98, 300, XH + OVER, w_stem=wm, w_arch=42, y_join=368, bot_l=42, bot_r=42)
    _arch_shoulder_with_stem(p, 300, 502, XH + OVER, w_stem=wm, w_arch=42, y_join=368, bot_l=44, bot_r=54)
    g["m"] = p

    # n (seamless arch-to-stem contour!)
    p = recording()
    serif_stem(p, 150, 0, XH, width=STEM_L, top_l=64, bot_l=60, bot_r=58)
    _arch_shoulder_with_stem(p, 150, 450, XH + OVER, w_stem=STEM_L, w_arch=44, y_join=364, bot_l=58, bot_r=60)
    g["n"] = p

    # o (rich Sun 12x22 oval 68..532!)
    p = recording()
    modulated_ring(p, 68, -OVER, 532, XH + OVER, w_vert=82, w_horiz=46, k_out=0.60, k_in=0.57)
    g["o"] = p

    # p
    p = recording()
    serif_stem(p, 142, DESC, XH, width=STEM_L, top_l=68, bot_l=68, bot_r=82)
    _side_bowl(p, 142, -OVER, XH + OVER, 534, side="right", w_vert=82, w_horiz=46)
    g["p"] = p

    # q
    p = recording()
    serif_stem(p, 458, DESC, XH, width=STEM_L, bot_l=82, bot_r=68)
    _side_bowl(p, 458, -OVER, XH + OVER, 66, side="left", w_vert=82, w_horiz=46)
    g["q"] = p

    # r (richer Sun 12x22 span 70..512, optically centered for 'story'!)
    p = recording()
    serif_stem(p, 194, 0, XH, width=STEM_L, top_l=84, bot_l=84, bot_r=118)
    cubics = [
        ((216, 354), (246, 446), (318, 490), (406, 490)),
        ((406, 490), (446, 490), (468, 474), (474, 448)),
    ]
    calligraphic_stroke(p, cubics, rx=36, ry=23, width_fn=lambda s: 0.78 + 0.22 * s)
    ellipse(p, 466, 446, 42, 42)
    g["r"] = p

    # s (richer Sun 12x22 span matching c/e/o!)
    p = recording()
    _s_curve(p, 84, 516, -OVER, XH + OVER, w_spine=80, w_arch=44, upper_inset=12)
    g["s"] = p

    # t (generous Sun 12x22 crossbar & foot span ~98..500 so words knit cleanly!)
    p = recording()
    t_half = 52 if style.bold else 39
    t_cx = 257
    pb = PathBuilder(p)
    pb.move(t_cx + t_half - 10, 650)
    pb.line(t_cx + t_half, 650)
    pb.line(t_cx + t_half, 120)
    pb.line(t_cx - t_half, 120)
    pb.line(t_cx - t_half, 514)
    pb.qcurve((t_cx - t_half + 22, 560), (t_cx + t_half - 10, 650))
    pb.close(clockwise=True)
    h_rect(p, 98, 454, 496, 498)
    cubics = [
        ((257, 140), (257, 44), (304, 12), (382, 12)),
        ((382, 12), (434, 12), (470, 30), (492, 62)),
    ]
    calligraphic_stroke(p, cubics, rx=39, ry=23, width_fn=lambda s: 1.0 - 0.22 * s)
    g["t"] = p

    # u (unified seamless left-stem-to-bowl contour matching n's velvety smoothness!)
    p = recording()
    u_left = recording()
    _arch_shoulder_with_stem(u_left, 150, 450, XH + OVER, w_stem=STEM_L, w_arch=44, y_join=364, bot_l=0, bot_r=64)
    transformed(u_left, Transform(-1, 0, 0, -1, 600, XH)).replay(p)
    serif_stem(p, 450, 0, XH, width=STEM_L, top_l=64, bot_r=64)
    g["u"] = p

    # v (richer Sun 12x22 stance 50..550!)
    p = recording()
    if style.bold:
        polygon(p, [(58, XH), (162, XH), (322, -10), (276, -10)], clockwise=True)
        polygon(p, [(276, -10), (318, -10), (532, XH), (456, XH)], clockwise=True)
    else:
        polygon(p, [(68, XH), (148, XH), (316, -10), (284, -10)], clockwise=True)
        polygon(p, [(284, -10), (314, -10), (522, XH), (466, XH)], clockwise=True)
    horiz_serif(p, 108, XH, 58, 72, h=40, up=False)
    horiz_serif(p, 492, XH, 68, 58, h=40, up=False)
    g["v"] = p

    # w (richer Sun 12x22 stance 30..570!)
    p = recording()
    if style.bold:
        polygon(p, [(38, XH), (126, XH), (212, -8), (164, -8)], clockwise=True)
        polygon(p, [(164, -8), (210, -8), (326, 486), (272, 486)], clockwise=True)
        polygon(p, [(268, 486), (344, 486), (434, -8), (386, -8)], clockwise=True)
        polygon(p, [(386, -8), (432, -8), (562, XH), (496, XH)], clockwise=True)
    else:
        polygon(p, [(44, XH), (114, XH), (206, -8), (170, -8)], clockwise=True)
        polygon(p, [(170, -8), (204, -8), (320, 486), (280, 486)], clockwise=True)
        polygon(p, [(276, 486), (336, 486), (428, -8), (392, -8)], clockwise=True)
        polygon(p, [(392, -8), (426, -8), (554, XH), (504, XH)], clockwise=True)
    horiz_serif(p, 80, XH, 48, 56, h=40, up=False)
    horiz_serif(p, 528, XH, 54, 48, h=40, up=False)
    g["w"] = p

    # x (richer Sun 12x22 stance 48..552!)
    p = recording()
    diagonal_bar(p, 114, XH, 486, 0, 82)
    diagonal_bar(p, 486, XH, 114, 0, 54)
    horiz_serif(p, 114, XH, 66, 76, h=40, up=False)
    horiz_serif(p, 486, XH, 74, 66, h=40, up=False)
    horiz_serif(p, 114, 0, 66, 74, h=40, up=True)
    horiz_serif(p, 486, 0, 76, 66, h=40, up=True)
    g["x"] = p

    # y (ONE continuous graceful right-diagonal-to-hook curve — richer stance!)
    p = recording()
    if style.bold:
        polygon(p, [(58, XH), (162, XH), (326, 4), (266, 4)], clockwise=True)
    else:
        polygon(p, [(68, XH), (148, XH), (318, 4), (274, 4)], clockwise=True)
    cubics = [
        ((490, XH), (422, 336), (348, 152), (288, -4)),
        ((288, -4), (240, -134), (206, -210), (148, -196)),
    ]
    calligraphic_stroke(p, cubics, rx=28, ry=23, samples_per_seg=10)
    ellipse(p, 150, -192, 37, 36)
    horiz_serif(p, 110, XH, 62, 74, h=40, up=False)
    horiz_serif(p, 490, XH, 68, 60, h=40, up=False)
    g["y"] = p

    # z (richer Sun 12x22 stance 80..524!)
    p = recording()
    serif_bar(p, 84, 516, XH - 23, thick=46, left_down=92, tip_w=34)
    serif_bar(p, 80, 520, 23, thick=46, right_up=96, tip_w=34)
    diagonal_bar(p, 480, XH - 14, 120, 14, 84)
    g["z"] = p

    return g


# =====================================================================
# CORE SPECIAL LATIN LETTERS (Norwegian, German, Icelandic, French, IPA)
# =====================================================================

def build_special_core_latin(base_glyphs):
    style = current_style()
    g = {}

    # Dotless i & j (U+0131, U+0237)
    p = recording()
    serif_stem(p, 300, 0, XH, width=STEM_L, top_l=108, bot_l=118, bot_r=118)
    g["\u0131"] = p

    p = recording()
    serif_stem(p, 376, 0, XH, width=STEM_L, top_l=108)
    cubics = [
        ((376, 16), (376, -146), (324, -214), (222, -214)),
        ((222, -214), (170, -214), (144, -194), (138, -168)),
    ]
    calligraphic_stroke(p, cubics, rx=40, ry=23, width_fn=lambda s: 1.0 - 0.16 * s)
    ellipse(p, 148, -168, 36, 36)
    g["\u0237"] = p

    # Harmonized Dutch IJ / ij digraphs (U+0132, U+0133) with balanced serif weight!
    p = recording()
    serif_stem(p, 168, 0, CAP, width=76, top_l=76, top_r=72, bot_l=76, bot_r=72)
    serif_stem(p, 438, 20, CAP, width=76, top_l=72, top_r=76)
    cubics = [
        ((438, 36), (438, -108), (392, -168), (314, -168)),
        ((314, -168), (272, -168), (250, -148), (246, -124)),
    ]
    calligraphic_stroke(p, cubics, rx=38, ry=23, width_fn=lambda s: 1.0 - 0.14 * s)
    ellipse(p, 254, -124, 34, 34)
    g["\u0132"] = p

    p = recording()
    serif_stem(p, 174, 0, XH, width=74, top_l=68, bot_l=72, bot_r=72)
    ellipse(p, 174, 646, 44, 46)
    serif_stem(p, 428, 0, XH, width=74, top_l=68)
    cubics = [
        ((428, 16), (428, -146), (382, -214), (304, -214)),
        ((304, -214), (264, -214), (242, -194), (238, -168)),
    ]
    calligraphic_stroke(p, cubics, rx=37, ry=22, width_fn=lambda s: 1.0 - 0.16 * s)
    ellipse(p, 246, -168, 33, 33)
    ellipse(p, 428, 646, 44, 46)
    g["\u0133"] = p

    # Norwegian/Danish æ (U+00E6) — flush right e crossbar!
    p = recording()
    cubics_a = [
        ((108, 398), (132, 472), (186, 490), (232, 490)),
        ((232, 490), (288, 490), (306, 434), (306, 336)),
        ((306, 336), (306, 200), (306, 110), (306, 40)),
    ]
    calligraphic_stroke(p, cubics_a, rx=34, ry=22, width_fn=lambda s: 0.80 + 0.20 * min(1.0, s * 5.0), samples_per_seg=10)
    ellipse(p, 110, 396, 31, 31)
    cubics_ab = [
        ((302, 294), (222, 282), (82, 248), (82, 136)),
        ((82, 136), (82, 50), (126, 10), (190, 10)),
        ((190, 10), (252, 10), (286, 44), (306, 106)),
    ]
    calligraphic_stroke(p, cubics_ab, rx=34, ry=22, samples_per_seg=10)
    cubics_e = [
        ((520, 260), (520, 410), (474, 490), (412, 490)),
        ((412, 490), (344, 490), (306, 394), (306, 250)),
        ((306, 250), (306, 94), (350, 10), (426, 10)),
        ((426, 10), (484, 10), (518, 44), (542, 102)),
    ]
    calligraphic_stroke(p, cubics_e, rx=34, ry=22, samples_per_seg=10)
    ae_right = 520 + (34 * style.stroke_rx_scale if style.bold else 34)
    h_rect(p, 306, 258, ae_right, 302)
    g["\u00e6"] = p

    # Norwegian/Danish Æ (U+00C6)
    p = recording()
    if style.bold:
        polygon(p, [(42, 0), (114, 0), (320, CAP), (246, CAP)], clockwise=True)
    else:
        polygon(p, [(50, 0), (106, 0), (312, CAP), (256, CAP)], clockwise=True)
    h_rect(p, 118, 206, 314, 252)
    horiz_serif(p, 84, 0, 52, 68, h=SERIF_H, up=True)
    serif_stem(p, 314, 0, CAP, width=72, top_l=68, bot_l=56)
    serif_bar(p, 314, 544, CAP - 24, thick=48, right_down=96, tip_w=34)
    serif_bar(p, 314, 498, 372, thick=44, right_up=50, right_down=50, tip_w=30, slant=4)
    serif_bar(p, 314, 550, 24, thick=48, right_up=100, tip_w=34)
    g["\u00c6"] = p

    # French œ (U+0153) — flush right e crossbar!
    p = recording()
    modulated_ring(p, 56, -OVER, 336, XH + OVER, w_vert=64, w_horiz=44, k_out=0.59, k_in=0.56)
    cubics_e = [
        ((522, 260), (522, 410), (478, 490), (416, 490)),
        ((416, 490), (346, 490), (306, 394), (306, 250)),
        ((306, 250), (306, 94), (352, 10), (428, 10)),
        ((428, 10), (486, 10), (520, 44), (544, 102)),
    ]
    calligraphic_stroke(p, cubics_e, rx=34, ry=22, samples_per_seg=10)
    oe_right = 522 + (34 * style.stroke_rx_scale if style.bold else 34)
    h_rect(p, 306, 258, oe_right, 302)
    g["\u0153"] = p

    # French Œ (U+0152)
    p = recording()
    modulated_ring(p, 48, -OVER, 344, CAP + OVER, w_vert=68, w_horiz=48, k_out=0.59, k_in=0.56)
    serif_stem(p, 318, 0, CAP, width=70)
    serif_bar(p, 318, 544, CAP - 24, thick=48, right_down=96, tip_w=34)
    serif_bar(p, 318, 498, 372, thick=44, right_up=50, right_down=50, tip_w=30, slant=4)
    serif_bar(p, 318, 550, 24, thick=48, right_up=100, tip_w=34)
    g["\u0152"] = p

    # Norwegian/Danish Ø / ø
    p = recording()
    base_glyphs["O"].replay(p)
    segment(p, (104, -36), (496, 736), 48)
    g["\u00d8"] = p

    p = recording()
    base_glyphs["o"].replay(p)
    segment(p, (124, -46), (476, 546), 44)
    g["\u00f8"] = p

    # German Eszett ß (U+00DF) — split cleanly at waist for zero kink!
    p = recording()
    serif_stem(p, 152, 0, 555, width=78, bot_l=66, bot_r=68)
    cubics_top = [
        ((152, 540), (152, 676), (222, 728), (318, 728)),
        ((318, 728), (416, 728), (460, 666), (460, 578)),
        ((460, 578), (460, 484), (398, 422), (288, 404)),
    ]
    calligraphic_stroke(p, cubics_top, rx=40, ry=23, samples_per_seg=10)
    cubics_bot = [
        ((288, 404), (434, 384), (494, 304), (494, 188)),
        ((494, 188), (494, 62), (422, 10), (336, 10)),
        ((336, 10), (284, 10), (248, 28), (226, 56)),
    ]
    calligraphic_stroke(p, cubics_bot, rx=42, ry=24, samples_per_seg=10)
    g["\u00df"] = p

    # German Capital ẞ (U+1E9E) — split cleanly at waist!
    p = recording()
    serif_stem(p, 134, 0, 520, width=82, bot_l=66, bot_r=68)
    cubics_top = [
        ((134, 505), (134, 646), (208, 696), (320, 696)),
        ((320, 696), (428, 696), (480, 636), (480, 548)),
        ((480, 548), (480, 466), (422, 406), (312, 388)),
    ]
    calligraphic_stroke(p, cubics_top, rx=41, ry=24, samples_per_seg=10)
    cubics_bot = [
        ((312, 388), (456, 366), (512, 282), (512, 174)),
        ((512, 174), (512, 56), (436, 12), (336, 12)),
        ((336, 12), (274, 12), (240, 26), (218, 52)),
    ]
    calligraphic_stroke(p, cubics_bot, rx=43, ry=24, samples_per_seg=10)
    g["\u1e9e"] = p

    # Icelandic/Faroese eth ð & Eth Ð
    p = recording()
    base_glyphs["D"].replay(p)
    h_rect(p, 48, 344, 296, 392)
    g["\u00d0"] = p

    p = recording()
    modulated_ring(p, 96, -OVER, 494, 434, w_vert=78, w_horiz=44, k_out=0.59, k_in=0.56)
    cubics = [
        ((454, 224), (456, 444), (376, 610), (192, 704)),
    ]
    calligraphic_stroke(p, cubics, rx=38, ry=23)
    segment(p, (232, 514), (476, 672), 42)
    g["\u00f0"] = p

    # Icelandic thorn Þ & þ
    p = recording()
    serif_stem(p, 158, 0, CAP, width=STEM_U, top_l=76, top_r=76, bot_l=76, bot_r=76)
    _d_bowl(p, 158, 174, 546, 514, w_vert=84, w_horiz=48, k=0.59)
    g["\u00de"] = p

    p = recording()
    serif_stem(p, 146, DESC, ASC, width=STEM_L, top_l=72, bot_l=72, bot_r=78, top_flag_slope=26)
    _side_bowl(p, 146, -OVER, XH + OVER, 506, side="right", w_vert=82, w_horiz=46)
    g["\u00fe"] = p

    # Eng Ŋ & ŋ (exact flush hook width!)
    p = recording()
    base_glyphs["N"].replay(p)
    cubics = [
        ((472, 20), (472, -135), (416, -205), (324, -205)),
    ]
    calligraphic_stroke(p, cubics, rx=32, ry=23)
    ellipse(p, 326, -184, 34, 34)
    g["\u014a"] = p

    p = recording()
    serif_stem(p, 146, 0, XH, width=STEM_L, top_l=70, bot_l=68, bot_r=60)
    _arch_shoulder_with_stem(p, 146, 452, XH + OVER, w_stem=STEM_L, w_arch=44, y_join=364, bot_l=0, bot_r=0)
    cubics = [
        ((452, 16), (452, -162), (398, -214), (312, -214)),
    ]
    calligraphic_stroke(p, cubics, rx=40, ry=23, width_fn=lambda s: 1.0 - 0.16 * s)
    ellipse(p, 314, -190, 36, 35)
    g["\u014b"] = p

    # Long s ſ (crisp left-only historical spur!)
    p = recording()
    serif_stem(p, 274, 0, 560, width=STEM_L, bot_l=118, bot_r=134)
    cubics = [
        ((274, 540), (274, 672), (332, 728), (420, 728)),
        ((420, 728), (460, 728), (482, 708), (486, 682)),
    ]
    calligraphic_stroke(p, cubics, rx=40, ry=24, width_fn=lambda s: 1.0 - 0.22 * s)
    ellipse(p, 478, 678, 34, 34)
    h_rect(p, 118, 454, 282, 498)
    g["\u017f"] = p

    # Florin / script f ƒ
    p = recording()
    cubics = [
        ((464, 682), (442, 726), (392, 730), (344, 704)),
        ((344, 704), (308, 684), (294, 520), (288, 250)),
        ((288, 250), (282, -20), (266, -184), (222, -206)),
        ((222, -206), (174, -228), (132, -216), (120, -182)),
    ]
    calligraphic_stroke(p, cubics, rx=39, ry=24, samples_per_seg=10)
    ellipse(p, 454, 676, 36, 36)
    ellipse(p, 130, -176, 36, 36)
    h_rect(p, 144, 454, 446, 498)
    g["\u0192"] = p

    # Polish Ł / ł
    p = recording()
    base_glyphs["L"].replay(p)
    segment(p, (58, 286), (314, 442), 46)
    g["\u0141"] = p

    p = recording()
    base_glyphs["l"].replay(p)
    segment(p, (164, 276), (446, 456), 44)
    g["\u0142"] = p

    # Vietnamese / Croatian Đ / đ
    p = recording()
    base_glyphs["D"].replay(p)
    h_rect(p, 48, 344, 296, 392)
    g["\u0110"] = p

    p = recording()
    base_glyphs["d"].replay(p)
    h_rect(p, 326, 566, 548, 612)
    g["\u0111"] = p

    # Maltese Ħ / ħ
    p = recording()
    base_glyphs["H"].replay(p)
    h_rect(p, 62, 548, 538, 594)
    g["\u0126"] = p

    p = recording()
    base_glyphs["h"].replay(p)
    h_rect(p, 58, 574, 344, 620)
    g["\u0127"] = p

    return g


def build_all_latin():
    style = current_style()
    glyphs = {}
    glyphs.update(build_uppercase())
    glyphs.update(build_digits())
    if style.italic:
        from glyphs_italic import build_italic_lowercase, build_italic_special_core
        glyphs.update(build_italic_lowercase())
        glyphs.update(build_special_core_latin(glyphs))
        glyphs.update(build_italic_special_core(glyphs))
    else:
        glyphs.update(build_lowercase())
        glyphs.update(build_special_core_latin(glyphs))
    return glyphs
