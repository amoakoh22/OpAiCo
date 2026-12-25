#!/usr/bin/env python3
"""
OpAiCo programmatic visual renderer (Playwright + FFmpeg).

Renders locked-dimension PNGs, crisp zero-dimming animated GIFs, and short MP4
videos from structured JSON poster specifications using the OpAiCo Obsidian
Telemetry Field Poster HTML/CSS/SVG template.
"""

from __future__ import annotations

import argparse
import base64
import json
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
LOCAL_PROFILE_PATH = STUDIO_DIR / "brand_profile.local.json"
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


def resolve_profile(tokens: dict[str, Any], profile_override: str | None = None) -> dict[str, Any]:
    """Load OpAiCo default profile, optionally merged with a local/custom profile JSON."""
    profile = dict(tokens["default_profile"])
    candidate: Path | None = None
    if profile_override:
        candidate = Path(profile_override).resolve()
    elif LOCAL_PROFILE_PATH.exists():
        candidate = LOCAL_PROFILE_PATH

    if candidate and candidate.exists():
        override_data = json.loads(candidate.read_text(encoding="utf-8"))
        profile.update({k: v for k, v in override_data.items() if v is not None})
    return profile


def load_headshot_data_uri(
    profile: dict[str, Any], headshot_override: str | None = None
) -> tuple[str | None, Path]:
    if headshot_override:
        headshot_path = Path(headshot_override).resolve()
    else:
        rel = profile.get("headshot_rel_path", "assets/avatar.jpg")
        headshot_path = (REPO_ROOT / rel).resolve()

    if not headshot_path.exists():
        return None, headshot_path

    suffix = headshot_path.suffix.lower()
    mime = "image/png" if suffix == ".png" else "image/webp" if suffix == ".webp" else "image/jpeg"
    b64 = base64.b64encode(headshot_path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}", headshot_path


def run_dom_preflight(
    page: Any,
    expected_w: int,
    expected_h: int,
    expect_headshot: bool,
    profile: dict[str, Any],
) -> dict[str, Any]:
    """Audit rendered DOM inside Chromium for overflow, clipping, avatar, and brand sign-off."""
    audit = page.evaluate(
        """({ expectedW, expectedH, expectHeadshot, expectedKickerPrefix, expectedName, expectedUrl }) => {
          const poster = document.getElementById('poster');
          const posterRect = poster.getBoundingClientRect();
          const issues = [];

          if (Math.round(posterRect.width) !== expectedW || Math.round(posterRect.height) !== expectedH) {
            issues.push(`Poster rect ${Math.round(posterRect.width)}x${Math.round(posterRect.height)} != ${expectedW}x${expectedH}`);
          }
          if (poster.scrollHeight > poster.clientHeight + 1 || poster.scrollWidth > poster.clientWidth + 1) {
            issues.push(`Poster overflow: scroll=${poster.scrollWidth}x${poster.scrollHeight}, client=${poster.clientWidth}x${poster.clientHeight}`);
          }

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

          const kicker = (document.getElementById('kicker')?.textContent || '').trim();
          const name = (document.getElementById('identity-name')?.textContent || '').trim();
          const link = (document.getElementById('identity-link')?.textContent || '').trim();
          const source = (document.getElementById('source-text')?.textContent || '').trim();
          if (!kicker.startsWith(expectedKickerPrefix.toUpperCase() + ' • ')) {
            issues.push(`Invalid kicker: "${kicker}"`);
          }
          if (name !== expectedName) {
            issues.push(`Invalid footer name: "${name}" != "${expectedName}"`);
          }
          if (link !== expectedUrl) {
            issues.push(`Invalid footer URL: "${link}" != "${expectedUrl}"`);
          }
          if (!source) {
            issues.push('Missing footer SOURCE text');
          }

          const img = document.getElementById('avatar-img');
          let headshotStatus = 'monogram_badge';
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
        {
            "expectedW": expected_w,
            "expectedH": expected_h,
            "expectHeadshot": expect_headshot,
            "expectedKickerPrefix": profile["kicker_prefix"],
            "expectedName": profile["display_name"],
            "expectedUrl": profile["profile_url"],
        },
    )
    return audit


def encode_gif_ffmpeg(frames_dir: Path, output_gif: Path, fps: int) -> None:
    """Encode crisp UI GIF using FFmpeg 2-pass palettegen/paletteuse with deterministic Bayer dithering."""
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
    profile_override: str | None = None,
    headshot_override: str | None = None,
    fps: int = 12,
    duration_sec: float = 8.0,
    video_fps: int = 24,
    video_duration_sec: float = 10.0,
) -> dict[str, Any]:
    tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    profile = resolve_profile(tokens, profile_override)

    preset_name = preset_override or spec.get("preset") or "linkedin_portrait"
    if preset_name not in tokens["presets"]:
        raise ValueError(f"Unknown preset '{preset_name}'. Valid: {list(tokens['presets'])}")

    preset = tokens["presets"][preset_name]
    width = int(preset["width"])
    height = int(preset["height"])

    headshot_uri, headshot_path = load_headshot_data_uri(profile, headshot_override)

    spec["preset"] = preset_name
    spec["dimensions"] = {"width": width, "height": height}
    spec["kicker_prefix"] = spec.get("kicker_prefix") or profile["kicker_prefix"]
    spec["author_name"] = spec.get("author_name") or profile["display_name"]
    spec["profile_url"] = spec.get("profile_url") or profile["profile_url"]
    spec["monogram"] = spec.get("monogram") or profile["monogram"]
    spec["headshot_data_uri"] = headshot_uri

    active_profile = {
        "kicker_prefix": spec["kicker_prefix"],
        "display_name": spec["author_name"],
        "profile_url": spec["profile_url"],
    }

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

        preflight = run_dom_preflight(
            page, width, height, expect_headshot=headshot_uri is not None, profile=active_profile
        )

        if "png" in formats:
            page.evaluate("() => window.setPosterProgress(0, 'static')")
            png_path = output_dir / f"{stem}_{width}x{height}.png"
            page.screenshot(path=str(png_path), type="png")
            outputs["png"] = str(png_path)

        if "gif" in formats:
            motion_mode = spec.get("motion_mode", "alert")
            total_frames = max(12, int(round(fps * duration_sec)))
            with tempfile.TemporaryDirectory(prefix="opaico_gif_") as tmp:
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
            with tempfile.TemporaryDirectory(prefix="opaico_mp4_") as tmp:
                tmp_dir = Path(tmp)
                for i in range(total_frames):
                    t = i / total_frames
                    page.evaluate("([t]) => window.setPosterProgress(t, 'video')", [t])
                    page.screenshot(path=str(tmp_dir / f"frame_{i:04d}.png"), type="png")
                mp4_path = output_dir / f"{stem}_{width}x{height}.mp4"
                encode_mp4_ffmpeg(tmp_dir, mp4_path, fps=video_fps)
                outputs["mp4"] = str(mp4_path)

        browser.close()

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
        "project": tokens.get("project", "OpAiCo"),
        "preflight": preflight,
        "headshot_path": str(headshot_path),
        "headshot_found": headshot_uri is not None,
        "preset": preset_name,
        "dimensions": f"{width}x{height}",
        "outputs": file_checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="OpAiCo programmatic renderer (Playwright + FFmpeg).")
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
    parser.add_argument("--profile", type=str, default=None, help="Optional path to local brand profile JSON override")
    parser.add_argument("--headshot", type=str, default=None, help="Optional override path to circular avatar image")
    parser.add_argument("--fps", type=int, default=12, help="GIF frames per second (default: 12)")
    parser.add_argument("--duration", type=float, default=8.0, help="GIF loop duration in seconds (default: 8.0)")
    args = parser.parse_args()

    formats = ["png", "gif", "mp4"] if args.format == "all" else [args.format]
    if args.format == "gif":
        formats = ["png", "gif"]

    report = render(
        spec_path=args.spec.resolve(),
        output_dir=args.output_dir.resolve(),
        formats=formats,
        preset_override=args.preset,
        profile_override=args.profile,
        headshot_override=args.headshot,
        fps=args.fps,
        duration_sec=args.duration,
    )
    print(json.dumps(report, indent=2))
    return 0 if report["preflight"]["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
