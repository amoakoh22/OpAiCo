"""Rendered Visual, Contrast, Zero-Dimming, Stationarity & Eye-Flow Agent Evals."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parent.parent
STUDIO_DIR = REPO_ROOT / "brand-studio"
sys.path.insert(0, str(STUDIO_DIR))

import render as brand_render  # noqa: E402

EXAMPLE_SPEC = STUDIO_DIR / "examples" / "hidden_unicode_readme.json"


class TestVisualReadabilityAndEyeFlowEvals(unittest.TestCase):
    """End-to-end Playwright visual evals guaranteeing readability, stationarity, and eye-flow."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.tokens = json.loads(brand_render.TOKENS_PATH.read_text(encoding="utf-8"))
        cls.profile = brand_render.resolve_profile(cls.tokens)
        cls.spec = json.loads(EXAMPLE_SPEC.read_text(encoding="utf-8"))
        cls.chrome_exe = brand_render.find_chrome_executable()

    def _prepare_spec(self, preset_name: str = "linkedin_portrait", headshot_data_uri: str | None = None) -> dict:
        preset = self.tokens["presets"][preset_name]
        spec = json.loads(json.dumps(self.spec))
        spec["preset"] = preset_name
        spec["dimensions"] = {"width": preset["width"], "height": preset["height"]}
        spec["kicker_prefix"] = self.profile["kicker_prefix"]
        spec["author_name"] = self.profile["display_name"]
        spec["profile_url"] = self.profile["profile_url"]
        spec["monogram"] = self.profile["monogram"]
        spec["headshot_data_uri"] = headshot_data_uri
        return spec

    def test_zero_dark_dimming_and_active_eye_flow_across_all_beats(self) -> None:
        spec = self._prepare_spec("linkedin_portrait", headshot_data_uri=None)
        w, h = spec["dimensions"]["width"], spec["dimensions"]["height"]

        with sync_playwright() as p:
            launch_kwargs = {"headless": True}
            if self.chrome_exe:
                launch_kwargs["executable_path"] = self.chrome_exe
            browser = p.chromium.launch(**launch_kwargs)
            page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            page.goto(brand_render.TEMPLATE_PATH.as_uri(), wait_until="load")
            page.evaluate("(s) => window.renderPoster(s)", spec)
            page.evaluate("() => document.fonts.ready")

            preflight = brand_render.run_dom_preflight(
                page, w, h, expect_headshot=False, profile=self.profile
            )
            self.assertTrue(preflight["ok"], f"DOM pre-flight failed: {preflight['issues']}")

            baseline_boxes = page.evaluate(
                """() => Array.from(document.querySelectorAll('.poster-title, .card-title, .stage-title, .step-row-title, .identity-name'))
                  .map(el => {
                    const r = el.getBoundingClientRect();
                    return { text: el.textContent.trim(), x: Math.round(r.x * 10) / 10, y: Math.round(r.y * 10) / 10 };
                  })"""
            )

            beats = [
                (0.08, "card", 0),
                (0.26, "conn", 0),
                (0.42, "card", 1),
                (0.70, "card", 2),
                (0.92, "hold", -1),
            ]
            for t, phase_type, expected_idx in beats:
                page.evaluate("([t]) => window.setPosterProgress(t, 'alert')", [t])
                state = page.evaluate(
                    """() => {
                      const cards = Array.from(document.querySelectorAll('.module-card')).map(c => ({
                        opacity: parseFloat(getComputedStyle(c).opacity),
                        focus: c.getAttribute('data-focus'),
                        bg: getComputedStyle(c).backgroundColor,
                        progressOpacity: parseFloat(getComputedStyle(c.querySelector('.card-progress-fill')).opacity)
                      }));
                      const subOpacities = Array.from(document.querySelectorAll('.sub-panel, .stage-box, .step-row, .target-pill'))
                        .map(el => parseFloat(getComputedStyle(el).opacity));
                      const activeConns = Array.from(document.querySelectorAll('.connector-pill'))
                        .map(p => p.getAttribute('data-active') === 'true');
                      const boxes = Array.from(document.querySelectorAll('.poster-title, .card-title, .stage-title, .step-row-title, .identity-name'))
                        .map(el => {
                          const r = el.getBoundingClientRect();
                          return { text: el.textContent.trim(), x: Math.round(r.x * 10) / 10, y: Math.round(r.y * 10) / 10 };
                        });
                      return { cards, minSubOpacity: Math.min(...subOpacities), activeConns, boxes };
                    }"""
                )

                for idx, c in enumerate(state["cards"]):
                    self.assertGreaterEqual(
                        c["opacity"],
                        0.99,
                        f"Card {idx} dimmed to opacity {c['opacity']} at t={t} — dark dimming degrades text contrast!",
                    )
                    self.assertEqual(c["bg"], "rgb(247, 249, 252)", f"Card {idx} background must stay #F7F9FC")
                self.assertGreaterEqual(
                    state["minSubOpacity"],
                    0.99,
                    f"Sub-element dimmed to opacity {state['minSubOpacity']} at t={t}!",
                )

                self.assertEqual(state["boxes"], baseline_boxes, f"Text shifted position at t={t}!")

                if phase_type == "card":
                    active_cards = [i for i, c in enumerate(state["cards"]) if c["focus"] == "active"]
                    self.assertEqual(active_cards, [expected_idx], f"Expected card {expected_idx} active at t={t}")
                    self.assertGreater(state["cards"][expected_idx]["progressOpacity"], 0.9)
                elif phase_type == "conn":
                    self.assertTrue(
                        state["activeConns"][expected_idx],
                        f"Expected connector {expected_idx} pill inverted/active at t={t}",
                    )
                elif phase_type == "hold":
                    active_cards = [i for i, c in enumerate(state["cards"]) if c["focus"] == "active"]
                    self.assertEqual(active_cards, [], "Overview hold beat should release single-card lock")

            browser.close()

    def test_default_monogram_renders_cleanly_as_op_badge(self) -> None:
        spec = self._prepare_spec("linkedin_portrait", headshot_data_uri=None)
        with sync_playwright() as p:
            launch_kwargs = {"headless": True}
            if self.chrome_exe:
                launch_kwargs["executable_path"] = self.chrome_exe
            browser = p.chromium.launch(**launch_kwargs)
            page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
            page.goto(brand_render.TEMPLATE_PATH.as_uri(), wait_until="load")
            page.evaluate("(s) => window.renderPoster(s)", spec)
            monogram = page.locator("#avatar-monogram").text_content()
            img_count = page.locator("#avatar-img").count()
            browser.close()

        self.assertEqual(monogram, "OP")
        self.assertEqual(img_count, 0)

    def test_renderer_exports_exact_locked_png_dimensions(self) -> None:
        with tempfile.TemporaryDirectory(prefix="eval_render_") as tmp:
            report = brand_render.render(
                spec_path=EXAMPLE_SPEC,
                output_dir=Path(tmp),
                formats=["png"],
                preset_override="linkedin_portrait",
            )
            self.assertTrue(report["preflight"]["ok"], report["preflight"]["issues"])
            png_info = report["outputs"]["png"]
            self.assertTrue(png_info["dimensions_match"])
            self.assertEqual(png_info["dimensions"], "1080x1350")
            with Image.open(png_info["path"]) as im:
                self.assertEqual(im.size, (1080, 1350))

    def test_multi_preset_square_and_x_landscape_render_cleanly(self) -> None:
        with tempfile.TemporaryDirectory(prefix="eval_presets_") as tmp:
            for preset_name, expected_dims in (
                ("linkedin_square", "1080x1080"),
                ("x_landscape", "1200x675"),
            ):
                report = brand_render.render(
                    spec_path=EXAMPLE_SPEC,
                    output_dir=Path(tmp),
                    formats=["png"],
                    preset_override=preset_name,
                )
                self.assertTrue(
                    report["preflight"]["ok"],
                    f"Preset {preset_name} preflight failed: {report['preflight']['issues']}",
                )
                self.assertEqual(report["outputs"]["png"]["dimensions"], expected_dims)
                self.assertTrue(report["outputs"]["png"]["dimensions_match"])

    def test_short_video_mp4_beats_and_export(self) -> None:
        spec = self._prepare_spec("linkedin_portrait", headshot_data_uri=None)
        with sync_playwright() as p:
            launch_kwargs = {"headless": True}
            if self.chrome_exe:
                launch_kwargs["executable_path"] = self.chrome_exe
            browser = p.chromium.launch(**launch_kwargs)
            page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
            page.goto(brand_render.TEMPLATE_PATH.as_uri(), wait_until="load")
            page.evaluate("(s) => window.renderPoster(s)", spec)

            page.evaluate("() => window.setPosterProgress(0.05, 'video')")
            self.assertEqual(page.evaluate("() => getComputedStyle(document.getElementById('video-bumper')).display"), "flex")

            page.evaluate("() => window.setPosterProgress(0.50, 'video')")
            self.assertEqual(page.evaluate("() => getComputedStyle(document.getElementById('video-bumper')).display"), "none")
            self.assertEqual(page.evaluate("() => getComputedStyle(document.getElementById('video-lower-third')).display"), "flex")

            page.evaluate("() => window.setPosterProgress(0.90, 'video')")
            self.assertEqual(page.evaluate("() => getComputedStyle(document.getElementById('video-lower-third')).display"), "none")
            self.assertEqual(page.evaluate("() => parseFloat(getComputedStyle(document.getElementById('poster-footer')).opacity)"), 1.0)
            browser.close()

        with tempfile.TemporaryDirectory(prefix="eval_mp4_") as tmp:
            report = brand_render.render(
                spec_path=EXAMPLE_SPEC,
                output_dir=Path(tmp),
                formats=["mp4"],
                preset_override="linkedin_portrait",
                video_fps=12,
                video_duration_sec=2.0,
            )
            self.assertTrue(report["preflight"]["ok"])
            mp4_info = report["outputs"]["mp4"]
            self.assertTrue(Path(mp4_info["path"]).exists())
            self.assertGreater(mp4_info["size_kb"], 20.0)


if __name__ == "__main__":
    unittest.main()
