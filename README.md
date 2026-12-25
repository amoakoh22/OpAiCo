<div align="center">

# OpAiCo

**Open-source AI skills hub & deterministic programmatic visual-content engine.**  
*Zero garbled diffusion text. Every visual, layout, and commit is verified before handoff.*

[![CI: Security & Agent Evals](https://github.com/amoakoh22/OpAiCo/actions/workflows/ci-security-and-evals.yml/badge.svg)](https://github.com/amoakoh22/OpAiCo/actions/workflows/ci-security-and-evals.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-1E3A5F.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-334155.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Exports: PNG | GIF | MP4](https://img.shields.io/badge/Exports-PNG_%7C_GIF_%7C_MP4-0F766E.svg)](#supported-platforms--motion-modes)
[![Security: Zero Hidden Unicode](https://img.shields.io/badge/Security-Zero_Hidden_Unicode-9F2D2D.svg)](#security--agent-evals)
[![Status: Active](https://img.shields.io/badge/Status-Active-B45309.svg)](#roadmap)

<p>
  <a href="#why-opaico">Why OpAiCo</a> &nbsp;&bull;&nbsp;
  <a href="#live-showcase">Live Showcase</a> &nbsp;&bull;&nbsp;
  <a href="#obsidian-telemetry-design-system">Design System</a> &nbsp;&bull;&nbsp;
  <a href="#quickstart">Quickstart</a> &nbsp;&bull;&nbsp;
  <a href="#security--agent-evals">Security &amp; Evals</a> &nbsp;&bull;&nbsp;
  <a href="#roadmap">Roadmap</a>
</p>

</div>

---

## Why OpAiCo?

Most AI visual generators produce blurred, garbled text posters with unpredictable framing and unusable animations. **OpAiCo** takes the opposite approach: every infographic, animated GIF, and short video is compiled **programmatically from real HTML/CSS/SVG** via **Playwright + FFmpeg**, governed by reusable agent skills (`.agents/skills/opaico/`), and passed through deterministic security, contrast, and stationarity evaluations before shipping.

| Capability | Diffusion / AI Image Generators | **OpAiCo Programmatic Pipeline** |
| :--- | :--- | :--- |
| **Typography Fidelity** | Warped glyphs, spelling errors, soft edges | Real system/web fonts (`Inter Display`, `Inter`, `JetBrains Mono`) |
| **Dimensions & Aspect Lock** | Approximate framing, frequent cropping bugs | Pixel-exact locked exports (`1080×1350`, `1080×1080`, `1200×675`) |
| **Animation & Eye-Tracking** | Distracting jitter or dark dimming washes | **Zero-dimming additive spotlight** (`opacity: 1.0`, `0.0px` text drift) |
| **Avatar / Portrait Handling** | AI redraws & distorts real faces | Untouched portrait inside circular CSS mask (clean `OP` monogram fallback) |
| **Repo & AI Agent Security** | Unaudited text & third-party assets | Hardcoded anti-hidden-Unicode, BiDi Trojan Source & prompt-injection CI gates |

---

## Live Showcase

Rendered directly from [`brand-studio/examples/hidden_unicode_readme.json`](brand-studio/examples/hidden_unicode_readme.json) at **`1080×1350` (`4:5`)** using deterministic Bayer GIF quantization—every card maintains `opacity: 1.0` readability while additive borders, a `5px` reading progress rail, soft tinted sub-beats, and inverted connector bridges guide the reader's eye beat-by-beat:

<div align="center">
  <img src="docs/assets/opaico_showcase_1080x1350.gif" alt="OpAiCo Obsidian Telemetry Field Poster — 1080x1350 Zero-Dimming Guided Eye-Flow GIF" width="520" />
  <br />
  <sub><em>1080×1350 (4:5) &bull; 96 frames @ 12 fps &bull; Zero dark dimming &bull; 100% stationary typography &bull; Rendered by OpAiCo</em></sub>
</div>

---

## Obsidian Telemetry Design System

OpAiCo rejects cliché neon gradients in favor of aerospace-grade graphite neutrals and high-contrast functional accents locked in [`brand-studio/brand_tokens.json`](brand-studio/brand_tokens.json):

| Role | Swatch | Token | Hex |
| :--- | :---: | :--- | :--- |
| **Outer Frame** | ![#0B0F14](https://img.shields.io/badge/%20-0B0F14?style=flat-square) | Obsidian Slate | `#0B0F14` |
| **Card Surfaces** | ![#F7F9FC](https://img.shields.io/badge/%20-F7F9FC?style=flat-square) | Crisp Chalk | `#F7F9FC` |
| **Hairlines & Connectors** | ![#CBD5E1](https://img.shields.io/badge/%20-CBD5E1?style=flat-square) | Precision Grey | `#CBD5E1` |
| **Primary Typography** | ![#0F172A](https://img.shields.io/badge/%20-0F172A?style=flat-square) | Ink Navy | `#0F172A` |
| **Core / Architecture (Default)** | ![#1E3A5F](https://img.shields.io/badge/%20-1E3A5F?style=flat-square) | Steel Cobalt | `#1E3A5F` |
| **Identity / AI / Systems** | ![#0F766E](https://img.shields.io/badge/%20-0F766E?style=flat-square) | Muted Teal-Slate | `#0F766E` |
| **Critical / Risk / Alert** | ![#9F2D2D](https://img.shields.io/badge/%20-9F2D2D?style=flat-square) | Oxide Crimson | `#9F2D2D` |
| **Execution / Infra / Action** | ![#B45309](https://img.shields.io/badge/%20-B45309?style=flat-square) | Industrial Ochre | `#B45309` |
| **Governance / Protection** | ![#334155](https://img.shields.io/badge/%20-334155?style=flat-square) | Gunmetal Slate | `#334155` |

---

## Supported Platforms & Motion Modes

### Platform Presets

| Preset Key | Platform | Resolution | Aspect | Layout Architecture |
| :--- | :--- | :---: | :---: | :--- |
| `linkedin_portrait` | LinkedIn (Default) | `1080×1350` | `4:5` | Full vertical Field Poster stack + connectors + Targets strip |
| `linkedin_square` | LinkedIn | `1080×1080` | `1:1` | Compact vertical Field Poster with `2×2` checklist grid |
| `x_landscape` | X (Twitter) | `1200×675` | `16:9` | Three-column engineering telemetry board |
| `x_square` | X (Twitter) | `1080×1080` | `1:1` | Compact square Field Poster with `2×2` checklist grid |

### Content-Adaptive Motion Choreography

| Mode | Best For | Visual Behavior (Text Always `0.0px` Stationary & `opacity: 1.0`) |
| :--- | :--- | :--- |
| `alert` | Security Advisories & Incidents | Oxide Crimson beacon pulse + additive card spotlight + animated ratio fill + inverted threat bridges + overview pause |
| `workflow` | Checklists & Pipelines | Sequential card, stage, and step accent rail sweep + illuminated directional connectors + overview pause |
| `architecture` | Systems & Comparisons | Rhythmic architectural spotlight across modules and data-flow bridges |
| `reference` | Dense Reference Guides | Clean static poster or subtle active border + bottom `Targets` strip sweep |
| `mp4` (`video`) | Short Branded Videos | `0–2s` `#0B0F14` opening bumper → beat-by-beat card reveals with persistent lower-third → full footer end card |

---

## Repository Architecture

```text
OpAiCo/
├── .agents/skills/opaico/      # Reusable OpAiCo agent skill & automated pre-flight checklist
├── .github/
│   ├── workflows/              # Least-privilege CI: strict Unicode scan + 17 Playwright/security evals
│   ├── CODEOWNERS              # Maintainer review gates for security, evals, and studio templates
│   ├── dependabot.yml          # Automated weekly security updates (GitHub Actions & pip)
│   └── pull_request_template.md
├── brand-studio/
│   ├── templates/              # Deterministic HTML/CSS/SVG Field Poster & motion engine
│   ├── examples/               # Reference JSON poster specs (hidden_unicode_readme.json)
│   ├── brand_tokens.json       # Locked Obsidian Telemetry palette, presets & OpAiCo hub defaults
│   ├── render.py               # Playwright + FFmpeg CLI exporter (PNG, GIF, MP4) + DOM audit
│   └── requirements.txt
├── docs/assets/                # Rendered OpAiCo documentation showcase assets
├── evals/
│   ├── security_scan.py        # Byte-level Unicode Tag, BiDi, zero-width & prompt-injection scanner
│   ├── test_security_integrity.py
│   ├── test_brand_contract.py
│   └── test_visual_readability_eval.py
├── AGENTS.md                   # Non-negotiable AI coding agent integrity rules
├── SECURITY.md                 # Vulnerability disclosure & AI supply-chain threat model
├── CONTRIBUTING.md             # Contributor workflow & mandatory verification gates
├── CODE_OF_CONDUCT.md          # Contributor Covenant v2.1
└── SUPPORT.md                  # Issue reporting & community support guide
```

---

## Quickstart

### 1. Install Dependencies

```bash
# Install FFmpeg and aerospace web fonts (Ubuntu / Debian)
sudo apt-get update && sudo apt-get install -y ffmpeg fonts-inter fonts-jetbrains-mono fonts-ibm-plex

# Install Python rendering dependencies & Playwright Chromium
pip install -r brand-studio/requirements.txt
playwright install chromium
```

### 2. Render Posters, GIFs & Short Videos

```bash
# Render default 1080x1350 (4:5) LinkedIn animated GIF + companion static PNG
python3 brand-studio/render.py brand-studio/examples/hidden_unicode_readme.json -o output -f gif

# Render X 16:9 landscape variant (1200x675)
python3 brand-studio/render.py brand-studio/examples/hidden_unicode_readme.json -o output -f png --preset x_landscape

# Render short branded H.264 MP4 video (bumper -> beat reveals -> end card)
python3 brand-studio/render.py brand-studio/examples/hidden_unicode_readme.json -o output -f mp4
```

### 3. Optional Local Personalization (Never Committed to Public Git)

Keep personal names, URLs, and portraits strictly local using gitignored overrides (`brand-studio/brand_profile.local.json` and `assets/avatar.jpg`):

```bash
python3 brand-studio/render.py brand-studio/examples/hidden_unicode_readme.json -o output -f gif \
  --profile brand-studio/brand_profile.local.json \
  --headshot assets/avatar.jpg
```

---

## Security & Agent Evals

Open-source repositories are increasingly targeted by invisible Unicode prompt-injection and supply-chain payloads. OpAiCo enforces **two mandatory, deterministic verification gates** locally and on every GitHub pull request:

```bash
# Gate 1: Strict byte-level Unicode, BiDi, secret-leak & prompt-injection scan
python3 evals/security_scan.py --strict

# Gate 2: Full deterministic security, brand-contract & headless Chromium visual eval suite
python3 -m unittest discover -s evals -v
```

| Verification Suite | Scope | Enforced Invariants |
| :--- | :--- | :--- |
| **`evals/security_scan.py`** | All repository text files | Blocks invisible Unicode Tag payloads (`U+E0000–U+E007F`), zero-width controls (`U+200B–U+200F`, `U+2060–U+206F`, mid-file `U+FEFF`), BiDi Trojan Source (`CVE-2021-42574`), Variation Selectors Supplement (`U+E0100–U+E01EF`), hidden HTML comment prompt injections, and leaked credentials |
| **`test_security_integrity.py`** | Repo + Red-Team Fixtures | Verifies `0` hidden bytes in repo, proves 100% positive detection on synthetic attack payloads, and enforces OSS governance file presence |
| **`test_brand_contract.py`** | Design Tokens & Privacy | Locks *Obsidian Telemetry* hex tokens, blocks cliché neon colors, locks platform presets, and prevents personal photo/profile leaks in public `assets/` |
| **`test_visual_readability_eval.py`** | Live Headless Chromium | Verifies `opacity >= 0.99` across every card & beat (zero dark dimming), `0.0px` text stationarity, active eye-flow choreography, `4:5` / `1:1` / `16:9` zero-overflow rendering, `OP` monogram fallback, and real H.264 MP4 export |

---

## Roadmap

- [x] **Obsidian Telemetry Field Poster Engine** — HTML/CSS/SVG template + Playwright + FFmpeg exporter (`PNG`, `GIF`, `MP4`)
- [x] **Zero-Dimming Guided Eye-Flow Choreography** — Additive spotlight engine with deterministic Bayer GIF compression (`< 1 MB`)
- [x] **OpAiCo Reusable Agent Skill** — Version-controlled `.agents/skills/opaico/SKILL.md` with automated pre-flight checklist
- [x] **Hardened Security Scanner & Agent Eval Suite** — Anti-hidden-Unicode scanner + 17 deterministic evals + least-privilege GitHub Actions CI
- [ ] **Additional Card Primitives** — Architecture comparison matrix, benchmark bar charts, and side-by-side code diff cards
- [ ] **LinkedIn Multi-Slide PDF Carousel Exporter** — Programmatic `1080×1350` multi-page PDF decks from a single JSON spec
- [ ] **Expanded OpAiCo Skills Hub** — Additional open-source content, security-audit, and publishing agent skills under `.agents/skills/`

---

## Contributing & Governance

Contributions are welcome! Please review our standards before opening a pull request:

- [Security Policy & Threat Model](SECURITY.md)
- [Contributing Guidelines & Pre-Flight Gates](CONTRIBUTING.md)
- [AI Agent Integrity Rules](AGENTS.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Support Guide](SUPPORT.md)

<div align="center">
  <br />
  <sub>Licensed under the <a href="LICENSE">MIT License</a> &bull; Built for transparent, verifiable AI-agent content workflows.</sub>
</div>
