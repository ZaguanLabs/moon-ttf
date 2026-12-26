#!/usr/bin/env python3
import subprocess
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
FONT = DIST / "Moon-Regular.ttf"
FONTS = {
    "Regular": DIST / "Moon-Regular.ttf",
    "Bold": DIST / "Moon-Bold.ttf",
    "Italic": DIST / "Moon-Italic.ttf",
    "BoldItalic": DIST / "Moon-BoldItalic.ttf",
}
OUTPUT = ROOT / "specimens"
BACKGROUND = "11151b"
FOREGROUND = "e6edf2"
ACCENT = "#82a9bd"
MUTED = "#7890a0"
LABEL_FONT = "/usr/share/fonts/TTF/dejavu/DejaVuSans.ttf"
LABEL_MONO = "/usr/share/fonts/TTF/dejavu/DejaVuSansMono.ttf"


def render_line(text, size=30, features=None, font=None):
    command = [
        "hb-view",
        f"--font-size={size}",
        "--margin=0",
        f"--background={BACKGROUND}",
        f"--foreground={FOREGROUND}",
    ]
    if features:
        command.append(f"--features={features}")
    command.extend(["-o", "-", str(font or FONT), "--", text])
    result = subprocess.run(command, stdout=subprocess.PIPE, check=True)
    return Image.open(BytesIO(result.stdout)).convert("RGB")


class Specimen:
    def __init__(self, width=1800, height=2200):
        self.image = Image.new("RGB", (width, height), f"#{BACKGROUND}")
        self.draw = ImageDraw.Draw(self.image)
        self.width = width

    def label(self, text, x, y, size=17, color=ACCENT, mono=False):
        font = ImageFont.truetype(LABEL_MONO if mono else LABEL_FONT, size)
        self.draw.text((x, y), text, font=font, fill=color)

    def line(self, text, x, y, size=30, features=None, spacing=14, font=None):
        line = render_line(text, size, features, font=font)
        if x + line.width > self.width - 40:
            raise ValueError(f"Specimen line is too wide: {line.width}px: {text[:60]}")
        self.image.paste(line, (x, y))
        return y + line.height + spacing

    def save(self, name, bottom):
        OUTPUT.mkdir(parents=True, exist_ok=True)
        self.image.crop((0, 0, self.width, bottom)).save(OUTPUT / name)


def main_specimen():
    specimen = Specimen()
    y = specimen.line("moon", 64, 34, 96, spacing=0)
    specimen.label("SUN 12x22, REIMAGINED AS A REFINED SERIF CODING FONT", 72, y + 4)
    y += 58
    specimen.label("CORE LATIN", 64, y)
    y += 32
    for text in [
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        "abcdefghijklmnopqrstuvwxyz",
        "0123456789  0O  1lI  5S  8B  6G  2Z",
        "! \" # $ % & ' ( ) * + , - . / : ; < = > ? @ [ \\ ] ^ _ ` { | } ~",
    ]:
        y = specimen.line(text, 64, y, 31, spacing=8)
    y += 24
    specimen.label("NORSK · ESPAÑOL · INTERNATIONAL LATIN", 64, y)
    y += 32
    for text in [
        "Blåbærsyltetøy · København · Ålesund · æøå ÆØÅ",
        "á é í ó ú ü ñ · Á É Í Ó Ú Ü Ñ · pingüino · corazón",
        "ä ö ü ß Ä Ö Ü ẞ · à â ç é è ê ë î ï ô û ù · Łódź · Đặng",
        "Ă â đ ê ô ơ ư · Ễ ễ Ệ ệ Ữ ữ Ự ự · Œœ · Ŋŋ · Łł",
    ]:
        y = specimen.line(text, 64, y, 30, spacing=8)
    y += 24
    specimen.label("CODING LIGATURES · CALT + LIGA", 64, y)
    y += 32
    for text in [
        "<- -> <-> <-- --> <--> => <== ==> <=> <==> |-> <-| |=> <=| ->*",
        "== === != !== =/= =!= <= >= <> =~ ~= !~ ~> <~ ~~> <~~ <~> ~~",
        "<< >> <<< >>> <<= >>= >>>= |> <| <|> =<< >=> <=< <*> <$> <+>",
        "</ /> </> /* */ // /// //// <!-- --> #! ## ### [| |]",
        "++ +++ -- --- ** *** && &&= || ||= ?? ??= ?. ?: ?= ?! !! :: ::: := ::= .. ... ..= ..< ..>",
    ]:
        y = specimen.line(text, 64, y, 27, spacing=8)
    y += 24
    specimen.label("IN THE EDITOR", 64, y)
    y += 32
    for text in [
        'const nordic = (value) => value |> normalize("NFC");',
        "if (a !== b && a >= 0) { count ??= 1; return ch <- [| 0..<n |]; }",
        "// Blåbærsyltetøy · pingüino · Đặng · Łódź · stig · still",
        "<!-- comments -->  /* disable calt/liga for literal operators */",
    ]:
        y = specimen.line(text, 64, y, 27, spacing=7)
    specimen.label(
        "MOON REGULAR · 1000 UPM · 600-UNIT ADVANCE · CCMP + LIGA + DLIG + HLIG + CALT",
        64,
        y + 18,
        color=MUTED,
    )
    specimen.save("moon-specimen.png", y + 62)


def international_specimen():
    specimen = Specimen(width=1900, height=2600)
    y = specimen.line("international moon", 64, 34, 64, spacing=0)
    specimen.label("COMPLETE LATIN BLOCKS + CP437 GREEK AND TERMINAL GLYPHS", 70, y + 4)
    y += 58
    blocks = [
        ("LATIN-1 SUPPLEMENT · PRINTABLE", 0x00A0, 0x00FF, 48),
        ("LATIN EXTENDED-A", 0x0100, 0x017F, 48),
        ("LATIN EXTENDED-B", 0x0180, 0x024F, 48),
        ("IPA EXTENSIONS", 0x0250, 0x02AF, 48),
        ("LATIN EXTENDED ADDITIONAL", 0x1E00, 0x1EFF, 48),
    ]
    for title, start, end, columns in blocks:
        specimen.label(title, 64, y)
        y += 30
        characters = [chr(cp) for cp in range(start, end + 1)]
        for offset in range(0, len(characters), columns):
            y = specimen.line("".join(characters[offset:offset + columns]), 64, y, 26, spacing=5)
        y += 20
    specimen.label("COMBINING DIACRITICAL MARKS · DOTTED CIRCLE BASE", 64, y)
    y += 30
    marks = [chr(cp) for cp in range(0x0300, 0x0370)]
    for offset in range(0, len(marks), 32):
        text = " ".join("\u25cc" + mark for mark in marks[offset:offset + 32])
        y = specimen.line(text, 64, y, 25, spacing=5)
    y += 20
    specimen.label("CP437 GREEK · SYMBOLS · BOX DRAWING", 64, y)
    y += 30
    for text in [
        "α ß Γ π Σ σ µ τ Φ Θ Ω δ ∞ φ ε ∩ ≡ ± ≥ ≤ ⌠ ⌡ ÷ ≈ ° ∙ · √ ⁿ ²",
        "┌─┬─┐ ╔═╦═╗ ╒═╤═╕ ╓─╥─╖ ├─┼─┤ ╠═╬═╣",
        "└─┴─┘ ╚═╩═╝ ╘═╧═╛ ╙─╨─╜ │ ─ ║ ═ ░ ▒ ▓ █",
    ]:
        y = specimen.line(text, 64, y, 28, spacing=7)
    specimen.save("moon-international.png", y + 34)


def ligature_specimen():
    specimen = Specimen(width=1900, height=2650)
    y = specimen.line("coding operators, connected", 64, 34, 56, spacing=0)
    specimen.label("CODING LIGATURES · DEFAULT ON (CALT + LIGA)", 64, y + 10)
    y += 42
    specimen.label("SOURCE TEXT", 64, y + 4, color=MUTED, mono=True)
    specimen.label("LIGATURES ON", 560, y + 4)
    specimen.label("LIGATURES OFF", 1250, y + 4, color=MUTED)
    y += 44
    rows = [
        "<- -> <-> <-- --> <--- --->",
        "=> <== ==> <=> <==> <=== ===>",
        "|-> <-| |=> <=| ->> <<- ->*",
        ">>- -<< >-> <-< =>> =<< >=> <=<",
        "== === != !== =/= =!= <= >= <>",
        "~> <~ ~~> <~~ <~> ~~ =~ ~= !~",
        "<< >> <<< >>> <<= >>= >>>=",
        "|> <| <|> <*> <$> <+> [| |]",
        "</ /> </> /* */ // /// ////",
        "<!-- <!--- #! ## ### ####",
        "++ +++ -- --- ** *** ;; !!",
        "&& &&& &&= || ||| ||=",
        "?? ??= ?. ?: ?= ?!",
        ":: ::: := ::= .. ... ..= ..< ..>",
    ]
    for text in rows:
        specimen.label(text, 64, y + 10, size=18, color=MUTED, mono=True)
        specimen.line(text, 560, y, 26, spacing=0)
        specimen.line(text, 1250, y, 26, features="calt=0,liga=0", spacing=0)
        y += 54

    y += 22
    specimen.label("OPT-IN TYPOGRAPHIC & HISTORICAL LIGATURES · OFF BY DEFAULT (DLIG · HLIG)", 64, y)
    y += 38
    typo_rows = [
        ("DEFAULT (OFF)", "stig still story const first office filter after", None),
        ("DLIG=1", "fi fl ff ffi ffl ft fj ct sp st Th Qu tt fb fh fk", "dlig=1"),
        ("DLIG WORDS", "first office difficult shuffle after fjord offbeat", "dlig=1"),
        ("HLIG=1", "The Quick space act aſſiſt ſtreet", "hlig=1"),
        ("UNICODE FB00..06", "ﬀ ﬁ ﬂ ﬃ ﬄ ﬅ ﬆ   ĳ Ĳ   æ Æ œ Œ ß ẞ", None),
    ]
    for label, text, feat in typo_rows:
        specimen.label(label, 64, y + 10, size=17, color=MUTED, mono=True)
        specimen.line(text, 340, y, 28, features=feat, spacing=0)
        y += 58

    specimen.label(
        "Every coding, discretionary, and historical ligature preserves the exact monospace cell advance.",
        64,
        y + 12,
        color=MUTED,
    )
    specimen.save("moon-ligatures.png", y + 58)


def legibility_specimen():
    specimen = Specimen(width=1500, height=700)
    y = specimen.line("stig invisible w ñÑ", 64, 34, 64, spacing=0)
    specimen.label("LOWERCASE LEGIBILITY · SUN 12x22 SERIFS · DOUBLE-STORY A/G · SMOOTH TILDE", 70, y + 4)
    y += 62
    specimen.label("16 PX & 20 PX · EDITOR SIZES", 64, y, color=MUTED)
    y += 28
    y = specimen.line("still plain plan pain story stig invisible tilde little illicit window niño mañana", 64, y, 16, spacing=10)
    y = specimen.line("still plain plan pain story stig invisible tilde little illicit window niño mañana", 64, y, 20)
    y += 20
    specimen.label("48 PX · LETTERFORM CHECK", 64, y, color=MUTED)
    y += 30
    y = specimen.line("stig invisible tilde w ñÑ a g r t s b e", 64, y, 48)
    specimen.label(
        "bracketed serifs · subtle vertical stress · distinct 1/l/I and 0/O · optically centered r, i, l, .",
        64,
        y + 8,
        color=MUTED,
    )
    specimen.save("moon-legibility.png", y + 52)


def _render_alpha_mask(text, size=25, features=None, font=None):
    command = [
        "hb-view",
        f"--font-size={size}",
        "--margin=0",
        "--background=000000",
        "--foreground=ffffff",
    ]
    if features:
        command.append(f"--features={features}")
    command.extend(["-o", "-", str(font or FONT), "--", text])
    result = subprocess.run(command, stdout=subprocess.PIPE, check=True)
    return Image.open(BytesIO(result.stdout)).convert("L")


def _paste_colored_line(canvas, x, y, spans, size=25, features=None):
    """Composite syntax-colored spans supporting mixed Regular/Bold/Italic/BoldItalic styles."""
    norm = [
        (sp[0], sp[1], sp[2] if len(sp) > 2 else "Regular")
        for sp in spans
    ]
    text = "".join(chunk for chunk, _, _ in norm)
    if not text:
        return int(round(size * 1.4))

    style_order = []
    for _, _, st_slug in norm:
        if st_slug not in style_order:
            style_order.append(st_slug)

    line_h = int(round(size * 1.4))
    for st_slug in style_order:
        # Preserve exact column grid by spacing out chunks from other styles
        masked_text = "".join(
            chunk if s == st_slug else (" " * len(chunk))
            for chunk, _, s in norm
        )
        mask = _render_alpha_mask(masked_text, size=size, features=features, font=FONTS[st_slug])
        line_h = mask.height
        color_img = Image.new("RGB", mask.size, f"#{FOREGROUND}")
        color_draw = ImageDraw.Draw(color_img)
        cell_w = mask.width / float(len(text))
        col = 0
        for chunk, color, s in norm:
            x0 = int(round(col * cell_w))
            x1 = int(round((col + len(chunk)) * cell_w))
            if s == st_slug:
                # Pad color strip slightly horizontally to cover italic overhang cleanly
                pad = int(round(cell_w * 0.45)) if "Italic" in st_slug else 0
                color_draw.rectangle([max(0, x0 - pad), 0, min(mask.width, x1 + pad), mask.height], fill=color)
            col += len(chunk)
        canvas.paste(color_img, (x, y), mask)
    return line_h


def _draw_window_frame(width, height, title, tabs=None, status_left="", status_right=""):
    outer_bg = "#0a0d12"
    win_bg = "#121720"
    bar_bg = "#171e29"
    border = "#273345"
    pad = 24
    title_h = 48
    status_h = 34 if (status_left or status_right) else 0

    img = Image.new("RGB", (width, height), outer_bg)
    draw = ImageDraw.Draw(img)

    # Rounded window shell
    draw.rounded_rectangle(
        [pad, pad, width - pad, height - pad],
        radius=14,
        fill=win_bg,
        outline=border,
        width=2,
    )
    # Title bar
    draw.rounded_rectangle(
        [pad + 1, pad + 1, width - pad - 1, pad + title_h],
        radius=13,
        fill=bar_bg,
    )
    draw.rectangle(
        [pad + 1, pad + title_h - 14, width - pad - 1, pad + title_h],
        fill=bar_bg,
    )
    draw.line([pad + 1, pad + title_h, width - pad - 1, pad + title_h], fill=border, width=1)

    # Subtle moonlit window controls
    for idx, dot_color in enumerate(("#d97777", "#e6c07b", "#89ca78")):
        cx = pad + 26 + idx * 22
        cy = pad + title_h // 2
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=dot_color)

    ui_font = ImageFont.truetype(LABEL_FONT, 15)
    mono_font = ImageFont.truetype(LABEL_MONO, 14)

    if tabs:
        tx = pad + 104
        for tab_name, active in tabs:
            tw = int(draw.textlength(tab_name, font=mono_font)) + 34
            if active:
                draw.rounded_rectangle(
                    [tx, pad + 8, tx + tw, pad + title_h + 1],
                    radius=8,
                    fill=win_bg,
                    outline=border,
                    width=1,
                )
                draw.line([tx + 1, pad + title_h, tx + tw - 1, pad + title_h], fill=win_bg, width=2)
                draw.text((tx + 17, pad + 17), tab_name, font=mono_font, fill="#e6edf2")
            else:
                draw.text((tx + 17, pad + 17), tab_name, font=mono_font, fill="#73879c")
            tx += tw + 8
        tw = int(draw.textlength(title, font=ui_font))
        draw.text((width - pad - 24 - tw, pad + 16), title, font=ui_font, fill="#6f8499")
    else:
        tw = int(draw.textlength(title, font=mono_font))
        draw.text(((width - tw) // 2, pad + 16), title, font=mono_font, fill="#9cb2c7")

    if status_h:
        sy = height - pad - status_h
        draw.rounded_rectangle(
            [pad + 1, sy, width - pad - 1, height - pad - 1],
            radius=13,
            fill=bar_bg,
        )
        draw.rectangle([pad + 1, sy, width - pad - 1, sy + 14], fill=bar_bg)
        draw.line([pad + 1, sy, width - pad - 1, sy], fill=border, width=1)
        draw.text((pad + 20, sy + 9), status_left, font=mono_font, fill="#7b93aa")
        rw = int(draw.textlength(status_right, font=mono_font))
        draw.text((width - pad - 20 - rw, sy + 9), status_right, font=mono_font, fill="#7b93aa")

    return img, draw, pad + 24, pad + title_h + 22


def code_in_action_specimen():
    """Render a syntax-highlighted editor showcase using Regular, Bold, Italic, and Bold Italic."""
    fg = "#e6edf2"
    kw = "#8ecae6"
    ty = "#f4c97a"
    st = "#95d5b2"
    op = "#c8a2f8"
    fn = "#7cc6fe"
    cm = "#6d8399"
    nu = "#f29e74"
    ln = "#4a5c70"

    R, B, I, BI = "Regular", "Bold", "Italic", "BoldItalic"

    code_lines = [
        [("// Moon Family · Regular, ", cm, I), ("Bold", cm, BI), (", ", cm, I), ("Italic", cm, I), (" & ", cm, I), ("Bold Italic", cm, BI), (" in action", cm, I)],
        [("struct ", kw, B), ("MoonConfig ", ty, B), ("{ ", fg, R), ("pitch", fg, R), (": ", op, R), ("u16", ty, R), (", ", fg, R), ("label", fg, R), (": ", op, R), ("&", op, R), ("'static ", kw, I), ("str", ty, R), (" }", fg, R)],
        [],
        [("fn ", kw, B), ("evaluate", fn, B), ("(items", fg, R), (": ", op, R), ("&", op, R), ("[", fg, R), ("i64", ty, R), ("], limit", fg, R), (": ", op, R), ("usize", ty, R), (") ", fg, R), ("->", op, B), (" ", fg, R), ("Result", ty, B), ("<", op, R), ("Vec", ty, R), ("<", op, R), ("i64", ty, R), (">, ", fg, R), ("Error", ty, B), ("> {", fg, R)],
        [("    ", fg, R), ("// Crisp identifiers: stig, still, story, const, first, filter", cm, I)],
        [("    ", fg, R), ("let ", kw, B), ("nordic ", fg, R), ("= ", op, R), ('"Blåbærsyltetøy · Ålesund · niño · mañana"', st, R), (";", fg, R)],
        [("    ", fg, R), ("let ", kw, B), ("mut ", kw, BI), ("offset ", fg, R), ("= ", op, R), ("0", nu, B), ("; ", fg, R), ("// distinct 0/O and 1/l/I", cm, I)],
        [],
        [("    ", fg, R), ("let ", kw, B), ("filtered", fg, R), (": ", op, R), ("Vec", ty, R), ("<", op, R), ("_", ty, R), ("> ", fg, R), ("= ", op, R), ("items.", fg, R), ("iter", fn, R), ("()", fg, R)],
        [("        .", fg, R), ("filter", fn, R), ("(|x| *x ", fg, R), (">=", op, B), (" ", fg, R), ("0 ", nu, R), ("&&", op, B), (" *x ", fg, R), ("!==", op, B), (" ", fg, R), ("42", nu, R), (")", fg, R)],
        [("        .", fg, R), ("map", fn, R), ("(|x| (x ", fg, R), ("<<=", op, B), (" ", fg, R), ("1", nu, R), (") ", fg, R), ("|>", op, B), (" ", fg, R), ("normalize", fn, I), (" ", fg, R), ("|->", op, B), (" ", fg, R), ("clamp", fn, I), (")", fg, R)],
        [("        .", fg, R), ("collect", fn, R), ("();", fg, R)],
        [],
        [("    ", fg, R), ("for ", kw, B), ("idx ", fg, I), ("in ", kw, B), ("0", nu, R), ("..<", op, B), ("limit {", fg, R)],
        [("        offset ", fg, R), ("??=", op, B), (" ", fg, R), ("1", nu, R), (";", fg, R)],
        [("        ", fg, R), ("if ", kw, B), ("nordic ", fg, R), ("=~", op, B), (" ", fg, R), ("/Ålesund/", st, I), (" ", fg, R), ("&&", op, B), (" nordic ", fg, R), ("!~", op, B), (" ", fg, R), ("/error/", st, I), (" {", fg, R)],
        [("            ch ", fg, R), ("<-", op, B), (" ", fg, R), ("[|", op, B), (" idx ", fg, I), ("==>", op, B), (" filtered[idx] ", fg, R), ("|]", op, B), (";", fg, R)],
        [("        }", fg, R)],
        [("    }", fg, R)],
        [("    ", fg, R), ("Ok", ty, B), ("(filtered) ", fg, R), ("/* disable calt/liga for literal operators */", cm, I)],
        [("}", fg, R)],
    ]

    size = 25
    line_step = 39
    width = 1480
    height = 24 * 2 + 48 + 34 + 22 + len(code_lines) * line_step + 24
    img, draw, x0, y = _draw_window_frame(
        width,
        height,
        title="ZaguanLabs/moon-ttf",
        tabs=[("pipeline.rs", True), ("ligatures.ts", False), ("README.md", False)],
        status_left="Moon Family · Regular / Bold / Italic / Bold Italic · 600u pitch",
        status_right="UTF-8 · Rust · 106 coding ligatures",
    )

    # Subtle active line highlight on line 11
    hl_y = y + 10 * line_step - 3
    draw.rectangle([25, hl_y, width - 25, hl_y + line_step], fill="#182130")
    draw.line([x0 + 54, 24 + 49, x0 + 54, height - 24 - 35], fill="#1e2938", width=1)

    for idx, spans in enumerate(code_lines, start=1):
        num = f"{idx:2d}"
        _paste_colored_line(img, x0, y, [(num, ln)], size=size)
        if spans:
            _paste_colored_line(img, x0 + 74, y, spans, size=size)
        y += line_step

    OUTPUT.mkdir(parents=True, exist_ok=True)
    img.save(OUTPUT / "moon-in-action-code.png")


def terminal_in_action_specimen():
    """Render a crisp terminal session showcasing CP437 box drawing, shades, and alignment."""
    fg = "#e6edf2"
    user_c = "#95d5b2"
    path_c = "#8ecae6"
    dim = "#687d92"
    accent = "#f4c97a"
    box_c = "#5b7a98"
    op = "#c8a2f8"
    bar_hi = "#7cc6fe"
    bar_lo = "#34465a"
    ok_c = "#95d5b2"

    # At size=30: exact integer cell_w=18px, box_h=33px (Sun 12x22 at 1.5x HiDPI!)
    size = 30
    box_step = 33
    text_step = 38

    # Each entry: (spans, step_after). Every box line is exactly 72 columns wide.
    rows = [
        (
            [
                ("stig@spifflemonk", user_c), (":", fg), ("~/dev/moon", path_c), ("$ ", fg),
                ("make verify", fg),
            ],
            text_step + 4,
        ),
        (
            [
                ("╔══════════════════════════════════════════════════════════════════════╗", box_c),
            ],
            box_step,
        ),
        (
            [
                ("║ ", box_c), ("MOON REGULAR 1.400", accent),
                ("  ·  ", dim), ("Sun 12x22 Inspired Serif Coding Font", fg),
                ("          ", fg), ("║", box_c),
            ],
            box_step,
        ),
        (
            [
                ("╠══════════════════════════╦═══════════════════╦═══════════════════════╣", box_c),
            ],
            box_step,
        ),
        (
            [
                ("║ ", box_c), ("Latin & IPA Blocks       ", fg), ("║ ", box_c), (" 1103 codepoints  ", accent),
                ("║ ", box_c), ("████████████████████ ", bar_hi), (" ║", box_c),
            ],
            box_step,
        ),
        (
            [
                ("╟──────────────────────────╫───────────────────╫───────────────────────╢", box_c),
            ],
            box_step,
        ),
        (
            [
                ("║ ", box_c), ("Coding Ligatures (calt)  ", fg), ("║ ", box_c), ("  106 operators   ", op),
                ("║ ", box_c), ("███████████████▓▓▒▒░ ", bar_hi), (" ║", box_c),
            ],
            box_step,
        ),
        (
            [
                ("╟──────────────────────────╫───────────────────╫───────────────────────╢", box_c),
            ],
            box_step,
        ),
        (
            [
                ("║ ", box_c), ("Fixed Advance & hmtx LSB ", fg), ("║ ", box_c), (" 600u / 1000 UPM  ", ok_c),
                ("║ ", box_c), ("████████████████████ ", ok_c), (" ║", box_c),
            ],
            box_step,
        ),
        (
            [
                ("╚══════════════════════════╩═══════════════════╩═══════════════════════╝", box_c),
            ],
            text_step + 6,
        ),
        (
            [
                ("┌────────────────┬───────────────────────┬─────────────────────────────┐", box_c),
            ],
            box_step,
        ),
        (
            [
                ("│ ", box_c), ("Check          ", accent), ("│ ", box_c), ("Sample                ", accent),
                ("│ ", box_c), ("Result                      ", accent), ("│", box_c),
            ],
            box_step,
        ),
        (
            [
                ("├────────────────┼───────────────────────┼─────────────────────────────┤", box_c),
            ],
            box_step,
        ),
        (
            [
                ("│ ", box_c), ("Colon & URL    ", fg), ("│ ", box_c), ("http://10.0.0.3:8080  ", path_c),
                ("│ ", box_c), ("OK  ", ok_c), ("00:12:34  std::vector   ", fg), ("│", box_c),
            ],
            box_step,
        ),
        (
            [
                ("│ ", box_c), ("Identifiers    ", fg), ("│ ", box_c), ("stig still const      ", fg),
                ("│ ", box_c), ("OK  ", ok_c), ("no default typo liga    ", dim), ("│", box_c),
            ],
            box_step,
        ),
        (
            [
                ("│ ", box_c), ("Operators      ", fg), ("│ ", box_c), ("a !== b && x >= 0     ", op),
                ("│ ", box_c), ("OK  ", ok_c), ("ch <- [| 0..<n |] |> f  ", op), ("│", box_c),
            ],
            box_step,
        ),
        (
            [
                ("└────────────────┴───────────────────────┴─────────────────────────────┘", box_c),
            ],
            text_step + 6,
        ),
        (
            [
                ("Ran 22 tests in 0.48s · ", dim), ("OK", ok_c),
                ("   fc-validate: ", dim), ("Satisfy en language", ok_c),
            ],
            text_step,
        ),
        (
            [
                ("stig@spifflemonk", user_c), (":", fg), ("~/dev/moon", path_c), ("$ ", fg),
                ("█", bar_hi),
            ],
            text_step,
        ),
    ]

    for spans, _ in rows:
        line_text = "".join(chunk for chunk, _ in spans)
        if line_text[0] in "╔║╠╟╚┌│├└":
            if len(line_text) != 72:
                raise ValueError(f"Terminal box line must be 72 chars, got {len(line_text)}: {line_text!r}")

    total_rows_h = sum(step for _, step in rows)
    width = 1420
    height = 24 * 2 + 48 + 34 + 22 + total_rows_h + 20
    img, _, x0, y = _draw_window_frame(
        width,
        height,
        title="stig@spifflemonk: ~/dev/moon — bash",
        status_left="Moon Regular · 30px · CP437 exact cell-edge box drawing",
        status_right="72×17 · 18×33px grid (12×22 @ 1.5×)",
    )

    for spans, step in rows:
        _paste_colored_line(img, x0 + 14, y, spans, size=size)
        y += step

    OUTPUT.mkdir(parents=True, exist_ok=True)
    img.save(OUTPUT / "moon-in-action-terminal.png")


def family_specimen():
    """Render a complete 4-style RIBBI family specimen (Regular, Bold, Italic, Bold Italic)."""
    specimen = Specimen(width=1800, height=2200)
    y = specimen.line("moon family", 64, 34, 82, spacing=0, font=FONTS["Regular"])
    specimen.label("REGULAR · BOLD · TRUE CURSIVE ITALIC · BOLD ITALIC · STRICT 600-UNIT PITCH", 70, y + 6)
    y += 58

    blocks = [
        ("REGULAR · WEIGHT 400 · UPRIGHT", FONTS["Regular"]),
        ("BOLD · WEIGHT 700 · PARAMETRIC VERTICAL-CONTRAST BOLD", FONTS["Bold"]),
        ("ITALIC · WEIGHT 400 · 10° TRUE CURSIVE SERIF (a f g k v w y z)", FONTS["Italic"]),
        ("BOLD ITALIC · WEIGHT 700 · 10° CURSIVE SERIF BOLD", FONTS["BoldItalic"]),
    ]
    for title, ttf in blocks:
        specimen.label(title, 64, y)
        y += 30
        for text in [
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ  0123456789  æøåÆØÅ ñÑ ßẞ",
            "abcdefghijklmnopqrstuvwxyz  stig still story const first filter window",
            "<- -> => !== >= <= |> <| |-> ??= 0..<n [| a <<= 1 |]  // Blåbærsyltetøy",
        ]:
            y = specimen.line(text, 64, y, 27, spacing=6, font=ttf)
        y += 22

    specimen.label("EDITOR SIZE COMPARISON · 18 PX · IDENTICAL COLUMN ALIGNMENT", 64, y)
    y += 32
    sample = 'fn moon(stig: &str) -> Result<bool> { // Blåbærsyltetøy · a !== b && x >= 0 }'
    for label, key in [("REGULAR", "Regular"), ("BOLD", "Bold"), ("ITALIC", "Italic"), ("BOLD ITALIC", "BoldItalic")]:
        specimen.label(label, 64, y + 4, size=15, color=MUTED, mono=True)
        specimen.line(sample, 210, y, 18, spacing=0, font=FONTS[key])
        y += 34

    specimen.label(
        "ALL FOUR STYLES SHARE 1000 UPM · 600u ADVANCE · 1100/-300 VERTICAL METRICS · RIBBI LINKED",
        64,
        y + 18,
        color=MUTED,
    )
    specimen.save("moon-family.png", y + 62)


def main():
    main_specimen()
    family_specimen()
    international_specimen()
    ligature_specimen()
    legibility_specimen()
    code_in_action_specimen()
    terminal_in_action_specimen()
    print(f"Wrote specimens to {OUTPUT}")


if __name__ == "__main__":
    main()
