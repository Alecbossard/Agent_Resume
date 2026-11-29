#!/usr/bin/env python3
"""Check the Git index for accidental private files and common secret patterns.

This is a basic guard, not a complete PII or secret detector. Review the diff too.
"""

import argparse
import re
import subprocess
import sys
from pathlib import PurePosixPath

PUBLIC_FILES = {
    ".gitignore", ".gitattributes", "README.md", "README.en.md", "LICENSE",
    "AGENTS.md", "COVER_LETTER_GUIDE.md", "CONTRIBUTING.md",
    ".github/workflows/checks.yml",
}
PUBLIC_DIRS = {"rules", "templates", "prompts", "scripts", "tests", "docs"}
TEXT_EXTENSIONS = {".md", ".py", ".tex"}
EMAIL = re.compile(r"[A-Za-z0-9_.+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
SECRETS = re.compile(
    r"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}"
    r"|sk-[A-Za-z0-9_\-]{20,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"
    r"|(?i:bearer)\s+[A-Za-z0-9._\-]{25,}"
)
LOCAL_PATH = re.compile(r"(?i)[A-Z]:[\\/]Users[\\/]|/[U]sers/|/[h]ome/[A-Za-z0-9_-]+/")


def allowed_path(path):
    parsed = PurePosixPath(path)
    return path in PUBLIC_FILES or (
        len(parsed.parts) > 1 and parsed.parts[0] in PUBLIC_DIRS
        and parsed.suffix in TEXT_EXTENSIONS
        and "__pycache__" not in parsed.parts
    )


def content_issues(content):
    issues = []
    if SECRETS.search(content):
        issues.append("possible secret")
    if LOCAL_PATH.search(content):
        issues.append("personal absolute path")
    for address in EMAIL.findall(content):
        domain = address.rsplit("@", 1)[1].lower()
        if domain not in {"example.com", "example.org", "example.invalid"}:
            issues.append("non-example email address")
            break
    return issues


def git(*args):
    return subprocess.check_output(["git", *args])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tracked", action="store_true", help="Check all indexed files, not only staged changes")
    args = parser.parse_args()
    try:
        listing = git("ls-files", "-z") if args.tracked else git(
            "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"
        )
        paths = [item.decode("utf-8") for item in listing.split(b"\0") if item]
        failures = []
        for path in paths:
            if not allowed_path(path):
                failures.append((path, "path is not on the public allowlist"))
                continue
            mode = git("ls-files", "--stage", "--", path).split(b" ", 1)[0]
            if mode not in (b"100644", b"100755"):
                failures.append((path, "symlinks and submodules are not publishable"))
                continue
            raw = git("show", f":{path}")
            if len(raw) > 1_000_000 or b"\0" in raw:
                failures.append((path, "unexpected binary/large file"))
                continue
            try:
                content = raw.decode("utf-8")
            except UnicodeDecodeError:
                failures.append((path, "not UTF-8 text"))
                continue
            failures.extend((path, reason) for reason in content_issues(content))
        for path, reason in failures:
            print(f"BLOCK: {path}: {reason}")
        print(f"Checked {len(paths)} indexed file(s); {len(failures)} issue(s). Review the staged diff manually too.")
        return 1 if failures else 0
    except (OSError, subprocess.CalledProcessError, UnicodeDecodeError) as error:
        print(f"Cannot inspect Git index: {type(error).__name__}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
