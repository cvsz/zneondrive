import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"


class WorkflowTokenIsolationTests(unittest.TestCase):
    def test_legacy_privileged_review_workflow_is_absent(self) -> None:
        self.assertFalse(
            (WORKFLOWS / "automated-audit-review-approve.yml").exists(),
            "Privileged review workflow must not execute PR-controlled code with a write token.",
        )

    def test_workflows_do_not_reference_reviewer_pat(self) -> None:
        for path in sorted((*WORKFLOWS.glob("*.yml"), *WORKFLOWS.glob("*.yaml"))):
            source = path.read_text(encoding="utf-8")
            self.assertNotIn(
                "secrets.POLIEDBC_PAT",
                source,
                f"{path.relative_to(ROOT)} must not depend on the reviewer PAT.",
            )

    def test_workflows_do_not_combine_issue_and_pull_request_write_scopes(self) -> None:
        for path in sorted((*WORKFLOWS.glob("*.yml"), *WORKFLOWS.glob("*.yaml"))):
            source = path.read_text(encoding="utf-8")
            self.assertFalse(
                "pull-requests: write" in source and "issues: write" in source,
                f"{path.relative_to(ROOT)} requests unnecessarily broad combined write permissions.",
            )

    def test_repository_hygiene_audit_is_read_only(self) -> None:
        source = (WORKFLOWS / "auto-fix-open-prs.yml").read_text(encoding="utf-8")
        self.assertIn("contents: read", source)
        self.assertNotIn("pull-requests: write", source)
        self.assertNotIn("issues: write", source)
        self.assertNotIn("refs/pull/", source)
        self.assertNotIn("persist-credentials: true", source)


if __name__ == "__main__":
    unittest.main()
