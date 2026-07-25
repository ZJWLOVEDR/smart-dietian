import ast
import unittest
from pathlib import Path

from app.api.v1.oss import ALLOWED_IMAGE_TYPES


class ConfigurationTests(unittest.TestCase):
    def test_python_sources_parse(self) -> None:
        root = Path(__file__).parents[1] / "app"
        for source in root.rglob("*.py"):
            with self.subTest(source=source):
                ast.parse(source.read_text(encoding="utf-8"), filename=str(source))

    def test_upload_types_are_images_only(self) -> None:
        self.assertEqual(ALLOWED_IMAGE_TYPES[".jpg"], "image/jpeg")
        self.assertNotIn(".svg", ALLOWED_IMAGE_TYPES)
        self.assertNotIn(".exe", ALLOWED_IMAGE_TYPES)


if __name__ == "__main__":
    unittest.main()
