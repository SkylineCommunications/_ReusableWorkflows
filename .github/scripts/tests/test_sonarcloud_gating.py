import unittest
from pathlib import Path

import yaml


WORKFLOWS = Path(__file__).resolve().parents[3] / ".github" / "workflows"
MANAGED = "needs.check_oidc.outputs.is-skyline-managed"
GATE = "env.RUN_SONARCLOUD == 'true'"
WARNING_STEP = "Warn about obsolete SonarCloud input"
# Workflow file -> (job running SonarCloud, caller-facing project name input).
SONAR_JOBS = {
    "Master Workflow.yml": ("ci", "sonarcloud-project-name"),
    "Connector Master Workflow.yml": ("validate_skyline_quality_gate", "sonarCloudProjectName"),
}


def flatten(steps):
    for step in steps:
        if "parallel" in step:
            yield from flatten(step["parallel"])
        else:
            yield step


def is_sonar_step(step):
    text = " ".join(str(step.get(key, "")) for key in ("name", "uses", "run")).lower()
    # JDK 17 only exists as the SonarScanner runtime.
    return "sonar" in text or step.get("uses", "").startswith("actions/setup-java@")


class SonarCloudGatingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = []
        for filename, (job_id, input_name) in SONAR_JOBS.items():
            job = yaml.safe_load((WORKFLOWS / filename).read_text(encoding="utf-8"))["jobs"][job_id]
            cls.cases.append((filename, job, list(flatten(job["steps"])), input_name))

    @staticmethod
    def step(steps, name):
        return next(step for step in steps if step.get("name") == name)

    def test_switch_skips_skyline_managed_orgs_regardless_of_project_name(self):
        for filename, job, _, input_name in self.cases:
            with self.subTest(workflow=filename):
                switch = job["env"]["RUN_SONARCLOUD"]
                self.assertIn(f"inputs.{input_name} != ''", switch)
                self.assertIn(f"{MANAGED} != 'true'", switch)

    def test_every_sonar_step_and_summary_input_uses_the_switch(self):
        for filename, _, steps, _ in self.cases:
            for step in steps:
                if not is_sonar_step(step) or step.get("name") == WARNING_STEP:
                    continue
                with self.subTest(workflow=filename, step=step.get("name")):
                    if "if" in step:
                        self.assertIn(GATE, step["if"])
                    else:
                        self.assertIn("RUN_SONARCLOUD", step.get("run", ""))
            summary = self.step(steps, "Quality Gate")["with"]
            for key in ("sonar-outcome", "sonar-status", "sonarcloud-project-name"):
                if key in summary:
                    with self.subTest(workflow=filename, summary_input=key):
                        self.assertTrue(GATE in summary[key] or f"{MANAGED} != 'true'" in summary[key])

    def test_skyline_managed_orgs_do_not_request_the_sonar_key_vault_secret(self):
        for filename, _, steps, _ in self.cases:
            with self.subTest(workflow=filename):
                names = self.step(steps, "Load secrets")["with"]["secret-names"].splitlines()
                sonar = [line for line in names if "sonar-token" in line]
                self.assertEqual(1, len(sonar))
                self.assertIn(f"{MANAGED} != 'true'", sonar[0])

    def test_skyline_managed_orgs_are_warned_to_remove_the_project_name(self):
        for filename, _, steps, input_name in self.cases:
            with self.subTest(workflow=filename):
                warning = self.step(steps, WARNING_STEP)
                self.assertIn(f"{MANAGED} == 'true'", warning["if"])
                self.assertIn(f"inputs.{input_name} != ''", warning["if"])
                self.assertEqual("bash", warning["shell"])
                self.assertTrue(warning["run"].startswith('echo "::warning '))
                self.assertIn(f"'{input_name}'", warning["run"])
                self.assertNotIn("${{", warning["run"])


if __name__ == "__main__":
    unittest.main()
