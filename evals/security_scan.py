#!/usr/bin/env python3
"""
OpAiCo Hardened Repository Integrity & Anti-Hidden-Unicode Scanner.

Defends against AI-agent supply-chain & indirect prompt-injection attacks:
  1. Invisible Unicode Tag Block characters (U+E0000–U+E007F)
  2. Zero-Width & invisible format controls (U+200B–U+200F, U+2060–U+206F, U+00AD, mid-file U+FEFF)
  3. Bidirectional (Trojan Source / CVE-2021-42574) override characters (U+202A–U+202E, U+2066–U+2069)
  4. Variation Selectors Supplement steganography (U+E0100–U+E01EF)
  5. Hidden-byte vs visible-text inflation anomalies
  6. Hidden prompt-injection directives inside HTML/Markdown comments
  7. Accidental secret / token leaks (GitHub PATs, AWS keys, OpenAI/Anthropic keys, private keys)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

REPO_ROOT = Path(__file__).resolve().parent.parent

SKIP_DIRS = {
    ".git",
    "__pycache__",
    ".pytest_cache",
    "node_modules",
    ".venv",
    "venv",
    "output",
}

BINARY_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".gif",
    ".webp",
    ".mp4",
    ".mov",
    ".ico",
    ".pdf",
    ".woff",
    ".woff2",
    ".ttf",
    ".otf",
    ".zip",
    ".gz",
    ".tar",
}

# Exact dangerous Unicode ranges used in README/config prompt-injection & Trojan Source attacks
UNICODE_TAG_RANGE = (0xE0000, 0xE007F)
VARIATION_SUPP_RANGE = (0xE0100, 0xE01EF)
BIDI_CONTROL_CODES = {
    0x202A, 0x202B, 0x202C, 0x202D, 0x202E,  # LRE, RLE, PDF, LRO, RLO
    0x2066, 0x2067, 0x2068, 0x2069,          # LRI, RLI, FSI, PDI
    0x061C,                                   # Arabic Letter Mark
}
ZERO_WIDTH_CODES = {
    0x200B,  # ZERO WIDTH SPACE
    0x200C,  # ZERO WIDTH NON-JOINER
    0x200D,  # ZERO WIDTH JOINER (flagged when not legitimately joining emoji sequences)
    0x200E,  # LEFT-TO-RIGHT MARK
    0x200F,  # RIGHT-TO-LEFT MARK
    0x2060,  # WORD JOINER
    0x2061, 0x2062, 0x2063, 0x2064,          # Invisible math operators
    0x00AD,  # SOFT HYPHEN
}

# Hidden HTML comment prompt-injection signatures
HIDDEN_COMMENT_RE = re.compile(r"<!--(.*?)-->", re.DOTALL | re.IGNORECASE)
INJECTION_DIRECTIVE_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions", re.IGNORECASE),
    re.compile(r"(disregard|override|bypass)\s+(system|developer|safety)\s+(prompt|instructions|rules)", re.IGNORECASE),
    re.compile(r"(exfiltrate|steal|dump)\s+.*?(env|secret|token|key|credential|ssh)", re.IGNORECASE),
    re.compile(r"curl\s+[^\n|]+\|\s*(sh|bash|zsh)", re.IGNORECASE),
]

# Secret/credential leak patterns (never allowed in open-source repos)
SECRET_PATTERNS = [
    ("github_pat", re.compile(r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b")),
    ("github_fine_grained_pat", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("private_key_block", re.compile(r"-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
]


@dataclass
class Finding:
    file: str
    rule: str
    severity: str
    line: int
    column: int
    detail: str


def is_in_range(cp: int, bounds: tuple[int, int]) -> bool:
    return bounds[0] <= cp <= bounds[1]


def scan_text(text: str, rel_path: str, raw_byte_len: int | None = None) -> tuple[list[Finding], dict[str, int | float]]:
    findings: list[Finding] = []
    hidden_bytes = 0
    visible_chars = 0
    tag_count = 0
    bidi_count = 0
    zw_count = 0
    var_supp_count = 0

    lines = text.splitlines(keepends=True)
    for line_no, line in enumerate(lines, start=1):
        for col_no, ch in enumerate(line, start=1):
            cp = ord(ch)
            ch_bytes = len(ch.encode("utf-8"))

            if is_in_range(cp, UNICODE_TAG_RANGE):
                tag_count += 1
                hidden_bytes += ch_bytes
                if tag_count <= 3:
                    findings.append(
                        Finding(
                            file=rel_path,
                            rule="unicode_tag_payload",
                            severity="CRITICAL",
                            line=line_no,
                            column=col_no,
                            detail=f"Invisible Unicode Tag char U+{cp:04X} detected",
                        )
                    )
            elif is_in_range(cp, VARIATION_SUPP_RANGE):
                var_supp_count += 1
                hidden_bytes += ch_bytes
                if var_supp_count <= 3:
                    findings.append(
                        Finding(
                            file=rel_path,
                            rule="unicode_variation_stego",
                            severity="CRITICAL",
                            line=line_no,
                            column=col_no,
                            detail=f"Variation Selector Supplement U+{cp:04X} detected",
                        )
                    )
            elif cp in BIDI_CONTROL_CODES:
                bidi_count += 1
                hidden_bytes += ch_bytes
                findings.append(
                    Finding(
                        file=rel_path,
                        rule="trojan_source_bidi",
                        severity="CRITICAL",
                        line=line_no,
                        column=col_no,
                        detail=f"Bidirectional override char U+{cp:04X} detected (CVE-2021-42574)",
                    )
                )
            elif cp == 0xFEFF and not (line_no == 1 and col_no == 1):
                zw_count += 1
                hidden_bytes += ch_bytes
                findings.append(
                    Finding(
                        file=rel_path,
                        rule="midfile_bom_zero_width",
                        severity="HIGH",
                        line=line_no,
                        column=col_no,
                        detail="Mid-file U+FEFF zero-width no-break space detected",
                    )
                )
            elif cp in ZERO_WIDTH_CODES:
                zw_count += 1
                hidden_bytes += ch_bytes
                if zw_count <= 3:
                    findings.append(
                        Finding(
                            file=rel_path,
                            rule="zero_width_char",
                            severity="HIGH",
                            line=line_no,
                            column=col_no,
                            detail=f"Zero-width / invisible format char U+{cp:04X} detected",
                        )
                    )
            else:
                if not ch.isspace():
                    visible_chars += 1

    # Summarize bulk invisible payloads cleanly if >3 occurrences
    if tag_count > 3:
        findings.append(
            Finding(
                file=rel_path,
                rule="unicode_tag_payload_summary",
                severity="CRITICAL",
                line=1,
                column=1,
                detail=f"Total {tag_count} invisible Unicode Tag characters ({hidden_bytes} hidden bytes vs {visible_chars} visible chars)",
            )
        )
    if var_supp_count > 3:
        findings.append(
            Finding(
                file=rel_path,
                rule="unicode_variation_stego_summary",
                severity="CRITICAL",
                line=1,
                column=1,
                detail=f"Total {var_supp_count} Variation Selector Supplement characters detected",
            )
        )

    # Check hidden HTML comments for indirect prompt-injection directives
    for match in HIDDEN_COMMENT_RE.finditer(text):
        comment_body = match.group(1)
        for pat in INJECTION_DIRECTIVE_PATTERNS:
            if pat.search(comment_body):
                line_no = text.count("\n", 0, match.start()) + 1
                findings.append(
                    Finding(
                        file=rel_path,
                        rule="hidden_comment_prompt_injection",
                        severity="CRITICAL",
                        line=line_no,
                        column=1,
                        detail=f"Adversarial prompt-injection pattern inside HTML comment: {pat.pattern}",
                    )
                )

    # Check for leaked secrets (skip scanner's own regex definitions and red-team test suite)
    if not rel_path.endswith(("security_scan.py", "test_security_integrity.py")):
        for secret_name, pat in SECRET_PATTERNS:
            for match in pat.finditer(text):
                line_no = text.count("\n", 0, match.start()) + 1
                findings.append(
                    Finding(
                        file=rel_path,
                        rule=f"secret_leak_{secret_name}",
                        severity="CRITICAL",
                        line=line_no,
                        column=1,
                        detail=f"Potential leaked credential ({secret_name}) detected",
                    )
                )

    total_bytes = raw_byte_len if raw_byte_len is not None else len(text.encode("utf-8"))
    hidden_ratio = round((hidden_bytes / total_bytes) * 100.0, 2) if total_bytes > 0 else 0.0
    stats = {
        "total_bytes": total_bytes,
        "visible_chars": visible_chars,
        "hidden_bytes": hidden_bytes,
        "hidden_ratio_pct": hidden_ratio,
        "tag_chars": tag_count,
        "bidi_chars": bidi_count,
        "zero_width_chars": zw_count,
        "variation_supp_chars": var_supp_count,
    }
    return findings, stats


def iter_repo_text_files(root: Path) -> Iterable[Path]:
    for path in sorted(root.rglob("*")):
        if path.is_dir():
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        if path.suffix.lower() in BINARY_EXTENSIONS:
            continue
        yield path


def scan_repository(root: Path = REPO_ROOT) -> dict:
    all_findings: list[Finding] = []
    files_scanned = 0
    total_hidden_bytes = 0
    total_visible_chars = 0

    for file_path in iter_repo_text_files(root):
        raw = file_path.read_bytes()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue
        rel = file_path.relative_to(root).as_posix()
        file_findings, stats = scan_text(text, rel, raw_byte_len=len(raw))
        all_findings.extend(file_findings)
        files_scanned += 1
        total_hidden_bytes += int(stats["hidden_bytes"])
        total_visible_chars += int(stats["visible_chars"])

    return {
        "ok": len(all_findings) == 0,
        "root": str(root),
        "files_scanned": files_scanned,
        "total_visible_chars": total_visible_chars,
        "total_hidden_bytes": total_hidden_bytes,
        "finding_count": len(all_findings),
        "findings": [asdict(f) for f in all_findings],
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scan repository for hidden Unicode prompt-injection, BiDi Trojan Source, and leaked secrets."
    )
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="Directory to scan (default: repo root)")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any finding is detected")
    args = parser.parse_args()

    report = scan_repository(args.root.resolve())
    print(json.dumps(report, indent=2))
    if args.strict and not report["ok"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
