#!/usr/bin/env python3
"""Set the treg partner/referral code across the repo in one command.

The repo ships `TREG_REF` as a visible placeholder rather than a real code,
so a fork never silently credits someone else's referral. Run this once
with your own partner code from https://treg.to.

    python3 skills/seo-client-engine/scripts/set_ref.py mycode
    python3 skills/seo-client-engine/scripts/set_ref.py --show
    python3 skills/seo-client-engine/scripts/set_ref.py --reset

The referral only applies when a NEW treg team is created. Existing teams
are unaffected, and nothing about pricing changes for the person signing
up — treg's catalog prices are the same either way.
"""
import pathlib
import re
import sys

PLACEHOLDER = "TREG_REF"
REPO = pathlib.Path(__file__).resolve().parents[3]
EXTS = {".md", ".json", ".yml", ".yaml", ".py"}
SKIP_NAMES = {"set_ref.py"}
CODE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{1,38}$")


def targets():
    for p in REPO.rglob("*"):
        if not p.is_file() or p.suffix not in EXTS:
            continue
        if ".git/" in str(p) or p.name in SKIP_NAMES:
            continue
        yield p


def find_current():
    """Return the code currently in use, or the placeholder if unset."""
    pat = re.compile(r"(?:\?ref=|--ref\s+)([A-Za-z0-9_-]+)")
    seen = set()
    for p in targets():
        for m in pat.finditer(p.read_text(encoding="utf-8", errors="replace")):
            seen.add(m.group(1))
    return seen


def apply(old, new):
    changed = []
    for p in targets():
        s = orig = p.read_text(encoding="utf-8")
        s = s.replace(f"?ref={old}", f"?ref={new}")
        s = s.replace(f"--ref {old}", f"--ref {new}")
        s = s.replace(f"`{old}`", f"`{new}`")
        if s != orig:
            p.write_text(s, encoding="utf-8")
            changed.append(str(p.relative_to(REPO)))
    return changed


def main():
    args = [a for a in sys.argv[1:] if a]
    if not args or args[0] in {"-h", "--help"}:
        print(__doc__)
        return 0

    if args[0] == "--show":
        codes = find_current()
        if not codes:
            print("no referral code found in the repo")
        for c in sorted(codes):
            mark = "  (placeholder — not set)" if c == PLACEHOLDER else ""
            print(f"{c}{mark}")
        return 0

    if args[0] == "--reset":
        codes = {c for c in find_current() if c != PLACEHOLDER}
        if not codes:
            print(f"already at the {PLACEHOLDER} placeholder")
            return 0
        total = []
        for c in codes:
            total += apply(c, PLACEHOLDER)
        print(f"reset to {PLACEHOLDER} in {len(set(total))} file(s)")
        return 0

    code = args[0].lstrip("@")
    if not CODE_RE.match(code):
        print(
            f"refusing {code!r}: a partner code is 2-39 chars, "
            "letters/digits/dash/underscore, starting alphanumeric",
            file=sys.stderr,
        )
        return 2

    current = find_current()
    old = PLACEHOLDER if PLACEHOLDER in current else None
    if old is None:
        others = sorted(c for c in current if c != code)
        if not others:
            print(f"already set to {code!r}; nothing to do")
            return 0
        if len(others) > 1:
            print(
                f"found several codes {others} — run --reset first",
                file=sys.stderr,
            )
            return 2
        old = others[0]

    changed = apply(old, code)
    if not changed:
        print("nothing changed")
        return 0
    print(f"referral {old!r} -> {code!r} in {len(changed)} file(s):")
    for c in sorted(changed):
        print("  ", c)
    print("\nVerify with: python3 skills/seo-client-engine/scripts/set_ref.py --show")
    return 0


if __name__ == "__main__":
    sys.exit(main())
