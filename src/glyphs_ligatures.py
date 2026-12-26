from fontTools.misc.transform import Transform

from drawing import (
    ADVANCE,
    AXIS,
    PathBuilder,
    arrow,
    calligraphic_stroke,
    chevron,
    current_style,
    diagonal_bar,
    ellipse,
    h_rect,
    polyline,
    recording,
    rectangle,
    transformed,
    v_rect,
)

# 106 coding ligatures aligned to AXIS=300 and Moon's Sun 12x22 serif geometry.
# Every sequence is unambiguous across C/C++, Rust, Python, JS/TS, Go, Haskell,
# Elixir, OCaml, F#, Swift, Kotlin, Scala, Erlang, SQL, Shell, HTML, and Markdown.
LIGATURES = [
    # Arrows (single, double, long, bidirectional, double-headed, maps-to, member)
    "--->", "<---", "<-->", "===>", "<===", "<==>",
    "-->", "<--", "<->", "->>", "<<-", "-<<", ">>-", ">->", "<-<",
    "==>", "<==", "<=>", "=>>",
    "|->", "<-|", "|=>", "<=|", "->*",
    "->", "<-", "=>",
    # Wavy arrows & tilde / regex operators
    "~~>", "<~~", "<~>",
    "~>", "<~", "~~", "=~", "~=", "!~",
    # Equality & comparison
    "===", "!==", "=/=", "=!=",
    "==", "!=", "<=", ">=", "<>",
    # Bit-shifts, pipes & functional composition
    ">>>=", "<<=", ">>=", "<<<", ">>>", "<<", ">>",
    "<|>", "|>", "<|",
    "=<<", ">=>", "<=<",
    "<*>", "<$>", "<+>",
    # Comments, tags & markup
    "<!---", "<!--", "////", "///", "//",
    "</>", "</", "/>", "/*", "*/",
    "####", "###", "##", "#!",
    # Logic, nullish, ranges, assignment & punctuation
    "+++", "++", "---", "--", "***", "**",
    "&&&", "&&=", "&&", "|||", "||=", "||",
    "??=", "??", "?.", "?:", "?=", "?!", "!!",
    ":::", "::=", "::", ":=",
    "...", "..=", "..<", "..>", "..",
    ";;",
    # Oxford brackets (OCaml/F#/Haskell arrays & quasiquoters)
    "[|", "|]",
]


def _wave(pen, x0, x1, cy=AXIS, amp=68, rx=28, ry=26, periods=1, flat_end_left=False, flat_end_right=False):
    """Smooth calligraphic wave for ~>, <~, ~~>, <~~, <~>, ~~, =~, ~=, !~."""
    span = (x1 - x0) / float(periods)
    cubics = []
    for k in range(periods):
        sx = x0 + k * span
        mx = sx + span * 0.5
        ex = sx + span
        y_start = cy if (k == 0 and flat_end_left) else (cy - amp * 0.25)
        y_end = cy if (k == periods - 1 and flat_end_right) else (cy + amp * 0.25)
        cubics.append((
            (sx, y_start),
            (sx + span * 0.16, cy + amp * 1.15),
            (sx + span * 0.34, cy + amp * 1.15),
            (mx, cy),
        ))
        cubics.append((
            (mx, cy),
            (sx + span * 0.66, cy - amp * 1.15),
            (sx + span * 0.84, cy - amp * 1.15),
            (ex, y_end),
        ))
    calligraphic_stroke(pen, cubics, rx=rx, ry=ry, angle=-0.28, samples_per_seg=8)


def _eq_bars(pen, x0, x1, offset=76, half_h=25):
    style = current_style()
    for y in (AXIS - offset, AXIS + offset):
        h_rect(pen, x0, y - half_h, x1, y + half_h, scale=style.line_scale)


def ligature_glyph(sequence, base_glyphs=None):
    """Build crisp, operator-axis-aligned coding ligatures matching Moon's Sun 12x22 style."""
    style = current_style()
    pen = recording()
    width = len(sequence) * ADVANCE
    center = width / 2.0
    w = 50

    # ------------------------------------------------------------------
    # Single, double, long & bidirectional arrows
    # ------------------------------------------------------------------
    if sequence in ("->", "-->", "--->"):
        arrow(pen, 84, width - 84, y=AXIS, width=w, right=True)
    elif sequence in ("<-", "<--", "<---"):
        arrow(pen, 84, width - 84, y=AXIS, width=w, left=True, right=False)
    elif sequence in ("<->", "<-->"):
        arrow(pen, 84, width - 84, y=AXIS, width=w, left=True, right=True)
    elif sequence in ("=>", "==>", "===>"):
        arrow(pen, 84, width - 84, y=AXIS, width=w, right=True, double=True)
    elif sequence in ("<==", "<==="):
        arrow(pen, 84, width - 84, y=AXIS, width=w, left=True, right=False, double=True)
    elif sequence in ("<=>", "<==>"):
        arrow(pen, 84, width - 84, y=AXIS, width=w, left=True, right=True, double=True)

    # Double-headed & Haskell single-shaft arrows
    elif sequence == "->>":
        arrow(pen, 84, width - 84, y=AXIS, width=w, right=True)
        polyline(pen, [(width - 435, AXIS + 150), (width - 270, AXIS), (width - 435, AXIS - 150)], w)
    elif sequence == "<<-":
        arrow(pen, 84, width - 84, y=AXIS, width=w, left=True, right=False)
        polyline(pen, [(435, AXIS + 150), (270, AXIS), (435, AXIS - 150)], w)
    elif sequence == "=>>":
        arrow(pen, 84, width - 294, y=AXIS, width=w, right=True, double=True)
        polyline(pen, [(width - 249, AXIS + 150), (width - 84, AXIS), (width - 249, AXIS - 150)], w)
    elif sequence == ">>-":
        chevron(pen, 249, AXIS, size=150, width=w, direction=-1)
        chevron(pen, 468, AXIS, size=150, width=w, direction=-1)
        h_rect(pen, 446, AXIS - 25, width - 84, AXIS + 25, scale=style.line_scale)
    elif sequence == "-<<":
        h_rect(pen, 84, AXIS - 25, width - 446, AXIS + 25, scale=style.line_scale)
        chevron(pen, width - 468, AXIS, size=150, width=w, direction=1)
        chevron(pen, width - 249, AXIS, size=150, width=w, direction=1)
    elif sequence == ">->":
        chevron(pen, 266, AXIS, size=150, width=w, direction=-1)
        arrow(pen, 250, width - 110, y=AXIS, width=w, right=True)
    elif sequence == "<-<":
        arrow(pen, 110, width - 250, y=AXIS, width=w, left=True, right=False)
        chevron(pen, width - 266, AXIS, size=150, width=w, direction=1)

    # Maps-to & pointer-to-member arrows
    elif sequence == "|->":
        v_rect(pen, 96, AXIS - 186, 150, AXIS + 186)
        arrow(pen, 144, width - 96, y=AXIS, width=w, right=True)
    elif sequence == "<-|":
        arrow(pen, 96, width - 144, y=AXIS, width=w, left=True, right=False)
        v_rect(pen, width - 150, AXIS - 186, width - 96, AXIS + 186)
    elif sequence == "|=>":
        v_rect(pen, 96, AXIS - 192, 150, AXIS + 192)
        arrow(pen, 144, width - 96, y=AXIS, width=w, right=True, double=True)
    elif sequence == "<=|":
        arrow(pen, 96, width - 144, y=AXIS, width=w, left=True, right=False, double=True)
        v_rect(pen, width - 150, AXIS - 192, width - 96, AXIS + 192)
    elif sequence == "->*" and base_glyphs is not None:
        arrow(pen, 84, 1136, y=AXIS, width=w, right=True)
        transformed(base_glyphs["*"], Transform(1, 0, 0, 1, 1180, -40)).replay(pen)

    # ------------------------------------------------------------------
    # Wavy arrows & tilde / regex operators
    # ------------------------------------------------------------------
    elif sequence in ("~>", "~~>"):
        periods = 2 if sequence == "~~>" else 1
        _wave(pen, 84, width - 134, cy=AXIS, amp=62, rx=28, ry=26, periods=periods, flat_end_right=True)
        polyline(pen, [(width - 264, AXIS + 152), (width - 96, AXIS), (width - 264, AXIS - 152)], w)
    elif sequence in ("<~", "<~~"):
        periods = 2 if sequence == "<~~" else 1
        _wave(pen, 134, width - 84, cy=AXIS, amp=62, rx=28, ry=26, periods=periods, flat_end_left=True)
        polyline(pen, [(264, AXIS + 152), (96, AXIS), (264, AXIS - 152)], w)
    elif sequence == "<~>":
        _wave(pen, 134, width - 134, cy=AXIS, amp=62, rx=28, ry=26, periods=2, flat_end_left=True, flat_end_right=True)
        polyline(pen, [(264, AXIS + 152), (96, AXIS), (264, AXIS - 152)], w)
        polyline(pen, [(width - 264, AXIS + 152), (width - 96, AXIS), (width - 264, AXIS - 152)], w)
    elif sequence == "~~":
        _wave(pen, 84, width - 84, cy=AXIS, amp=68, rx=28, ry=26, periods=2)
    elif sequence == "~=":
        # Distinct 2-stroke approx-equal ≃ (wave cleanly above single bar)
        h_rect(pen, 84, AXIS - 109, width - 84, AXIS - 59, scale=style.line_scale)
        _wave(pen, 92, width - 92, cy=AXIS + 72, amp=48, rx=27, ry=24)
    elif sequence == "=~":
        # Distinct 3-stroke regex match ≅ (wave comfortably spaced above =)
        h_rect(pen, 84, AXIS - 167, width - 84, AXIS - 121, scale=style.bar_scale)
        h_rect(pen, 84, AXIS - 57, width - 84, AXIS - 11, scale=style.bar_scale)
        _wave(pen, 94, width - 94, cy=AXIS + 114, amp=40, rx=26, ry=22)
    elif sequence == "!~":
        # Distinct slashed wave ≁ (regex non-match, no misleading = bar)
        _wave(pen, 88, width - 88, cy=AXIS, amp=68, rx=30, ry=27)
        diagonal_bar(pen, center + 130, AXIS + 216, center - 130, AXIS - 216, 54)

    # ------------------------------------------------------------------
    # Equality, inequality & comparison
    # ------------------------------------------------------------------
    elif sequence in ("==", "===", "!=", "!==", "=/="):
        if sequence in ("===", "!=="):
            gap3 = 138 if style.bold else 126
            ys = (AXIS - gap3, AXIS, AXIS + gap3)
        elif sequence == "=/=":
            ys = (AXIS - 80, AXIS + 80)
        else:
            ys = (AXIS - 76, AXIS + 76)
        for y in ys:
            h_rect(pen, 82, y - 25, width - 82, y + 25, scale=style.line_scale)
        if sequence == "!=":
            diagonal_bar(pen, center + 132, AXIS + 226, center - 132, AXIS - 226, 54)
        elif sequence == "!==":
            diagonal_bar(pen, center + 160, AXIS + 244, center - 160, AXIS - 244, 58)
        elif sequence == "=/=":
            diagonal_bar(pen, center + 164, AXIS + 236, center - 164, AXIS - 236, 56)
    elif sequence == "=!=" and base_glyphs is not None:
        _eq_bars(pen, 96, 584)
        transformed(base_glyphs["!"], Transform(1, 0, 0, 1, 600, 0)).replay(pen)
        _eq_bars(pen, 1216, 1704)
    elif sequence in ("<=", ">="):
        # Clean mathematical ≤ / ≥ coding ligature centered across 1200u
        if sequence == "<=":
            polyline(pen, [(width - 230, 548), (230, 366), (width - 230, 184)], 52)
        else:
            polyline(pen, [(230, 548), (width - 230, 366), (230, 184)], 52)
        h_rect(pen, 224, 62, width - 224, 114, scale=style.line_scale)

    # ------------------------------------------------------------------
    # Bit-shifts, pipes & functional composition
    # ------------------------------------------------------------------
    elif sequence == "<<=":
        chevron(pen, 146, AXIS, size=156, width=w, direction=1)
        chevron(pen, 476, AXIS, size=156, width=w, direction=1)
        _eq_bars(pen, 860, 1654)
    elif sequence == ">>=":
        chevron(pen, 302, AXIS, size=156, width=w, direction=-1)
        chevron(pen, 632, AXIS, size=156, width=w, direction=-1)
        _eq_bars(pen, 860, 1654)
    elif sequence == ">>>=":
        chevron(pen, 302, AXIS, size=156, width=w, direction=-1)
        chevron(pen, 622, AXIS, size=156, width=w, direction=-1)
        chevron(pen, 942, AXIS, size=156, width=w, direction=-1)
        _eq_bars(pen, 1170, 2254)
    elif sequence == "=<<":
        _eq_bars(pen, 146, 940)
        chevron(pen, 1168, AXIS, size=156, width=w, direction=1)
        chevron(pen, 1498, AXIS, size=156, width=w, direction=1)
    elif sequence == ">=>":
        chevron(pen, 302, AXIS, size=156, width=w, direction=-1)
        _eq_bars(pen, 436, 1364, offset=66, half_h=24)
        chevron(pen, 1654, AXIS, size=156, width=w, direction=-1)
    elif sequence == "<=<":
        chevron(pen, 146, AXIS, size=156, width=w, direction=1)
        _eq_bars(pen, 436, 1364, offset=66, half_h=24)
        chevron(pen, 1498, AXIS, size=156, width=w, direction=1)
    elif sequence == "|>":
        # Crisp hollow pipe-forward triangle ▷ (all 3 corners evenly rounded)
        polyline(pen, [(268, AXIS + 198), (932, AXIS), (268, AXIS - 198), (268, AXIS + 198)], 52)
        r_cap = 26 * (style.line_scale if style.bold else 1.0)
        ellipse(pen, 268, AXIS + 198, r_cap, r_cap, _raw=True)
    elif sequence == "<|":
        # Crisp hollow pipe-backward triangle ◁ (all 3 corners evenly rounded)
        polyline(pen, [(932, AXIS + 198), (268, AXIS), (932, AXIS - 198), (932, AXIS + 198)], 52)
        r_cap = 26 * (style.line_scale if style.bold else 1.0)
        ellipse(pen, 932, AXIS + 198, r_cap, r_cap, _raw=True)
    elif sequence == "<|>":
        # Symmetric Haskell/FP Alternative diamond with crisp center divider
        polyline(pen, [(900, AXIS + 200), (340, AXIS), (900, AXIS - 200), (1460, AXIS), (900, AXIS + 200)], 50)
        r_cap = 25 * (style.line_scale if style.bold else 1.0)
        ellipse(pen, 900, AXIS + 200, r_cap, r_cap, _raw=True)
        v_rect(pen, 875, AXIS - 200, 925, AXIS + 200)
    elif sequence in ("<*>", "<$>", "<+>") and base_glyphs is not None:
        mid_char = sequence[1]
        dy = -40 if mid_char == "*" else 0
        transformed(base_glyphs["<"], Transform(1, 0, 0, 1, 140, 0)).replay(pen)
        transformed(base_glyphs[mid_char], Transform(1, 0, 0, 1, 600, dy)).replay(pen)
        transformed(base_glyphs[">"], Transform(1, 0, 0, 1, 1060, 0)).replay(pen)
    elif sequence in ("<<", ">>", "<<<", ">>>", "<>", "</>", "</", "/>"):
        if sequence == "</>":
            chevron(pen, 174, AXIS, size=154, width=w, direction=1)
            diagonal_bar(pen, center + 124, 610, center - 124, -10, 54)
            chevron(pen, width - 174, AXIS, size=154, width=w, direction=-1)
        elif sequence == "<>":
            chevron(pen, 264, AXIS, size=172, width=w, direction=1)
            chevron(pen, width - 264, AXIS, size=172, width=w, direction=-1)
        elif sequence == "</":
            chevron(pen, 186, AXIS, size=156, width=w, direction=1)
            diagonal_bar(pen, 946, 610, 684, -10, 54)
        elif sequence == "/>":
            diagonal_bar(pen, 516, 610, 254, -10, 54)
            chevron(pen, width - 186, AXIS, size=156, width=w, direction=-1)
        else:
            direction = 1 if sequence.startswith("<") else -1
            count = len(sequence)
            step = 344
            span = (count - 1) * step
            start_x = (width - span) / 2.0 - (76 if direction > 0 else -76)
            for idx in range(count):
                chevron(pen, start_x + idx * step, AXIS, size=156, width=w, direction=direction)

    # ------------------------------------------------------------------
    # Comments, tags & markup
    # ------------------------------------------------------------------
    elif sequence in ("//", "///", "////"):
        count = len(sequence)
        step = 380 if count == 4 else 340
        span = (count - 1) * step
        start_x = (width - span) / 2.0
        for idx in range(count):
            cx = start_x + idx * step
            diagonal_bar(pen, cx + 166, 730, cx - 166, -130, 56)
    elif sequence in ("/*", "*/", "**", "***") and base_glyphs is not None:
        if sequence == "/*":
            transformed(base_glyphs["/"], Transform(1, 0, 0, 1, 56, 0)).replay(pen)
            transformed(base_glyphs["*"], Transform(1, 0, 0, 1, 564, -20)).replay(pen)
        elif sequence == "*/":
            transformed(base_glyphs["*"], Transform(1, 0, 0, 1, 36, -20)).replay(pen)
            transformed(base_glyphs["/"], Transform(1, 0, 0, 1, 544, 0)).replay(pen)
        elif sequence == "**":
            transformed(base_glyphs["*"], Transform(1, 0, 0, 1, 56, 0)).replay(pen)
            transformed(base_glyphs["*"], Transform(1, 0, 0, 1, 544, 0)).replay(pen)
        else:  # ***
            for dx in (112, 600, 1088):
                transformed(base_glyphs["*"], Transform(1, 0, 0, 1, dx, 0)).replay(pen)
    elif sequence in ("<!--", "<!---"):
        chevron(pen, 140, AXIS, size=152, width=w, direction=1)
        ehw_t = 42 if style.bold else 32
        ehw_b = 27 if style.bold else 20
        pb = PathBuilder(pen)
        pb.move(606 - ehw_t, 594); pb.line(606 + ehw_t, 594)
        pb.line(606 + ehw_b, 206); pb.line(606 - ehw_b, 206)
        pb.close(clockwise=True)
        ellipse(pen, 606, 86, 46, 46)
        h_rect(pen, 780, AXIS - 26, width - 84, AXIS + 26, scale=style.line_scale)
    elif sequence == "#!" and base_glyphs is not None:
        transformed(base_glyphs["#"], Transform(1, 0, 0, 1, 48, 0)).replay(pen)
        transformed(base_glyphs["!"], Transform(1, 0, 0, 1, 548, 0)).replay(pen)
    elif sequence in ("##", "###", "####") and base_glyphs is not None:
        count = len(sequence)
        step = 510
        span = (count - 1) * step
        start_cx = (width - span) / 2.0
        for idx in range(count):
            dx = start_cx + idx * step - 300.0
            transformed(base_glyphs["#"], Transform(1, 0, 0, 1, dx, 0)).replay(pen)

    # ------------------------------------------------------------------
    # Logic, nullish, ranges, assignment & punctuation
    # ------------------------------------------------------------------
    elif sequence in ("--", "---"):
        h_rect(pen, 84, AXIS - 28, width - 84, AXIS + 28, scale=style.line_scale)
    elif sequence in ("++", "+++"):
        h_rect(pen, 84, AXIS - 28, width - 84, AXIS + 28, scale=style.line_scale)
        xs = (340, 860) if sequence == "++" else (380, 900, 1420)
        for x in xs:
            v_rect(pen, x - 28, AXIS - 208, x + 28, AXIS + 208)
    elif sequence in ("||", "|||"):
        xs = (392, width - 392) if sequence == "||" else (484, 900, 1316)
        for x in xs:
            v_rect(pen, x - 29, -160, x + 29, 750)
    elif sequence == "||=":
        for x in (270, 560):
            v_rect(pen, x - 29, -160, x + 29, 750)
        _eq_bars(pen, 750, 1559)
    elif sequence in ("&&", "&&&", "&&=") and base_glyphs is not None:
        if sequence == "&&":
            for dx in (32, 568):
                transformed(base_glyphs["&"], Transform(1, 0, 0, 1, dx, 0)).replay(pen)
        elif sequence == "&&&":
            for dx in (64, 600, 1136):
                transformed(base_glyphs["&"], Transform(1, 0, 0, 1, dx, 0)).replay(pen)
        else:  # &&=
            transformed(base_glyphs["&"], Transform(1, 0, 0, 1, 50, 0)).replay(pen)
            transformed(base_glyphs["&"], Transform(1, 0, 0, 1, 570, 0)).replay(pen)
            _eq_bars(pen, 1196, 1685)
    elif sequence in ("??", "?.", "?:", "?!", "!!", ";;") and base_glyphs is not None:
        offsets = {
            "??": (38, 562),
            "?.": (42, 540),
            "?:": (42, 544),
            "?!": (48, 552),
            "!!": (96, 504),
            ";;": (80, 520),
        }[sequence]
        for ch, dx in zip(sequence, offsets):
            transformed(base_glyphs[ch], Transform(1, 0, 0, 1, dx, 0)).replay(pen)
    elif sequence == "?=" and base_glyphs is not None:
        transformed(base_glyphs["?"], Transform(1, 0, 0, 1, 20, 0)).replay(pen)
        _eq_bars(pen, 600, 1066)
    elif sequence == "??=" and base_glyphs is not None:
        transformed(base_glyphs["?"], Transform(1, 0, 0, 1, 30, 0)).replay(pen)
        transformed(base_glyphs["?"], Transform(1, 0, 0, 1, 490, 0)).replay(pen)
        _eq_bars(pen, 1110, 1656)
    elif sequence in ("::", ":::", ":=", "::="):
        if sequence == "::":
            xs = (350, 850)
        elif sequence == ":::":
            xs = (430, 900, 1370)
        elif sequence == ":=":
            xs = (248,)
        else:  # ::=
            xs = (254, 654)
        for x in xs:
            ellipse(pen, x, 58, 56, 56)
            ellipse(pen, x, 426, 56, 56)
        if sequence == ":=":
            _eq_bars(pen, 480, 1008)
        elif sequence == "::=":
            _eq_bars(pen, 920, 1602)
    elif sequence in ("..", "...", "..=", "..<", "..>"):
        if sequence == "..":
            xs = (360, 840)
        elif sequence == "...":
            xs = (360, 900, 1440)
        elif sequence == "..=":
            xs = (240, 680)
        else:  # ..< or ..>
            xs = (310, 766)
        for x in xs:
            ellipse(pen, x, 58, 58, 58)
        if sequence == "..=":
            _eq_bars(pen, 960, 1618)
        elif sequence == "..<" and base_glyphs is not None:
            transformed(base_glyphs["<"], Transform(1, 0, 0, 1, 1040, 0)).replay(pen)
        elif sequence == "..>" and base_glyphs is not None:
            transformed(base_glyphs[">"], Transform(1, 0, 0, 1, 1040, 0)).replay(pen)

    # ------------------------------------------------------------------
    # Oxford brackets [| and |] (content-hugging margins matching [ and ])
    # ------------------------------------------------------------------
    elif sequence == "[|":
        v_rect(pen, 400, -140, 460, 740, anchor="left")
        v_rect(pen, 610, -140, 670, 740)
        h_rect(pen, 400, 686, 980, 740, anchor="top")
        h_rect(pen, 400, -140, 980, -86, anchor="bottom")
    elif sequence == "|]":
        v_rect(pen, 740, -140, 800, 740, anchor="right")
        v_rect(pen, 530, -140, 590, 740)
        h_rect(pen, 220, 686, 800, 740, anchor="top")
        h_rect(pen, 220, -140, 800, -86, anchor="bottom")

    return pen
