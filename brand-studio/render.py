#!/usr/bin/env python3
"""
samuel-brand-studio programmatic renderer (Playwright + FFmpeg).

Renders locked-dimension PNGs, crisp animated GIFs, and short MP4 videos from
structured JSON poster specifications using the Obsidian Telemetry Field Poster
HTML/CSS/SVG template.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image
from playwright.sync_api import sync_playwright

STUDIO_DIR = Path(__file__).resolve().parent
REPO_ROOT = STUDIO_DIR.parent
TOKENS_PATH = STUDIO_DIR / "brand_tokens.json"
TEMPLATE_PATH = STUDIO_DIR / "templates" / "field_poster.html"


def find_chrome_executable() -> str | None:
    for candidate in (
        "/usr/bin/google-chrome",
        "/usr/bin/google-chrome-stable",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
    ):
        if Path(candidate).exists():
            return candidate
    return None


def load_headshot_data_uri(tokens: dict[str, Any], headshot_override: str | None = None) -> tuple[str | None, Path]:
    if headshot_override:
        headshot_path = Path(headshot_override).resolve()
    else:
        rel = tokens["owner"]["headshot_rel_path"]
        headshot_path = (REPO_ROOT / rel).resolve()

    if not headshot_path.exists():
        return None, headshot_path

    suffix = headshot_path.suffix.lower()
    mime = "image/png" if suffix == ".png" else "image/webp" if suffix == ".webp" else "image/jpeg"
    b64 = base64.b64encode(headshot_path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}", headshot_path


def run_dom_preflight(page: Any, expected_w: int, expected_h: int, expect_headshot: bool) -> dict[str, Any]:
    """Audit rendered DOM inside Chromium for overflow, clipping, fonts, headshot, and brand sign-off."""
    audit = page.evaluate(
        """({ expectedW, expectedH, expectHeadshot }) => {
          const poster = document.getElementById('poster');
          const posterRect = poster.getBoundingClientRect();
          const issues = [];

          if (Math.round(posterRect.width) !== expectedW || Math.round(posterRect.height) !== expectedH) {
            issues.push(`Poster rect ${Math.round(posterRect.width)}x${Math.round(posterRect.height)} != ${expectedW}x${expectedH}`);
          }
          if (poster.scrollHeight > poster.clientHeight + 1 || poster.scrollWidth > poster.clientWidth + 1) {
            issues.push(`Poster overflow: scroll=${poster.scrollWidth}x${poster.scrollHeight}, client=${poster.clientWidth}x${poster.clientHeight}`);
          }

          // Check all cards & text blocks for clipping or overflow
          const checkEls = document.querySelectorAll('.module-card, .sub-panel, .stage-box, .step-row, .targets-strip, .poster-footer, .poster-header');
          checkEls.forEach((el, idx) => {
            const rect = el.getBoundingClientRect();
            if (rect.right > expectedW + 1 || rect.bottom > expectedH + 1 || rect.left < -1 || rect.top < -1) {
              issues.push(`Element #${idx} (${el.className}) extends outside canvas bounds`);
            }
            if (el.scrollHeight > el.clientHeight + 2) {
              issues.push(`Vertical text clipping in ${el.className}: scrollH=${el.scrollHeight} > clientH=${el.clientHeight}`);
            }
            if (el.scrollWidth > el.clientWidth + 2) {
              issues.push(`Horizontal overflow in ${el.className}: scrollW=${el.scrollWidth} > clientW=${el.clientWidth}`);
            }
          });

          // Check mandatory header/footer branding
          const kicker = (document.getElementById('kicker')?.textContent || '').trim();
          const name = (document.getElementById('identity-name')?.textContent || '').trim();
          const link = (document.getElementById('identity-link')?.textContent || '').trim();
          const source = (document.getElementById('source-text')?.textContent || '').trim();
          if (!kicker.startsWith('SAMUEL AMOAKOH • AI EXPERT • ')) {
            issues.push(`Invalid kicker: "${kicker}"`);
          }
          if (name !== 'Samuel Amoakoh, AI Expert') {
            issues.push(`Invalid footer name: "${name}"`);
          }
          if (link !== 'linkedin.com/in/samuel-amoakoh-740709216') {
            issues.push(`Invalid footer LinkedIn: "${link}"`);
          }
          if (!source) {
            issues.push('Missing footer SOURCE text');
          }

          // Check headshot integrity
          const img = document.getElementById('avatar-img');
          let headshotStatus = 'monogram_fallback';
          if (expectHeadshot) {
            if (!img) {
              issues.push('Expected headshot <img> not rendered');
            } else if (!img.complete || img.naturalWidth === 0) {
              issues.push('Headshot <img> failed to load');
            } else {
              headshotStatus = `loaded (${img.naturalWidth}x${img.naturalHeight})`;
            }
          }

          const fontsLoaded = Array.from(document.fonts).filter(f => f.status === 'loaded').map(f => f.family);

          return {
            ok: issues.length === 0,
            issues,
            posterSize: `${Math.round(posterRect.width)}x${Math.round(posterRect.height)}`,
            kicker,
            headshotStatus,
            loadedFonts: Array.from(new Set(fontsLoaded))
          };
        }""",
        {"expectedW": expected_w, "expectedH": expected_h, "expectHeadshot": expect_headshot},
    )
    return audit


def encode_gif_ffmpeg(frames_dir: Path, output_gif: Path, fps: int) -> None:
    """Encode crisp UI GIF using FFmpeg 2-pass palettegen/paletteuse without muddy dithering."""
    palette_path = frames_dir / "palette.png"
    pattern = str(frames_dir / "frame_%04d.png")

    cmd_palette = [
        "ffmpeg",
        "-y",
        "-framerate",
        str(fps),
        "-i",
        pattern,
        "-vf",
        "palettegen=max_colors=256:stats_mode=full:reserve_transparent=0",
        str(palette_path),
    ]
    subprocess.run(cmd_palette, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    cmd_gif = [
        "ffmpeg",
        "-y",
        "-framerate",
        str(fps),
        "-i",
        pattern,
        "-i",
        str(palette_path),
        "-lavfi",
        "paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle",
        "-loop",
        "0",
        str(output_gif),
    ]
    subprocess.run(cmd_gif, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def encode_mp4_ffmpeg(frames_dir: Path, output_mp4: Path, fps: int) -> None:
    """Encode high-clarity H.264 MP4 suitable for LinkedIn and X."""
    pattern = str(frames_dir / "frame_%04d.png")
    cmd = [
        "ffmpeg",
        "-y",
        "-framerate",
        str(fps),
        "-i",
        pattern,
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "18",
        "-preset",
        "medium",
        "-movflags",
        "+faststart",
        str(output_mp4),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def render(
    spec_path: Path,
    output_dir: Path,
    formats: list[str],
    preset_override: str | None = None,
    headshot_override: str | None = None,
    fps: int = 12,
    duration_sec: float = 8.0,
    video_fps: int = 24,
    video_duration_sec: float = 10.0,
) -> dict[str, Any]:
    tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    spec = json.loads(spec_path.read_text(encoding="utf-8"))

    preset_name = preset_override or spec.get("preset") or "linkedin_portrait"
    if preset_name not in tokens["presets"]:
        raise ValueError(f"Unknown preset '{preset_name}'. Valid: {list(tokens['presets'])}")

    preset = tokens["presets"][preset_name]
    width = int(preset["width"])
    height = int(preset["height"])

    headshot_uri, headshot_path = load_headshot_data_uri(tokens, headshot_override)

    spec["preset"] = preset_name
    spec["dimensions"] = {"width": width, "height": height}
    spec["author_name"] = tokens["owner"]["display_name"]
    spec["author_linkedin"] = tokens["owner"]["linkedin"]
    spec["headshot_data_uri"] = headshot_uri

    output_dir.mkdir(parents=True, exist_ok=True)
    stem = spec_path.stem
    outputs: dict[str, str] = {}
    chrome_exe = find_chrome_executable()

    with sync_playwright() as p:
        launch_kwargs: dict[str, Any] = {"headless": True}
        if chrome_exe:
            launch_kwargs["executable_path"] = chrome_exe
        browser = p.chromium.launch(**launch_kwargs)
        context = browser.new_context(
            viewport={"width": width, "height": height},
            device_scale_factor=1,
        )
        page = context.new_page()
        page.goto(TEMPLATE_PATH.as_uri(), wait_until="load")
        page.evaluate("(spec) => window.renderPoster(spec)", spec)
        page.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(150)

        # Run DOM pre-flight audit on clean resting frame
        preflight = run_dom_preflight(page, width, height, expect_headshot=headshot_uri is not None)

        if "png" in formats:
            page.evaluate("() => window.setPosterProgress(0, 'static')")
            png_path = output_dir / f"{stem}_{width}x{height}.png"
            page.screenshot(path=str(png_path), type="png")
            outputs["png"] = str(png_path)

        if "gif" in formats:
            motion_mode = spec.get("motion_mode", "alert")
            total_frames = max(12, int(round(fps * duration_sec)))
            with tempfile.TemporaryDirectory(prefix="sbs_gif_") as tmp:
                tmp_dir = Path(tmp)
                for i in range(total_frames):
                    t = i / total_frames
                    page.evaluate("([t, mode]) => window.setPosterProgress(t, mode)", [t, motion_mode])
                    page.screenshot(path=str(tmp_dir / f"frame_{i:04d}.png"), type="png")
                gif_path = output_dir / f"{stem}_{width}x{height}.gif"
                encode_gif_ffmpeg(tmp_dir, gif_path, fps=fps)
                outputs["gif"] = str(gif_path)

        if "mp4" in formats:
            total_frames = max(24, int(round(video_fps * video_duration_sec)))
            with tempfile.TemporaryDirectory(prefix="sbs_mp4_") as tmp:
                tmp_dir = Path(tmp)
                for i in range(total_frames):
                    t = i / total_frames
                    page.evaluate("([t]) => window.setPosterProgress(t, 'video')", [t])
                    page.screenshot(path=str(tmp_dir / f"frame_{i:04d}.png"), type="png")
                mp4_path = output_dir / f"{stem}_{width}x{height}.mp4"
                encode_mp4_ffmpeg(tmp_dir, mp4_path, fps=video_fps)
                outputs["mp4"] = str(mp4_path)

        browser.close()

    # Verify exported raster dimensions directly from files
    file_checks: dict[str, Any] = {}
    for fmt, out_path_str in outputs.items():
        p_out = Path(out_path_str)
        size_kb = round(p_out.stat().st_size / 1024, 1)
        if fmt in ("png", "gif"):
            with Image.open(p_out) as im:
                dim_ok = im.size == (width, height)
                frames = getattr(im, "n_frames", 1)
                file_checks[fmt] = {
                    "path": str(p_out),
                    "size_kb": size_kb,
                    "dimensions": f"{im.size[0]}x{im.size[1]}",
                    "frames": frames,
                    "dimensions_match": dim_ok,
                }
        else:
            file_checks[fmt] = {"path": str(p_out), "size_kb": size_kb}

    return {
        "preflight": preflight,
        "headshot_path": str(headshot_path),
        "headshot_found": headshot_uri is not None,
        "preset": preset_name,
        "dimensions": f"{width}x{height}",
        "outputs": file_checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Render Obsidian Telemetry visuals via Playwright + FFmpeg.")
    parser.add_argument("spec", type=Path, help="Path to JSON poster specification")
    parser.add_argument("-o", "--output-dir", type=Path, default=REPO_ROOT / "output", help="Output directory")
    parser.add_argument(
        "-f",
        "--format",
        choices=["png", "gif", "mp4", "all"],
        default="gif",
        help="Output format (default: gif)",
    )
    parser.add_argument("--preset", type=str, default=None, help="Override preset (linkedin_portrait, linkedin_square, x_landscape, x_square)")
    parser.add_argument("--headshot", type=str, default=None, help="Optional override path to headshot image")
    parser.add_argument("--fps", type=int, default=12, help="GIF frames per second (default: 12)")
    parser.add_argument("--duration", type=float, default=8.0, help="GIF loop duration in seconds (default: 8.0)")
    args = parser.parse_args()

    formats = ["png", "gif", "mp4"] if args.format == "all" else [args.format]
    if args.format == "gif":
        # Always also generate static PNG companion for instant frame verification
        formats = ["png", "gif"]

    report = render(
        spec_path=args.spec.resolve(),
        output_dir=args.output_dir.resolve(),
        formats=formats,
        preset_override=args.preset,
        headshot_override=args.headshot,
        fps=args.fps,
        duration_sec=args.duration,
    )
    print(json.dumps(report, indent=2))
    return 0 if report["preflight"]["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
