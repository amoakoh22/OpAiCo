---
name: samuel-brand-studio
description: Programmatic visual-generation skill and Playwright + FFmpeg rendering pipeline for Samuel Amoakoh's personal brand across LinkedIn and X using the locked Obsidian Telemetry Field Poster design system. Use whenever creating LinkedIn or X infographics, security advisories, engineering checklists, comparison diagrams, animated GIFs, or short branded videos for Samuel Amoakoh. Never use AI diffusion/image/GIF generators for text-heavy posters.
---

# Samuel Brand Studio — Obsidian Telemetry Pipeline

Build every static poster (`PNG`), animated loop (`GIF`), and short video (`MP4`) **100% programmatically using real HTML/CSS/SVG rendered with Playwright + FFmpeg**.

## 1. Non-Negotiable Core Rules

1. **Zero AI Diffusion Text Posters:** Never use image-generation or diffusion models to draw text-heavy posters or GIFs. Every character must render in real web/system fonts (`Inter Display`, `Inter`, `IBM Plex Sans`, `JetBrains Mono`).
2. **Untouched Real Headshot:** Always place `assets/samuel_headshot.jpg` inside a circular CSS mask (`border-radius: 50%`, `object-fit: cover`) untouched—never redraw, stylize, or distort it with AI. Fall back to the circular `SA` monogram badge **only** if the file is missing.
3. **Locked Export Dimensions:** Enforce exact pixel dimensions in Playwright (`device_scale_factor=1`):
   - **LinkedIn Vertical (Default):** `linkedin_portrait` — `1080×1350` (`4:5`). Never default to small landscape framing for LinkedIn posters.
   - **LinkedIn / X Square:** `linkedin_square` / `x_square` — `1080×1080` (`1:1`).
   - **X Landscape:** `x_landscape` — `1200×675` (`16:9`).
4. **Zero Dark Dimming (100% Readability at Every Frame):** Never lower opacity on light `#F7F9FC` cards over `#0B0F14` Obsidian Slate. Every card, sub-panel, stage, checklist row, and target pill must stay at **`opacity: 1.0`** in all GIF modes so every word remains sharp and readable at any millisecond.
5. **Privacy & Attribution Hygiene:** Never leak employer names, internal tooling, credentials, or private personal data in copy, specs, or `SOURCE` footers.

---

## 2. Locked Brand Identity: *Obsidian Telemetry*

Avoid glowing neon purples, hot pinks, or electric cyans. Use architectural graphite neutrals with aerospace-grade functional accents defined in `brand-studio/brand_tokens.json`:

| Role | Token | Hex |
| :--- | :--- | :--- |
| Outer Frame | Obsidian Slate | `#0B0F14` |
| Card Surfaces | Crisp Chalk | `#F7F9FC` |
| Hairlines & Connectors | Precision Grey | `#CBD5E1` |
| Primary Typography | Ink Navy | `#0F172A` |
| Core / Architecture (Default) | Steel Cobalt | `#1E3A5F` |
| Identity / AI / Systems | Muted Teal-Slate | `#0F766E` |
| Critical / Risk / Alert | Oxide Crimson | `#9F2D2D` |
| Execution / Infra / Action | Industrial Ochre | `#B45309` |
| Governance / Protection | Gunmetal Slate | `#334155` |

---

## 3. Mandatory Header & Footer Sign-Off (Every Output)

- **Header Eyebrow Kicker:** `SAMUEL AMOAKOH • AI EXPERT • [MONTH YEAR]` (uppercase, tracked out, crisp light text on `#0B0F14`).
- **Main Title:** Bold high-contrast title flanked by minimal geometric inline-SVG icons/medallions matching the topic.
- **Subtitle:** Crisp one-line scope statement.
- **Footer Left:** Circular cropped portrait from `assets/samuel_headshot.jpg` (`SA` monogram fallback only if missing) + **`Samuel Amoakoh, AI Expert`** + **`linkedin.com/in/samuel-amoakoh-740709216`**.
- **Footer Right:** `SOURCE` badge (`#B45309`) + clean reference note.

---

## 4. Field Poster Layout & Content-Adaptive Motion

Use `brand-studio/templates/field_poster.html` and `brand-studio/render.py`:

- **Modular Card Types:**
  - `payload_trap` — Side-by-side telemetry metrics + animated proportional ratio bar + monospace code anatomy + dark alert callout strip.
  - `pipeline` — Horizontal 3-stage engineering/attack flow with vector icons, illuminated directional arrows, and a bottom `FIELD FINDING` strip.
  - `checklist` — Numbered modular step rows (`1`, `2`, `3`, `4`...) with functional accent badges and right-aligned geometric icons.
- **Directional Bridges & Targets Strip:** `#CBD5E1` connectors with centered pill callouts between cards, plus a compact bottom `Targets` strip mapping step numbers to priority tiers or time horizons.
- **Zero-Dimming Additive Eye-Flow Motion (`motion_mode`):** Keep all text `0.0px` stationary and `opacity: 1.0`:
  - `alert` (Security Advisories / Incidents): Additive architectural focus ring + `5px` reading progress rail + Oxide Crimson pulse indicator + animated sub-beats (`ratio fill` → `code anatomy` → `stages` → `steps`) + inverted high-contrast connector pills + calm overview hold pause (`8.0s` @ `12 fps`).
  - `workflow` (Checklists / Pipelines): Sequential additive card & step highlight sweep with illuminated directional connector fills ending on a clean pause.
  - `architecture` (Systems / Comparisons): Clean rhythmic additive highlight across modules and data-flow bridges.
  - `reference` (Dense Reference Guides): Static layout or subtle border highlight + minimal progress sweep along the bottom `Targets` strip.
  - `mp4` (`video` mode): `0–2s` `#0B0F14` opening bumper (`SA` badge + kicker + title) → `#F7F9FC` cards animated one beat at a time with persistent subtle lower-third (`Samuel Amoakoh, AI Expert`) → full footer end card with circular headshot.

---

## 5. Standard Generation Workflow

1. **Draft the JSON Spec:** Create a new spec in `brand-studio/examples/<slug>.json` (using `brand-studio/examples/hidden_unicode_readme.json` as the reference schema). Pick the right `preset` (`linkedin_portrait`, `linkedin_square`, `x_landscape`, `x_square`) and `motion_mode` (`alert`, `workflow`, `architecture`, `reference`).
2. **Render Programmatically:**
   ```bash
   # LinkedIn 4:5 animated GIF + companion static PNG
   python3 brand-studio/render.py brand-studio/examples/<slug>.json -o output -f gif

   # Static PNG only
   python3 brand-studio/render.py brand-studio/examples/<slug>.json -o output -f png

   # Short branded MP4 video
   python3 brand-studio/render.py brand-studio/examples/<slug>.json -o output -f mp4

   # All formats (PNG + GIF + MP4)
   python3 brand-studio/render.py brand-studio/examples/<slug>.json -o output -f all
   ```
   Use `--preset x_landscape` (or `linkedin_square` / `x_square`) to render platform variants from the same spec.

---

## 6. Mandatory Automated Pre-Flight Checklist (Auto-Verify Every Run)

Before delivering any rendered PNG, GIF, or MP4 to Samuel, run and verify **every check below** without skipping:

1. **Repository & Spec Integrity Scan (Zero Hidden Unicode / Injection / Leaks):**
   ```bash
   python3 evals/security_scan.py --strict
   ```
   Must return `"ok": true`, `"total_hidden_bytes": 0`, and `"finding_count": 0`.
2. **Built-In Renderer DOM & Dimension Audit:**
   Verify `render.py` JSON stdout reports:
   - `"preflight.ok": true` and `"issues": []` (zero overflow, zero text clipping, mandatory kicker & footer present, headshot loaded).
   - `"dimensions_match": true` matching the locked platform preset (`1080x1350`, `1080x1080`, or `1200x675`).
   - GIF file size under `5 MB` (`< 5120 KB`, typically `0.5–1.8 MB` via deterministic Bayer dithering).
3. **Full Automated Eval Suite (When Editing Templates, Tokens, or Renderer):**
   ```bash
   python3 -m unittest discover -s evals -v
   ```
   Must pass 100% (verifies locked *Obsidian Telemetry* palette, zero banned neons, `opacity >= 0.99` readability across all beats, `0.0px` text stationarity, active eye-flow choreography, `SA` fallback, multi-preset integrity, and MP4 export).
4. **Visual Self-Inspection Gate:**
   Open the rendered `.png` (and an active mid-beat frame extracted from the `.gif` if animated) via `view_file` and confirm visually:
   - Zero garbled, wrapped-orphan, or clipped text.
   - Headshot is crisp, centered with balanced headroom, and undistorted.
   - Zero dark dimming on non-active cards; additive focus highlights guide the eye cleanly.
   - Colors match *Obsidian Telemetry* (`#0B0F14` / `#F7F9FC` + exact functional accents).
