#!/usr/bin/env python3
"""Honesty gate — CI check for undated statistics and hardcoded secrets.  <!-- no-cite -->

Two failure classes, both fail-closed (exit 1):

  1. A number that looks like a metric with no year anchor and no source
     nearby. Catches "61,300 commercial premises were burgled" with no year
     and no citation.
  2. Anything resembling a credential committed to the repo.

Also warns on banned hedge phrases, which are fabrication with a
disclaimer attached. See HEDGES below for the list.

Numbers that are thresholds, allocations, derived ratios or self-measured
sizes are not claims about the world and are skipped — see NOT_A_CLAIM.
Append "<!-- no-cite -->" to any line to exempt it explicitly.

Usage:  python3 skills/seo-client-engine/scripts/honesty_gate.py [path ...]
"""
import os
import re
import sys

# A metric-looking number: 1,234 / 1234 / 12.5% / $1,234 / 61 300 (fr)
METRIC = re.compile(
    r"(?<![\w/.-])(?:[$€£]\s?)?\d{1,3}(?:[,  \u202f]\d{3})+(?:[.,]\d+)?%?"
    r"|(?<![\w/.-])\d+[.,]\d+\s?%"
    r"|(?<![\w/.-])\d{2,}\s?%"
)
YEAR = re.compile(r"\b(19|20)\d{2}\b")
# A citation signal near the claim
SOURCE_HINT = re.compile(
    r"https?://|\bsource\b|\bSSMSI\b|\bper\b\s|\baccording to\b|"
    r"\bselon\b|\[\d+\]|\(\w+,\s*(19|20)\d{2}\)|\bGSC\b|Search Console|"
    r"Serpstat|DataForSEO|treg|observed|measured|\bSources\b",
    re.I,
)
HEDGES = re.compile(  # no-cite: this IS the banned-phrase list
    r"studies suggest|research shows|industry data shows|experts agree|"
    r"it is well known|statistics show that|many studies",
    re.I,
)
SECRETS = [
    (re.compile(r"(?i)\b(?:authorization|authorisation)\s*:\s*(?:basic|bearer)\s+\S{12,}"), "auth header"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}"), "GitHub token"),
    (re.compile(r"\bsk-[A-Za-z0-9]{20,}"), "OpenAI-style key"),
    (re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}"), "Slack token"),
    (re.compile(r"(?i)\b(?:api[_-]?key|password|passwd|secret|token)\s*[:=]\s*['\"][^'\"]{12,}['\"]"), "inline credential"),
    (re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"), "private key"),
]

# Lines that legitimately contain numbers without citations.
SKIP_LINE = re.compile(
    r"^\s*(?:\||```|#{1,6}\s|\[!\[|<img|<picture|!\[)"  # tables, code, images
    r"|^\s*[-*]\s*\[[ x]\]"                              # checklists
    r"|shields\.io|badge|camo\.githubusercontent"
    r"|^\s*(?:version|v)\s*[:=]"
    r"|\b\d{4}-\d{2}-\d{2}\b"                            # ISO dates carry their year
)
SKIP_PATH = re.compile(r"(?:^|/)(?:\.git|node_modules|__pycache__|dist|\.venv)/")

# Numbers that are NOT claims about the world, and so need no citation:
# thresholds, allocations, derived ratios, self-measured sizes.
# Append "<!-- no-cite -->" to a line to exempt it explicitly.
NOT_A_CLAIM = re.compile(
    r"no-cite"                                   # explicit opt-out
    r"|[~>=<≥≤]\s*\d"                            # ~15%, >= 60%, <=20
    r"|\b\d[\d,.]*\s?x\b"                        # 1,728x — a derived ratio
    r"|\b\d[\d,.]*\s+(?:characters|words|chars|files?|lines?|rows?|slots?)\b"
    r"|\bdifficulty\b|\bposition\b|\bexit code\b"
    r"|\bHTTP\s*\d{3}\b"                         # status codes
    r"|\$\s?0\.\d+",                             # our own observed prices
    re.I,
)


def check_file(path):
    errors, warnings = [], []
    try:
        lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
    except OSError:
        return errors, warnings

    in_fence = False
    for n, line in enumerate(lines, 1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue

        for pat, label in SECRETS:
            if pat.search(line):
                errors.append(f"{path}:{n}: possible {label} committed")

        if in_fence or SKIP_LINE.search(line):
            continue

        if HEDGES.search(line) and "no-cite" not in "\n".join(
            lines[max(0, n - 3): n + 2]
        ):
            warnings.append(
                f"{path}:{n}: hedge phrase — cite a source or cut the claim"
            )

        if path.endswith(".md"):
            m = METRIC.search(line)
            if m and not NOT_A_CLAIM.search(line):
                window = "\n".join(lines[max(0, n - 4): n + 3])
                if not YEAR.search(window) and not SOURCE_HINT.search(window):
                    errors.append(
                        f"{path}:{n}: metric {m.group().strip()!r} has no year "
                        "anchor and no source within 3 lines"
                    )
    return errors, warnings


def main():
    roots = sys.argv[1:] or ["."]
    targets = []
    for root in roots:
        if os.path.isfile(root):
            targets.append(root)
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [
                d for d in dirnames
                if d not in {".git", "node_modules", "__pycache__", "dist", ".venv"}
            ]
            for f in filenames:
                p = os.path.join(dirpath, f)
                if SKIP_PATH.search(p):
                    continue
                if f.endswith((".md", ".py", ".json", ".yml", ".yaml", ".sh")):
                    targets.append(p)

    all_err, all_warn = [], []
    for t in sorted(set(targets)):
        e, w = check_file(t)
        all_err += e
        all_warn += w

    for w in all_warn:
        print(f"WARN  {w}")
    for e in all_err:
        print(f"FAIL  {e}")

    print(
        f"\nhonesty gate: {len(targets)} file(s), "
        f"{len(all_err)} error(s), {len(all_warn)} warning(s)"
    )
    if all_err:
        print("\nEvery statistic needs a year in the prose and a named source.")
        print("Unverifiable claims get cut, not hedged.")
        return 1
    print("pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
