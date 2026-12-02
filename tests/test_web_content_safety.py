from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class WebCharacterContentSafetyTests(unittest.TestCase):
    def test_character_catalog_is_not_interpolated_as_html(self):
        source = (ROOT / "web" / "app.js").read_text(encoding="utf-8")
        self.assertNotIn(".innerHTML", source)
        self.assertIn("textContent", source)
        self.assertIn("createTextNode", source)

    def test_character_portraits_are_same_origin_and_path_scoped(self):
        source = (ROOT / "web" / "app.js").read_text(encoding="utf-8")
        self.assertIn("new URL(value, window.location.origin)", source)
        self.assertIn("url.origin !== window.location.origin", source)
        self.assertIn('url.pathname.startsWith("/assets/characters/")', source)


if __name__ == "__main__":
    unittest.main()
