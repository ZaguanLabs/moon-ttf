from fontTools.misc.transform import Transform

from drawing import (
    ADVANCE,
    ASC,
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
    current_style,
    diagonal_bar,
    ellipse,
    h_rect,
    horiz_serif,
    modulated_ring,
    polygon,
    recording,
    rectangle,
    serif_bar,
    serif_stem,
    transformed,
)
from glyphs_latin import _arch_shoulder_with_stem, _c_curve, _s_curve, _side_bowl

# Default `liga` stays coding-only so prose and identifiers (e.g. `stig`, `const`, `first`)
# never mutate into letter ligatures unless the user explicitly opts in via `dlig`/`hlig`.
TYPO_LIGA_SEQUENCES = []

# Discretionary typographic ligatures (opt-in `dlig`, off by default)
DISCRETIONARY_LIGATURES = [
    "ffi", "ffl", "ff", "fi", "fl", "ft", "fj",
    "ffb", "ffh", "ffk", "fb", "fh", "fk",
    "ct", "sp", "st", "Th", "Qu", "tt",
]

# Historical ligatures (opt-in `hlig`, off by default)
HISTORICAL_LIGATURES = [
    "\u017f\u017fi", "\u017f\u017fl", "\u017f\u017f",
    "\u017ft", "\u017fi", "\u017fl", "\u017fs",
    "st", "ct", "sp", "Th", "Qu",
]

ALL_TYPO_LIGATURES = sorted(
    set(TYPO_LIGA_SEQUENCES) | set(DISCRETIONARY_LIGATURES) | set(HISTORICAL_LIGATURES),
    key=lambda seq: (-len(seq), seq),
)


def _draw_t_body(pen, cx, draw_bar=True, bar_x0=None, bar_x1=None, w=78, foot_reach=234):
    """Draw a clean serif `t` stem + curved foot centered at stem `cx`."""
    style = current_style()
    w_eff = w * (1.26 if w <= 70 else 1.33) if style.bold else w
    half = w_eff / 2.0
    pb = PathBuilder(pen)
    pb.move(cx + half - 10, 650)
    pb.line(cx + half, 650)
    pb.line(cx + half, 120)
    pb.line(cx - half, 120)
    pb.line(cx - half, 514)
    pb.qcurve((cx - half + 22, 560), (cx + half - 10, 650))
    pb.close(clockwise=True)
    if draw_bar:
        bx0 = cx - 158 if bar_x0 is None else bar_x0
        bx1 = cx + 238 if bar_x1 is None else bar_x1
        h_rect(pen, bx0, 454, bx1, 498)
    f_mid = foot_reach * 0.53
    cubics = [
        ((cx, 140), (cx, 44), (cx + foot_reach * 0.20, 12), (cx + f_mid, 12)),
        ((cx + f_mid, 12), (cx + foot_reach * 0.76, 12), (cx + foot_reach * 0.91, 30), (cx + foot_reach, 62)),
    ]
    calligraphic_stroke(pen, cubics, rx=w / 2.0, ry=23, width_fn=lambda s: 1.0 - 0.22 * s)


def _f_arch_to_ball(pen, x_f, x_ball, y_peak=738, y_ball=678, ball_r=34, w=STEM_L):
    """Draw the arching top hook of `f` / `ſ` from stem `x_f` to terminal `(x_ball, y_ball)`."""
    mid = x_f + (x_ball - x_f) * 0.56
    cubics = [
        ((x_f, 540), (x_f, y_peak - 52), (x_f + (mid - x_f) * 0.48, y_peak), (mid, y_peak)),
        ((mid, y_peak), (x_ball - (x_ball - mid) * 0.25, y_peak), (x_ball + 8, y_peak - 24), (x_ball + 6, y_ball + 4)),
    ]
    calligraphic_stroke(pen, cubics, rx=w / 2.0, ry=24, width_fn=lambda s: 1.0 - 0.22 * s, samples_per_seg=10)
    ellipse(pen, x_ball, y_ball, ball_r, ball_r)


def _f_arch_to_dot(pen, x_f, x_dot, y_peak=744, y_dot=656, dot_r=45, w=STEM_L):
    """Draw the classic `fi` / `ffi` / `fj` arch sweeping seamlessly into the fused i/j dot."""
    span = x_dot - x_f
    mid = x_f + span * 0.54
    cubics = [
        ((x_f, 540), (x_f, y_peak - 54), (x_f + span * 0.22, y_peak), (mid, y_peak)),
        ((mid, y_peak), (x_dot - span * 0.16, y_peak), (x_dot + 8, y_peak - 32), (x_dot + 4, y_dot + 8)),
    ]
    calligraphic_stroke(pen, cubics, rx=w / 2.0, ry=23, width_fn=lambda s: 1.0 - 0.28 * s, samples_per_seg=10)
    ellipse(pen, x_dot, y_dot, dot_r, dot_r + 1)


def _f_arch_to_ascender(pen, x_f, x_target, y_peak=744, y_target=722, w=STEM_L):
    """Draw the classic `fl` / `ffl` / `fb` / `fh` / `fk` bridge arch into an ascender stem."""
    span = x_target - x_f
    mid = x_f + span * 0.50
    cubics = [
        ((x_f, 540), (x_f, y_peak - 54), (x_f + span * 0.22, y_peak), (mid, y_peak)),
        ((mid, y_peak), (x_target - span * 0.22, y_peak), (x_target - 18, y_target + 14), (x_target, y_target - 18)),
    ]
    calligraphic_stroke(pen, cubics, rx=w / 2.0, ry=23, width_fn=lambda s: 1.0 - 0.18 * s, samples_per_seg=10)


def _draw_double_f_stems(pen, x1, x2, long_s=False, cross_end=None):
    """Draw twin stems + continuous crossbar (or left spurs for long-s) of ff/ffi/ffl."""
    serif_stem(pen, x1, 0, 560, width=STEM_L, bot_l=114, bot_r=116)
    serif_stem(pen, x2, 0, 560, width=STEM_L, bot_l=116, bot_r=122)
    # First f arches slightly lower and tucks cleanly beside the second f's rising arch
    _f_arch_to_ball(pen, x1, x1 + 224, y_peak=718, y_ball=670, ball_r=31, w=STEM_L)
    if long_s:
        h_rect(pen, x1 - 158, 454, x1 + 8, 498)
        h_rect(pen, x2 - 154, 454, x2 + 8, 498)
    else:
        ce = (x2 + 216) if cross_end is None else cross_end
        h_rect(pen, x1 - 158, 454, ce, 498)


def _arch_crown(pen, x0, y0, x1, y1, peak_y=704, rx=18, ry=18):
    """Refined calligraphic historical arch sweeping organically from s/c finial to t/p."""
    mid_x = x0 + (x1 - x0) * 0.50
    cubics = [
        ((x0, y0), (x0 + (mid_x - x0) * 0.14, peak_y - 24), (mid_x - (mid_x - x0) * 0.44, peak_y), (mid_x, peak_y)),
        ((mid_x, peak_y), (mid_x + (x1 - mid_x) * 0.56, peak_y), (x1 - (x1 - mid_x) * 0.16, y1 + 34), (x1, y1)),
    ]
    calligraphic_stroke(
        pen, cubics, rx=rx, ry=ry,
        width_fn=lambda s: 0.76 + 0.28 * (1.0 - abs(2.0 * s - 1.0)),
        samples_per_seg=10,
    )


def typo_ligature_glyph(sequence, base_glyphs):
    """Build a multi-cell monospace typographic or historical ligature (exact len * 600 advance).

    Outer stems sit close to their natural monospace cell centers so surrounding words
    flow evenly without awkward white gaps on either side of the ligature.
    """
    pen = recording()

    # ------------------------------------------------------------------
    # Standard f-ligatures & long-s ligatures
    # ------------------------------------------------------------------
    if sequence in ("fi", "\u017fi"):
        long_s = sequence.startswith("\u017f")
        xf, xi = 304, 896
        serif_stem(pen, xf, 0, 560, width=STEM_L, bot_l=118, bot_r=126)
        _f_arch_to_dot(pen, xf, xi, y_peak=744, y_dot=656, dot_r=45)
        h_rect(pen, xf - 160, 454, (xf + 8) if long_s else (xf + 216), 498)
        serif_stem(pen, xi, 0, XH, width=STEM_L, top_l=102, bot_l=118, bot_r=118)

    elif sequence in ("fl", "\u017fl"):
        long_s = sequence.startswith("\u017f")
        xf, xl = 304, 896
        serif_stem(pen, xf, 0, 560, width=STEM_L, bot_l=118, bot_r=126)
        _f_arch_to_ascender(pen, xf, xl, y_peak=744, y_target=722)
        h_rect(pen, xf - 160, 454, (xf + 8) if long_s else (xf + 226), 498)
        serif_stem(pen, xl, 0, ASC, width=STEM_L, top_l=0, bot_l=118, bot_r=118)

    elif sequence in ("ff", "\u017f\u017f"):
        long_s = sequence.startswith("\u017f")
        x1, x2 = 304, 888
        _draw_double_f_stems(pen, x1, x2, long_s=long_s)
        _f_arch_to_ball(pen, x2, x2 + 216, y_peak=744, y_ball=680, ball_r=34)

    elif sequence in ("ffi", "\u017f\u017fi"):
        long_s = sequence.startswith("\u017f")
        x1, x2, xi = 304, 896, 1492
        _draw_double_f_stems(pen, x1, x2, long_s=long_s, cross_end=x2 + 216)
        _f_arch_to_dot(pen, x2, xi, y_peak=744, y_dot=656, dot_r=45)
        serif_stem(pen, xi, 0, XH, width=STEM_L, top_l=102, bot_l=118, bot_r=118)

    elif sequence in ("ffl", "\u017f\u017fl"):
        long_s = sequence.startswith("\u017f")
        x1, x2, xl = 304, 896, 1494
        _draw_double_f_stems(pen, x1, x2, long_s=long_s, cross_end=x2 + 226)
        _f_arch_to_ascender(pen, x2, xl, y_peak=744, y_target=722)
        serif_stem(pen, xl, 0, ASC, width=STEM_L, top_l=0, bot_l=118, bot_r=118)

    elif sequence in ("ft", "\u017ft"):
        long_s = sequence.startswith("\u017f")
        xf, xt = 306, 852
        serif_stem(pen, xf, 0, 560, width=STEM_L, bot_l=118, bot_r=124)
        if long_s:
            _f_arch_to_ascender(pen, xf, xt + 28, y_peak=744, y_target=654)
            h_rect(pen, xf - 158, 454, xf + 10, 498)
            _draw_t_body(pen, xt, draw_bar=True, bar_x0=xt - 144, bar_x1=xt + 238)
        else:
            _f_arch_to_ball(pen, xf, xf + 224, y_peak=742, y_ball=678, ball_r=34)
            _draw_t_body(pen, xt, draw_bar=False)
            h_rect(pen, xf - 160, 454, xt + 238, 498)

    elif sequence == "fj":
        xf, xj = 304, 962
        serif_stem(pen, xf, 0, 560, width=STEM_L, bot_l=118, bot_r=126)
        _f_arch_to_dot(pen, xf, xj, y_peak=744, y_dot=656, dot_r=45)
        h_rect(pen, xf - 160, 454, xf + 216, 498)
        serif_stem(pen, xj, 0, XH, width=STEM_L, top_l=106)
        cubics = [
            ((xj, 16), (xj, -146), (xj - 52, -214), (xj - 154, -214)),
            ((xj - 154, -214), (xj - 206, -214), (xj - 232, -194), (xj - 238, -168)),
        ]
        calligraphic_stroke(pen, cubics, rx=40, ry=23, width_fn=lambda s: 1.0 - 0.16 * s)
        ellipse(pen, xj - 228, -168, 36, 36)

    elif sequence == "\u017fs":
        xf = 302
        serif_stem(pen, xf, 0, 560, width=STEM_L, bot_l=118, bot_r=124)
        _f_arch_to_ball(pen, xf, xf + 218, y_peak=742, y_ball=678, ball_r=34)
        h_rect(pen, xf - 158, 454, xf + 10, 498)
        transformed(base_glyphs["s"], Transform(1, 0, 0, 1, 580, 0)).replay(pen)

    # ------------------------------------------------------------------
    # Classic arched serif ligatures: st, ct, sp (gentle +/-20u balance for word flow!)
    # ------------------------------------------------------------------
    elif sequence == "st":
        transformed(base_glyphs["s"], Transform(1, 0, 0, 1, 20, 0)).replay(pen)
        xt = 600 + 257 - 20  # 837
        _draw_t_body(pen, xt, draw_bar=True, bar_x0=xt - 152, bar_x1=xt + 238)
        _arch_crown(pen, 506, 492, xt + 28, 646, peak_y=704, rx=18, ry=18)

    elif sequence == "ct":
        transformed(base_glyphs["c"], Transform(1, 0, 0, 1, 20, 0)).replay(pen)
        xt = 600 + 257 - 20  # 837
        _draw_t_body(pen, xt, draw_bar=True, bar_x0=xt - 152, bar_x1=xt + 238)
        _arch_crown(pen, 514, 492, xt + 28, 646, peak_y=704, rx=18, ry=18)

    elif sequence == "sp":
        transformed(base_glyphs["s"], Transform(1, 0, 0, 1, 20, 0)).replay(pen)
        transformed(base_glyphs["p"], Transform(1, 0, 0, 1, 580, 0)).replay(pen)
        _arch_crown(pen, 506, 492, 712, 494, peak_y=620, rx=18, ry=18)

    # ------------------------------------------------------------------
    # Editorial & historical book ligatures: Th, Qu, tt, fb/fh/fk, ffb/ffh/ffk
    # ------------------------------------------------------------------
    elif sequence == "Th":
        # Seamless sweeping bridge from T's right horizontal arm into h's tall ascender!
        serif_stem(pen, 316, 0, CAP, width=86, bot_l=106, bot_r=106)
        serif_bar(pen, 84, 530, CAP - BAR_U / 2, thick=BAR_U, left_down=110, tip_w=38)
        xh = 738
        cubics = [
            ((500, CAP - BAR_U / 2), (602, CAP - BAR_U / 2), (674, 692), (xh, 722)),
        ]
        calligraphic_stroke(pen, cubics, rx=25, ry=25, samples_per_seg=10)
        serif_stem(pen, xh, 0, ASC, width=STEM_L, top_l=0, bot_l=60, bot_r=58)
        _arch_shoulder_with_stem(pen, xh, xh + 300, XH + OVER, w_stem=STEM_L, w_arch=44, y_join=364, bot_l=58, bot_r=60)

    elif sequence == "Qu":
        # Q's calligraphic tail sweeps gracefully underneath u without crowding the next glyph!
        modulated_ring(pen, 78, -OVER, 554, CAP + OVER, w_vert=88, w_horiz=50, k_out=0.60, k_in=0.57)
        cubics = [
            ((248, 34), (290, -110), (456, -158), (684, -158)),
            ((684, -158), (864, -158), (992, -138), (1048, -84)),
        ]
        calligraphic_stroke(
            pen, cubics, rx=34, ry=26,
            width_fn=lambda s: 0.72 + 0.34 * (1.0 - abs(2.0 * s - 0.9)),
            samples_per_seg=10,
        )
        transformed(base_glyphs["u"], Transform(1, 0, 0, 1, 586, 0)).replay(pen)

    elif sequence == "tt":
        x1, x2 = 278, 838
        _draw_t_body(pen, x1, draw_bar=False)
        _draw_t_body(pen, x2, draw_bar=False)
        h_rect(pen, x1 - 156, 454, x2 + 238, 498)

    elif sequence in ("fb", "fh", "fk"):
        xf = 304
        serif_stem(pen, xf, 0, 560, width=STEM_L, bot_l=118, bot_r=120)
        h_rect(pen, xf - 160, 454, xf + 216, 498)
        second = sequence[1]
        x2 = 740
        _f_arch_to_ascender(pen, xf, x2, y_peak=744, y_target=722)
        if second == "b":
            serif_stem(pen, x2, 0, ASC, width=STEM_L, top_l=0)
            _side_bowl(pen, x2, -OVER, XH + OVER, x2 + 392, side="right", w_vert=82, w_horiz=46)
        elif second == "h":
            serif_stem(pen, x2, 0, ASC, width=STEM_L, top_l=0, bot_l=60, bot_r=58)
            _arch_shoulder_with_stem(pen, x2, x2 + 300, XH + OVER, w_stem=STEM_L, w_arch=44, y_join=364, bot_l=58, bot_r=60)
        else:  # fk
            serif_stem(pen, x2, 0, ASC, width=STEM_L, top_l=0, bot_l=64, bot_r=64)
            diagonal_bar(pen, x2 + 38, 224, x2 + 312, XH, 56)
            horiz_serif(pen, x2 + 312, XH, 58, 58, h=40, up=False)
            diagonal_bar(pen, x2 + 104, 294, x2 + 336, 0, 82)
            horiz_serif(pen, x2 + 336, 0, 66, 62, h=40, up=True)

    elif sequence in ("ffb", "ffh", "ffk"):
        x1, x2 = 304, 888
        _draw_double_f_stems(pen, x1, x2, long_s=False, cross_end=x2 + 210)
        second = sequence[2]
        x3 = 1338
        _f_arch_to_ascender(pen, x2, x3, y_peak=744, y_target=722)
        if second == "b":
            serif_stem(pen, x3, 0, ASC, width=STEM_L, top_l=0)
            _side_bowl(pen, x3, -OVER, XH + OVER, x3 + 392, side="right", w_vert=82, w_horiz=46)
        elif second == "h":
            serif_stem(pen, x3, 0, ASC, width=STEM_L, top_l=0, bot_l=60, bot_r=58)
            _arch_shoulder_with_stem(pen, x3, x3 + 300, XH + OVER, w_stem=STEM_L, w_arch=44, y_join=364, bot_l=58, bot_r=60)
        else:  # ffk
            serif_stem(pen, x3, 0, ASC, width=STEM_L, top_l=0, bot_l=64, bot_r=64)
            diagonal_bar(pen, x3 + 38, 224, x3 + 312, XH, 56)
            horiz_serif(pen, x3 + 312, XH, 58, 58, h=40, up=False)
            diagonal_bar(pen, x3 + 104, 294, x3 + 336, 0, 82)
            horiz_serif(pen, x3 + 336, 0, 66, 62, h=40, up=True)

    return pen


def build_unicode_presentation_ligatures(base_glyphs):
    """Build crisp 600-unit single-cell Unicode Alphabetic Presentation Forms U+FB00..U+FB06.

    ﬀ (U+FB00), ﬁ (U+FB01), ﬂ (U+FB02), ﬃ (U+FB03), ﬄ (U+FB04), ﬅ (U+FB05), ﬆ (U+FB06)
    All strictly bounded inside 0..600 horizontal cell with sturdy optical stems.
    """
    g = {}

    # U+FB00 ﬀ (ff)
    p = recording()
    w = 64
    serif_stem(p, 152, 0, 560, width=w, bot_l=64, bot_r=56)
    serif_stem(p, 412, 0, 560, width=w, bot_l=56, bot_r=68)
    _f_arch_to_ball(p, 152, 316, y_peak=712, y_ball=668, ball_r=26, w=w)
    _f_arch_to_ball(p, 412, 544, y_peak=740, y_ball=682, ball_r=28, w=w)
    h_rect(p, 72, 454, 536, 496)
    g["\ufb00"] = p

    # U+FB01 ﬁ (fi)
    p = recording()
    w = 68
    serif_stem(p, 166, 0, 560, width=w, bot_l=72, bot_r=64)
    _f_arch_to_dot(p, 166, 434, y_peak=740, y_dot=656, dot_r=38, w=w)
    h_rect(p, 78, 454, 304, 496)
    serif_stem(p, 434, 0, XH, width=w, top_l=60, bot_l=68, bot_r=76)
    g["\ufb01"] = p

    # U+FB02 ﬂ (fl)
    p = recording()
    w = 68
    serif_stem(p, 166, 0, 560, width=w, bot_l=72, bot_r=64)
    _f_arch_to_ascender(p, 166, 434, y_peak=740, y_target=720, w=w)
    h_rect(p, 78, 454, 316, 496)
    serif_stem(p, 434, 0, ASC, width=w, top_l=0, bot_l=68, bot_r=76)
    g["\ufb02"] = p

    # U+FB03 ﬃ (ffi)
    p = recording()
    w = 56
    serif_stem(p, 108, 0, 550, width=w, bot_l=48, bot_r=42)
    serif_stem(p, 294, 0, 550, width=w, bot_l=40, bot_r=42)
    serif_stem(p, 492, 0, XH, width=w, top_l=42, bot_l=44, bot_r=52)
    _f_arch_to_ball(p, 108, 226, y_peak=708, y_ball=666, ball_r=22, w=w)
    _f_arch_to_dot(p, 294, 492, y_peak=740, y_dot=656, dot_r=33, w=w)
    h_rect(p, 46, 454, 396, 494)
    g["\ufb03"] = p

    # U+FB04 ﬄ (ffl)
    p = recording()
    w = 56
    serif_stem(p, 108, 0, 550, width=w, bot_l=48, bot_r=42)
    serif_stem(p, 294, 0, 550, width=w, bot_l=40, bot_r=42)
    serif_stem(p, 494, 0, ASC, width=w, top_l=0, bot_l=44, bot_r=52)
    _f_arch_to_ball(p, 108, 226, y_peak=708, y_ball=666, ball_r=22, w=w)
    _f_arch_to_ascender(p, 294, 494, y_peak=740, y_target=720, w=w)
    h_rect(p, 46, 454, 404, 494)
    g["\ufb04"] = p

    # U+FB05 ﬅ (ſt) — compact foot strictly inside 0..600!
    p = recording()
    w = 64
    serif_stem(p, 156, 0, 560, width=w, bot_l=68, bot_r=64)
    _f_arch_to_ascender(p, 156, 418, y_peak=740, y_target=654, w=w)
    h_rect(p, 70, 454, 168, 496)
    _draw_t_body(p, 398, draw_bar=True, bar_x0=296, bar_x1=546, w=w, foot_reach=148)
    g["\ufb05"] = p

    # U+FB06 ﬆ (st) — compact foot strictly inside 0..600!
    p = recording()
    _s_curve(p, 36, 298, -OVER, XH + OVER, w_spine=64, w_arch=40, upper_inset=8)
    _draw_t_body(p, 404, draw_bar=True, bar_x0=310, bar_x1=552, w=64, foot_reach=148)
    _arch_crown(pen=p, x0=272, y0=490, x1=426, y1=644, peak_y=704, rx=16, ry=16)
    g["\ufb06"] = p

    return g
