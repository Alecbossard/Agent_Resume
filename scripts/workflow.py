#!/usr/bin/env python3
"""Local file helpers; no model calls, accounts, network access or dependencies."""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JOB_ID = re.compile(r"A\d{3}\Z")
WORD_ID = re.compile(r"^\[(A\d{3})\](?:\s+.*)?$")
MD_ID = re.compile(r"^#{1,6}[ \t]+\[(A\d{3})\](?:[ \t]+.*)?[ \t]*$")
PLACEHOLDER = re.compile(r"\b(?:TODO|TBD)\b|\{\{[^}]+\}\}", re.I)
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def require_id(value):
    if not JOB_ID.fullmatch(value):
        raise ValueError("Use an ID such as A001 (A followed by three digits).")
    return value


def read_text(path):
    return path.read_text(encoding="utf-8-sig")


def run(args, cwd):
    result = subprocess.run(
        [str(arg) for arg in args], cwd=cwd, capture_output=True,
        text=True, encoding="utf-8", errors="replace", timeout=120,
    )
    if result.returncode:
        # Do not echo CV contents or candidate data into command output.
        raise ValueError(f"{args[0]} failed. Inspect the local build logs in {cwd}.")
    return result.stdout


def word_rows(path):
    """Read document-order paragraphs, including tables, without executing Word."""
    with zipfile.ZipFile(path) as archive:
        if any(info.file_size > 20_000_000 for info in archive.infolist()):
            raise ValueError("Word file is too large for this small local helper.")
        document = ET.fromstring(archive.read("word/document.xml"))
        heading_styles = set()
        if "word/styles.xml" in archive.namelist():
            styles = ET.fromstring(archive.read("word/styles.xml"))
            for style in styles.findall(f"{W}style"):
                if style.find(f"{W}pPr/{W}outlineLvl") is not None:
                    heading_styles.add(style.get(f"{W}styleId"))
        rows = []
        for paragraph in document.iter(f"{W}p"):
            parts = []
            for element in paragraph.iter():
                if element.tag == f"{W}t":
                    parts.append(element.text or "")
                elif element.tag in (f"{W}tab", f"{W}br", f"{W}cr"):
                    parts.append(" ")
            text = "".join(parts).strip()
            style = paragraph.find(f"{W}pPr/{W}pStyle")
            style_id = style.get(f"{W}val", "") if style is not None else ""
            heading = (
                style_id in heading_styles
                or re.fullmatch(r"(?:Heading|Titre)[1-9]", style_id, re.I) is not None
                or paragraph.find(f"{W}pPr/{W}outlineLvl") is not None
            )
            match = WORD_ID.fullmatch(text) if heading else None
            rows.append((text, match.group(1) if match else None))
    return rows


def offer_rows(path):
    if path.suffix.lower() == ".docx":
        return word_rows(path)
    rows = []
    fence = None
    for line in read_text(path).splitlines():
        # Markdown examples in fenced blocks are not real offer headings.
        marker = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if marker:
            token = marker.group(1)
            if fence is None:
                fence = (token[0], len(token))
            elif token[0] == fence[0] and len(token) >= fence[1]:
                fence = None
            rows.append((line, None))
            continue
        match = MD_ID.fullmatch(line) if fence is None else None
        rows.append((line, match.group(1) if match else None))
    return rows


def validate_rows(rows):
    ids = [identifier for _, identifier in rows if identifier]
    duplicates = sorted({identifier for identifier in ids if ids.count(identifier) > 1})
    if duplicates:
        raise ValueError("Duplicate offer headings: " + ", ".join(duplicates))
    if not ids:
        raise ValueError("No offer headings found. Use ## [A001] Title or Word Heading 1/2.")
    return ids


def extract_offer(path, identifier):
    require_id(identifier)
    rows = offer_rows(path)
    ids = validate_rows(rows)
    if identifier not in ids:
        raise ValueError(f"No heading [{identifier}] found in the local offer source.")
    start = next(i for i, (_, found) in enumerate(rows) if found == identifier)
    end = next((i for i in range(start + 1, len(rows)) if rows[i][1]), len(rows))
    return "\n".join(text for text, _ in rows[start:end]).strip() + "\n"


def offers_path(root):
    word = root / "jobs/offers.docx"
    if word.is_file():
        return word
    markdown = root / "jobs/offers.md"
    if markdown.is_file():
        return markdown
    raise ValueError("No local offers. Run init, then fill jobs/offers.md or add offers.docx.")


def init(root):
    for directory in ("profile", "jobs", "applications", "resumes", "tmp"):
        (root / directory).mkdir(parents=True, exist_ok=True)
    copies = [("master_profile.example.md", "profile/master_profile.md")]
    if not (root / "jobs/offers.docx").exists():
        copies.append(("offers.example.md", "jobs/offers.md"))
    for source, destination in copies:
        target = root / destination
        if target.exists():
            print(f"Preserved existing {destination}")
            continue
        with target.open("x", encoding="utf-8", newline="\n") as handle:
            handle.write(read_text(root / "templates" / source))
        print(f"Created local-only {destination}")
    print("Fill the profile and real offer; remove TODOs and form instructions before selecting.")


def doctor(root):
    issues = []
    for filename in ("profile/master_profile.md", "rules/resume_rules.md", "COVER_LETTER_GUIDE.md"):
        path = root / filename
        if not path.is_file():
            issues.append(f"Missing {filename}")
        elif PLACEHOLDER.search(read_text(path)) and filename.startswith("profile/"):
            issues.append(f"Unfilled placeholders in {filename}")
    try:
        path = offers_path(root)
        ids = validate_rows(offer_rows(path))
        print(f"Offer source: {path.relative_to(root)} ({len(ids)} heading(s)); no selection made")
        if PLACEHOLDER.search("\n".join(text for text, _ in offer_rows(path))):
            print("NOTE: offers contain placeholders; each selected offer must be complete.")
    except (ValueError, OSError, zipfile.BadZipFile, ET.ParseError, KeyError) as error:
        issues.append(str(error))
    for program in ("pdflatex", "pdfinfo", "pdftotext", "pdftoppm"):
        if shutil.which(program):
            print(f"OK: {program}")
        else:
            issues.append(f"Missing {program} on PATH (see docs/SETUP.md)")
    for issue in issues:
        print(f"ACTION: {issue}")
    print("Environment checks only. Candidate truth and document quality require human/agent review.")
    return 1 if issues else 0


def select(root, identifier):
    require_id(identifier)
    profile = root / "profile/master_profile.md"
    if not profile.is_file():
        raise ValueError("Missing factual profile. Run init and fill profile/master_profile.md.")
    if PLACEHOLDER.search(read_text(profile)):
        raise ValueError("Complete the factual profile and remove TODOs before tailoring.")
    source = offers_path(root)
    text = extract_offer(source, identifier)
    if PLACEHOLDER.search(text):
        raise ValueError("Selected offer still has placeholders. Paste the real posting first.")
    application = root / "applications" / identifier
    application.parent.mkdir(parents=True, exist_ok=True)
    if application.exists():
        raise ValueError("Application folder already exists; revise it explicitly without overwriting history.")
    application.mkdir()
    (application / "job.md").write_text(
        f"Source: `{source.relative_to(root).as_posix()}`\n\n{text}", encoding="utf-8"
    )
    for filename in ("resume.tex", "cover_letter.tex"):
        shutil.copyfile(root / "templates" / filename, application / filename)
    print(f"Prepared applications/{identifier}/. Draft proposal and documents with the agent; no AI call made.")


def application_path(root, identifier):
    require_id(identifier)
    application = root / "applications" / identifier
    if not application.is_dir():
        raise ValueError("Application folder missing. Select the offer first.")
    return application


def build(root, identifier, stem):
    application = application_path(root, identifier)
    if not re.fullmatch(r"[A-Za-z0-9]+(?:_[A-Za-z0-9]+)+", stem):
        raise ValueError("Use an ASCII stem such as First_Last_TargetRole, without spaces or paths.")
    if not shutil.which("pdflatex"):
        raise ValueError("pdflatex missing; see docs/SETUP.md.")
    # Preflight both sources and destinations before writing either PDF.
    outputs = []
    for source, suffix in (("resume.tex", "CV"), ("cover_letter.tex", "Cover_Letter")):
        path = application / source
        if not path.is_file():
            raise ValueError(f"Missing {source}; letter skips must be explicitly documented.")
        content = re.sub(r"(?m)(?<!\\)%.*$", "", read_text(path))
        if PLACEHOLDER.search(content):
            raise ValueError(f"Unfilled placeholders in {source}; ask the agent to finish the draft.")
        destination = application / f"{stem}_{suffix}.pdf"
        if destination.exists():
            raise ValueError(f"{destination.name} exists. Archive the prior output before rebuilding.")
        outputs.append((source, destination))
    build_root = application / "build"
    build_root.mkdir(exist_ok=True)
    build_dir = Path(tempfile.mkdtemp(prefix="attempt-", dir=build_root))
    for source, destination in outputs:
        try:
            for _ in range(2):
                run(["pdflatex", "-no-shell-escape", "-interaction=nonstopmode",
                     "-halt-on-error", f"-output-directory={build_dir}", source], application)
        except (ValueError, subprocess.TimeoutExpired) as error:
            raise ValueError(f"Could not compile {source}. Inspect the logs in {build_dir}.") from error

    published = []
    try:
        for source, destination in outputs:
            with (build_dir / Path(source).with_suffix(".pdf").name).open("rb") as compiled:
                with destination.open("xb") as output:
                    published.append(destination)
                    shutil.copyfileobj(compiled, output)
    except OSError:
        for destination in published:
            destination.unlink()
        raise

    for destination in published:
        print(f"Built applications/{identifier}/{destination.name}")
    print("Run qa next. Compilation success alone does not make an application ready.")


def qa(root, identifier):
    application = application_path(root, identifier)
    for program in ("pdfinfo", "pdftotext", "pdftoppm"):
        if not shutil.which(program):
            raise ValueError(f"Missing {program}; see docs/SETUP.md.")
    cvs = sorted(application.glob("*_CV.pdf"))
    letters = sorted(application.glob("*_Cover_Letter.pdf"))
    if len(cvs) != 1 or len(letters) != 1:
        raise ValueError("Expected one CV and one letter PDF. Move older PDFs into an archive/ subfolder.")
    if letters[0].name != cvs[0].name.replace("_CV.pdf", "_Cover_Letter.pdf"):
        raise ValueError("CV and letter filename stems do not match.")
    qa_dir = application / "qa"
    qa_dir.mkdir(exist_ok=True)
    lines = ["# Automated PDF checks", "", "Manual factual, content and visual review is still required.", ""]
    failed = False
    for pdf in (cvs[0], letters[0]):
        info = run(["pdfinfo", pdf], application)
        match = re.search(r"^Pages:\s+(\d+)", info, re.M)
        pages = int(match.group(1)) if match else 0
        extracted = qa_dir / f"{pdf.stem}.txt"
        run(["pdftotext", "-layout", pdf, extracted], application)
        text = read_text(extracted)
        page_ok = pages == 1
        text_ok = len(re.findall(r"\w+", text)) >= 20
        placeholders = PLACEHOLDER.search(text) is not None
        failed |= not page_ok or not text_ok or placeholders
        lines.extend([
            f"## {pdf.name}", "",
            f"- Page count: {pages} ({'PASS' if page_ok else 'REVIEW: default is one page'})",
            f"- Extracted text: {'PASS: basic presence only' if text_ok else 'FAIL: missing/too little text'}",
            f"- Placeholder scan: {'FAIL' if placeholders else 'PASS'}", "",
        ])
        if pages:
            run(["pdftoppm", "-scale-to", "1600", "-png", pdf, qa_dir / pdf.stem], application)
    lines.extend([
        "## Required manual review", "",
        "- Verify all facts and supported/partial/gap mapping against the profile and selected offer.",
        "- Inspect every PNG and the full extracted text for order, clipping and missing glyphs.",
        "- Check actual link destinations, typography, dates and professional filenames.",
        "- Count letter BODY words separately: 250-350, in three or four paragraphs.",
        "- Complete both guides' checklists in ../qa.md; record any approved page exception.",
        "- No employer ATS acceptance or factual accuracy is certified by this report.", "",
    ])
    (qa_dir / "automated.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Report, text and page images: applications/{identifier}/qa/")
    print("Automated checks: " + ("REVIEW REQUIRED" if failed else "PASS; manual review still required"))
    return 1 if failed else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init", help="Create ignored personal files without overwriting existing ones")
    commands.add_parser("doctor", help="Check local inputs and PDF tools; no job selection")
    selected = commands.add_parser("select", help="Extract exactly one heading-bounded local offer")
    selected.add_argument("job_id")
    compiled = commands.add_parser("build", help="Compile completed CV and letter sources")
    compiled.add_argument("job_id")
    compiled.add_argument("--stem", required=True, help="First_Last_TargetRole")
    checked = commands.add_parser("qa", help="Check PDF page/text basics and render all pages")
    checked.add_argument("job_id")
    args = parser.parse_args()
    try:
        if args.command == "init":
            init(ROOT)
        elif args.command == "doctor":
            return doctor(ROOT)
        elif args.command == "select":
            select(ROOT, args.job_id)
        elif args.command == "build":
            build(ROOT, args.job_id, args.stem)
        elif args.command == "qa":
            return qa(ROOT, args.job_id)
    except (ValueError, OSError, zipfile.BadZipFile, ET.ParseError, KeyError,
            subprocess.TimeoutExpired) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
