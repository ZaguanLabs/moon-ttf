# Moon (`moon-ttf`)

A monospaced serif coding font family (**Regular**, **Bold**, **Italic**, and **Bold Italic**) inspired by the Linux kernel's iconic **`sun12x22`** console font — crafted directly as smooth TrueType Bezier outlines with true cursive serif italics, parametric bold contrast, 106 coding ligatures, comprehensive international Latin coverage, and pixel-exact CP437 box drawing.

![Moon in a code editor](specimens/moon-in-action-code.png)

## Why "Moon"?

Anyone who has spent long nights on a Linux virtual console knows **`sun12x22`** (`lib/fonts/font_sun12x22.c`) — the tall, crisp, classic Sun Microsystems workstation serif font that looks effortlessly legible even on a bare framebuffer.

Bitmap fonts don't scale gracefully to modern HiDPI displays, editors, and terminals, and auto-tracing pixels ruins serifs and bowls. **Moon** is our scalable, late-night, dark-mode counterpart to **Sun**: it reflects Sun 12x22's tall proportions, sturdy bracketed serifs, classic double-story `a` and `g`, and CP437 character — rebuilt from scratch as smooth cubic-to-quadratic Bezier outlines. (Even its `.notdef` fallback glyph is a tiny crescent moon.)

## The Full Family (Regular · Bold · Italic · Bold Italic)

Moon ships as a properly RIBBI-linked 4-style TrueType family sharing identical vertical metrics (`1100 / -300`) and strict `600`-unit advances so mixing weights and styles on the same line never shifts columns or line height:

- **Moon Regular (`400`)**: Sun 12x22 proportions, subtle ~1.65:1 vertical-dominant contrast, sturdy bracketed serifs, and double-story `a` / `g`.
- **Moon Bold (`700`)**: Parametric vertical-dominant bold (~1.38x vertical stems, ~1.26x horizontals) that grows bowls inward to keep counters crisp at 14px–18px without breaking monospace pitch or CP437 cell edges.
- **Moon Italic (`400`, `10°`)**: **True cursive serif italic** — not merely slanted Roman — featuring hand-crafted single-story cursive `a` and `g`, descending cursive `f` and `ſ`, fluid cursive `k`, `v`, `w`, `x`, `y`, `z`, angled calligraphic entry flags, upturned exit tails, matched slanted diacritics, and upright CP437 box drawing so terminal borders never skew.
- **Moon Bold Italic (`700`, `10°`)**: Combines every cursive italic letterform with full parametric Bold weight.

![Moon 4-style family specimen](specimens/moon-family.png)

## In Action

### Terminal & CP437 Box Drawing

Exact cell-edge CP437 box drawing, blocks, shades, and optically centered punctuation (`:`, `.`, `/`, `1lI`, `0O`) keep terminals, TUI dashboards, and URLs razor-sharp:

![Moon in a terminal](specimens/moon-in-action-terminal.png)

### Small-Size Legibility

Designed and tested at real editor sizes (14px–24px) as well as HiDPI displays. Subtle `calt` contextual alternates harmonize stem clusters (`still`, `tilde`, `little`, `illicit`, `window`) while keeping every single glyph at an exact 600-unit pitch:

![Lowercase legibility specimen](specimens/moon-legibility.png)

### Complete Specimen

![Moon specimen](specimens/moon-specimen.png)

## Highlights

- **Pure vector construction:** Drawn directly as smooth cubic Bezier outlines (converted to TrueType quadratic splines) with subtle ~1.65:1 vertical-dominant stroke contrast, sturdy 42-unit bracketed serifs, teardrop terminals, and +/-14-unit optical overshoot.
- **Strict monospace geometry:** 1000 UPM, fixed 600-unit advance (`post.isFixedPitch = 1`), `hmtx` left sidebearings matched to `glyf.xMin`, 700-unit cap height, 740-unit ascenders, and 500-unit x-height.
- **Unmistakable coding characters:** Dotted slender `0` vs `O`, distinct `1 / l / I`, classic double-story `a` and `g`, angled Sun 12x22 ascender flags on `b d h k`, and optically centered `:`, `;`, `.`, `,`, `i`, `l`, and `r`.
- **106 coding ligatures active by default (`calt` + `liga`):** Axis-aligned arrows, pipes, comparisons, shifts, ranges, comments, logical assignments, and Oxford brackets — curated to avoid collisions with real syntax (e.g. Rust `(|x|)` / `(||)`, C++ `Vec<::T>` / `Vec<int*>`, and `/**/`).
- **Zero surprise prose mutations:** Typographic and historical letter ligatures (`fi fl ff ffi ffl ft fj st ct sp Th Qu tt fb fh fk ffb ffh ffk` and long-s `ſt ſi ſl ſs ſſ ſſi ſſl`) are strictly **opt-in** via `dlig` and `hlig`, so code identifiers and everyday words (`stig`, `still`, `const`, `first`, `filter`, `struct`) stay crisp by default.
- **International Latin, Box Drawing, Blocks & Braille:** 1471 Unicode mappings (1612 glyphs), canonical `ccmp` composition, zero-width combining marks, dedicated Norwegian (`æ ø å Æ Ø Å`) and Spanish (`ñ Ñ á é í ó ú ü`) forms, complete Unicode Box Drawing (`U+2500..U+257F`, including `btop` rounded corners `╭╮╯╰`), Block Elements (`U+2580..U+259F`), and Braille Patterns (`U+2800..U+28FF`) spanning the full zero-lineGap cell height (`-300..1100`) for unbroken terminal borders.

## Ligatures

Default coding ligatures (`calt` + `liga`, active by default):

```text
Arrows & maps-to:   <- -> <-> <-- --> <--- ---> <-->
                    => <== ==> <=> <==> <=== ===>
                    |-> <-| |=> <=| ->> <<- -<< >>- >-> <-< =>> ->*
Pipes & FP:         |> <| <|> =<< >=> <=< <*> <$> <+> [| |]
Equality & waves:   == === != !== =/= =!= <= >= <>
                    ~> <~ ~~> <~~ <~> ~~ =~ ~= !~
Shifts & comments:  << >> <<< >>> <<= >>= >>>=
                    </ /> </> /* */ // /// //// <!-- <!--- #! ## ### ####
Logic & ranges:     ++ +++ -- --- ** *** && &&& &&= || ||| ||=
                    ?? ??= ?. ?: ?= ?! !! :: ::: := ::= .. ... ..= ..< ..> ;;
```

Opt-in discretionary (`dlig`) and historical (`hlig`) letter ligatures (off by default):

```text
dlig:        fi fl ff ffi ffl ft fj ct sp st Th Qu tt fb fh fk ffb ffh ffk
hlig:        st ct sp Th Qu  ſt ſi ſl ſs ſſ ſſi ſſl
U+FB00..06:  ﬀ ﬁ ﬂ ﬃ ﬄ ﬅ ﬆ
```

Disable `calt` and `liga` in your editor or terminal to render literal source characters. Every ligature preserves the exact total advance (`len × 600`) of its source characters:

![Ligature comparison](specimens/moon-ligatures.png)

## International Coverage

Moon covers every codepoint across these Unicode Latin blocks, plus CP437 Greek, math, terminal symbols, shades, blocks, box drawing, and `U+FB00..U+FB06`:

| Block | Coverage |
|---|---:|
| ASCII | 95/95 |
| Latin-1 Supplement (printable) | 96/96 |
| Latin Extended-A | 128/128 |
| Latin Extended-B | 208/208 |
| IPA Extensions | 96/96 |
| Combining Diacritical Marks | 112/112 |
| Latin Extended Additional | 256/256 |
| Box Drawing (`U+2500..U+257F`) | 128/128 |
| Block Elements (`U+2580..U+259F`) | 32/32 |
| Braille Patterns (`U+2800..U+28FF`) | 256/256 |

The generated [coverage report](dist/coverage.json) records the exact counts (1471 Unicode mappings, 1612 glyphs). CJK, Arabic, Hebrew, Indic, and other non-Latin scripts are outside this release's scope.

![International specimen](specimens/moon-international.png)

## Installation

Grab all four ready-to-use font styles directly from [`dist/`](dist/) (`Moon-Regular.ttf`, `Moon-Bold.ttf`, `Moon-Italic.ttf`, `Moon-BoldItalic.ttf`):

**Linux**

```sh
mkdir -p ~/.local/share/fonts
cp dist/Moon-*.ttf ~/.local/share/fonts/
fc-cache -f ~/.local/share/fonts
```

**macOS**

```sh
cp dist/Moon-*.ttf ~/Library/Fonts/
```

**Windows**

Select all four `dist/Moon-*.ttf` files, right-click, and choose **Install** (or **Install for all users**).

## Build and Verify

Requirements: `uv`, HarfBuzz (`hb-shape` and `hb-view`), fontconfig (`fc-validate`), and DejaVu Sans for specimen labels. Python dependencies are pinned in `requirements.txt` and installed into a project-local `.venv`.

```sh
git clone https://github.com/ZaguanLabs/moon-ttf.git
cd moon-ttf
make verify
```

Individual targets:

```sh
make font       # build all four dist/Moon-*.ttf styles, coverage.json, and features.fea
make specimens  # render all seven PNG specimens headlessly with HarfBuzz
make test       # run 23 family, coverage, metrics, shaping, ligature, and legibility tests
```

Builds are deterministic: repeated builds from the same source produce identical TTF bytes.

## Repository Layout

- `src/build.py` — 4-style RIBBI family builder, Unicode composition, diacritics, and OpenType features (`ccmp`, `dlig`, `hlig`, `liga`, `calt`).
- `src/drawing.py` — Style engine (`Regular`, `Bold`, `Italic`, `BoldItalic`), cubic Bezier path builder, bracketed serif primitives, and calligraphic elliptical-nib stroke engine.
- `src/glyphs_latin.py` — Sun 12x22-inspired uppercase, lowercase, digits, and core European Latin glyphs (Regular & Bold).
- `src/glyphs_italic.py` — Hand-crafted true cursive serif italic lowercase (`a`–`z`, `ı`, `ȷ`, `ſ`, `æ`, `ŋ`, `ø`, `ł`, `đ`, `ħ`) for Italic & Bold Italic.
- `src/glyphs_punct.py` — ASCII punctuation, operators, and Latin-1 currency, punctuation, and fractions.
- `src/glyphs_cp437.py` — Exact cell-edge CP437 box drawing, blocks, shades, Greek, math, and terminal symbols (kept upright in Italic).
- `src/glyphs_ligatures.py` — All 106 coding ligatures aligned to the operator axis.
- `src/glyphs_typo_ligatures.py` — All 26 opt-in discretionary/historical ligatures plus `U+FB00..U+FB06`.
- `src/render.py` — Headless HarfBuzz specimen and multi-style in-action screenshot renderer.
- `reference/font_sun12x22.c` — Unmodified GPL-2.0 reference bitmap data from the Linux kernel.
- `dist/Moon-*.ttf` — Ready-to-use TrueType font family (`Regular`, `Bold`, `Italic`, `BoldItalic`).
- `tests/test_font.py` — Automated RIBBI family, coverage, metrics, `hmtx` LSB, shaping, and ligature tests.

## License and Attribution

Moon is distributed under the **GNU General Public License version 2.0**; see [COPYING](COPYING).

The design takes inspiration and reference data from the Linux kernel's `lib/fonts/font_sun12x22.c` (`GPL-2.0`), preserved unmodified in [`reference/font_sun12x22.c`](reference/font_sun12x22.c).

- Upstream reference: <https://github.com/torvalds/linux/blob/master/lib/fonts/font_sun12x22.c>
