from pathlib import Path
import re

ROOT = Path(__file__).parents[2]
WORKFLOW = ROOT.parent / ".github" / "workflows" / "ci.yml"


def test_ci_checkout_is_pinned_to_event_commit_sha() -> None:
    workflow = WORKFLOW.read_text(encoding="utf-8")

    assert re.search(
        r"^[ \t]*ref:[ \t]*\$\{\{\s*github\.event\.pull_request\.head\.sha"
        r"\s*\|\|\s*github\.sha\s*\}\}[ \t]*$",
        workflow,
        re.M,
    )
    assert "github.head_ref || github.ref_name" not in workflow
