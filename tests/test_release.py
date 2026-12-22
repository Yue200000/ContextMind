"""Portable structural and installer checks; no LLM/API or third-party dependency."""
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "contextmind"

class ReleaseTests(unittest.TestCase):
    def test_structure(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: contextmind\ndescription:"))
        self.assertLess(len(text.split("---", 2)[1]), 1100)
        refs = re.findall(r"\]\((references/[^)#]+)", text)
        self.assertEqual(len(set(refs)), 4)
        for ref in refs:
            self.assertTrue((SKILL / ref).is_file(), ref)
        ui = (SKILL / "agents/openai.yaml").read_text(encoding="utf-8")
        self.assertIn("allow_implicit_invocation: true", ui)
        self.assertIn("$contextmind", ui)
        self.assertTrue((SKILL / "assets/icon.svg").is_file())

    def test_archive(self):
        with zipfile.ZipFile(ROOT / "ContextMind-v0.4.0.zip") as archive:
            self.assertIsNone(archive.testzip())
            expected = {p.relative_to(ROOT).as_posix() for p in SKILL.rglob("*") if p.is_file()}
            self.assertEqual(set(archive.namelist()), expected)
            for name in expected:
                self.assertEqual(archive.read(name), (ROOT / name).read_bytes())

    def test_install_lifecycle(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "skills"
            def run(*args, expected=0):
                result = subprocess.run([sys.executable, str(ROOT/"setup.py"), "--target", str(target), *args],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
                return result.stdout
            run("--dry-run")
            self.assertFalse(target.exists())
            run()
            installed = target/"contextmind"/"SKILL.md"
            original = installed.read_bytes()
            self.assertEqual(original, (SKILL/"SKILL.md").read_bytes())
            self.assertIn("Already installed", run())
            installed.write_bytes(original + b"\nprevious version\n")
            self.assertIn("Previous version saved", run())
            self.assertEqual(installed.read_bytes(), original)
            backups = list((root/"contextmind-backups").glob("*/SKILL.md"))
            self.assertEqual(len(backups), 1)
            self.assertTrue(backups[0].read_bytes().endswith(b"previous version\n"))
            installed.write_text("---\nname: unrelated\n---\n", encoding="utf-8")
            result = subprocess.run([sys.executable, str(ROOT/"setup.py"), "--target", str(target)],
                                    capture_output=True,text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("name: unrelated", installed.read_text())

if __name__ == "__main__":
    unittest.main()
