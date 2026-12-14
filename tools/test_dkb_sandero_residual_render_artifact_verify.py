import unittest

from dkb_sandero_residual_render_artifact_verify import valid_png_signature


class PngSignatureTests(unittest.TestCase):
    def test_accepts_png_signature(self):
        self.assertTrue(valid_png_signature(b"\\x89PNG\\r\\n\\x1a\\n" + b"payload"))

    def test_rejects_text_and_truncated_headers(self):
        self.assertFalse(valid_png_signature(b"\\\\x89PNG\\r\\n\\x1a\\n"))
        self.assertFalse(valid_png_signature(b"\\x89PNG"))


if __name__ == "__main__":
    unittest.main()
