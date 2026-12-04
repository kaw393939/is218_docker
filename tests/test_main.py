"""Behavior tests for the application that students containerize."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image
import main


class QRGeneratorTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)

    def test_nested_output_is_a_readable_png_with_expected_colors(self):
        output = self.root / "nested" / "njit.png"
        main.generate_qr_code("https://www.njit.edu", output, "blue", "white")
        self.assertEqual(output.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
        with Image.open(output) as image:
            self.assertEqual(image.format, "PNG")
            self.assertEqual(image.width, image.height)
            self.assertGreater(image.width, 100)
            colors = set(image.convert("RGB").get_flattened_data())
            self.assertEqual(colors, {(0, 0, 255), (255, 255, 255)})

    def test_invalid_urls_are_rejected_without_creating_a_file(self):
        for url in ("example.com", "ftp://example.com", "https://", "https://user:pass@example.com", "https://example.com:99999", "https://example.com/a b"):
            with self.subTest(url=url):
                output = self.root / "bad.png"
                with self.assertRaises(ValueError):
                    main.generate_qr_code(url, output)
                self.assertFalse(output.exists())

    def test_environment_output_directory_and_unique_names(self):
        with patch.dict(os.environ, {"QR_CODE_DIR": str(self.root), "FILL_COLOR": "black", "BACK_COLOR": "white"}):
            self.assertEqual(main.main([]), 0)
            self.assertEqual(main.main([]), 0)
        self.assertEqual(len(list(self.root.glob("QRCode_*.png"))), 2)

    def test_explicit_output_takes_precedence_and_can_be_replaced(self):
        output = self.root / "explicit.png"
        with patch.dict(os.environ, {"QR_CODE_DIR": str(self.root / "unused"), "FILL_COLOR": "black", "BACK_COLOR": "white"}):
            self.assertEqual(main.main(["--output", str(output)]), 0)
            first = output.read_bytes()
            self.assertEqual(main.main(["--url", "https://example.com/other", "--output", str(output)]), 0)
        self.assertNotEqual(first, output.read_bytes())
        self.assertFalse((self.root / "unused").exists())

    def test_bad_color_and_unwritable_path_report_failure(self):
        with patch.dict(os.environ, {"FILL_COLOR": "not-a-color", "BACK_COLOR": "white"}):
            self.assertEqual(main.main(["--output", str(self.root / "bad.png")]), 1)
        blocking_file = self.root / "file"
        blocking_file.write_text("not a directory")
        with patch.dict(os.environ, {"FILL_COLOR": "black", "BACK_COLOR": "white"}):
            self.assertEqual(main.main(["--output", str(blocking_file / "qr.png")]), 1)

    def test_identical_colors_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "must be different"):
            main.generate_qr_code("https://example.com", self.root / "bad.png", "white", "#ffffff")

    def test_invalid_cli_url_has_nonzero_exit_status(self):
        result = subprocess.run([sys.executable, str(Path(main.__file__)), "--url", "not-a-url", "--output", str(self.root / "bad.png")], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("--url", result.stderr)
        self.assertFalse((self.root / "bad.png").exists())


if __name__ == "__main__":
    unittest.main()
