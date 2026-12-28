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
    current_style,
    diagonal_bar,
    ellipse,
    h_rect,
    horiz_serif,
    modulated_ring,
    polygon,
    polyline,
    recording,
    rectangle,
    ring,
    segment,
    serif_bar,
    serif_stem,
    transformed,
    v_rect,
)

# Exact seamless terminal cell box coordinates matching full line height (x=0..600, y=-300..1100)
BOX_X0, BOX_X1 = 0, 600
BOX_Y0, BOX_Y1 = -300, 1100
BOX_CX, BOX_CY = 300, 350   # horizontal rule center aligned with cap-height midpoint (0..700)
BOX_MID = (BOX_Y0 + BOX_Y1) // 2  # 400: exact 50/50 split for half/eighth block elements
SINGLE_W = 64
HEAVY_W = 124
DOUBLE_W = 52
DOUBLE_GAP = 68  # center-to-center offset from axis: +/- (DOUBLE_W/2 + DOUBLE_GAP/2) = +/- 60
DOUBLE_OFF = (DOUBLE_W + DOUBLE_GAP) / 2.0  # 60


def _box_glyph(up=0, down=0, left=0, right=0):
    """Build exact, razor-sharp Unicode box drawing glyph (0=none, 1=light, 2=double, 3=heavy)."""
    style = current_style()
    p = recording()
    single_w = 82 if style.bold else SINGLE_W
    heavy_w = 152 if style.bold else HEAVY_W
    double_w = 64 if style.bold else DOUBLE_W
    off = 64 if style.bold else DOUBLE_OFF
    sw = single_w / 2.0
    hw = heavy_w / 2.0
    dw = double_w / 2.0

    def half_w(kind):
        if kind == 3:
            return hw
        if kind == 2:
            return off + dw
        if kind == 1:
            return sw
        return 0.0

    v_ext = max(half_w(up), half_w(down))
    h_ext = max(half_w(left), half_w(right))
    v_outer_l = BOX_CX - v_ext
    v_outer_r = BOX_CX + v_ext
    h_outer_b = BOX_CY - h_ext
    h_outer_t = BOX_CY + h_ext

    # Light (1) or Heavy (3) vertical segments
    if up in (1, 3):
        vw = hw if up == 3 else sw
        if down in (1, 3):
            y_start = BOX_CY - (hw if (down == 3 and up == 1) else vw)
            if left == 3 or right == 3:
                y_start = min(y_start, BOX_CY - hw)
        elif left == 2 or right == 2:
            y_start = h_outer_t - double_w
        elif left or right:
            y_start = h_outer_b
        else:
            y_start = BOX_CY - vw
        rectangle(p, BOX_CX - vw, y_start, BOX_CX + vw, BOX_Y1)

    if down in (1, 3):
        vw = hw if down == 3 else sw
        if up in (1, 3):
            y_end = BOX_CY + (hw if (up == 3 and down == 1) else vw)
            if left == 3 or right == 3:
                y_end = max(y_end, BOX_CY + hw)
        elif left == 2 or right == 2:
            y_end = h_outer_b + double_w
        elif left or right:
            y_end = h_outer_t
        else:
            y_end = BOX_CY + vw
        rectangle(p, BOX_CX - vw, BOX_Y0, BOX_CX + vw, y_end)

    # Light (1) or Heavy (3) horizontal segments
    if left in (1, 3):
        hh = hw if left == 3 else sw
        if right in (1, 3):
            x_end = BOX_CX + (hw if (right == 3 and left == 1) else hh)
            if up == 3 or down == 3:
                x_end = max(x_end, BOX_CX + hw)
        elif up == 2 or down == 2:
            x_end = v_outer_l + double_w
        elif up or down:
            x_end = v_outer_r
        else:
            x_end = BOX_CX + hh
        rectangle(p, BOX_X0, BOX_CY - hh, x_end, BOX_CY + hh)

    if right in (1, 3):
        hh = hw if right == 3 else sw
        if left in (1, 3):
            x_start = BOX_CX - (hw if (left == 3 and right == 1) else hh)
            if up == 3 or down == 3:
                x_start = min(x_start, BOX_CX - hw)
        elif up == 2 or down == 2:
            x_start = v_outer_r - double_w
        elif up or down:
            x_start = v_outer_l
        else:
            x_start = BOX_CX - hh
        rectangle(p, x_start, BOX_CY - hh, BOX_X1, BOX_CY + hh)

    # Double (2) vertical segments (left rail & right rail independently trimmed)
    if up == 2:
        if left == 2:
            yl = BOX_CY + off - dw
        elif left in (1, 3):
            yl = BOX_CY - half_w(left)
        elif right == 2 and down == 0:
            yl = BOX_CY - off - dw
        elif right in (1, 3) and down == 0:
            yl = BOX_CY - half_w(right)
        else:
            yl = BOX_CY
        rectangle(p, BOX_CX - off - dw, yl, BOX_CX - off + dw, BOX_Y1)
        if right == 2:
            yr = BOX_CY + off - dw
        elif right in (1, 3):
            yr = BOX_CY - half_w(right)
        elif left == 2 and down == 0:
            yr = BOX_CY - off - dw
        elif left in (1, 3) and down == 0:
            yr = BOX_CY - half_w(left)
        else:
            yr = BOX_CY
        rectangle(p, BOX_CX + off - dw, yr, BOX_CX + off + dw, BOX_Y1)

    if down == 2:
        if left == 2:
            yl = BOX_CY - off + dw
        elif left in (1, 3):
            yl = BOX_CY + half_w(left)
        elif right == 2 and up == 0:
            yl = BOX_CY + off + dw
        elif right in (1, 3) and up == 0:
            yl = BOX_CY + half_w(right)
        else:
            yl = BOX_CY
        rectangle(p, BOX_CX - off - dw, BOX_Y0, BOX_CX - off + dw, yl)
        if right == 2:
            yr = BOX_CY - off + dw
        elif right in (1, 3):
            yr = BOX_CY + half_w(right)
        elif left == 2 and up == 0:
            yr = BOX_CY + off + dw
        elif left in (1, 3) and up == 0:
            yr = BOX_CY + half_w(left)
        else:
            yr = BOX_CY
        rectangle(p, BOX_CX + off - dw, BOX_Y0, BOX_CX + off + dw, yr)

    # Double (2) horizontal segments (top rail & bottom rail independently trimmed)
    if left == 2:
        if up == 2:
            xt = BOX_CX - off + dw
        elif up in (1, 3):
            xt = BOX_CX + half_w(up)
        elif down == 2 and right == 0:
            xt = BOX_CX + off + dw
        elif down in (1, 3) and right == 0:
            xt = BOX_CX + half_w(down)
        else:
            xt = BOX_CX
        rectangle(p, BOX_X0, BOX_CY + off - dw, xt, BOX_CY + off + dw)
        if down == 2:
            xb = BOX_CX - off + dw
        elif down in (1, 3):
            xb = BOX_CX + half_w(down)
        elif up == 2 and right == 0:
            xb = BOX_CX + off + dw
        elif up in (1, 3) and right == 0:
            xb = BOX_CX + half_w(up)
        else:
            xb = BOX_CX
        rectangle(p, BOX_X0, BOX_CY - off - dw, xb, BOX_CY - off + dw)

    if right == 2:
        if up == 2:
            xt = BOX_CX + off - dw
        elif up in (1, 3):
            xt = BOX_CX - half_w(up)
        elif down == 2 and left == 0:
            xt = BOX_CX - off - dw
        elif down in (1, 3) and left == 0:
            xt = BOX_CX - half_w(down)
        else:
            xt = BOX_CX
        rectangle(p, xt, BOX_CY + off - dw, BOX_X1, BOX_CY + off + dw)
        if down == 2:
            xb = BOX_CX + off - dw
        elif down in (1, 3):
            xb = BOX_CX - half_w(down)
        elif up == 2 and left == 0:
            xb = BOX_CX - off - dw
        elif up in (1, 3) and left == 0:
            xb = BOX_CX - half_w(up)
        else:
            xb = BOX_CX
        rectangle(p, xb, BOX_CY - off - dw, BOX_X1, BOX_CY - off + dw)

    return p


def _box_arc(down=True, right=True):
    """Exact quarter-circle rounded box corner (╭ ╮ ╯ ╰) flush with BOX_X0..X1 & BOX_Y0..Y1."""
    style = current_style()
    sw = (82 if style.bold else SINGLE_W) / 2.0
    r = 220.0
    k = 0.5522847498307936
    # Build ╭ (down & right) in canonical orientation, then mirror cleanly for ╮, ╯, ╰
    cx = BOX_CX + r
    cy = BOX_CY - r
    ro = r + sw
    ri = r - sw
    p = recording()
    pb = PathBuilder(p)
    # Outer edge from bottom-left up vertical leg, around quarter-circle, to right edge
    pb.move(BOX_CX - sw, BOX_Y0)
    pb.line(BOX_CX - sw, cy)
    pb.curve((BOX_CX - sw, cy + k * ro), (cx - k * ro, BOX_CY + sw), (cx, BOX_CY + sw))
    pb.line(BOX_X1, BOX_CY + sw)
    pb.line(BOX_X1, BOX_CY - sw)
    pb.line(cx, BOX_CY - sw)
    pb.curve((cx - k * ri, BOX_CY - sw), (BOX_CX + sw, cy + k * ri), (BOX_CX + sw, cy))
    pb.line(BOX_CX + sw, BOX_Y0)
    pb.close(clockwise=True)

    sx = 1 if right else -1
    tx = 0 if right else (BOX_X0 + BOX_X1)
    if down:
        if right:
            return p
        return transformed(p, Transform(sx, 0, 0, 1, tx, 0))
    # For ╰ / ╯ (up & right / up & left): rebuild directly so top leg hits exact BOX_Y1!
    p2 = recording()
    cy2 = BOX_CY + r
    pb2 = PathBuilder(p2)
    pb2.move(BOX_CX - sw, BOX_Y1)
    pb2.line(BOX_CX + sw, BOX_Y1)
    pb2.line(BOX_CX + sw, cy2)
    pb2.curve((BOX_CX + sw, cy2 - k * ri), (cx - k * ri, BOX_CY + sw), (cx, BOX_CY + sw))
    pb2.line(BOX_X1, BOX_CY + sw)
    pb2.line(BOX_X1, BOX_CY - sw)
    pb2.line(cx, BOX_CY - sw)
    pb2.curve((cx - k * ro, BOX_CY - sw), (BOX_CX - sw, cy2 - k * ro), (BOX_CX - sw, cy2))
    pb2.close(clockwise=True)
    if right:
        return p2
    return transformed(p2, Transform(sx, 0, 0, 1, tx, 0))


def _box_dash(vertical=False, count=2, heavy=False):
    """Evenly spaced dashed box-drawing line (┄ ┅ ┆ ┇ ┈ ┉ ┊ ┋ ╌ ╍ ╎ ╏)."""
    style = current_style()
    w = (152 if style.bold else HEAVY_W) if heavy else (82 if style.bold else SINGLE_W)
    hw = w / 2.0
    p = recording()
    if vertical:
        span = (BOX_Y1 - BOX_Y0) / float(count)
        gap = span * 0.28
        for i in range(count):
            y0 = BOX_Y0 + i * span + gap * 0.5
            y1 = BOX_Y0 + (i + 1) * span - gap * 0.5
            rectangle(p, BOX_CX - hw, y0, BOX_CX + hw, y1)
    else:
        span = (BOX_X1 - BOX_X0) / float(count)
        gap = span * 0.30
        for i in range(count):
            x0 = BOX_X0 + i * span + gap * 0.5
            x1 = BOX_X0 + (i + 1) * span - gap * 0.5
            rectangle(p, x0, BOX_CY - hw, x1, BOX_CY + hw)
    return p


def _box_diagonal(slash=True, backslash=False):
    """Exact corner-to-corner box diagonals (╱ ╲ ╳) clipped to [0..600] x [-300..1100]."""
    style = current_style()
    hw = (82 if style.bold else SINGLE_W) * 0.58
    p = recording()
    if slash:
        polygon(p, [
            (BOX_X0, BOX_Y0), (BOX_X0 + hw, BOX_Y0),
            (BOX_X1, BOX_Y1 - hw * 2.0), (BOX_X1, BOX_Y1),
            (BOX_X1 - hw, BOX_Y1), (BOX_X0, BOX_Y0 + hw * 2.0),
        ], clockwise=True)
    if backslash:
        polygon(p, [
            (BOX_X0, BOX_Y1), (BOX_X0 + hw, BOX_Y1),
            (BOX_X1, BOX_Y0 + hw * 2.0), (BOX_X1, BOX_Y0),
            (BOX_X1 - hw, BOX_Y0), (BOX_X0, BOX_Y1 - hw * 2.0),
        ], clockwise=True)
    return p


def build_box_and_blocks():
    g = {}
    # Complete Unicode Box Drawing block U+2500..U+257F (all 128 glyphs!)
    # Tuple order: (up, down, left, right), weights: 0=none, 1=light, 2=double, 3=heavy
    spec = {
        0x2500: (0, 0, 1, 1),  # ─
        0x2501: (0, 0, 3, 3),  # ━
        0x2502: (1, 1, 0, 0),  # │
        0x2503: (3, 3, 0, 0),  # ┃
        0x250C: (0, 1, 0, 1),  # ┌
        0x250D: (0, 1, 0, 3),  # ┍
        0x250E: (0, 3, 0, 1),  # ┎
        0x250F: (0, 3, 0, 3),  # ┏
        0x2510: (0, 1, 1, 0),  # ┐
        0x2511: (0, 1, 3, 0),  # ┑
        0x2512: (0, 3, 1, 0),  # ┒
        0x2513: (0, 3, 3, 0),  # ┓
        0x2514: (1, 0, 0, 1),  # └
        0x2515: (1, 0, 0, 3),  # ┕
        0x2516: (3, 0, 0, 1),  # ┖
        0x2517: (3, 0, 0, 3),  # ┗
        0x2518: (1, 0, 1, 0),  # ┘
        0x2519: (1, 0, 3, 0),  # ┙
        0x251A: (3, 0, 1, 0),  # ┚
        0x251B: (3, 0, 3, 0),  # ┛
        0x251C: (1, 1, 0, 1),  # ├
        0x251D: (1, 1, 0, 3),  # ┝
        0x251E: (3, 1, 0, 1),  # ┞
        0x251F: (1, 3, 0, 1),  # ┟
        0x2520: (3, 3, 0, 1),  # ┠
        0x2521: (3, 1, 0, 3),  # ┡
        0x2522: (1, 3, 0, 3),  # ┢
        0x2523: (3, 3, 0, 3),  # ┣
        0x2524: (1, 1, 1, 0),  # ┤
        0x2525: (1, 1, 3, 0),  # ┥
        0x2526: (3, 1, 1, 0),  # ┦
        0x2527: (1, 3, 1, 0),  # ┧
        0x2528: (3, 3, 1, 0),  # ┨
        0x2529: (3, 1, 3, 0),  # ┩
        0x252A: (1, 3, 3, 0),  # ┪
        0x252B: (3, 3, 3, 0),  # ┫
        0x252C: (0, 1, 1, 1),  # ┬
        0x252D: (0, 1, 3, 1),  # ┭
        0x252E: (0, 1, 1, 3),  # ┮
        0x252F: (0, 1, 3, 3),  # ┯
        0x2530: (0, 3, 1, 1),  # ┰
        0x2531: (0, 3, 3, 1),  # ┱
        0x2532: (0, 3, 1, 3),  # ┲
        0x2533: (0, 3, 3, 3),  # ┳
        0x2534: (1, 0, 1, 1),  # ┴
        0x2535: (1, 0, 3, 1),  # ┵
        0x2536: (1, 0, 1, 3),  # ┶
        0x2537: (1, 0, 3, 3),  # ┷
        0x2538: (3, 0, 1, 1),  # ┸
        0x2539: (3, 0, 3, 1),  # ┹
        0x253A: (3, 0, 1, 3),  # ┺
        0x253B: (3, 0, 3, 3),  # ┻
        0x253C: (1, 1, 1, 1),  # ┼
        0x253D: (1, 1, 3, 1),  # ┽
        0x253E: (1, 1, 1, 3),  # ┾
        0x253F: (1, 1, 3, 3),  # ┿
        0x2540: (3, 1, 1, 1),  # ╀
        0x2541: (1, 3, 1, 1),  # ╁
        0x2542: (3, 3, 1, 1),  # ╂
        0x2543: (3, 1, 3, 1),  # ╃
        0x2544: (3, 1, 1, 3),  # ╄
        0x2545: (1, 3, 3, 1),  # ╅
        0x2546: (1, 3, 1, 3),  # ╆
        0x2547: (3, 1, 3, 3),  # ╇
        0x2548: (1, 3, 3, 3),  # ╈
        0x2549: (3, 3, 3, 1),  # ╉
        0x254A: (3, 3, 1, 3),  # ╊
        0x254B: (3, 3, 3, 3),  # ╋
        0x2550: (0, 0, 2, 2),  # ═
        0x2551: (2, 2, 0, 0),  # ║
        0x2552: (0, 1, 0, 2),  # ╒
        0x2553: (0, 2, 0, 1),  # ╓
        0x2554: (0, 2, 0, 2),  # ╔
        0x2555: (0, 1, 2, 0),  # ╕
        0x2556: (0, 2, 1, 0),  # ╖
        0x2557: (0, 2, 2, 0),  # ╗
        0x2558: (1, 0, 0, 2),  # ╘
        0x2559: (2, 0, 0, 1),  # ╙
        0x255A: (2, 0, 0, 2),  # ╚
        0x255B: (1, 0, 2, 0),  # ╛
        0x255C: (2, 0, 1, 0),  # ╜
        0x255D: (2, 0, 2, 0),  # ╝
        0x255E: (1, 1, 0, 2),  # ╞
        0x255F: (2, 2, 0, 1),  # ╟
        0x2560: (2, 2, 0, 2),  # ╠
        0x2561: (1, 1, 2, 0),  # ╡
        0x2562: (2, 2, 1, 0),  # ╢
        0x2563: (2, 2, 2, 0),  # ╣
        0x2564: (0, 1, 2, 2),  # ╤
        0x2565: (0, 2, 1, 1),  # ╥
        0x2566: (0, 2, 2, 2),  # ╦
        0x2567: (1, 0, 2, 2),  # ╧
        0x2568: (2, 0, 1, 1),  # ╨
        0x2569: (2, 0, 2, 2),  # ╩
        0x256A: (1, 1, 2, 2),  # ╪
        0x256B: (2, 2, 1, 1),  # ╫
        0x256C: (2, 2, 2, 2),  # ╬
        0x2574: (0, 0, 1, 0),  # ╴
        0x2575: (1, 0, 0, 0),  # ╵
        0x2576: (0, 0, 0, 1),  # ╶
        0x2577: (0, 1, 0, 0),  # ╷
        0x2578: (0, 0, 3, 0),  # ╸
        0x2579: (3, 0, 0, 0),  # ╹
        0x257A: (0, 0, 0, 3),  # ╺
        0x257B: (0, 3, 0, 0),  # ╻
        0x257C: (0, 0, 1, 3),  # ╼
        0x257D: (1, 3, 0, 0),  # ╽
        0x257E: (0, 0, 3, 1),  # ╾
        0x257F: (3, 1, 0, 0),  # ╿
    }
    for cp, dirs in spec.items():
        g[chr(cp)] = _box_glyph(*dirs)

    # Dashed box-drawing variants (U+2504..U+250B, U+254C..U+254F)
    g["\u2504"] = _box_dash(vertical=False, count=3, heavy=False)  # ┄
    g["\u2505"] = _box_dash(vertical=False, count=3, heavy=True)   # ┅
    g["\u2506"] = _box_dash(vertical=True, count=3, heavy=False)   # ┆
    g["\u2507"] = _box_dash(vertical=True, count=3, heavy=True)    # ┇
    g["\u2508"] = _box_dash(vertical=False, count=4, heavy=False)  # ┈
    g["\u2509"] = _box_dash(vertical=False, count=4, heavy=True)   # ┉
    g["\u250a"] = _box_dash(vertical=True, count=4, heavy=False)   # ┊
    g["\u250b"] = _box_dash(vertical=True, count=4, heavy=True)    # ┋
    g["\u254c"] = _box_dash(vertical=False, count=2, heavy=False)  # ╌
    g["\u254d"] = _box_dash(vertical=False, count=2, heavy=True)   # ╍
    g["\u254e"] = _box_dash(vertical=True, count=2, heavy=False)   # ╎
    g["\u254f"] = _box_dash(vertical=True, count=2, heavy=True)    # ╏

    # Rounded box corners (btop default!) U+256D..U+2570
    g["\u256d"] = _box_arc(down=True, right=True)    # ╭
    g["\u256e"] = _box_arc(down=True, right=False)   # ╮
    g["\u256f"] = _box_arc(down=False, right=False)  # ╯
    g["\u2570"] = _box_arc(down=False, right=True)   # ╰

    # Diagonals U+2571..U+2573
    g["\u2571"] = _box_diagonal(slash=True, backslash=False)  # ╱
    g["\u2572"] = _box_diagonal(slash=False, backslash=True)  # ╲
    g["\u2573"] = _box_diagonal(slash=True, backslash=True)   # ╳

    # Complete Unicode Block Elements block U+2580..U+259F (all 32 glyphs!)
    cell_h = BOX_Y1 - BOX_Y0  # 1400
    cell_w = BOX_X1 - BOX_X0  # 600
    p = recording(); rectangle(p, BOX_X0, BOX_MID, BOX_X1, BOX_Y1); g["\u2580"] = p  # ▀
    # Lower 1/8 .. 8/8 blocks (▁▂▃▄▅▆▇█, U+2581..U+2588)
    for k in range(1, 9):
        p = recording()
        rectangle(p, BOX_X0, BOX_Y0, BOX_X1, BOX_Y0 + round(cell_h * k / 8.0))
        g[chr(0x2580 + k)] = p
    # Left 7/8 .. 1/8 blocks (▉▊▋▌▍▎▏, U+2589..U+258F)
    for idx, k in enumerate(range(7, 0, -1)):
        p = recording()
        rectangle(p, BOX_X0, BOX_Y0, BOX_X0 + round(cell_w * k / 8.0), BOX_Y1)
        g[chr(0x2589 + idx)] = p
    p = recording(); rectangle(p, BOX_CX, BOX_Y0, BOX_X1, BOX_Y1); g["\u2590"] = p  # ▐

    # Crisp uniform geometric Shades (░ ▒ ▓) — moiré-free 4x10 tiling inside 600x1400!
    # 4 cols x 10 rows (150x140 tiles; both dimensions even for seamless cross-cell tiling)
    shade_dx, shade_dy = 150, 140
    # ░ LIGHT SHADE (clean 2x5 orthogonal dot grid on 300x280 pitch — zero moiré at 12-24px)
    p = recording()
    for row in range(5):
        cy = BOX_Y0 + row * 280 + 140
        for col in range(2):
            cx = BOX_X0 + col * 300 + 150
            rectangle(p, cx - 58, cy - 56, cx + 58, cy + 56)
    g["\u2591"] = p

    # ▒ MEDIUM SHADE (50% crisp 4x10 checkerboard)
    p = recording()
    for row in range(10):
        y = BOX_Y0 + row * shade_dy
        for col in range(4):
            if (row + col) % 2 == 0:
                x = BOX_X0 + col * shade_dx
                rectangle(p, x, y, x + shade_dx, y + shade_dy)
    g["\u2592"] = p

    # ▓ DARK SHADE (75% density: full block with crisp 2x5 CCW holes!)
    p = recording()
    rectangle(p, BOX_X0, BOX_Y0, BOX_X1, BOX_Y1, clockwise=True)
    for row in range(5):
        cy = BOX_Y0 + row * 280 + 140
        for col in range(2):
            cx = BOX_X0 + col * 300 + 150
            rectangle(p, cx - 70, cy - 67, cx + 70, cy + 67, clockwise=False)
    g["\u2593"] = p

    # Upper 1/8 (▔ U+2594) and Right 1/8 (▕ U+2595)
    p = recording(); rectangle(p, BOX_X0, BOX_Y1 - round(cell_h / 8.0), BOX_X1, BOX_Y1); g["\u2594"] = p
    p = recording(); rectangle(p, BOX_X1 - round(cell_w / 8.0), BOX_Y0, BOX_X1, BOX_Y1); g["\u2595"] = p

    # Quadrants (▖ ▗ ▘ ▙ ▚ ▛ ▜ ▝ ▞ ▟, U+2596..U+259F): bits (UL, UR, LL, LR)
    quads = {
        0x2596: (0, 0, 1, 0),  # ▖
        0x2597: (0, 0, 0, 1),  # ▗
        0x2598: (1, 0, 0, 0),  # ▘
        0x2599: (1, 0, 1, 1),  # ▙
        0x259A: (1, 0, 0, 1),  # ▚
        0x259B: (1, 1, 1, 0),  # ▛
        0x259C: (1, 1, 0, 1),  # ▜
        0x259D: (0, 1, 0, 0),  # ▝
        0x259E: (0, 1, 1, 0),  # ▞
        0x259F: (0, 1, 1, 1),  # ▟
    }
    for cp, (ul, ur, ll, lr) in quads.items():
        p = recording()
        if ul:
            rectangle(p, BOX_X0, BOX_MID, BOX_CX, BOX_Y1)
        if ur:
            rectangle(p, BOX_CX, BOX_MID, BOX_X1, BOX_Y1)
        if ll:
            rectangle(p, BOX_X0, BOX_Y0, BOX_CX, BOX_MID)
        if lr:
            rectangle(p, BOX_CX, BOX_Y0, BOX_X1, BOX_MID)
        g[chr(cp)] = p

    # Complete Unicode Braille Patterns U+2800..U+28FF (all 256 glyphs for btop graphs!)
    # Exact uniform 2x4 grid inside 600x1400: 300u horizontal pitch & 350u vertical pitch
    # both within each cell and across cell/row boundaries, with crisp square dots.
    # bit 0 -> (0,0), bit 1 -> (0,1), bit 2 -> (0,2), bit 6 -> (0,3)
    # bit 3 -> (1,0), bit 4 -> (1,1), bit 5 -> (1,2), bit 7 -> (1,3)
    braille_xs = (150, 450)
    braille_ys = (925, 575, 225, -125)
    dot_rx, dot_ry = 60, 65
    bit_pos = [
        (0, 0), (0, 1), (0, 2),
        (1, 0), (1, 1), (1, 2),
        (0, 3), (1, 3),
    ]
    for bits in range(256):
        p = recording()
        for bit, (col, row) in enumerate(bit_pos):
            if bits & (1 << bit):
                cx, cy = braille_xs[col], braille_ys[row]
                rectangle(p, cx - dot_rx, cy - dot_ry, cx + dot_rx, cy + dot_ry)
        g[chr(0x2800 + bits)] = p

    # ■ BLACK SQUARE (crisp segmented meter bar for btop CPU/GPU/Disk usage), ▬ BLACK RECTANGLE
    p = recording(); rectangle(p, 45, 40, 555, 600); g["\u25a0"] = p
    p = recording(); rectangle(p, 60, 170, 540, 350); g["\u25ac"] = p

    return g


def build_cp437_greek_and_math(latin_glyphs):
    g = {}

    # Γ (U+0393)
    p = recording()
    serif_stem(p, 166, 0, CAP, width=STEM_U, top_l=76, bot_l=76, bot_r=86)
    serif_bar(p, 166, 526, CAP - BAR_U / 2, thick=BAR_U, right_down=120, tip_w=38)
    g["\u0393"] = p

    # Θ (U+0398)
    p = recording()
    modulated_ring(p, 64, -OVER, 536, CAP + OVER, w_vert=86, w_horiz=50, k_out=0.60, k_in=0.57)
    serif_bar(p, 196, 404, 350, thick=46, left_up=46, left_down=46, right_up=46, right_down=46, tip_w=30, slant=2)
    g["\u0398"] = p

    # Σ (U+03A3)
    p = recording()
    serif_bar(p, 74, 520, CAP - BAR_U / 2, thick=BAR_U, right_down=108, tip_w=38)
    serif_bar(p, 74, 528, BAR_U / 2, thick=BAR_U, right_up=114, tip_w=38)
    diagonal_bar(p, 134, CAP - 16, 336, 350, 82)
    diagonal_bar(p, 336, 350, 124, 16, 60)
    g["\u03a3"] = p

    # Φ (U+03A6)
    p = recording()
    serif_stem(p, 300, 0, CAP, width=82, top_l=88, top_r=88, bot_l=88, bot_r=88)
    modulated_ring(p, 76, 122, 524, 578, w_vert=76, w_horiz=46, k_out=0.59, k_in=0.56)
    g["\u03a6"] = p

    # Ω (U+03A9)
    p = recording()
    cubics = [
        ((186, 48), (112, 136), (88, 258), (88, 392)),
        ((88, 392), (88, 576), (176, 690), (300, 690)),
        ((300, 690), (424, 690), (512, 576), (512, 392)),
        ((512, 392), (512, 258), (488, 136), (414, 48)),
    ]
    calligraphic_stroke(p, cubics, rx=43, ry=25, samples_per_seg=10)
    serif_bar(p, 64, 214, 26, thick=52, left_up=92, tip_w=36)
    serif_bar(p, 386, 536, 26, thick=52, right_up=92, tip_w=36)
    g["\u03a9"] = p

    # α (U+03B1)
    p = recording()
    cubics = [
        ((476, 490), (446, 304), (376, 12), (240, 12)),
        ((240, 12), (144, 12), (96, 108), (96, 250)),
        ((96, 250), (96, 396), (154, 490), (246, 490)),
        ((246, 490), (356, 490), (386, 256), (428, 86)),
        ((428, 86), (446, 22), (476, 12), (520, 32)),
    ]
    calligraphic_stroke(p, cubics, rx=38, ry=23, samples_per_seg=10)
    g["\u03b1"] = p

    # δ (U+03B4)
    p = recording()
    modulated_ring(p, 96, -OVER, 504, 434, w_vert=78, w_horiz=44, k_out=0.59, k_in=0.56)
    cubics = [
        ((296, 412), (214, 488), (168, 546), (168, 616)),
        ((168, 616), (168, 686), (236, 728), (336, 728)),
        ((336, 728), (412, 728), (464, 704), (492, 668)),
    ]
    calligraphic_stroke(p, cubics, rx=34, ry=23, samples_per_seg=10)
    g["\u03b4"] = p

    # ε (U+03B5)
    p = recording()
    cubics_top = [
        ((466, 424), (434, 476), (374, 492), (304, 492)),
        ((304, 492), (192, 492), (132, 444), (132, 372)),
        ((132, 372), (132, 304), (194, 266), (344, 266)),
    ]
    calligraphic_stroke(p, cubics_top, rx=39, ry=23, samples_per_seg=10)
    cubics_bot = [
        ((344, 266), (186, 266), (118, 218), (118, 134)),
        ((118, 134), (118, 50), (190, 10), (308, 10)),
        ((308, 10), (394, 10), (454, 38), (484, 92)),
    ]
    calligraphic_stroke(p, cubics_bot, rx=41, ry=23, samples_per_seg=10)
    g["\u03b5"] = p

    # π (U+03C0)
    p = recording()
    serif_bar(p, 74, 526, 476, thick=48, left_down=72, tip_w=34)
    serif_stem(p, 198, 0, 476, width=74, bot_l=56, bot_r=56)
    serif_stem(p, 412, 54, 476, width=74)
    cubics = [((412, 76), (412, 22), (444, 10), (496, 28))]
    calligraphic_stroke(p, cubics, rx=37, ry=23)
    g["\u03c0"] = p

    # σ (U+03C3)
    p = recording()
    modulated_ring(p, 84, -OVER, 456, 494, w_vert=76, w_horiz=44, k_out=0.59, k_in=0.56)
    h_rect(p, 270, 450, 536, 500, anchor="top")
    g["\u03c3"] = p

    # τ (U+03C4)
    p = recording()
    serif_bar(p, 84, 516, 476, thick=48, left_down=76, right_down=76, tip_w=34)
    serif_stem(p, 300, 0, 476, width=78, bot_l=82, bot_r=82)
    g["\u03c4"] = p

    # φ (U+03C6)
    p = recording()
    serif_stem(p, 300, DESC, 610, width=74, top_l=64, top_r=64, bot_l=72, bot_r=72)
    modulated_ring(p, 84, 0, 516, 496, w_vert=74, w_horiz=44, k_out=0.59, k_in=0.56)
    g["\u03c6"] = p

    # Superscript digits ⁰ ⁴ ⁵ ⁶ ⁷ ⁸ ⁹ (matching ¹ ² ³ for btop ¹cpu..⁵gpu0 headers) & ⁿ
    g["\u2070"] = transformed(latin_glyphs["0"], Transform(0.56, 0, 0, 0.56, 132, 336))
    for digit, cp in zip("456789", range(0x2074, 0x207A)):
        g[chr(cp)] = transformed(latin_glyphs[digit], Transform(0.56, 0, 0, 0.56, 132, 336))
    g["\u207f"] = transformed(latin_glyphs["n"], Transform(0.56, 0, 0, 0.56, 132, 344))

    # ₧ (U+20A7) PESETA SIGN
    p = recording()
    transformed(latin_glyphs["P"], Transform(0.62, 0, 0, 0.96, 16, 0)).replay(p)
    transformed(latin_glyphs["t"], Transform(0.62, 0, 0, 0.96, 260, 0)).replay(p)
    g["\u20a7"] = p

    # Math symbols
    # ∙ (U+2219) BULLET OPERATOR
    p = recording(); ellipse(p, 300, AXIS, 70, 70); g["\u2219"] = p

    # √ (U+221A) SQUARE ROOT
    p = recording()
    polyline(p, [(64, 280), (136, 320), (242, 24), (434, 710), (546, 710)], 50)
    g["\u221a"] = p

    # ∞ (U+221E) INFINITY
    p = recording()
    cubics = [
        ((300, AXIS), (236, 412), (186, 444), (136, 444)),
        ((136, 444), (76, 444), (48, 384), (48, AXIS)),
        ((48, AXIS), (48, 216), (76, 156), (136, 156)),
        ((136, 156), (186, 156), (236, 188), (300, AXIS)),
        ((300, AXIS), (364, 412), (414, 444), (464, 444)),
        ((464, 444), (524, 444), (552, 384), (552, AXIS)),
        ((552, AXIS), (552, 216), (524, 156), (464, 156)),
        ((464, 156), (414, 156), (364, 188), (300, AXIS)),
    ]
    calligraphic_stroke(p, cubics, rx=30, ry=24, samples_per_seg=8)
    g["\u221e"] = p

    # ∟ (U+221F) RIGHT ANGLE
    p = recording()
    v_rect(p, 118, 96, 174, 580, anchor="left")
    h_rect(p, 118, 96, 512, 152, anchor="bottom")
    g["\u221f"] = p

    # ∩ (U+2229) INTERSECTION
    p = recording()
    cubics = [
        ((122, 60), (122, 290), (122, 350), (122, 380)),
        ((122, 380), (122, 520), (192, 586), (300, 586)),
        ((300, 586), (408, 586), (478, 520), (478, 380)),
        ((478, 380), (478, 350), (478, 290), (478, 60)),
    ]
    calligraphic_stroke(p, cubics, rx=34, ry=26, samples_per_seg=8)
    g["\u2229"] = p

    # ≈ (U+2248) ALMOST EQUAL TO
    p = recording()
    for dy in (-74, 74):
        cubics = [
            ((80, AXIS + dy - 22), (134, AXIS + dy + 68), (206, AXIS + dy + 68), (300, AXIS + dy)),
            ((300, AXIS + dy), (394, AXIS + dy - 68), (466, AXIS + dy - 68), (520, AXIS + dy + 22)),
        ]
        calligraphic_stroke(p, cubics, rx=28, ry=25, angle=-0.3)
    g["\u2248"] = p

    # ≡ (U+2261) IDENTICAL TO
    p = recording()
    for y in (156, AXIS, 444):
        h_rect(p, 82, y - 26, 518, y + 26)
    g["\u2261"] = p

    # ≤ (U+2264) & ≥ (U+2265)
    p = recording()
    polyline(p, [(492, 554), (112, 376), (492, 198)], 52)
    h_rect(p, 108, 72, 496, 124)
    g["\u2264"] = p
    g["\u2265"] = transformed(p, Transform(-1, 0, 0, 1, 600, 0))

    # ⌐ (U+2310) REVERSED NOT SIGN
    p = recording()
    h_rect(p, 84, 346, 516, 400, anchor="top")
    v_rect(p, 84, 176, 138, 400, anchor="left")
    g["\u2310"] = p

    # ⌠ (U+2320) & ⌡ (U+2321) TOP / BOTTOM HALF INTEGRAL
    p = recording()
    cubics = [
        ((300, -300), (300, 320), (300, 560), (344, 650)),
        ((344, 650), (376, 714), (428, 738), (484, 718)),
    ]
    calligraphic_stroke(p, cubics, rx=34, ry=24)
    ellipse(p, 476, 706, 36, 36)
    g["\u2320"] = p
    g["\u2321"] = transformed(p, Transform(-1, 0, 0, -1, 600, 500))

    return g


def build_cp437_controls():
    g = {}

    # • (U+2022) BULLET
    p = recording(); ellipse(p, 300, AXIS, 116, 116); g["\u2022"] = p

    # ‼ (U+203C) DOUBLE EXCLAMATION MARK
    p = recording()
    for cx in (194, 406):
        pb = PathBuilder(p)
        pb.move(cx - 36, 720); pb.line(cx + 36, 720)
        pb.line(cx + 22, 200); pb.line(cx - 22, 200)
        pb.close(clockwise=True)
        ellipse(p, cx, 58, 52, 52)
    g["\u203c"] = p

    # Arrows: ← ↑ → ↓ ↔ ↕ ↨
    def _arrow_h(left=False, right=False):
        p = recording()
        x0 = 76 if left else 68
        x1 = 524 if right else 532
        rectangle(p, x0 + (48 if left else 0), AXIS - 26, x1 - (48 if right else 0), AXIS + 26)
        if right:
            polygon(p, [(x1, AXIS), (x1 - 156, AXIS + 136), (x1 - 156, AXIS - 136)])
        if left:
            polygon(p, [(x0, AXIS), (x0 + 156, AXIS + 136), (x0 + 156, AXIS - 136)])
        return p

    def _arrow_v(up=False, down=False, base=False):
        p = recording()
        y0 = 40 if not base else 108
        y1 = 660
        rectangle(p, 274, y0 + (48 if down else 0), 326, y1 - (48 if up else 0))
        if up:
            polygon(p, [(300, y1), (168, y1 - 152), (432, y1 - 152)])
        if down:
            polygon(p, [(300, y0), (168, y0 + 152), (432, y0 + 152)])
        if base:
            rectangle(p, 118, 20, 482, 74)
        return p

    g["\u2190"] = _arrow_h(left=True)
    g["\u2192"] = _arrow_h(right=True)
    g["\u2194"] = _arrow_h(left=True, right=True)
    g["\u2191"] = _arrow_v(up=True)
    g["\u2193"] = _arrow_v(down=True)
    g["\u2195"] = _arrow_v(up=True, down=True)
    g["\u21a8"] = _arrow_v(up=True, down=True, base=True)

    # ↵ (U+21B5) DOWNWARDS ARROW WITH CORNER LEFTWARDS (Return / Enter key in btop)
    p = recording()
    rectangle(p, 456, 234, 508, 610)
    rectangle(p, 138, 234, 508, 286)
    polygon(p, [(90, 260), (246, 396), (246, 124)])
    g["\u21b5"] = p

    # ⌂ (U+2302) HOUSE
    p = recording()
    polyline(p, [(94, 340), (300, 620), (506, 340)], 50)
    polyline(p, [(134, 360), (134, 60), (466, 60), (466, 360)], 50)
    g["\u2302"] = p

    # Triangles / pointers: ▲ ▼ ► ◄
    p = recording(); polygon(p, [(300, 620), (66, 100), (534, 100)]); g["\u25b2"] = p
    p = recording(); polygon(p, [(300, 100), (66, 620), (534, 620)]); g["\u25bc"] = p
    p = recording(); polygon(p, [(534, 350), (96, 86), (96, 614)]); g["\u25ba"] = p
    p = recording(); polygon(p, [(66, 350), (504, 86), (504, 614)]); g["\u25c4"] = p

    # ○ (U+25CB), ◘ (U+25D8), ◙ (U+25D9)
    p = recording(); ring(p, 300, 350, 204, 204, 54); g["\u25cb"] = p
    p = recording()
    rectangle(p, 20, -240, 580, 760, clockwise=True)
    ellipse(p, 300, 260, 134, 134, clockwise=False)
    g["\u25d8"] = p
    p = recording()
    rectangle(p, 20, -240, 580, 760, clockwise=True)
    ellipse(p, 300, 260, 192, 192, clockwise=False)
    ellipse(p, 300, 260, 118, 118, clockwise=True)
    g["\u25d9"] = p

    # ☺ (U+263A) & ☻ (U+263B)
    p = recording()
    ring(p, 300, 340, 236, 266, 48)
    ellipse(p, 212, 412, 34, 42)
    ellipse(p, 388, 412, 34, 42)
    cubics = [((188, 248), (224, 168), (376, 168), (412, 248))]
    calligraphic_stroke(p, cubics, rx=22, ry=22)
    g["\u263a"] = p

    p = recording()
    ellipse(p, 300, 340, 236, 266, clockwise=True)
    ellipse(p, 212, 412, 36, 44, clockwise=False)
    ellipse(p, 388, 412, 36, 44, clockwise=False)
    # Smiling mouth hole
    pb = PathBuilder(p)
    pb.move(182, 244)
    pb.curve((222, 152), (378, 152), (418, 244))
    pb.line(384, 256)
    pb.curve((356, 198), (244, 198), (216, 256))
    pb.close(clockwise=False)
    g["\u263b"] = p

    # ☼ (U+263C) WHITE SUN WITH RAYS
    p = recording()
    ring(p, 300, 350, 126, 126, 44)
    for k in range(8):
        ang = k * pi / 4.0
        segment(
            p,
            (300 + cos(ang) * 144, 350 + sin(ang) * 144),
            (300 + cos(ang) * 244, 350 + sin(ang) * 244),
            40,
        )
    g["\u263c"] = p

    # ♀ (U+2640) & ♂ (U+2642)
    p = recording()
    ring(p, 300, 480, 152, 152, 48)
    v_rect(p, 276, 44, 324, 340)
    h_rect(p, 178, 154, 422, 202)
    g["\u2640"] = p

    p = recording()
    ring(p, 244, 244, 152, 152, 48)
    segment(p, (346, 346), (512, 560), 48)
    polyline(p, [(376, 560), (512, 560), (512, 420)], 48)
    g["\u2642"] = p

    # Card suits: ♠ ♣ ♥ ♦
    # ♦ (U+2666)
    p = recording()
    polygon(p, [(300, 660), (514, 340), (300, 20), (86, 340)])
    g["\u2666"] = p

    # ♥ (U+2665)
    p = recording()
    pb = PathBuilder(p)
    pb.move(300, 40)
    pb.curve((220, 170), (74, 290), (74, 456))
    pb.curve((74, 574), (146, 650), (218, 650))
    pb.curve((264, 650), (288, 610), (300, 566))
    pb.curve((312, 610), (336, 650), (382, 650))
    pb.curve((454, 650), (526, 574), (526, 456))
    pb.curve((526, 290), (380, 170), (300, 40))
    pb.close(clockwise=True)
    g["\u2665"] = p

    # ♠ (U+2660)
    p = recording()
    pb = PathBuilder(p)
    pb.move(300, 676)
    pb.curve((380, 540), (526, 420), (526, 286))
    pb.curve((526, 178), (456, 128), (388, 128))
    pb.curve((346, 128), (322, 156), (300, 198))
    pb.curve((278, 156), (254, 128), (212, 128))
    pb.curve((144, 128), (74, 178), (74, 286))
    pb.curve((74, 420), (220, 540), (300, 676))
    pb.close(clockwise=True)
    polygon(p, [(270, 220), (330, 220), (390, 20), (210, 20)])
    g["\u2660"] = p

    # ♣ (U+2663)
    p = recording()
    ellipse(p, 300, 520, 126, 126)
    ellipse(p, 184, 300, 120, 120)
    ellipse(p, 416, 300, 120, 120)
    polygon(p, [(268, 340), (332, 340), (396, 20), (204, 20)])
    g["\u2663"] = p

    # ♪ (U+266A) & ♫ (U+266B)
    p = recording()
    ellipse(p, 214, 134, 108, 80)
    rectangle(p, 284, 134, 336, 676)
    polygon(p, [(284, 676), (506, 570), (506, 464), (284, 570)])
    g["\u266a"] = p

    p = recording()
    ellipse(p, 146, 118, 92, 70)
    ellipse(p, 434, 178, 92, 70)
    rectangle(p, 204, 118, 252, 624)
    rectangle(p, 492, 178, 540, 684)
    polygon(p, [(204, 624), (540, 684), (540, 594), (204, 534)])
    g["\u266b"] = p

    return g


def build_all_cp437(latin_glyphs):
    g = {}
    g.update(build_box_and_blocks())
    g.update(build_cp437_greek_and_math(latin_glyphs))
    g.update(build_cp437_controls())
    return g
