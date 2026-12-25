"""Locked OpAiCo Obsidian Telemetry Brand Contract & Open-Source Privacy Evals."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
STUDIO_DIR = REPO_ROOT / "brand-studio"
TOKENS_PATH = STUDIO_DIR / "brand_tokens.json"
TEMPLATE_PATH = STUDIO_DIR / "templates" / "field_poster.html"
SKILL_PATH = REPO_ROOT / ".agents" / "skills" / "opaico" / "SKILL.md"

BANNED_NEON_HEXES = {
    "#FF00FF", "#FF00AA", "#FF007F", "#00FFFF", "#00F5FF", "#BF00FF", "#A855F7", "#EC4899"
}


class TestBrandContract(unittest.TestCase):
    """Ensures strict adherence to OpAiCo's locked Obsidian Telemetry design system."""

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

    def test_opaico_open_source_hub_identity_contract(self) -> None:
        self.assertEqual(self.tokens["project"], "OpAiCo")
        profile = self.tokens["default_profile"]
        self.assertTrue(profile["kicker_prefix"].startswith("OPAICO"))
        self.assertEqual(profile["display_name"], "OpAiCo")
        self.assertEqual(profile["monogram"], "OP")
        self.assertNotIn("linkedin.com/in/", profile["profile_url"].lower())
        self.assertTrue(SKILL_PATH.exists(), "Missing flagship .agents/skills/opaico/SKILL.md")

    def test_no_personal_headshots_committed_in_public_assets(self) -> None:
        assets_dir = REPO_ROOT / "assets"
        if assets_dir.exists():
            personal_photos = [
                p.name for p in assets_dir.iterdir()
                if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
            ]
            self.assertEqual(
                personal_photos,
                [],
                f"Personal image files must not be committed to public OpAiCo repo: {personal_photos}",
            )


if __name__ == "__main__":
    unittest.main()
