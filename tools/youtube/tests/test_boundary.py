"""Tests for tools/check_boundary.py (repository <-> Drive boundary)."""

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location(
    "check_boundary", ROOT / "tools" / "check_boundary.py"
)
boundary = importlib.util.module_from_spec(spec)
spec.loader.exec_module(boundary)


class BoundaryRulesTest(unittest.TestCase):
    def violations(self, tracked, code=(), images=(), sizes=None):
        return boundary.find_violations(
            tracked, set(code), set(images), sizes or {}
        )

    def test_site_needed_files_pass(self):
        tracked = [
            "index.html",
            "assets/js/main.js",
            "assets/data/videos/video-001.json",
            "assets/code/video/video-001/main.py",
            "assets/images/videos/video-001/thumbnail-final.jpg",
            "AGENTS.md",
            "docs/youtube-workflow/06-drive-and-git.md",
            "tools/youtube/README.md",
        ]
        self.assertEqual(
            self.violations(
                tracked,
                code={"assets/code/video/video-001/main.py"},
                images={"assets/images/videos/video-001/thumbnail-final.jpg"},
            ),
            [],
        )

    def test_audio_and_video_anywhere_fail(self):
        for rel in (
            "assets/code/video/video-003/voiceover.mp3",
            "assets/code/video/video-005/voice/L1.mp3",
            "recordings/clip.mp4",
            "assets/code/video/video-004/captions.srt",
        ):
            with self.subTest(rel=rel):
                self.assertTrue(self.violations([rel]))

    def test_unreferenced_pack_files_fail(self):
        tracked = ["assets/code/video/video-004/edit-notes.md"]
        self.assertTrue(self.violations(tracked))
        self.assertTrue(
            self.violations(
                tracked, code={"assets/code/video/video-004/lotus.py"}
            )
        )

    def test_referenced_code_passes_but_unreferenced_image_fails(self):
        self.assertEqual(
            self.violations(
                ["assets/code/video/video-004/lotus.py"],
                code={"assets/code/video/video-004/lotus.py"},
            ),
            [],
        )
        self.assertTrue(
            self.violations(
                ["assets/images/videos/video-005/thumbnail-candidate-a.jpg"],
                images={"assets/images/videos/video-005/thumbnail-final.jpg"},
            )
        )

    def test_stray_markdown_fails_governance_markdown_passes(self):
        self.assertTrue(self.violations(["assets/code/video/video-005/brief.md"]))
        self.assertTrue(self.violations(["notes.md"]))
        self.assertEqual(self.violations(["skill.md"]), [])
        self.assertEqual(self.violations(["START-HERE.md"]), [])
        self.assertEqual(self.violations(["steps.md"]), [])
        self.assertEqual(self.violations(["docs/youtube-workflow/README.md"]), [])

    def test_secrets_and_oversize_fail(self):
        self.assertTrue(self.violations(["token.json"]))
        self.assertTrue(
            self.violations(
                ["assets/images/og-banner.png"],
                sizes={"assets/images/og-banner.png": 6 * 1024 * 1024},
            )
        )


if __name__ == "__main__":
    unittest.main()
