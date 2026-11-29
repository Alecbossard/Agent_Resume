#!/usr/bin/env python3
"""Build the fictional example in a fresh, Git-ignored directory."""

import shutil
import sys
import tempfile
from pathlib import Path

import workflow


def main():
    example = workflow.ROOT / "docs" / "example"
    scratch = workflow.ROOT / "tmp"
    scratch.mkdir(exist_ok=True)
    root = Path(tempfile.mkdtemp(prefix="resume-demo-", dir=scratch))
    print(f"Example workspace: {root}")
    shutil.copytree(workflow.ROOT / "templates", root / "templates")
    workflow.init(root)
    shutil.copyfile(example / "profile.md", root / "profile" / "master_profile.md")
    shutil.copyfile(example / "offer.md", root / "jobs" / "offers.md")
    workflow.select(root, "A001")

    application = root / "applications" / "A001"
    capture_dir = application / "offer-sources"
    capture_dir.mkdir()
    shutil.copyfile(example / "offer.md", capture_dir / "2026-11-29-fictional.md")
    for name in ("proposal.md", "resume.tex", "cover_letter.tex", "qa.md"):
        shutil.copyfile(example / name, application / name)

    try:
        workflow.build(root, "A001", "Maya_Rivera_Robotics_Intern")
        return workflow.qa(root, "A001")
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
