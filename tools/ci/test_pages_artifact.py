"""The Pages job must select only the archive from its own attempt."""

from pathlib import Path
import re
import unittest

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/pages.yml"


class PagesArtifact(unittest.TestCase):
    def test_retry_publishes_only_its_own_upload(self):
        workflow = WORKFLOW.read_text()
        # Keep discovery independent of third-party YAML parsers on the runner.
        steps = re.split(r"^      - ", workflow, flags=re.M)
        (upload,) = (s for s in steps if "uses: actions/upload-pages-artifact@" in s)
        (deploy,) = (s for s in steps if "uses: actions/deploy-pages@" in s)
        self.assertLess(steps.index(upload), steps.index(deploy))
        binding = re.findall(r"^      PAGES_ARTIFACT: (.+)$", steps[0], re.M)
        self.assertEqual(
            binding, ["github-pages-${{ github.run_id }}-${{ github.run_attempt }}"]
        )
        for step, key in [(upload, "name"), (deploy, "artifact_name")]:
            self.assertEqual(
                re.findall(rf"^          {key}: (.+)$", step, re.M),
                ["${{ env.PAGES_ARTIFACT }}"],
            )
