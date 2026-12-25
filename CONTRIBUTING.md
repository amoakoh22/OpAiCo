# Contributing to OpAiCo

We welcome high-integrity contributions that improve our programmatic rendering pipelines, templates, security scanners, and automated agent evaluations.

## Mandatory Pre-Flight Gates (Required Before Opening a PR)

Every contribution must pass both automated integrity gates locally and in CI:

```bash
# 1. Strict Unicode, BiDi, secret-leak & prompt-injection scan
python3 evals/security_scan.py --strict

# 2. Full automated security, brand-contract & visual readability eval suite
python3 -m unittest discover -s evals -v
```

## Engineering & Security Standards

1. **Zero Hidden Characters:** Do not introduce invisible Unicode Tag characters (`U+E0000–U+E007F`), zero-width spaces (`U+200B–U+200F`), BiDi overrides (`U+202A–U+202E`, `U+2066–U+2069`), or Variation Selectors Supplement (`U+E0100–U+E01EF`).
2. **Programmatic Rendering Only:** Never commit AI-generated text posters. All visual outputs must render deterministically from real HTML/CSS/SVG + Playwright + FFmpeg.
3. **100% Text Readability:** Never apply dark opacity dimming over light card surfaces that degrades text contrast. Use additive focus indicators only.
4. **No Leaked Secrets or Internal Data:** Never commit API keys, credentials, private hostnames, or internal employer tooling references.
5. **Eval Coverage:** Any new card type, motion mode, or template feature must include deterministic tests in `evals/`.

## Pull Request Process

1. Fork the repository and create a focused feature branch.
2. Run both security and eval commands above and verify zero failures.
3. Complete the pull request checklist in `.github/pull_request_template.md`.
4. Request review from the code owners listed in `.github/CODEOWNERS`.
