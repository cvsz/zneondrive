from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
WINDOWS_TOOLS = ROOT / "tools" / "windows"


class WindowsToolingSafetyTests(unittest.TestCase):
    def test_legacy_root_level_windows_scripts_are_absent(self):
        for path in ROOT.glob("C:*"):
            self.assertFalse(path.is_file(), f"Legacy absolute-path file remains: {path.name}")

    def test_transfer_scripts_require_sha256_and_do_not_overwrite(self):
        for name in ("download-ue.ps1", "transfer-ue.ps1", "extract-ue.ps1"):
            content = (WINDOWS_TOOLS / name).read_text(encoding="utf-8")
            self.assertIn("ValidatePattern", content, name)
            self.assertIn("Get-FileHash", content, name)
            self.assertIn("Destination already exists", content, name)

    def test_download_defaults_to_https(self):
        content = (WINDOWS_TOOLS / "download-ue.ps1").read_text(encoding="utf-8")
        self.assertIn('$Uri.Scheme -ne "https"', content)
        self.assertNotIn("192.168.", content)

    def test_extract_does_not_delete_existing_installation(self):
        content = (WINDOWS_TOOLS / "extract-ue.ps1").read_text(encoding="utf-8")
        self.assertIn("Extraction will not delete or overwrite", content)
        self.assertNotIn("Remove-Item $destPath", content)

    def test_build_script_checks_each_go_exit_code(self):
        content = (WINDOWS_TOOLS / "build-game-api.ps1").read_text(encoding="utf-8")
        self.assertGreaterEqual(content.count("$LASTEXITCODE -ne 0"), 3)


if __name__ == "__main__":
    unittest.main()
