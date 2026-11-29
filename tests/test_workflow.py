import contextlib
import importlib.util
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch


def load_script(name):
    spec = importlib.util.spec_from_file_location(
        name, Path(__file__).resolve().parents[1] / "scripts" / f"{name}.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


workflow = load_script("workflow")
public = load_script("check_public")


class OfferTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def markdown(self, text):
        path = self.root / "offers.md"
        path.write_text(text, encoding="utf-8")
        return path

    def test_selected_entry_does_not_leak_adjacent_offers(self):
        path = self.markdown(
            "# Offers\nIntro [A002]\n## [A001] First\nCompany: Example One\n"
            "See [A002] in notes\n### Requirements\nPython\n"
            "## [A002] Second\nCompany: Example Two\n"
        )
        result = workflow.extract_offer(path, "A001")
        self.assertIn("See [A002] in notes", result)
        self.assertIn("Python", result)
        self.assertNotIn("Example Two", result)
        self.assertNotIn("Intro", result)

    def test_first_middle_and_last_entries(self):
        path = self.markdown("## [A001] One\nfirst\n## [A002] Two\nmiddle\n## [A003] Three\nlast\n")
        self.assertEqual(workflow.extract_offer(path, "A002"), "## [A002] Two\nmiddle\n")
        self.assertEqual(workflow.extract_offer(path, "A003"), "## [A003] Three\nlast\n")

    def test_fenced_examples_are_not_boundaries(self):
        path = self.markdown("## [A001] One\n```md\n## [A002] Fake\n```\nStill first\n## [A002] Two\nreal\n")
        self.assertIn("Still first", workflow.extract_offer(path, "A001"))
        self.assertEqual(workflow.extract_offer(path, "A002"), "## [A002] Two\nreal\n")

    def test_duplicate_headings_fail_even_if_selecting_another_entry(self):
        path = self.markdown("## [A001] One\n## [A002] Two\n## [A002] Again\n")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            workflow.extract_offer(path, "A001")

    def test_incidental_id_cannot_satisfy_missing_offer(self):
        path = self.markdown("## [A001] One\nSee [A002] in notes\n")
        with self.assertRaisesRegex(ValueError, "No heading"):
            workflow.extract_offer(path, "A002")

    def test_invalid_ids_cannot_escape_application_directory(self):
        for value in ("../A001", "A001/../../", "A1", "B001", "A001\n"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                workflow.require_id(value)

    def test_word_headings_and_table_content_with_split_runs(self):
        path = self.root / "offers.docx"
        ns = workflow.W[1:-1]
        xml = f'''<w:document xmlns:w="{ns}"><w:body>
          <w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr>
            <w:r><w:t>[A0</w:t></w:r><w:r><w:t>01] First</w:t></w:r></w:p>
          <w:p><w:r><w:t>[A002] incidental body paragraph</w:t></w:r></w:p>
          <w:tbl><w:tr><w:tc><w:p><w:r><w:t>Required: Python</w:t></w:r></w:p></w:tc></w:tr></w:tbl>
          <w:p><w:pPr><w:pStyle w:val="CustomHeading"/></w:pPr>
            <w:r><w:t>[A002] Second</w:t></w:r></w:p>
          <w:p><w:r><w:t>Other employer</w:t></w:r></w:p>
        </w:body></w:document>'''
        styles = f'''<w:styles xmlns:w="{ns}"><w:style w:styleId="CustomHeading">
          <w:pPr><w:outlineLvl w:val="0"/></w:pPr></w:style></w:styles>'''
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("word/document.xml", xml)
            archive.writestr("word/styles.xml", styles)
        result = workflow.extract_offer(path, "A001")
        self.assertIn("[A001] First", result)
        self.assertIn("incidental body", result)
        self.assertIn("Required: Python", result)
        self.assertNotIn("Other employer", result)

    def test_docx_takes_precedence(self):
        (self.root / "jobs").mkdir()
        (self.root / "jobs/offers.md").touch()
        (self.root / "jobs/offers.docx").touch()
        self.assertEqual(workflow.offers_path(self.root).suffix, ".docx")


class ApplicationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil_source = Path(__file__).resolve().parents[1] / "templates"
        shutil.copytree(shutil_source, self.root / "templates")
        with contextlib.redirect_stdout(io.StringIO()):
            workflow.init(self.root)

    def complete_inputs(self):
        (self.root / "profile/master_profile.md").write_text("Verified candidate facts", encoding="utf-8")
        (self.root / "jobs/offers.md").write_text("## [A001] Internship\nCompany: Example\nRequired: Python\n", encoding="utf-8")

    def test_init_preserves_personal_files(self):
        profile = self.root / "profile/master_profile.md"
        profile.write_text("Keep my verified facts", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            workflow.init(self.root)
        self.assertEqual(profile.read_text(), "Keep my verified facts")

    def test_select_refuses_unfilled_profile(self):
        with self.assertRaisesRegex(ValueError, "profile"):
            workflow.select(self.root, "A001")
        self.assertFalse((self.root / "applications/A001").exists())

    def test_select_refuses_unfilled_offer(self):
        self.complete_inputs()
        (self.root / "jobs/offers.md").write_text("## [A001] TODO role", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "offer"):
            workflow.select(self.root, "A001")

    def test_select_creates_only_one_application_and_preserves_revisions(self):
        self.complete_inputs()
        with contextlib.redirect_stdout(io.StringIO()):
            workflow.select(self.root, "A001")
        app = self.root / "applications/A001"
        self.assertEqual({p.name for p in app.iterdir()}, {"job.md", "resume.tex", "cover_letter.tex"})
        (app / "proposal.md").write_text("Existing work", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "already exists"):
            workflow.select(self.root, "A001")
        self.assertEqual((app / "proposal.md").read_text(), "Existing work")

    def test_build_refuses_unfilled_sources_and_path_stems(self):
        self.complete_inputs()
        with contextlib.redirect_stdout(io.StringIO()):
            workflow.select(self.root, "A001")
        with self.assertRaisesRegex(ValueError, "ASCII"):
            workflow.build(self.root, "A001", "../escape")
        with patch.object(workflow.shutil, "which", return_value="pdflatex"):
            with self.assertRaisesRegex(ValueError, "placeholders"):
                workflow.build(self.root, "A001", "First_Last_Intern")

    def test_build_preflight_prevents_overwriting_existing_pdf(self):
        self.complete_inputs()
        with contextlib.redirect_stdout(io.StringIO()):
            workflow.select(self.root, "A001")
        app = self.root / "applications/A001"
        for name in ("resume.tex", "cover_letter.tex"):
            (app / name).write_text("Completed source", encoding="utf-8")
        old = app / "First_Last_Intern_Cover_Letter.pdf"
        old.write_bytes(b"prior artifact")
        with patch.object(workflow.shutil, "which", return_value="pdflatex"):
            with self.assertRaisesRegex(ValueError, "exists"):
                workflow.build(self.root, "A001", "First_Last_Intern")
        self.assertEqual(old.read_bytes(), b"prior artifact")
        self.assertFalse((app / "build").exists())

    def test_qa_rejects_mismatched_pair_before_running_tools(self):
        self.complete_inputs()
        with contextlib.redirect_stdout(io.StringIO()):
            workflow.select(self.root, "A001")
        app = self.root / "applications/A001"
        (app / "First_Last_One_CV.pdf").touch()
        (app / "First_Last_Two_Cover_Letter.pdf").touch()
        with patch.object(workflow.shutil, "which", return_value="tool"):
            with self.assertRaisesRegex(ValueError, "stems"):
                workflow.qa(self.root, "A001")

    def test_build_can_retry_after_the_letter_fails(self):
        self.complete_inputs()
        with contextlib.redirect_stdout(io.StringIO()):
            workflow.select(self.root, "A001")
        app = self.root / "applications/A001"
        (app / "resume.tex").write_text("Valid", encoding="utf-8")
        letter = app / "cover_letter.tex"
        letter.write_text("Invalid", encoding="utf-8")

        def compile_pdf(args, cwd):
            source = cwd / args[-1]
            if source.read_text(encoding="utf-8") == "Invalid":
                raise ValueError("Compiler failed")
            build_dir = Path(args[-2].split("=", 1)[1])
            (build_dir / source.with_suffix(".pdf").name).write_bytes(b"compiled")

        with patch.object(workflow.shutil, "which", return_value="pdflatex"):
            with patch.object(workflow, "run", side_effect=compile_pdf):
                with self.assertRaisesRegex(ValueError, "cover_letter.tex"):
                    workflow.build(self.root, "A001", "First_Last_Intern")
                self.assertEqual(list(app.glob("*.pdf")), [])
                letter.write_text("Valid", encoding="utf-8")
                with contextlib.redirect_stdout(io.StringIO()):
                    workflow.build(self.root, "A001", "First_Last_Intern")
        self.assertEqual(
            {path.name for path in app.glob("*.pdf")},
            {"First_Last_Intern_CV.pdf", "First_Last_Intern_Cover_Letter.pdf"},
        )


class PrivacyTests(unittest.TestCase):
    def test_private_and_binary_paths_are_blocked(self):
        for path in ("profile/master_profile.md", "applications/A001/resume.tex",
                     "jobs/offers.docx", ".env", "templates/resume.pdf",
                     "resumes/original.tex", "scripts/__pycache__/file.pyc",
                     ".github/private.md", ".github/workflows/other.yml"):
            with self.subTest(path=path):
                self.assertFalse(public.allowed_path(path))

    def test_public_paths_are_allowed(self):
        for path in ("README.md", "templates/resume.tex", "scripts/workflow.py",
                     ".github/workflows/checks.yml"):
            self.assertTrue(public.allowed_path(path))

    def test_email_guard_allows_only_example_domains(self):
        self.assertFalse(public.content_issues("candidate@example.invalid"))
        address = "candidate" + "@" + "personal.test"
        self.assertIn("non-example email address", public.content_issues(address))

    def test_secret_patterns_and_absolute_paths_are_detected(self):
        token = "gh" + "p_" + "x" * 36
        self.assertIn("possible secret", public.content_issues(token))
        path = "C:" + "\\" + "Users" + "\\" + "Example"
        self.assertIn("personal absolute path", public.content_issues(path))


@unittest.skipUnless(shutil.which("git"), "Git is required for index integration tests")
class GitIndexTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.toolkit = Path(__file__).resolve().parents[1]
        self.git("init", "--quiet")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)

    def check(self):
        return subprocess.run(
            [sys.executable, str(self.toolkit / "scripts/check_public.py"), "--tracked"],
            cwd=self.root, capture_output=True, text=True,
        )

    def test_guard_reads_index_even_after_worktree_secret_removed(self):
        path = self.root / "README.md"
        path.write_text("person" + "@" + "private.test", encoding="utf-8")
        self.git("add", "README.md")
        path.write_text("Clean working tree text", encoding="utf-8")
        result = self.check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("non-example email", result.stdout)
        self.assertNotIn("private.test", result.stdout)

    def test_guard_blocks_forced_private_file(self):
        (self.root / "profile").mkdir()
        (self.root / "profile/master_profile.md").write_text("Private facts", encoding="utf-8")
        self.git("add", "-f", "profile/master_profile.md")
        result = self.check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("not on the public allowlist", result.stdout)

    def test_ignore_policy_covers_private_data_but_allows_toolkit(self):
        shutil.copyfile(self.toolkit / ".gitignore", self.root / ".gitignore")
        for path in ("profile/master_profile.md", "jobs/offers.docx",
                     "applications/A001/resume.tex", ".env", "tmp/render.png"):
            result = self.git("check-ignore", path)
            self.assertIn(path.encode(), result.stdout)
        result = subprocess.run(
            ["git", "check-ignore", "templates/resume.tex"], cwd=self.root, capture_output=True,
        )
        self.assertEqual(result.returncode, 1)


if __name__ == "__main__":
    unittest.main()
