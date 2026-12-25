import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/event-folder-media-organizer/scripts"


class MediaManifestTests(unittest.TestCase):
    def run_script(self, name, *args, success=True):
        result = subprocess.run([sys.executable, "-B", SCRIPTS / (name + ".py"), *args],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)

    def test_preview_rerun_and_restore(self):
        for name, flag, suffix in [("move_blur_hits", "--hits", ".json"),
                                   ("dedupe_media", "--dhashes", ".json"),
                                   ("rename_by_time", "--times", ".csv")]:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp) / "20261201"
                folder.mkdir()
                records = []
                for filename in ("a.jpg", "b.jpg"):
                    (folder / filename).write_text(filename)
                    records.append(dict(folder=folder.name, name=filename, hash=1, size=5,
                                        w=1, h=1, isVideo=False, ts=1, tsSource="test"))
                data = Path(tmp) / "input.json"
                if flag == "--hits":
                    records = {"hits": [{"filename": folder.name + "/a.jpg"}]}
                data.write_text(json.dumps(records))
                manifest = Path(tmp) / ("restore" + suffix)
                common = ["--base", tmp, "--manifest", manifest]
                args = [flag, data, *common]
                self.run_script(name, *args, "--dry-run")
                self.assertFalse(manifest.exists())
                self.run_script(name, *args)
                original = manifest.read_bytes()
                self.assertLess(sum((folder / f).exists() for f in ("a.jpg", "b.jpg")), 2)
                self.run_script(name, *args, "--dry-run")
                self.assertEqual(manifest.read_bytes(), original)
                self.run_script("restore_from_manifest", *common)
                self.run_script(name, *args, success=False)
                self.assertEqual(manifest.read_bytes(), original)
                for filename in ("a.jpg", "b.jpg"):
                    self.assertEqual((folder / filename).read_text(), filename)

    def test_interrupted_move_can_restore(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "photo"
            src.write_text("photo")
            manifest = Path(tmp) / "restore.json"
            script = """from move_manifest import move_with_manifest
move_with_manifest('restore.json', [{'src':'photo','dst':'review/photo'},
                                    {'src':'missing','dst':'review/missing'}])"""
            result = subprocess.run([sys.executable, "-B", "-c", f"import sys;sys.path.insert(0,{str(SCRIPTS)!r})\n" + script],
                                    cwd=tmp, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(src.exists())
            subprocess.run([sys.executable, "-B", SCRIPTS / "restore_from_manifest.py",
                            "--manifest", manifest], cwd=tmp, check=True)
            self.assertEqual(src.read_text(), "photo")
