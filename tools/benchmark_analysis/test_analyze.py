import tempfile
import unittest
from pathlib import Path
from analyze import analyze, load_manifest


class AnalysisTests(unittest.TestCase):
    def test_manifest_and_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "video.csv"
            path.write_text("prompt,concept,motion_level\nA,activity,low\nB,nature,high\n")
            digest, manifest = load_manifest(path, "video")
        result = analyze(manifest, digest, {"manifest_sha256": digest, "configuration": "x",
                         "results": [{"prompt_id": "0", "supplementary_scores": {"quality": 0.8}}]}, "quality")
        self.assertEqual(result["coverage"], .5)
        self.assertEqual(result["missing_ids"], ["1"])

    def test_duplicate(self):
        row = {"prompt_id": "0", "supplementary_scores": {"x": 1}}
        with self.assertRaises(ValueError):
            analyze({"0": ("a", "low")}, "digest",
                    {"manifest_sha256": "digest", "configuration": "x", "results": [row, row]}, "x")

    def test_wrong_revision(self):
        with self.assertRaises(ValueError):
            analyze({"0": ("a", "low")}, "digest",
                    {"manifest_sha256": "wrong", "configuration": "x", "results": []}, "x")


if __name__ == "__main__":
    unittest.main()
