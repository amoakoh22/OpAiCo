"""Locked Obsidian Telemetry Brand Contract & Asset Integrity Evals."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
STUDIO_DIR = REPO_ROOT / "brand-studio"
TOKENS_PATH = STUDIO_DIR / "brand_tokens.json"
TEMPLATE_PATH = STUDIO_DIR / "templates" / "field_poster.html"

BANNED_NEON_HEXES = {
    "#FF00FF", "#FF00AA", "#FF007F", "#00FFFF", "#00F5FF", "#BF00FF", "#A855F7", "#EC4899"
}


class TestBrandContract(unittest.TestCase):
    """Ensures strict adherence to Samuel's locked Obsidian Telemetry design system."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
        cls.template_text = TEMPLATE_PATH.read_text(encoding="utf-8")

    def test_locked_obsidian_telemetry_palette(self) -> None:
        palette = self.tokens["palette"]
        self.assertEqual(palette["outer_frame"].upper(), "#0B0F14")
        self.assertEqual(palette["card_surface"].upper(), "#F7F9FC")
        self.assertEqual(palette["hairline"].upper(), "#CBD5E1")
        self.assertEqual(palette["primary_text"].upper(), "#0F172A")

        accents = palette["accents"]
        self.assertEqual(accents["cobalt"].upper(), "#1E3A5F")
        self.assertEqual(accents["teal"].upper(), "#0F766E")
        self.assertEqual(accents["crimson"].upper(), "#9F2D2D")
        self.assertEqual(accents["ochre"].upper(), "#B45309")
        self.assertEqual(accents["gunmetal"].upper(), "#334155")

    def test_zero_banned_cliche_neon_colors(self) -> None:
        found_hexes = {h.upper() for h in re.findall(r"#[0-9A-Fa-f]{6}\b", self.template_text)}
        overlap = found_hexes & BANNED_NEON_HEXES
        self.assertEqual(overlap, set(), f"Banned cliché neon colors detected: {overlap}")

    def test_platform_dimension_presets_locked(self) -> None:
        presets = self.tokens["presets"]
        self.assertEqual((presets["linkedin_portrait"]["width"], presets["linkedin_portrait"]["height"]), (1080, 1350))
        self.assertEqual((presets["linkedin_square"]["width"], presets["linkedin_square"]["height"]), (1080, 1080))
        self.assertEqual((presets["x_landscape"]["width"], presets["x_landscape"]["height"]), (1200, 675))
        self.assertEqual((presets["x_square"]["width"], presets["x_square"]["height"]), (1080, 1080))

    def test_mandatory_brand_identity_owner_fields(self) -> None:
        owner = self.tokens["owner"]
        self.assertEqual(owner["kicker_prefix"], "SAMUEL AMOAKOH • AI EXPERT")
        self.assertEqual(owner["display_name"], "Samuel Amoakoh, AI Expert")
        self.assertEqual(owner["linkedin"], "linkedin.com/in/samuel-amoakoh-740709216")
        self.assertEqual(owner["monogram"], "SA")

    def test_headshot_asset_exists_and_is_valid_image(self) -> None:
        headshot_path = REPO_ROOT / self.tokens["owner"]["headshot_rel_path"]
        self.assertTrue(headshot_path.exists(), f"Headshot missing at {headshot_path}")
        with Image.open(headshot_path) as im:
            self.assertGreaterEqual(im.size[0], 200)
            self.assertGreaterEqual(im.size[1], 200)
            self.assertEqual(im.format, "JPEG")


if __name__ == "__main__":
    unittest.main()
