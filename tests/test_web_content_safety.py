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

    @unittest.skipUnless(shutil.which("node"), "Node.js is required for runtime DOM tests")
    def test_load_crew_renders_safely_in_dom_harness(self):
        source = (ROOT / "web" / "app.js").read_text(encoding="utf-8")
        script = r"""
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const source = fs.readFileSync(0, "utf8");

function makeNode(tagName) {
  const children = [];
  const styleProps = {};
  const node = {
    tagName: tagName.toUpperCase(),
    className: "",
    textContent: "",
    src: "",
    alt: "",
    loading: "",
    children,
    classList: { add() {} },
    style: { setProperty(k, v) { styleProps[k] = v; }, getPropertyValue(k) { return styleProps[k]; } },
    addEventListener() {},
    appendChild(child) {
      if (child && child.tagName === "#FRAGMENT") {
        children.push(...child.children);
      } else {
        children.push(child);
      }
      return child;
    },
    replaceChildren(...nodes) {
      children.length = 0;
      for (const n of nodes) this.appendChild(n);
    },
  };
  Object.defineProperty(node, "innerHTML", {
    set() { throw new Error("innerHTML must never be assigned"); },
    get() { return ""; },
  });
  return node;
}

const grid = makeNode("div");
const context = {
  URL,
  window: { location: { origin: "https://example.test" } },
  document: {
    querySelector(selector) {
      return selector === "#crew-grid" ? grid : makeNode("div");
    },
    createElement(tag) { return makeNode(tag); },
    createTextNode(text) { return { nodeType: 3, textContent: String(text) }; },
    createDocumentFragment() { return makeNode("#fragment"); },
  },
  fetch: async (url) => {
    if (url === "/characters.json") {
      return {
        ok: true,
        status: 200,
        async json() {
          return {
            characters: [
              null,
              "malformed-entry",
              {
                name_en: "<script>alert(1)</script>",
                name_th: "<img src=x onerror=alert(1)>",
                kind_th: "<b>Hacker</b>",
                faction: "Syndicate<svg onload=alert(1)>",
                bio_en: "Bio with <iframe src=evil>",
                accent: "red; background: url(https://evil.test)",
                portrait: "/assets/characters/%2e%2e/secret.png?x=1#y",
                stats: { spd: 9 },
              },
              {
                name_en: "Valid",
                portrait: "/assets/characters/valid_01.png",
                accent: "#ff00aa",
                stats: null,
              },
            ],
          };
        },
      };
    }
    return { ok: false, status: 503 };
  },
  console,
};

(async () => {
  vm.runInNewContext(source + "\nglobalThis.__loadCrew = loadCrew;", context);
  await context.__loadCrew();
  assert.equal(grid.children.length, 2, "Malformed non-object entries should be skipped");

  const hostileCard = grid.children[0];
  assert.equal(hostileCard.style.getPropertyValue("--accent"), "#22d3ee", "Invalid accent must fall back");
  const hostileImg = hostileCard.children[0];
  assert.equal(hostileImg.src, "", "Hostile portrait path must not be assigned");

  const validCard = grid.children[1];
  assert.equal(validCard.style.getPropertyValue("--accent"), "#ff00aa");
  assert.equal(validCard.children[0].src, "/assets/characters/valid_01.png");

  // Verify fallback when fetch fails does not throw
  context.fetch = async () => ({ ok: false, status: 500 });
  await context.__loadCrew();
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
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
