# Security Policy

OpAiCo takes repository integrity, supply-chain security, and AI agent safety seriously.

## Supported Versions

Security fixes and integrity checks are actively maintained on the default branch (`main`).

## Threat Model & AI Agent Integrity

Modern open-source repositories are increasingly targeted by indirect prompt-injection attacks targeting coding agents and LLM workflows, including:

- **Invisible Unicode Tag Payloads (`U+E0000–U+E007F`)** embedded in `README.md`, documentation, or configuration files.
- **Zero-Width & Format Control Characters (`U+200B–U+200F`, `U+2060–U+206F`, mid-file `U+FEFF`, `U+00AD`)** used to smuggle instructions past human review.
- **Bidirectional (Trojan Source) Overrides (`U+202A–U+202E`, `U+2066–U+2069`)** (CVE-2021-42574).
- **Variation Selectors Supplement (`U+E0100–U+E01EF`)** used for Unicode steganography.
- **Hidden Prompt-Injection Directives** in comments, specs, or templates attempting to override agent instructions or exfiltrate secrets.

Every pull request and commit in this repository is automatically gated by:
1. `python3 evals/security_scan.py --strict` — deterministic byte-level Unicode, BiDi, hidden-ratio, secret-leak, and prompt-injection scanner.
2. `python3 -m unittest discover -s evals -v` — deterministic security, red-team detection, brand-contract, and rendered visual readability evals.

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

Instead, please report them privately via GitHub Security Advisories for `amoakoh22/OpAiCo` (**Security → Advisories → Report a vulnerability**). Include:
- Type of issue (e.g., hidden Unicode smuggling, prompt injection, template XSS, dependency vulnerability, secret exposure)
- Full paths of affected source files
- Step-by-step reproduction instructions or minimal proof-of-concept
- Potential impact

You should receive an acknowledgment within 48 hours and a coordinated remediation timeline upon triage.
