"""Every script in src/ parses (Phase 17 C: a stray double comma in app.js broke the whole page and only the browser suites noticed)."""
import glob, os, shutil, subprocess, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@unittest.skipUnless(shutil.which("node"), "node not installed")
class JsSyntax(unittest.TestCase):
    def test_every_source_script_parses(self):
        files = sorted(glob.glob(os.path.join(ROOT, "src", "*.js")))
        self.assertTrue(files)
        for f in files:
            r = subprocess.run(["node", "--check", f], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, f"{os.path.basename(f)}: {r.stderr[:300]}")


if __name__ == "__main__":
    unittest.main()
