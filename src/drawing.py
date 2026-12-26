from dataclasses import dataclass
from math import cos, hypot, pi, sin, tan, radians

from fontTools.misc.transform import Transform
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen

# Core Moon typographic metrics (inspired by Sun 12x22 on 1000 UPM / 600 advance)
UPM = 1000
ADVANCE = 600
CAP = 700
XH = 500
ASC = 740
DESC = -230
OVER = 14
AXIS = 300

# Stroke weights & serif proportions (subtle ~1.65:1 vertical-dominant contrast)
STEM_U = 84
STEM_L = 80
BAR_U = 50
BAR_L = 46
SERIF_H = 42
BRACKET = 26
SERIF_EXT = 76

ITALIC_ANGLE_DEG = 10.0
ITALIC_SLOPE = tan(radians(ITALIC_ANGLE_DEG))
ITALIC_PIVOT_Y = 260.0


@dataclass(frozen=True)
class FontStyle:
    slug: str
    style_name: str
    bold: bool = False
    italic: bool = False
    weight_class: int = 400
    fs_selection: int = 0x40
    mac_style: int = 0
    italic_angle: float = 0.0
    slant_slope: float = 0.0
    caret_rise: int = 1
    caret_run: int = 0
    panose_weight: int = 5
    panose_letterform: int = 2
    # Parametric weight multipliers (1.0 in Regular/Italic for bit-exact stability)
    stem_scale: float = 1.0
    bar_scale: float = 1.0
    serif_h_scale: float = 1.0
    serif_ext_scale: float = 1.0
    diag_scale: float = 1.0
    stroke_rx_scale: float = 1.0
    stroke_ry_scale: float = 1.0
    line_scale: float = 1.0
    dot_scale: float = 1.0

    @property
    def filename(self):
        return f"Moon-{self.slug}.ttf"

    @property
    def ps_name(self):
        return f"Moon-{self.slug}"

    @property
    def full_name(self):
        return f"Moon {self.style_name}"


REGULAR_STYLE = FontStyle(
    slug="Regular",
    style_name="Regular",
    bold=False,
    italic=False,
    weight_class=400,
    fs_selection=0x40,
    mac_style=0,
    panose_weight=5,
    panose_letterform=2,
)

BOLD_STYLE = FontStyle(
    slug="Bold",
    style_name="Bold",
    bold=True,
    italic=False,
    weight_class=700,
    fs_selection=0x20,
    mac_style=1,
    panose_weight=8,
    panose_letterform=2,
    stem_scale=1.38,
    bar_scale=1.26,
    serif_h_scale=1.22,
    serif_ext_scale=0.80,
    diag_scale=1.30,
    stroke_rx_scale=1.32,
    stroke_ry_scale=1.20,
    line_scale=1.30,
    dot_scale=1.14,
)

ITALIC_STYLE = FontStyle(
    slug="Italic",
    style_name="Italic",
    bold=False,
    italic=True,
    weight_class=400,
    fs_selection=0x01,
    mac_style=2,
    italic_angle=-ITALIC_ANGLE_DEG,
    slant_slope=ITALIC_SLOPE,
    caret_rise=1000,
    caret_run=round(1000 * ITALIC_SLOPE),
    panose_weight=5,
    panose_letterform=9,
)

BOLD_ITALIC_STYLE = FontStyle(
    slug="BoldItalic",
    style_name="Bold Italic",
    bold=True,
    italic=True,
    weight_class=700,
    fs_selection=0x21,
    mac_style=3,
    italic_angle=-ITALIC_ANGLE_DEG,
    slant_slope=ITALIC_SLOPE,
    caret_rise=1000,
    caret_run=round(1000 * ITALIC_SLOPE),
    panose_weight=8,
    panose_letterform=9,
    stem_scale=1.38,
    bar_scale=1.26,
    serif_h_scale=1.22,
    serif_ext_scale=0.80,
    diag_scale=1.30,
    stroke_rx_scale=1.32,
    stroke_ry_scale=1.20,
    line_scale=1.30,
    dot_scale=1.14,
)

ALL_STYLES = (REGULAR_STYLE, BOLD_STYLE, ITALIC_STYLE, BOLD_ITALIC_STYLE)

_CURRENT_STYLE = REGULAR_STYLE


def current_style():
    return _CURRENT_STYLE


def set_style(style):
    global _CURRENT_STYLE
    _CURRENT_STYLE = style
    return style


def recording():
    return RecordingPen()


def _cubic_point(p0, p1, p2, p3, t):
    mt = 1.0 - t
    mt2 = mt * mt
    t2 = t * t
    return (
        mt2 * mt * p0[0] + 3 * mt2 * t * p1[0] + 3 * mt * t2 * p2[0] + t2 * t * p3[0],
        mt2 * mt * p0[1] + 3 * mt2 * t * p1[1] + 3 * mt * t2 * p2[1] + t2 * t * p3[1],
    )


def _cubic_deriv(p0, p1, p2, p3, t):
    mt = 1.0 - t
    dx = 3 * mt * mt * (p1[0] - p0[0]) + 6 * mt * t * (p2[0] - p1[0]) + 3 * t * t * (p3[0] - p2[0])
    dy = 3 * mt * mt * (p1[1] - p0[1]) + 6 * mt * t * (p2[1] - p1[1]) + 3 * t * t * (p3[1] - p2[1])
    return dx, dy


class PathBuilder:
    """Fluent cubic Bezier contour builder with automatic winding enforcement."""

    def __init__(self, pen):
        self.pen = pen
        self._start = None
        self._segments = []  # list of ("line", (p1,)) or ("curve", (c1, c2, p1))

    def move(self, x, y):
        self._start = (float(x), float(y))
        self._segments = []
        return self

    def line(self, x, y):
        pt = (float(x), float(y))
        prev = self._current()
        if hypot(pt[0] - prev[0], pt[1] - prev[1]) > 1e-4:
            self._segments.append(("line", (pt,)))
        return self

    def curve(self, c1, c2, p1):
        self._segments.append((
            "curve",
            ((float(c1[0]), float(c1[1])), (float(c2[0]), float(c2[1])), (float(p1[0]), float(p1[1]))),
        ))
        return self

    def qcurve(self, c, p1):
        p0 = self._current()
        c = (float(c[0]), float(c[1]))
        p1 = (float(p1[0]), float(p1[1]))
        c1 = (p0[0] + 2.0 / 3.0 * (c[0] - p0[0]), p0[1] + 2.0 / 3.0 * (c[1] - p0[1]))
        c2 = (p1[0] + 2.0 / 3.0 * (c[0] - p1[0]), p1[1] + 2.0 / 3.0 * (c[1] - p1[1]))
        return self.curve(c1, c2, p1)

    def _current(self):
        if not self._segments:
            return self._start
        return self._segments[-1][1][-1]

    def _signed_area(self):
        pts = [self._start]
        cur = self._start
        for kind, data in self._segments:
            if kind == "line":
                pts.append(data[0])
                cur = data[0]
            else:
                c1, c2, p1 = data
                for step in range(1, 9):
                    pts.append(_cubic_point(cur, c1, c2, p1, step / 8.0))
                cur = p1
        if hypot(cur[0] - self._start[0], cur[1] - self._start[1]) > 1e-4:
            pts.append(self._start)
        area = 0.0
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            area += x1 * y2 - x2 * y1
        return 0.5 * area

    def close(self, clockwise=True):
        if self._start is None or not self._segments:
            return self.pen
        cur = self._current()
        if hypot(cur[0] - self._start[0], cur[1] - self._start[1]) > 1e-3:
            self._segments.append(("line", (self._start,)))
        area = self._signed_area()
        # In standard Y-up coordinates, area < 0 is clockwise, area > 0 is CCW
        is_cw = area < 0
        if is_cw != clockwise:
            rev = []
            prev_pts = [self._start]
            for _, data in self._segments:
                prev_pts.append(data[-1])
            for idx in range(len(self._segments) - 1, -1, -1):
                kind, data = self._segments[idx]
                p_prev = prev_pts[idx]
                if kind == "line":
                    rev.append(("line", (p_prev,)))
                else:
                    c1, c2, _ = data
                    rev.append(("curve", (c2, c1, p_prev)))
            start = prev_pts[-1]
            segs = rev
        else:
            start = self._start
            segs = self._segments

        self.pen.moveTo(start)
        for kind, data in segs:
            if kind == "line":
                self.pen.lineTo(data[0])
            else:
                self.pen.curveTo(*data)
        self.pen.closePath()
        self._start = None
        self._segments = []
        return self.pen


def polygon(pen, points, clockwise=True):
    points = [(float(x), float(y)) for x, y in points]
    if len(points) < 3:
        return pen
    area = sum(
        x1 * y2 - x2 * y1
        for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1])
    )
    if (clockwise and area > 0) or (not clockwise and area < 0):
        points.reverse()
    pen.moveTo(points[0])
    for point in points[1:]:
        pen.lineTo(point)
    pen.closePath()
    return pen


def rectangle(pen, x0, y0, x1, y1, clockwise=True):
    if x0 > x1:
        x0, x1 = x1, x0
    if y0 > y1:
        y0, y1 = y1, y0
    return polygon(pen, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], clockwise=clockwise)


def h_rect(pen, x0, y0, x1, y1, scale=None, anchor="center"):
    """Horizontal bar rectangle that thickens vertically in Bold around its anchor."""
    style = _CURRENT_STYLE
    if style.bold:
        if y0 > y1:
            y0, y1 = y1, y0
        s = style.bar_scale if scale is None else scale
        h = (y1 - y0) * s
        if anchor == "top":
            y0 = y1 - h
        elif anchor == "bottom":
            y1 = y0 + h
        else:
            cy = (y0 + y1) / 2.0
            y0, y1 = cy - h / 2.0, cy + h / 2.0
    return rectangle(pen, x0, y0, x1, y1)


def v_rect(pen, x0, y0, x1, y1, scale=None, anchor="center"):
    """Vertical bar rectangle that thickens horizontally in Bold around its anchor."""
    style = _CURRENT_STYLE
    if style.bold:
        if x0 > x1:
            x0, x1 = x1, x0
        s = style.line_scale if scale is None else scale
        w = (x1 - x0) * s
        if anchor == "left":
            x1 = x0 + w
        elif anchor == "right":
            x0 = x1 - w
        else:
            cx = (x0 + x1) / 2.0
            x0, x1 = cx - w / 2.0, cx + w / 2.0
    return rectangle(pen, x0, y0, x1, y1)


def superellipse(pen, cx, cy, rx, ry=None, k=0.585, clockwise=True):
    """Draw a smooth 4-segment cubic superellipse (k=0.5523 circle, ~0.59 refined oval)."""
    ry = rx if ry is None else ry
    pb = PathBuilder(pen)
    pb.move(cx + rx, cy)
    if clockwise:
        pb.curve((cx + rx, cy - k * ry), (cx + k * rx, cy - ry), (cx, cy - ry))
        pb.curve((cx - k * rx, cy - ry), (cx - rx, cy - k * ry), (cx - rx, cy))
        pb.curve((cx - rx, cy + k * ry), (cx - k * rx, cy + ry), (cx, cy + ry))
        pb.curve((cx + k * rx, cy + ry), (cx + rx, cy + k * ry), (cx + rx, cy))
    else:
        pb.curve((cx + rx, cy + k * ry), (cx + k * rx, cy + ry), (cx, cy + ry))
        pb.curve((cx - k * rx, cy + ry), (cx - rx, cy + k * ry), (cx - rx, cy))
        pb.curve((cx - rx, cy - k * ry), (cx - k * rx, cy - ry), (cx, cy - ry))
        pb.curve((cx + k * rx, cy - ry), (cx + rx, cy - k * ry), (cx + rx, cy))
    return pb.close(clockwise=clockwise)


def ellipse(pen, cx, cy, rx, ry=None, clockwise=True, _raw=False):
    ry = rx if ry is None else ry
    style = _CURRENT_STYLE
    if style.bold and not _raw and clockwise and max(rx, ry) <= 65:
        rx = rx * style.dot_scale
        ry = ry * style.dot_scale
    return superellipse(pen, cx, cy, rx, ry, k=0.5522847498307936, clockwise=clockwise)


def modulated_ring(pen, x0, y0, x1, y1, w_vert, w_horiz, k_out=0.59, k_in=0.56):
    """Vertical-stress modulated oval ring (thick sides, refined top/bottom)."""
    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0
    rx = (x1 - x0) / 2.0
    ry = (y1 - y0) / 2.0
    style = _CURRENT_STYLE
    if style.bold:
        vs = 1.26 if w_vert <= 68 else 1.36
        hs = 1.22
        w_vert = min(w_vert * vs, rx * 0.78)
        w_horiz = min(w_horiz * hs, ry * 0.72)
    superellipse(pen, cx, cy, rx, ry, k=k_out, clockwise=True)
    superellipse(pen, cx, cy, max(4.0, rx - w_vert), max(4.0, ry - w_horiz), k=k_in, clockwise=False)
    return pen


def ring(pen, cx, cy, rx, ry, thickness):
    style = _CURRENT_STYLE
    if style.bold:
        thickness = min(thickness * 1.26, min(rx, ry) * 0.62)
    ellipse(pen, cx, cy, rx, ry, clockwise=True, _raw=True)
    ellipse(
        pen,
        cx,
        cy,
        max(1, rx - thickness),
        max(1, ry - thickness),
        clockwise=False,
        _raw=True,
    )
    return pen


def serif_stem(
    pen,
    cx,
    y0,
    y1,
    width=STEM_U,
    top_l=0,
    top_r=0,
    bot_l=0,
    bot_r=0,
    sh=SERIF_H,
    br=BRACKET,
    top_flag_slope=0,
    serif_tip_taper=5,
):
    """Draw ONE unified clockwise vertical stem with smooth bracketed serifs.

    top_flag_slope > 0 creates the classic Sun 12x22 / calligraphic angled top-left
    wedge flag (used on b, d, h, k) where the outer left tip sits slightly lower
    and angles up to the stem apex.
    """
    style = _CURRENT_STYLE
    if style.bold:
        ws = 1.28 if width <= 72 else style.stem_scale
        width = width * ws
        sh = sh * style.serif_h_scale
        top_l = top_l * style.serif_ext_scale
        top_r = top_r * style.serif_ext_scale
        bot_l = bot_l * style.serif_ext_scale
        bot_r = bot_r * style.serif_ext_scale

    xl = cx - width / 2.0
    xr = cx + width / 2.0
    pb = PathBuilder(pen)

    # Trace clockwise starting from top-left apex / top-left serif
    if top_l > 0:
        if top_flag_slope > 0:
            # Angled wedge flag on top-left (classic Sun 12x22 ascender serif)
            pb.move(xl - top_l, y1 - top_flag_slope)
            pb.line(xl + width * 0.25, y1)
            pb.line(xr, y1)
        else:
            pb.move(xl - top_l, y1)
            pb.line(xr + (top_r if top_r > 0 else 0), y1)
    else:
        pb.move(xl, y1)
        pb.line(xr + (top_r if top_r > 0 else 0), y1)

    # Top-right serif down to right stem
    if top_r > 0:
        b = min(br, top_r * 0.75, (y1 - y0) * 0.25)
        h_tip = max(24.0, sh - serif_tip_taper)
        pb.line(xr + top_r, y1 - h_tip)
        pb.line(xr + b, y1 - sh)
        pb.qcurve((xr, y1 - sh), (xr, y1 - sh - b))

    # Right stem down to bottom-right serif
    if bot_r > 0:
        b = min(br, bot_r * 0.75, (y1 - y0) * 0.25)
        h_tip = max(24.0, sh - serif_tip_taper)
        pb.line(xr, y0 + sh + b)
        pb.qcurve((xr, y0 + sh), (xr + b, y0 + sh))
        pb.line(xr + bot_r, y0 + h_tip)
        pb.line(xr + bot_r, y0)
    else:
        pb.line(xr, y0)

    # Bottom edge to bottom-left serif
    if bot_l > 0:
        b = min(br, bot_l * 0.75, (y1 - y0) * 0.25)
        h_tip = max(24.0, sh - serif_tip_taper)
        pb.line(xl - bot_l, y0)
        pb.line(xl - bot_l, y0 + h_tip)
        pb.line(xl - b, y0 + sh)
        pb.qcurve((xl, y0 + sh), (xl, y0 + sh + b))
    else:
        pb.line(xl, y0)

    # Left stem up to top-left serif
    if top_l > 0:
        if top_flag_slope > 0:
            b = min(br, top_l * 0.7, (y1 - y0) * 0.25)
            h_tip = max(24.0, sh - serif_tip_taper)
            y_under = y1 - top_flag_slope - h_tip
            pb.line(xl, y_under - b * 0.8)
            pb.qcurve((xl, y_under), (xl - b * 0.8, y_under))
            pb.line(xl - top_l, y_under)
        else:
            b = min(br, top_l * 0.75, (y1 - y0) * 0.25)
            h_tip = max(24.0, sh - serif_tip_taper)
            pb.line(xl, y1 - sh - b)
            pb.qcurve((xl, y1 - sh), (xl - b, y1 - sh))
            pb.line(xl - top_l, y1 - h_tip)

    return pb.close(clockwise=True)


def serif_bar(
    pen,
    x0,
    x1,
    cy,
    thick=BAR_U,
    left_up=0,
    left_down=0,
    right_up=0,
    right_down=0,
    tip_w=38,
    br=24,
    slant=8,
):
    """Draw ONE unified horizontal bar with optional vertical bracketed end-serifs.

    Used for E, F, L, T, Z, z, 7 arms. `slant` gives subtle classical outward flare.
    """
    style = _CURRENT_STYLE
    if style.bold:
        old_t = thick
        thick = thick * style.bar_scale
        tip_w = tip_w * 1.24
        # Keep top-edge bars (CAP) and bottom-edge bars (0) anchored to CAP/baseline
        if cy > CAP - old_t:
            cy = CAP - thick / 2.0
        elif cy < old_t:
            cy = thick / 2.0
        elif abs(cy - (XH - old_t / 2.0)) < 3.0:
            cy = XH - thick / 2.0

    yb = cy - thick / 2.0
    yt = cy + thick / 2.0
    pb = PathBuilder(pen)

    # Start top-left
    if left_up > 0:
        b = min(br, left_up * 0.7, (x1 - x0) * 0.3)
        pb.move(x0 - slant, yt + left_up)
        pb.line(x0 - slant + tip_w, yt + left_up)
        pb.qcurve((x0 + tip_w, yt), (x0 + tip_w + b, yt))
    else:
        pb.move(x0, yt)

    # Top edge to top-right
    if right_up > 0:
        b = min(br, right_up * 0.7, (x1 - x0) * 0.3)
        pb.line(x1 - tip_w - b, yt)
        pb.qcurve((x1 - tip_w, yt), (x1 + slant - tip_w, yt + right_up))
        pb.line(x1 + slant, yt + right_up)
    else:
        pb.line(x1, yt)

    # Right edge to bottom-right
    if right_down > 0:
        b = min(br, right_down * 0.7, (x1 - x0) * 0.3)
        pb.line(x1 + slant, yb - right_down)
        pb.line(x1 + slant - tip_w, yb - right_down)
        pb.qcurve((x1 - tip_w, yb), (x1 - tip_w - b, yb))
    else:
        pb.line(x1, yb)

    # Bottom edge to bottom-left
    if left_down > 0:
        b = min(br, left_down * 0.7, (x1 - x0) * 0.3)
        pb.line(x0 + tip_w + b, yb)
        pb.qcurve((x0 + tip_w, yb), (x0 - slant + tip_w, yb - left_down))
        pb.line(x0 - slant, yb - left_down)
    else:
        pb.line(x0, yb)

    return pb.close(clockwise=True)


def diagonal_bar(pen, x0, y0, x1, y1, hwidth):
    """Diagonal stroke with horizontal top & bottom cuts and exact horizontal width `hwidth`."""
    style = _CURRENT_STYLE
    if style.bold:
        hwidth = hwidth * style.diag_scale
    hw = hwidth / 2.0
    return polygon(
        pen,
        [(x0 - hw, y0), (x0 + hw, y0), (x1 + hw, y1), (x1 - hw, y1)],
        clockwise=True,
    )


def horiz_serif(pen, cx, y, left_w, right_w, h=SERIF_H, up=True, taper=5):
    """Standalone horizontal bracketed serif cap at baseline (up=True) or cap/x-height (up=False)."""
    style = _CURRENT_STYLE
    if style.bold:
        h = h * style.serif_h_scale
        left_w = left_w * 0.94
        right_w = right_w * 0.94
    x0 = cx - left_w
    x1 = cx + right_w
    pb = PathBuilder(pen)
    if up:
        pb.move(x0, y)
        pb.line(x1, y)
        pb.line(x1, y + h - taper)
        pb.qcurve((cx + right_w * 0.45, y + h), (cx + right_w * 0.25, y + h + 18))
        pb.line(cx - left_w * 0.25, y + h + 18)
        pb.qcurve((cx - left_w * 0.45, y + h), (x0, y + h - taper))
    else:
        pb.move(x0, y)
        pb.line(x1, y)
        pb.line(x1, y - h + taper)
        pb.qcurve((cx + right_w * 0.45, y - h), (cx + right_w * 0.25, y - h - 18))
        pb.line(cx - left_w * 0.25, y - h - 18)
        pb.qcurve((cx - left_w * 0.45, y - h), (x0, y - h + taper))
    return pb.close(clockwise=True)


def _ellipse_support(nx, ny, rx, ry, angle=0.0):
    """Exact Minkowski support offset of an ellipse (rx, ry) rotated by `angle` along unit normal (nx, ny)."""
    if angle != 0.0:
        ca, sa = cos(-angle), sin(-angle)
        lnx = nx * ca - ny * sa
        lny = nx * sa + ny * ca
        denom = hypot(rx * lnx, ry * lny) or 1.0
        lu = (rx * rx * lnx) / denom
        lv = (ry * ry * lny) / denom
        ca2, sa2 = cos(angle), sin(angle)
        return lu * ca2 - lv * sa2, lu * sa2 + lv * ca2
    denom = hypot(rx * nx, ry * ny) or 1.0
    return (rx * rx * nx) / denom, (ry * ry * ny) / denom


def _eval_cubic_list(cubics, s):
    """Evaluate position and unit tangent on a chain of cubic Beziers for s in [0, 1]."""
    n = len(cubics)
    u = s * n
    idx = min(n - 1, max(0, int(u)))
    t = u - idx
    p0, c1, c2, p1 = cubics[idx]
    pt = _cubic_point(p0, c1, c2, p1, t)
    dx, dy = _cubic_deriv(p0, c1, c2, p1, t)
    if hypot(dx, dy) < 1e-6:
        eps = 1e-4 if t < 0.5 else -1e-4
        dx, dy = _cubic_deriv(p0, c1, c2, p1, max(0.0, min(1.0, t + eps)))
    L = hypot(dx, dy) or 1.0
    return pt, (dx / L, dy / L)


def _fit_hermite_cubic(pts, tans):
    """Fit a smooth sequence of cubic Beziers to sampled (point, unit_tangent) pairs."""
    segs = []
    for i in range(len(pts) - 1):
        p0, p1 = pts[i], pts[i + 1]
        t0, t1 = tans[i], tans[i + 1]
        chord = hypot(p1[0] - p0[0], p1[1] - p0[1])
        if chord < 1e-3:
            continue
        dot = max(-1.0, min(1.0, t0[0] * t1[0] + t0[1] * t1[1]))
        alpha = chord / (3.0 if dot > 0.7 else 2.75)
        c1 = (p0[0] + t0[0] * alpha, p0[1] + t0[1] * alpha)
        c2 = (p1[0] - t1[0] * alpha, p1[1] - t1[1] * alpha)
        segs.append((c1, c2, p1))
    return segs


def _sample_envelope(cubics, rx, ry, angle=0.0, width_fn=None, samples_per_seg=8, closed=False):
    n = len(cubics)
    total = n * samples_per_seg
    left_pts, right_pts = [], []
    base_tans = []
    for i in range(total if closed else total + 1):
        s = i / float(total)
        pt, (tx, ty) = _eval_cubic_list(cubics, min(1.0, s))
        scale = 1.0 if width_fn is None else float(width_fn(s))
        ox, oy = _ellipse_support(-ty, tx, rx * scale, ry * scale, angle)
        left_pts.append((pt[0] + ox, pt[1] + oy))
        right_pts.append((pt[0] - ox, pt[1] - oy))
        base_tans.append((tx, ty))

    def compute_tans(pts, is_closed):
        m = len(pts)
        res = []
        for i in range(m):
            if is_closed:
                p_prev = pts[(i - 1) % m]
                p_next = pts[(i + 1) % m]
            else:
                if i == 0:
                    p_prev, p_next = pts[0], pts[1]
                elif i == m - 1:
                    p_prev, p_next = pts[-2], pts[-1]
                else:
                    p_prev, p_next = pts[i - 1], pts[i + 1]
            dx, dy = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
            L = hypot(dx, dy)
            if L < 1e-6:
                res.append(base_tans[i])
            else:
                res.append((dx / L, dy / L))
        if not is_closed:
            res[0] = base_tans[0]
            res[-1] = base_tans[-1]
        return res

    step = 2
    if closed:
        l_sub = left_pts[::step] + [left_pts[0]]
        r_sub = right_pts[::step] + [right_pts[0]]
        lt = compute_tans(left_pts[::step], True)
        lt = lt + [lt[0]]
        rt = compute_tans(right_pts[::step], True)
        rt = rt + [rt[0]]
    else:
        idx = list(range(0, len(left_pts), step))
        if idx[-1] != len(left_pts) - 1:
            idx.append(len(left_pts) - 1)
        l_sub = [left_pts[i] for i in idx]
        r_sub = [right_pts[i] for i in idx]
        lt_all = compute_tans(left_pts, False)
        rt_all = compute_tans(right_pts, False)
        lt = [lt_all[i] for i in idx]
        rt = [rt_all[i] for i in idx]

    return l_sub, lt, r_sub, rt


def calligraphic_stroke(
    pen,
    cubics,
    rx=STEM_L / 2.0,
    ry=BAR_L / 2.0,
    angle=0.0,
    width_fn=None,
    closed=False,
    cap_start="flat",
    cap_end="flat",
    samples_per_seg=8,
):
    """Sweep an elliptical calligraphic nib (rx, ry) along a chain of cubic Beziers."""
    style = _CURRENT_STYLE
    if style.bold:
        rxs = 1.24 if rx <= 32 else style.stroke_rx_scale
        rx = rx * rxs
        ry = ry * style.stroke_ry_scale

    l_pts, l_tans, r_pts, r_tans = _sample_envelope(
        cubics, rx, ry, angle=angle, width_fn=width_fn,
        samples_per_seg=samples_per_seg, closed=closed,
    )
    if closed:
        def poly_area(ps):
            return 0.5 * sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(ps, ps[1:]))

        l_segs = _fit_hermite_cubic(l_pts, l_tans)
        r_segs = _fit_hermite_cubic(r_pts, r_tans)
        if abs(poly_area(l_pts)) >= abs(poly_area(r_pts)):
            outer_pts, outer_segs = l_pts, l_segs
            inner_pts, inner_segs = r_pts, r_segs
        else:
            outer_pts, outer_segs = r_pts, r_segs
            inner_pts, inner_segs = l_pts, l_segs

        pb_out = PathBuilder(pen)
        pb_out.move(*outer_pts[0])
        for c1, c2, p1 in outer_segs:
            pb_out.curve(c1, c2, p1)
        pb_out.close(clockwise=True)

        pb_in = PathBuilder(pen)
        pb_in.move(*inner_pts[0])
        for c1, c2, p1 in inner_segs:
            pb_in.curve(c1, c2, p1)
        pb_in.close(clockwise=False)
        return pen

    l_segs = _fit_hermite_cubic(l_pts, l_tans)
    r_rev_pts = list(reversed(r_pts))
    r_rev_tans = [(-tx, -ty) for tx, ty in reversed(r_tans)]
    r_segs = _fit_hermite_cubic(r_rev_pts, r_rev_tans)

    def add_cap(pb, p_from, p_to, tan_dir, kind):
        if kind == "round":
            mx = (p_from[0] + p_to[0]) / 2.0
            my = (p_from[1] + p_to[1]) / 2.0
            rad = hypot(p_to[0] - p_from[0], p_to[1] - p_from[1]) / 2.0
            k = 0.55228475 * rad
            apex = (mx + tan_dir[0] * rad, my + tan_dir[1] * rad)
            c1 = (p_from[0] + tan_dir[0] * k, p_from[1] + tan_dir[1] * k)
            dx = (p_to[0] - p_from[0]) / (2.0 * rad or 1.0)
            dy = (p_to[1] - p_from[1]) / (2.0 * rad or 1.0)
            c2 = (apex[0] - dx * k, apex[1] - dy * k)
            c3 = (apex[0] + dx * k, apex[1] + dy * k)
            c4 = (p_to[0] + tan_dir[0] * k, p_to[1] + tan_dir[1] * k)
            pb.curve(c1, c2, apex)
            pb.curve(c3, c4, p_to)
        else:
            pb.line(*p_to)

    pb = PathBuilder(pen)
    pb.move(*l_pts[0])
    for c1, c2, p1 in l_segs:
        pb.curve(c1, c2, p1)
    add_cap(pb, l_pts[-1], r_rev_pts[0], l_tans[-1], cap_end)
    for c1, c2, p1 in r_segs:
        pb.curve(c1, c2, p1)
    add_cap(pb, r_rev_pts[-1], l_pts[0], (-l_tans[0][0], -l_tans[0][1]), cap_start)
    return pb.close(clockwise=True)


def vertical_terminal(pen, x, y0, y1, width=36, side="left"):
    """Crisp tapered vertical serif terminal (used on C, G, S, c, s)."""
    style = _CURRENT_STYLE
    if style.bold:
        width = width * style.bar_scale
    if y0 > y1:
        y0, y1 = y1, y0
    x0 = x - width / 2.0
    x1 = x + width / 2.0
    if side == "left":
        pts = [(x0, y0), (x1, y0), (x1 + 5, y1), (x0 + 4, y1)]
    else:
        pts = [(x0 - 5, y0), (x1 - 4, y0), (x1, y1), (x0, y1)]
    return polygon(pen, pts, clockwise=True)


def segment(pen, start, end, width, _scaled=False):
    style = _CURRENT_STYLE
    if style.bold and not _scaled:
        width = width * style.line_scale
    x1, y1 = start
    x2, y2 = end
    length = hypot(x2 - x1, y2 - y1)
    if not length:
        return ellipse(pen, x1, y1, width / 2, _raw=True)
    nx = -(y2 - y1) * width / (2 * length)
    ny = (x2 - x1) * width / (2 * length)
    return polygon(
        pen,
        [
            (x1 + nx, y1 + ny),
            (x2 + nx, y2 + ny),
            (x2 - nx, y2 - ny),
            (x1 - nx, y1 - ny),
        ],
    )


def polyline(pen, points, width, round_joints=True, _scaled=False):
    style = _CURRENT_STYLE
    if style.bold and not _scaled:
        width = width * style.line_scale
    for start, end in zip(points, points[1:]):
        segment(pen, start, end, width, _scaled=True)
    if round_joints:
        for x, y in points[1:-1]:
            ellipse(pen, x, y, width / 2, _raw=True)
    return pen


def stroke_outline(pen, points, width, closed=False):
    style = _CURRENT_STYLE
    if style.bold:
        width = width * style.line_scale
    points = list(points)
    if len(points) == 1:
        return ellipse(pen, points[0][0], points[0][1], width / 2, _raw=True)
    radius = width / 2
    left = []
    right = []
    count = len(points)
    for index, point in enumerate(points):
        if closed:
            previous = points[(index - 1) % count]
            following = points[(index + 1) % count]
        else:
            previous = points[max(0, index - 1)]
            following = points[min(count - 1, index + 1)]
        dx = following[0] - previous[0]
        dy = following[1] - previous[1]
        length = hypot(dx, dy) or 1
        nx = -dy / length * radius
        ny = dx / length * radius
        left.append((point[0] + nx, point[1] + ny))
        right.append((point[0] - nx, point[1] - ny))
    if closed:
        area = sum(
            x1 * y2 - x2 * y1
            for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1])
        )
        if area > 0:
            polygon(pen, right, clockwise=True)
            polygon(pen, left, clockwise=False)
        else:
            polygon(pen, left, clockwise=True)
            polygon(pen, right, clockwise=False)
    else:
        polygon(pen, left + list(reversed(right)))
    return pen


def transformed(source, transform=None, **kwargs):
    result = recording()
    transform = transform or Transform(**kwargs)
    source.replay(TransformPen(result, transform))
    return result


def italic_shear(source, slope=None, y_pivot=ITALIC_PIVOT_Y):
    """Apply optical italic shear around y_pivot, preserving horizontal cell centering."""
    if slope is None:
        slope = _CURRENT_STYLE.slant_slope
    if not slope:
        return source
    return transformed(source, Transform(1, 0, slope, 1, -slope * y_pivot, 0))


def merged(*sources):
    result = recording()
    for source in sources:
        source.replay(result)
    return result


def chevron(pen, x, y, size=145, width=50, direction=1):
    """Crisp coding chevron (< when direction=1, > when direction=-1)."""
    return polyline(
        pen,
        [
            (x + direction * size, y + size),
            (x, y),
            (x + direction * size, y - size),
        ],
        width,
    )


def arrow(pen, x0, x1, y=AXIS, width=50, left=False, right=True, double=False):
    style = _CURRENT_STYLE
    if double:
        ys = (y - 68, y + 68) if style.bold else (y - 62, y + 62)
        inset = 66 if style.bold else 56
        inset_r = inset if right else 0
        inset_l = inset if left else 0
        for line_y in ys:
            segment(pen, (x0 + inset_l, line_y), (x1 - inset_r, line_y), width * 0.92)
    else:
        inset_r = 26 if right else 0
        inset_l = 26 if left else 0
        segment(pen, (x0 + inset_l, y), (x1 - inset_r, y), width)
    head_dx = 165
    head_dy = 150
    if right:
        polyline(
            pen,
            [(x1 - head_dx, y + head_dy), (x1, y), (x1 - head_dx, y - head_dy)],
            width,
        )
    if left:
        polyline(
            pen,
            [(x0 + head_dx, y + head_dy), (x0, y), (x0 + head_dx, y - head_dy)],
            width,
        )
    return pen
