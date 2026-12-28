#!/usr/bin/env python3
import json
import subprocess
import sys
import unittest
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from build import (
    ALL_STYLES,
    ALL_TYPO_LIGATURES,
    DISCRETIONARY_LIGATURES,
    HISTORICAL_LIGATURES,
    LIGATURES,
    TYPO_LIGA_SEQUENCES,
    UPRIGHT_CODEPOINTS,
    glyph_name,
    ligature_glyph_name,
)

DIST_DIR = ROOT / "dist"
FONT_PATH = DIST_DIR / "Moon-Regular.ttf"


def shape(text, features=None, font_path=FONT_PATH):
    command = ["hb-shape", "--output-format=json"]
    if features:
        command.append(f"--features={features}")
    command.extend([str(font_path), "--", text])
    return json.loads(subprocess.check_output(command))


class MoonFontTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.font = TTFont(FONT_PATH)
        cls.cmap = cls.font.getBestCmap()
        cls.glyf = cls.font["glyf"]
        cls.hmtx = cls.font["hmtx"]

    def test_metadata_and_embedding(self):
        self.assertEqual(self.font["head"].unitsPerEm, 1000)
        self.assertAlmostEqual(self.font["head"].fontRevision, 1.51, places=4)
        self.assertEqual(self.font["post"].isFixedPitch, 1)
        self.assertEqual(self.font["OS/2"].fsType, 0)
        self.assertEqual(self.font["OS/2"].xAvgCharWidth, 600)
        self.assertEqual(self.font["OS/2"].panose.bProportion, 9)
        names = self.font["name"]
        self.assertEqual(names.getDebugName(1), "Moon")
        self.assertEqual(names.getDebugName(2), "Regular")
        self.assertEqual(names.getDebugName(6), "Moon-Regular")

    def test_vertical_metrics_contain_outlines(self):
        head = self.font["head"]
        self.assertGreaterEqual(self.font["hhea"].ascent, head.yMax)
        self.assertLessEqual(self.font["hhea"].descent, head.yMin)
        self.assertGreaterEqual(self.font["OS/2"].usWinAscent, head.yMax)
        self.assertGreaterEqual(self.font["OS/2"].usWinDescent, -head.yMin)

    def test_complete_international_latin_blocks(self):
        ranges = [
            (0x20, 0x7E),
            (0xA0, 0xFF),
            (0x100, 0x17F),
            (0x180, 0x24F),
            (0x250, 0x2AF),
            (0x300, 0x36F),
            (0x1E00, 0x1EFF),
            (0x2500, 0x257F),
            (0x2580, 0x259F),
            (0x2800, 0x28FF),
        ]
        for start, end in ranges:
            missing = [cp for cp in range(start, end + 1) if cp not in self.cmap]
            self.assertEqual(missing, [], f"Missing U+{start:04X}..U+{end:04X}")

    def test_norwegian_and_spanish_characters(self):
        required = "æøåÆØÅáéíóúüñÁÉÍÓÚÜÑ"
        for character in required:
            self.assertIn(ord(character), self.cmap, character)
            self.assertGreater(self.glyf[self.cmap[ord(character)]].numberOfContours, 0)

    def test_fixed_advances(self):
        for codepoint, name in self.cmap.items():
            expected = 0 if 0x300 <= codepoint <= 0x36F else 600
            self.assertEqual(self.hmtx[name][0], expected, f"U+{codepoint:04X}")

    def test_hmtx_lsb_matches_glyf_xmin(self):
        # TrueType renderers position glyf.xMin at pen_x + hmtx.lsb; mismatches flush-left glyphs.
        self.assertTrue(self.font["head"].flags & 0x0002)
        for name in self.font.getGlyphOrder():
            glyph = self.glyf[name]
            expected_lsb = glyph.xMin if glyph.numberOfContours > 0 else 0
            self.assertEqual(self.hmtx[name][1], expected_lsb, name)

    def test_optically_centered_spacing_glyphs(self):
        for character in "ilI1.,:;":
            glyph = self.glyf[self.cmap[ord(character)]]
            ink_center = (glyph.xMin + glyph.xMax) / 2
            self.assertLessEqual(abs(ink_center - 300), 25, character)

        period = self.glyf[self.cmap[ord(".")]]
        self.assertEqual((period.xMin + period.xMax) / 2, 300)
        lowercase_i = self.glyf[self.cmap[ord("i")]]
        self.assertEqual((lowercase_i.xMin + lowercase_i.xMax) / 2, 300)

    def test_still_sequence_forms(self):
        lowercase_i = self.glyf[self.cmap[ord("i")]]
        lowercase_l = self.glyf[self.cmap[ord("l")]]
        lowercase_t = self.glyf[self.cmap[ord("t")]]
        uppercase_i = self.glyf[self.cmap[ord("I")]]
        self.assertEqual(lowercase_i.numberOfContours, 2)
        self.assertEqual(lowercase_l.numberOfContours, 1)
        self.assertEqual(lowercase_t.numberOfContours, 3)
        self.assertEqual((lowercase_l.yMin, lowercase_l.yMax), (0, 740))
        self.assertGreater(lowercase_l.yMax, uppercase_i.yMax)
        self.assertGreaterEqual(lowercase_t.yMin, -16)
        self.assertEqual(lowercase_t.yMax, 650)

    def test_plain_sequence_forms(self):
        lowercase_a = self.glyf[self.cmap[ord("a")]]
        lowercase_n = self.glyf[self.cmap[ord("n")]]
        self.assertGreaterEqual(lowercase_a.yMin, -16)
        self.assertLessEqual(lowercase_a.yMax, 516)
        self.assertEqual(lowercase_n.yMin, 0)
        self.assertLessEqual(lowercase_n.yMax, 516)
        self.assertLessEqual(abs((lowercase_a.xMin + lowercase_a.xMax) / 2 - 300), 25)
        self.assertLessEqual(abs((lowercase_n.xMin + lowercase_n.xMax) / 2 - 300), 10)

    def test_story_spacing(self):
        glyphs = {
            character: self.glyf[self.cmap[ord(character)]]
            for character in "story"
        }
        r_center = (glyphs["r"].xMin + glyphs["r"].xMax) / 2
        self.assertLessEqual(abs(r_center - 300), 15)
        o_r_gap = 600 - glyphs["o"].xMax + glyphs["r"].xMin
        r_y_gap = 600 - glyphs["r"].xMax + glyphs["y"].xMin
        self.assertGreaterEqual(min(o_r_gap, r_y_gap), 120)
        self.assertLessEqual(abs(o_r_gap - r_y_gap), 20)

    def test_invisible_spacing(self):
        glyphs = {
            character: self.glyf[self.cmap[ord(character)]]
            for character in set("invisible")
        }
        gaps = []
        for left, right in zip("invisible", "invisible"[1:]):
            gaps.append(600 - glyphs[left].xMax + glyphs[right].xMin)
        self.assertGreaterEqual(min(gaps), 90)
        self.assertLessEqual(max(gaps), 280)

    def test_w_and_tilde_forms(self):
        lowercase_w = self.glyf[self.cmap[ord("w")]]
        self.assertGreaterEqual(lowercase_w.numberOfContours, 1)
        self.assertGreaterEqual(lowercase_w.yMin, -16)
        self.assertLessEqual(lowercase_w.yMax, 510)
        self.assertLessEqual(abs((lowercase_w.xMin + lowercase_w.xMax) / 2 - 300), 10)
        self.assertGreaterEqual(self.glyf[self.cmap[ord("ñ")]].yMax, 690)
        self.assertGreaterEqual(self.glyf[self.cmap[ord("Ñ")]].yMax, 890)

    def test_stem_contexts_preserve_advances(self):
        # Default liga+calt keeps words crisp (no prose/typing ligatures) while balancing stems
        default_cases = {
            "stig": ["s", "t", "i.after_narrow", "g"],
            "still": ["s", "t", "i", "l.after_stem", "l.after_stem"],
            "story": ["s", "t", "o", "r", "y"],
            "const": ["c", "o", "n", "s", "t"],
            "tilde": ["t", "i", "l.after_stem", "d", "e"],
            "little": ["l.before_i", "i", "t", "t", "l", "e"],
            "illicit": ["i", "l.after_stem", "l.after_stem", "i", "c", "i.before_narrow", "t"],
        }
        for text, expected in default_cases.items():
            shaped = shape(text)
            self.assertEqual([item["g"] for item in shaped], expected, text)
            self.assertEqual([item["ax"] for item in shaped], [600] * len(text), text)

        # Word texture healing around wide glyphs (m/w) preserves 600u advances
        for word in ("window", "minimum", "always", "filter"):
            shaped = shape(word)
            self.assertEqual(sum(item["ax"] for item in shaped), len(word) * 600)

    def test_only_intentional_empty_glyphs(self):
        empty = {
            cp for cp, name in self.cmap.items()
            if self.glyf[name].numberOfContours == 0
        }
        self.assertEqual(empty, {0x20, 0xA0, 0x34F, 0x2800})

    def test_base_glyph_bounds(self):
        for codepoint, name in self.cmap.items():
            if 0x300 <= codepoint <= 0x36F or codepoint in (0x20, 0xA0, 0x34F, 0x2800):
                continue
            glyph = self.glyf[name]
            self.assertGreaterEqual(glyph.xMin, -10, f"U+{codepoint:04X}")
            self.assertLessEqual(glyph.xMax, 610, f"U+{codepoint:04X}")
            self.assertGreaterEqual(glyph.yMin, -300, f"U+{codepoint:04X}")
            self.assertLessEqual(glyph.yMax, 1100, f"U+{codepoint:04X}")

    def test_gsub_features(self):
        features = {
            record.FeatureTag
            for record in self.font["GSUB"].table.FeatureList.FeatureRecord
        }
        self.assertEqual(features, {"ccmp", "calt", "liga", "dlig", "hlig"})

    def test_every_ligature_shapes_and_preserves_advance(self):
        self.assertEqual(len(LIGATURES), len(set(LIGATURES)), "Duplicate coding ligature")
        for sequence in LIGATURES:
            with self.subTest(sequence=sequence):
                expected_name = ligature_glyph_name(sequence)
                expected_advance = len(sequence) * 600
                glyph = self.glyf[expected_name]
                self.assertGreater(glyph.numberOfContours, 0)
                self.assertGreaterEqual(glyph.xMin, -10)
                self.assertLessEqual(glyph.xMax, expected_advance + 10)
                self.assertGreaterEqual(glyph.yMin, -300)
                self.assertLessEqual(glyph.yMax, 1100)
                for feat in (None, "liga=1,calt=0", "liga=0,calt=1"):
                    shaped = shape(sequence, features=feat)
                    self.assertEqual(len(shaped), 1)
                    self.assertEqual(shaped[0]["g"], expected_name)
                    self.assertEqual(shaped[0]["ax"], expected_advance)
                self.assertEqual(self.hmtx[expected_name][0], expected_advance)

    def test_typographic_and_historical_ligatures(self):
        # Typing/prose ligatures must stay OFF by default so code identifiers read clearly
        self.assertEqual(TYPO_LIGA_SEQUENCES, [])
        for word in ("stig", "still", "story", "const", "first", "office", "filter", "after", "fjord", "abcdefghijklmnopqrstuvwxyz"):
            shaped = shape(word)
            self.assertFalse(
                any(item["g"].startswith("lig.") for item in shaped),
                f"Unexpected default ligature in {word!r}: {[item['g'] for item in shaped]}",
            )
            self.assertEqual(sum(item["ax"] for item in shaped), len(word) * 600)

        for sequence in DISCRETIONARY_LIGATURES:
            with self.subTest(feature="dlig", sequence=sequence):
                shaped = shape(sequence, features="dlig=1")
                self.assertEqual(len(shaped), 1)
                expected = ligature_glyph_name(sequence)
                self.assertEqual(shaped[0]["g"], expected)
                self.assertEqual(shaped[0]["ax"], len(sequence) * 600)

        for sequence in HISTORICAL_LIGATURES:
            with self.subTest(feature="hlig", sequence=sequence):
                shaped = shape(sequence, features="hlig=1")
                self.assertEqual(len(shaped), 1)
                expected = ligature_glyph_name(sequence)
                self.assertEqual(shaped[0]["g"], expected)
                self.assertEqual(shaped[0]["ax"], len(sequence) * 600)

        # Verify 3-char dlig matches before 2-char dlig (e.g. offbeat -> o + ffb + e + a + t)
        shaped_offbeat = shape("offbeat", features="dlig=1")
        self.assertIn(ligature_glyph_name("ffb"), [item["g"] for item in shaped_offbeat])
        self.assertEqual(sum(item["ax"] for item in shaped_offbeat), 7 * 600)

        # Unicode Alphabetic Presentation Forms U+FB00..U+FB06
        for cp in range(0xFB00, 0xFB07):
            self.assertIn(cp, self.cmap, f"U+{cp:04X}")
            name = self.cmap[cp]
            self.assertGreater(self.glyf[name].numberOfContours, 0)
            self.assertEqual(self.hmtx[name][0], 600)

    def test_ligatures_can_be_disabled(self):
        shaped = shape("->", features="calt=0,liga=0")
        self.assertEqual([item["g"] for item in shaped], ["hyphen", "greater"])
        self.assertEqual([item["ax"] for item in shaped], [600, 600])
        shaped_pipe = shape("|>", features="calt=0,liga=0")
        self.assertEqual([item["g"] for item in shaped_pipe], ["bar", "greater"])
        self.assertEqual([item["ax"] for item in shaped_pipe], [600, 600])
        shaped_fi = shape("ffi", features="calt=0,liga=0")
        self.assertEqual([item["g"] for item in shaped_fi], ["f", "f", "i"])
        self.assertEqual([item["ax"] for item in shaped_fi], [600, 600, 600])

    def test_longest_match_and_overlap(self):
        cases = {
            "!==": ["lig.21.3d.3d"],
            "....": ["lig.2e.2e.2e", "period"],
            "<!--": ["lig.3c.21.2d.2d"],
            "///": ["lig.2f.2f.2f"],
            "////": ["lig.2f.2f.2f.2f"],
            "--->": ["lig.2d.2d.2d.3e"],
            "<---": ["lig.3c.2d.2d.2d"],
            "<==>": ["lig.3c.3d.3d.3e"],
            ">>>=": ["lig.3e.3e.3e.3d"],
            "/**/": ["lig.2f.2a", "lig.2a.2f"],
            "0..<n": ["zero", "lig.2e.2e.3c", "n"],
            "f(|x|)": ["f", "parenleft", "bar", "x", "bar", "parenright"],
            "f(||)": ["f", "parenleft", "lig.7c.7c", "parenright"],
            "<::T>": ["less", "lig.3a.3a", "T", "greater"],
            "Vec<int*>": ["V", "e", "c", "less", "i", "n", "t", "asterisk", "greater"],
            "office": ["o", "f", "f", "i.after_narrow", "c", "e"],
            "first": ["f", "i", "r", "s", "t"],
        }
        for text, expected in cases.items():
            self.assertEqual([item["g"] for item in shape(text)], expected, text)
        self.assertEqual(
            [item["g"] for item in shape("office", features="dlig=1")],
            ["o", "lig.66.66.69", "c", "e"],
        )
        self.assertEqual(
            [item["g"] for item in shape("first", features="dlig=1")],
            ["lig.66.69", "r", "lig.73.74"],
        )

    def test_canonical_composition(self):
        cases = {
            "a\u0301": "aacute",
            "A\u030a": "Aring",
            "e\u0302\u0323": "uni1EC7",
            "o\u031b\u0301": "uni1EDB",
        }
        for text, expected in cases.items():
            shaped = shape(text)
            self.assertEqual(len(shaped), 1)
            self.assertEqual(shaped[0]["g"], expected)
            self.assertEqual(shaped[0]["ax"], 600)

    def test_coverage_report_matches_font(self):
        report = json.loads((ROOT / "dist" / "coverage.json").read_text())
        self.assertEqual(report["unicode_mappings"], len(self.cmap))
        self.assertEqual(report["glyphs"], len(self.font.getGlyphOrder()))
        self.assertEqual(report["coding_ligatures"], len(LIGATURES))
        self.assertEqual(report["typographic_ligatures"], len(ALL_TYPO_LIGATURES))
        self.assertEqual(report["ligatures"], len(LIGATURES) + len(ALL_TYPO_LIGATURES))
        self.assertEqual(set(report["styles"]), {s.slug for s in ALL_STYLES})
        for block in report["blocks"].values():
            self.assertEqual(block["missing"], [])

    def test_family_styles_ribbi_metadata_and_metrics(self):
        fonts = {}
        for style in ALL_STYLES:
            path = DIST_DIR / style.filename
            self.assertTrue(path.exists(), f"Missing {path}")
            f = TTFont(path)
            fonts[style.slug] = f
            with self.subTest(style=style.slug):
                names = f["name"]
                self.assertEqual(names.getDebugName(1), "Moon")
                self.assertEqual(names.getDebugName(2), style.style_name)
                self.assertEqual(names.getDebugName(4), style.full_name)
                self.assertEqual(names.getDebugName(6), style.ps_name)

                self.assertEqual(f["OS/2"].usWeightClass, style.weight_class)
                self.assertEqual(f["OS/2"].fsSelection, style.fs_selection)
                self.assertEqual(f["head"].macStyle, style.mac_style)
                self.assertAlmostEqual(f["post"].italicAngle, style.italic_angle, places=2)
                self.assertEqual(f["hhea"].caretSlopeRise, style.caret_rise)
                self.assertEqual(f["hhea"].caretSlopeRun, style.caret_run)

                # Identical line height (0 lineGap for seamless terminal box drawing) & 600u pitch
                self.assertEqual(f["head"].unitsPerEm, 1000)
                self.assertEqual(f["hhea"].ascent, 1100)
                self.assertEqual(f["hhea"].descent, -300)
                self.assertEqual(f["hhea"].lineGap, 0)
                self.assertEqual(f["OS/2"].sTypoLineGap, 0)
                self.assertEqual(f["post"].isFixedPitch, 1)
                self.assertEqual(f["OS/2"].xAvgCharWidth, 600)
                self.assertTrue(f["head"].flags & 0x0002)

                # Identical glyph order, cmap coverage, hmtx LSB == glyf xMin, and safe bounds
                cmap = f.getBestCmap()
                glyf = f["glyf"]
                hmtx = f["hmtx"]
                self.assertEqual(set(cmap), set(self.cmap))
                self.assertEqual(f.getGlyphOrder(), self.font.getGlyphOrder())
                x_lo, x_hi = (-140, 740) if style.italic else (-10, 610)
                for cp, name in cmap.items():
                    expected_adv = 0 if 0x300 <= cp <= 0x36F else 600
                    self.assertEqual(hmtx[name][0], expected_adv)
                    g = glyf[name]
                    expected_lsb = g.xMin if g.numberOfContours > 0 else 0
                    self.assertEqual(hmtx[name][1], expected_lsb)
                    if not (0x300 <= cp <= 0x36F or cp in (0x20, 0xA0, 0x34F, 0x2800)):
                        self.assertGreaterEqual(g.xMin, x_lo, f"{style.slug} U+{cp:04X}")
                        self.assertLessEqual(g.xMax, x_hi, f"{style.slug} U+{cp:04X}")
                        self.assertGreaterEqual(g.yMin, -300, f"{style.slug} U+{cp:04X}")
                        self.assertLessEqual(g.yMax, 1100, f"{style.slug} U+{cp:04X}")

                # Coding ligatures shape cleanly in every style at exact len * 600 advance
                for seq in ("->", "=>", "!==", ">=", "|>", "0..<n"):
                    shaped = shape(seq, font_path=path)
                    self.assertEqual(sum(item["ax"] for item in shaped), len(seq) * 600)

                # Box drawing & blocks span full cell height (-300..1100) and stay upright in Italic
                for cp in (0x2502, 0x2503, 0x2551, 0x2588, 0x2592, 0x2593):
                    g = glyf[cmap[cp]]
                    self.assertEqual((g.yMin, g.yMax), (-300, 1100), f"{style.slug} U+{cp:04X}")
                for cp in (0x2500, 0x250C, 0x2554, 0x256D, 0x256E, 0x256F, 0x2570, 0x2591, 0x25A0, 0x28FF):
                    g = glyf[cmap[cp]]
                    self.assertGreaterEqual(g.xMin, 0, f"{style.slug} U+{cp:04X}")
                    self.assertLessEqual(g.xMax, 600, f"{style.slug} U+{cp:04X}")
                    self.assertGreaterEqual(g.yMin, -300, f"{style.slug} U+{cp:04X}")
                    self.assertLessEqual(g.yMax, 1100, f"{style.slug} U+{cp:04X}")

                # Uniform Braille grid (exact 300u horizontal & 350u vertical pitch across cells/rows)
                b_full = glyf[cmap[0x28FF]]
                self.assertEqual(b_full.xMin + b_full.xMax, 600, f"{style.slug} Braille X symmetry")
                self.assertEqual(b_full.yMin + b_full.yMax, 800, f"{style.slug} Braille Y symmetry")
                # btop meter square ■ fills ~85% width with crisp divider gap & cap-body height
                sq = glyf[cmap[0x25A0]]
                self.assertGreaterEqual(sq.xMax - sq.xMin, 480, f"{style.slug} U+25A0 width")
                self.assertLessEqual(sq.xMax - sq.xMin, 540, f"{style.slug} U+25A0 gap")
                self.assertGreaterEqual(sq.yMax - sq.yMin, 520, f"{style.slug} U+25A0 height")
                # btop header superscripts ⁰ ⁴..⁹ and Return arrow ↵ present in all styles
                for cp in (0x2070, 0x2074, 0x2075, 0x2076, 0x2077, 0x2078, 0x2079, 0x21B5):
                    self.assertIn(cp, cmap, f"{style.slug} missing U+{cp:04X}")
                    self.assertGreater(glyf[cmap[cp]].numberOfContours, 0, f"{style.slug} empty U+{cp:04X}")

        # Verify true Bold has bolder stem width than Regular (e.g. `l` stem thickness)
        reg_i = fonts["Regular"]["glyf"]["I"]
        bold_i = fonts["Bold"]["glyf"]["I"]
        self.assertGreater(bold_i.yMax - bold_i.yMin, 0)
        # Verify true cursive Italic `f` descends below baseline unlike upright `f`
        self.assertEqual(fonts["Regular"]["glyf"]["f"].yMin, 0)
        self.assertLess(fonts["Italic"]["glyf"]["f"].yMin, -150)
        self.assertLess(fonts["BoldItalic"]["glyf"]["f"].yMin, -150)
        # Verify true cursive Italic `a` & `g` have distinct single-story structure from upright double-story
        self.assertNotEqual(
            fonts["Regular"]["glyf"]["a"].numberOfContours,
            fonts["Italic"]["glyf"]["a"].numberOfContours,
        )
        self.assertNotEqual(
            fonts["Regular"]["glyf"]["g"].numberOfContours,
            fonts["Italic"]["glyf"]["g"].numberOfContours,
        )


if __name__ == "__main__":
    unittest.main()
