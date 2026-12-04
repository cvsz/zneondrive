from pathlib import Path
import shutil
import subprocess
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
        self.assertIn('value.startsWith("/assets/characters/")', source)
        self.assertIn("url.origin !== window.location.origin", source)
        self.assertIn("decodeURIComponent(url.pathname)", source)
        self.assertIn("%(?:2f|5c|2e)", source)

    @unittest.skipUnless(shutil.which("node"), "Node.js is required for runtime URL validation tests")
    def test_portrait_path_validator_rejects_hostile_paths_at_runtime(self):
        source = (ROOT / "web" / "app.js").read_text(encoding="utf-8")
        script = r"""
const fs = require("node:fs");
const vm = require("node:vm");
const source = fs.readFileSync(0, "utf8");
const element = () => ({
  className: "",
  textContent: "",
  classList: { add() {} },
  addEventListener() {},
});
const context = {
  URL,
  window: { location: { origin: "https://example.test" } },
  document: { querySelector(selector) {
    return selector === "#crew-grid" ? null : element();
  }},
  fetch: async () => ({ ok: false, status: 503 }),
  console,
};
vm.runInNewContext(source + "\nglobalThis.__testSafePortraitPath = safePortraitPath;", context);
const safe = context.__testSafePortraitPath;
const accepted = [
  "/assets/characters/driver_01.webp",
  "/assets/characters/driver-02.PNG",
];
const rejected = [
  "https://evil.test/assets/characters/x.png",
  "//evil.test/assets/characters/x.png",
  "/assets/characters/../secret.png",
  "/assets/characters/%2e%2e/secret.png",
  "/assets/characters%2fsecret.png",
  "/assets/characters/x.png?next=https://evil.test",
  "/assets/characters/x.png#fragment",
  "/assets/characters/..%5csecret.png",
  "/assets/characters/x.svg",
  "/assets/characters/" + "a".repeat(600) + ".png",
];
for (const value of accepted) {
  if (safe(value) !== value) throw new Error("Expected allowed portrait path: " + value);
}
for (const value of rejected) {
  if (safe(value) !== null) throw new Error("Expected rejected portrait path: " + value);
}
"""
        result = subprocess.run(
            ["node", "-e", script],
            input=source,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
