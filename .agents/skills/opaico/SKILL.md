---
name: opaico
description: OpAiCo open-source AI content hub and programmatic visual rendering skill (Playwright + FFmpeg) using the Obsidian Telemetry Field Poster design system. Use whenever creating LinkedIn or X infographics, security advisories, engineering checklists, comparison diagrams, animated GIFs, or short branded videos with OpAiCo. Never use AI diffusion/image/GIF generators for text-heavy posters.
---

# OpAiCo — Open-Source Programmatic Brand & Content Hub

Build every static poster (`PNG`), animated loop (`GIF`), and short video (`MP4`) **100% programmatically using real HTML/CSS/SVG rendered with Playwright + FFmpeg**.

## 1. Non-Negotiable Core Rules

1. **Zero AI Diffusion Text Posters:** Never use image-generation or diffusion models to draw text-heavy posters or GIFs. Every character must render in real web/system fonts (`Inter Display`, `Inter`, `IBM Plex Sans`, `JetBrains Mono`).
2. **Untouched Circular Avatar (Optional Local Override):** When a user provides a local portrait (`assets/avatar.jpg` or `--headshot <path>`), render it inside a circular CSS mask (`border-radius: 50%`, `object-fit: cover`) untouched—never redraw or distort it with AI. Default cleanly to the circular monogram badge (`OP` for OpAiCo, or custom `monogram`) when no local image is supplied. Never commit personal photos or private profile files to the public open-source repository.
3. **Locked Export Dimensions:** Enforce exact pixel dimensions in Playwright (`device_scale_factor=1`):
   - **LinkedIn Vertical (Default):** `linkedin_portrait` — `1080×1350` (`4:5`). Never default to small landscape framing for LinkedIn posters.
   - **LinkedIn / X Square:** `linkedin_square` / `x_square` — `1080×1080` (`1:1`).
   - **X Landscape:** `x_landscape` — `1200×675` (`16:9`).
4. **Zero Dark Dimming (100% Readability at Every Frame):** Never lower opacity on light `#F7F9FC` cards over `#0B0F14` Obsidian Slate. Every card, sub-panel, stage, checklist row, and target pill must stay at **`opacity: 1.0`** in all GIF modes so every word remains sharp and readable at any millisecond.
5. **Open-Source Privacy & Attribution Hygiene:** Keep the public `OpAiCo` repository free of personal names, personal LinkedIn URLs, personal headshots, employer names, credentials, or internal tooling references. Use gitignored `brand-studio/brand_profile.local.json` or `--profile` / `--headshot` flags for local personalization.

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

## 3. Header & Footer Sign-Off (Configurable via OpAiCo Profile)

- **Header Eyebrow Kicker:** `[KICKER_PREFIX] • [MONTH YEAR]` (default: `OPAICO • OPEN AI CONTENT HUB • [MONTH YEAR]`).
- **Main Title:** Bold high-contrast title flanked by minimal geometric inline-SVG icons/medallions matching the topic.
- **Subtitle:** Crisp one-line scope statement.
- **Footer Left:** Circular monogram (`OP`) or optional untouched local portrait (`--headshot`) + display name (default: **`OpAiCo`**) + profile/project URL (default: **`github.com/amoakoh22/OpAiCo`**).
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
  - `mp4` (`video` mode): `0–2s` `#0B0F14` opening bumper (monogram badge + kicker + title) → `#F7F9FC` cards animated one beat at a time with persistent subtle lower-third → full footer end card.

---

## 5. Standard Generation Workflow

1. **Draft the JSON Spec:** Create a spec in `brand-studio/examples/<slug>.json` (using `brand-studio/examples/hidden_unicode_readme.json` as the reference schema). Pick the target `preset` (`linkedin_portrait`, `linkedin_square`, `x_landscape`, `x_square`) and `motion_mode` (`alert`, `workflow`, `architecture`, `reference`).
2. **Render Programmatically:**
   ```bash
   # LinkedIn 4:5 animated GIF + companion static PNG (OpAiCo open-source default)
   python3 brand-studio/render.py brand-studio/examples/<slug>.json -o output -f gif

   # Optional local personalization (never commit local profile or avatar files)
   python3 brand-studio/render.py brand-studio/examples/<slug>.json -o output -f gif \
     --profile brand-studio/brand_profile.local.json --headshot assets/avatar.jpg

   # Short branded MP4 video or multi-platform preset
   python3 brand-studio/render.py brand-studio/examples/<slug>.json -o output -f mp4
   python3 brand-studio/render.py brand-studio/examples/<slug>.json -o output -f png --preset x_landscape
   ```

---

## 6. Mandatory Automated Pre-Flight Checklist (Auto-Verify Every Run)

Before delivering any rendered PNG, GIF, or MP4—or committing changes to `OpAiCo`—run and verify **every check below**:

1. **Repository & Spec Integrity Scan (Zero Hidden Unicode / Injection / Leaks):**
   ```bash
   python3 evals/security_scan.py --strict
   ```
   Must return `"ok": true`, `"total_hidden_bytes": 0`, and `"finding_count": 0`.
2. **Built-In Renderer DOM & Dimension Audit:**
   Verify `render.py` JSON stdout reports:
   - `"preflight.ok": true` and `"issues": []` (zero overflow, zero clipping, valid kicker & footer).
   - `"dimensions_match": true` matching the locked platform preset (`1080x1350`, `1080x1080`, or `1200x675`).
   - GIF file size under `5 MB` (`< 5120 KB`, typically `0.5–1.8 MB` via deterministic Bayer dithering).
3. **Full Automated Eval Suite:**
   ```bash
   python3 -m unittest discover -s evals -v
   ```
   Must pass 100% (verifies locked *Obsidian Telemetry* palette, zero banned neons, zero personal-data leaks in public repo, `opacity >= 0.99` readability across all beats, `0.0px` text stationarity, active eye-flow choreography, monogram fallback, multi-preset integrity, and MP4 export).
4. **Visual Self-Inspection Gate:**
   Open the rendered `.png` (and an active mid-beat frame extracted from the `.gif` if animated) via `view_file` and confirm visually:
   - Zero garbled, wrapped-orphan, or clipped text.
   - Zero dark dimming on non-active cards; additive focus highlights guide the eye cleanly.
   - Colors match *Obsidian Telemetry* (`#0B0F14` / `#F7F9FC` + exact functional accents).
