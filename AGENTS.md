# Moon

Moon is a GPL-2.0 monospaced serif coding font that reimagines the Linux kernel's Sun 12x22
bitmap as TrueType outlines. It preserves Sun 12x22's tall proportions, crisp horizontal
bracketed serifs, subtle ~1.65:1 vertical-dominant stroke contrast, classic double-story
`a/g`, and CP437 character, crafted as smooth cubic Bezier outlines rather than traced
pixels or skeletonized polylines.

Version 1.500 has 1471 Unicode mappings (including `U+FB00..U+FB06` presentation
ligatures), comprehensive international Latin coverage, Norwegian and Spanish support,
complete Unicode Box Drawing (`U+2500..U+257F`), Block Elements (`U+2580..U+259F`), and
Braille Patterns (`U+2800..U+28FF`) spanning the full zero-lineGap cell height (`-300..1100`)
for seamless `btop`/TUI rendering, 106 coding ligatures active by default in
`calt` and `liga`, and 26 opt-in discretionary (`dlig`) and historical (`hlig`) letter
ligatures (`fi fl ff ffi ffl ft fj st ct sp Th Qu tt fb fh fk ffb ffh ffk` and long-s
`ſt ſi ſl ſs ſſ ſſi ſſl`) kept off by default so code identifiers and prose stay crisp.
A fixed 600-unit advance and `post.isFixedPitch = 1` are invariants, including for
ligatures and contextual word-healing alternates.

## Design Lessons

Small-size testing matters more than raw pixel tracing. Earlier Potrace blurring and
Zhang-Suen bitmap skeleton thinning mangled serifs, diagonals, and bowls, which forced
ad-hoc sans-serif overrides. Direct cubic-Bezier construction with an elliptical
calligraphic nib, unified seamless arch-to-stem contours, sturdy 42-unit bracketed serifs,
and +/-14-unit optical overshoot solved those failure modes while staying true to Sun
12x22: rendered comparisons at 14px, 16px, 20px, 22px, and 48px show crisp legibility on
`still`, `plain`, `plan`, `pain`, `story`, `stig`, `invisible`, `tilde`, `little`,
`illicit`, `window`, and `niño`. Contextual `i/l` alternates subtly refine adjacent stems
without changing advances.

## Build System

`make font` creates a project-local `uv` environment from `requirements.txt`, then runs
`src/build.py`. The builder validates `reference/font_sun12x22.c`, constructs vector
glyphs via `src/drawing.py`, `src/glyphs_latin.py`, `src/glyphs_italic.py`,
`src/glyphs_punct.py`, `src/glyphs_cp437.py`, `src/glyphs_ligatures.py`, and
`src/glyphs_typo_ligatures.py`, composes international Latin glyphs and calligraphic
diacritics, and emits `ccmp`, `dlig`, `hlig`, `liga`, and `calt` features with fontTools
for the full 4-style RIBBI family (`Regular`, `Bold`, `Italic`, `BoldItalic`).
Outputs are `dist/Moon-Regular.ttf`, `dist/Moon-Bold.ttf`, `dist/Moon-Italic.ttf`,
`dist/Moon-BoldItalic.ttf`, `dist/coverage.json`, and `dist/features.fea`.

`make specimens` renders all 7 PNG specimens headlessly with HarfBuzz and Pillow.
`make test` runs 23 family, coverage, metrics, `hmtx` LSB, shaping, ligature, and
legibility tests; `make verify` builds everything and runs `fc-validate` on all 4 TTFs.
Builds are deterministic. Installation is separate: copy `dist/Moon-*.ttf` to
`~/.local/share/fonts` and run `fc-cache -f` on that directory.
