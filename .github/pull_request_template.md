## Summary

<!-- Describe what this PR changes and why. -->

## Mandatory Integrity & Agent Eval Checklist

- [ ] Ran `python3 evals/security_scan.py --strict` with **0 findings** (no hidden Unicode, BiDi overrides, secret leaks, or prompt-injection directives).
- [ ] Ran `python3 -m unittest discover -s evals -v` with **100% passing evals**.
- [ ] Verified rendered outputs maintain exact locked dimensions, stationary text, and `opacity: 1` readability across all cards.
- [ ] Confirmed no employer names, internal tooling, credentials, or private personal data were introduced.
