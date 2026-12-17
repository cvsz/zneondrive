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

    def test_workflows_do_not_expose_reviewer_pat_to_steps(self) -> None:
        for path in sorted((*WORKFLOWS.glob("*.yml"), *WORKFLOWS.glob("*.yaml"))):
            source = path.read_text(encoding="utf-8")
            self.assertNotIn(
                "secrets.POLIEDBC_PAT",
                source,
                f"{path.relative_to(ROOT)} exposes the reviewer PAT to workflow steps.",
            )

    def test_workflows_do_not_request_issue_and_pr_write_together(self) -> None:
        for path in sorted((*WORKFLOWS.glob("*.yml"), *WORKFLOWS.glob("*.yaml"))):
            source = path.read_text(encoding="utf-8")
            self.assertFalse(
                "pull-requests: write" in source and "issues: write" in source,
                f"{path.relative_to(ROOT)} combines broad PR and issue write permissions; "
                "use a separately trusted workflow with narrowly scoped permissions.",
            )


if __name__ == "__main__":
    unittest.main()
