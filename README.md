# OpAiCo

**OpAiCo** is an open-source AI skills hub and programmatic visual-content pipeline engineered with strict repository security integrity and automated visual/security evaluations.

## Architecture

- **`.agents/skills/opaico/`** — Reusable **OpAiCo** agent skill encoding the *Obsidian Telemetry* Field Poster design system, zero-dimming eye-flow choreography, and automated pre-flight checklists.
- **`brand-studio/`** — Deterministic HTML/CSS/SVG + Playwright + FFmpeg renderer for LinkedIn (`4:5` `1080×1350`, `1:1` `1080×1080`) and X (`16:9` `1200×675`, `1:1` `1080×1080`):
  - Zero AI-generated text: all copy renders in real web fonts (`Inter Display`, `Inter`, `JetBrains Mono`).
  - Zero-dimming additive eye-tracking spotlight choreography: every card remains `opacity: 1` (`#0F172A` on `#F7F9FC`) across every frame while active borders, progress rails, tinted callouts, and inverted connector bridges guide reader focus.
  - Pluggable local branding via gitignored `brand-studio/brand_profile.local.json` or `--profile` / `--headshot` CLI flags so contributors never commit personal data.
- **`evals/`** — Hardcoded security integrity scanners and deterministic agent evaluation suites:
  - `evals/security_scan.py` — Scans every repository text file for invisible Unicode Tag blocks (`U+E0000–U+E007F`), zero-width characters (`U+200B–U+200F`, `U+2060–U+206F`, mid-file `U+FEFF`), BiDi Trojan Source overrides (`U+202A–U+202E`, `U+2066–U+2069`), Variation Selectors Supplement (`U+E0100–U+E01EF`), hidden HTML comment prompt-injection directives, and leaked credentials.
  - `evals/test_security_integrity.py` — Full-repo scan + red-team positive detection tests + OSS governance & privacy leak verification.
  - `evals/test_brand_contract.py` — Locked *Obsidian Telemetry* color tokens, zero banned cliché neons, platform presets, and OpAiCo hub contract checks.
  - `evals/test_visual_readability_eval.py` — Headless Chromium Playwright visual evals verifying exact pixel dimensions (`4:5`, `1:1`, `16:9`), zero DOM overflow, `opacity >= 0.99` readability across all beats, `0.0px` text stationarity, active eye-flow signals, monogram fallback, and H.264 MP4 video export.

## Quickstart

```bash
# Install dependencies
pip install -r brand-studio/requirements.txt

# Render an OpAiCo 1080x1350 LinkedIn animated GIF + static PNG
python3 brand-studio/render.py brand-studio/examples/hidden_unicode_readme.json -o output -f gif

# Run strict security integrity scan
python3 evals/security_scan.py --strict

# Run full deterministic agent eval suite
python3 -m unittest discover -s evals -v
```

## Security & Governance

See [SECURITY.md](SECURITY.md), [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), and [SUPPORT.md](SUPPORT.md).
