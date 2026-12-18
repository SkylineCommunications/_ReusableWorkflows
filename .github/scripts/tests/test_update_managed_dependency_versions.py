import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
import urllib.error
import urllib.parse
from pathlib import Path


SCRIPT_PATH = Path(__file__).parents[1] / "update_managed_dependency_versions.py"
REPO_ROOT = SCRIPT_PATH.parents[2]
SPEC = importlib.util.spec_from_file_location("update_managed_dependency_versions", SCRIPT_PATH)
UPDATER = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules[SPEC.name] = UPDATER
SPEC.loader.exec_module(UPDATER)


class Response(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()


class ManagedDependencyUpdaterTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.repo_root = Path(self.temporary_directory.name)
        self.master_path = self.repo_root / ".github/workflows/Master Workflow.yml"
        self.action_script_path = (
            self.repo_root
            / ".github/actions/update-global-json-sdks/update-global-json-sdks.ps1"
        )
        self.test_workflow_path = self.repo_root / ".github/workflows/Test composite actions.yml"
        self.publisher_workflow_path = (
            self.repo_root / ".github/workflows/Agent Marketplace Workflow.yml"
        )
        self.master_path.parent.mkdir(parents=True)
        self.action_script_path.parent.mkdir(parents=True)
        self._write_fixture_versions("4.1.0", "2.5.5", "2.5.5")
        self.publisher_workflow_path.write_text(
            "name: Agent Marketplace\n\nenv:\n  VERSION_AGENT_MARKETPLACE_PUBLISHER: '1.2.0'\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.temporary_directory.cleanup()

    def _write_fixture_versions(self, app_version, sdk_version, expected_sdk_version):
        self.master_path.write_text(
            f"name: Main workflow\n\nenv:\n  VERSION_APPPACKAGEINSTALLER: '{app_version}'\n",
            encoding="utf-8",
        )
        self.action_script_path.write_text(
            f"$DATAMINER_SDK_VERSION = '{sdk_version}'\n",
            encoding="utf-8",
        )
        self.test_workflow_path.write_text(
            "jobs:\n  test:\n    steps:\n      - shell: bash\n"
            f'        run: echo "version={expected_sdk_version}" >> "$GITHUB_OUTPUT"\n',
            encoding="utf-8",
        )

    def _prepare(self, app_version="4.1.0", sdk_version="2.5.5", publisher_version="1.2.0"):
        return UPDATER.prepare_updates(
            self.repo_root,
            {
                "apppackageinstaller": app_version,
                "dataminer-sdk": sdk_version,
                "agent-marketplace-publisher": publisher_version,
            },
        )

    def test_parse_and_compare_numeric_versions(self):
        self.assertEqual((4, 1, 0), UPDATER.parse_stable_version("4.1.0"))
        self.assertGreater(UPDATER.compare_versions("2.10.0", "2.9.9"), 0)
        self.assertEqual(UPDATER.compare_versions("1.2.3", "1.2.3.0"), 0)

    def test_parse_rejects_prerelease_and_invalid_versions(self):
        for version in ("2.5.7-rc.1", "2.5", "v2.5.7", "02.5.7"):
            with self.subTest(version=version), self.assertRaises(UPDATER.UpdateError):
                UPDATER.parse_stable_version(version)

    def test_stable_candidate_compares_against_prerelease_pin(self):
        for candidate, expected in (("2.6.1", -1), ("2.6.2", 1), ("2.6.3", 1)):
            with self.subTest(candidate=candidate):
                self.assertEqual(
                    expected,
                    UPDATER.compare_versions(candidate, "2.6.2-internal.1"),
                )
        with self.assertRaises(UPDATER.UpdateError):
            UPDATER.compare_versions("2.6.3-internal.1", "2.6.2")

    def test_invalid_prerelease_pin_fails_closed(self):
        for version in ("2.6.2-", "2.6.2-rc..1", "2.6.2-rc/1"):
            with self.subTest(version=version), self.assertRaises(UPDATER.UpdateError):
                UPDATER.compare_versions("2.6.3", version)

    def test_fetch_latest_stable_requires_exact_package_and_ignores_prerelease(self):
        payload = {
            "data": [
                {"id": "Other.Package", "versions": [{"version": "99.0.0", "downloads": 1}]},
                {
                    "id": "Skyline.DataMiner.Sdk",
                    "versions": [
                        {"version": "2.5.6", "downloads": 10},
                        {"version": "2.6.0-rc.1", "downloads": 5},
                        {"version": "2.5.7", "downloads": 2},
                    ],
                },
            ]
        }

        def opener(request, timeout):
            self.assertIn("prerelease=false", request.full_url)
            self.assertEqual(UPDATER.HTTP_TIMEOUT_SECONDS, timeout)
            return Response(json.dumps(payload).encode())

        self.assertEqual(
            "2.5.7",
            UPDATER.fetch_latest_stable("Skyline.DataMiner.Sdk", opener=opener),
        )

    def test_fetch_latest_stable_fails_closed_on_bad_results(self):
        payloads = (
            {},
            {"data": []},
            {"data": [{"id": "Skyline.DataMiner.Sdk", "versions": []}]},
            {
                "data": [
                    {"id": "Skyline.DataMiner.Sdk", "versions": []},
                    {"id": "skyline.dataminer.sdk", "versions": []},
                ]
            },
        )
        for payload in payloads:
            with self.subTest(payload=payload):
                def opener(request, timeout, response=payload):
                    return Response(json.dumps(response).encode())

                with self.assertRaises(UPDATER.UpdateError):
                    UPDATER.fetch_latest_stable("Skyline.DataMiner.Sdk", opener=opener)

    def test_fetch_latest_stable_npm_uses_scoped_url_auth_and_skips_unstable_versions(self):
        package = "@skylinecommunications/agent-marketplace-publisher"
        payload = {
            "name": package,
            "dist-tags": {"latest": "1.4.0-rc.1"},
            "versions": {
                "1.2.0": {"version": "1.2.0"},
                "1.10.0": {"version": "1.10.0"},
                "1.11.0": {"version": "1.11.0", "deprecated": "Broken release"},
                "1.12.0": {"version": "1.13.0"},
                "1.4.0-rc.1": {"version": "1.4.0-rc.1"},
                "2.0.0+build.1": {"version": "2.0.0+build.1"},
                "1.9.0": {"version": "1.9.0", "deprecated": ""},
            },
        }

        def opener(request, timeout):
            self.assertEqual(
                "https://npm.pkg.github.com/@skylinecommunications%2Fagent-marketplace-publisher",
                request.full_url,
            )
            self.assertEqual("Bearer secret-token", request.get_header("Authorization"))
            self.assertNotIn("Authorization", request.headers)
            self.assertEqual(UPDATER.HTTP_TIMEOUT_SECONDS, timeout)
            return Response(json.dumps(payload).encode())

        self.assertEqual(
            "1.10.0",
            UPDATER.fetch_latest_stable_npm(package, token="secret-token", opener=opener),
        )

    def test_fetch_latest_stable_npm_fails_closed(self):
        package = "@skylinecommunications/agent-marketplace-publisher"

        def unexpected_request(request, timeout):
            self.fail("No registry request may be sent without a token")

        with self.assertRaisesRegex(UPDATER.UpdateError, "token"):
            UPDATER.fetch_latest_stable_npm(package, token="", opener=unexpected_request)

        def unauthorized(request, timeout):
            raise urllib.error.HTTPError(request.full_url, 401, "Unauthorized", {}, None)

        with self.assertRaisesRegex(UPDATER.UpdateError, "401") as context:
            UPDATER.fetch_latest_stable_npm(package, token="secret-token", opener=unauthorized)
        self.assertNotIn("secret-token", str(context.exception))

        payloads = (
            [],
            {"name": "@other/package", "versions": {"9.0.0": {}}},
            {"name": package},
            {"name": package, "versions": {"1.3.0-rc.1": {}, "1.2.0": {"deprecated": "x"}}},
        )
        for payload in payloads:
            with self.subTest(payload=payload):
                def opener(request, timeout, response=payload):
                    return Response(json.dumps(response).encode())

                with self.assertRaises(UPDATER.UpdateError):
                    UPDATER.fetch_latest_stable_npm(package, token="secret-token", opener=opener)

    def test_fetch_latest_versions_routes_each_dependency_to_its_feed(self):
        def opener(request, timeout):
            url = urllib.parse.urlsplit(request.full_url)
            if url.netloc == "nuget.test":
                self.assertIsNone(request.get_header("Authorization"))
                package_id = urllib.parse.parse_qs(url.query)["q"][0].removeprefix("packageid:")
                body = {"data": [{"id": package_id, "versions": [{"version": "3.0.0"}]}]}
            elif url.netloc == "npm.test":
                self.assertEqual("Bearer secret-token", request.get_header("Authorization"))
                body = {
                    "name": urllib.parse.unquote(url.path.lstrip("/")),
                    "versions": {"1.3.0": {"version": "1.3.0"}},
                }
            else:
                self.fail(f"Unexpected registry {url.netloc}")
            return Response(json.dumps(body).encode())

        self.assertEqual(
            {
                "apppackageinstaller": "3.0.0",
                "dataminer-sdk": "3.0.0",
                "agent-marketplace-publisher": "1.3.0",
            },
            UPDATER.fetch_latest_versions(
                nuget_query_url="https://nuget.test/query",
                npm_registry_url="https://npm.test",
                github_packages_token="secret-token",
                opener=opener,
            ),
        )

    def test_no_updates_when_versions_are_current_or_older(self):
        updates, current = self._prepare(
            app_version="4.0.0", sdk_version="2.5.5", publisher_version="1.1.0"
        )
        self.assertEqual({}, updates)
        self.assertEqual(
            {
                "apppackageinstaller": "4.1.0",
                "dataminer-sdk": "2.5.5",
                "agent-marketplace-publisher": "1.2.0",
            },
            current,
        )

    def test_updates_agent_marketplace_publisher_only(self):
        updates, _ = self._prepare(publisher_version="1.3.0")
        self.assertEqual(
            {Path(".github/workflows/Agent Marketplace Workflow.yml")}, set(updates)
        )
        UPDATER.write_updates(self.repo_root, updates)
        self.assertIn(
            "VERSION_AGENT_MARKETPLACE_PUBLISHER: '1.3.0'",
            self.publisher_workflow_path.read_text(),
        )
        self.assertIn("VERSION_APPPACKAGEINSTALLER: '4.1.0'", self.master_path.read_text())

    def test_updates_apppackageinstaller_only(self):
        updates, _ = self._prepare(app_version="4.2.0")
        self.assertEqual({Path(".github/workflows/Master Workflow.yml")}, set(updates))
        UPDATER.write_updates(self.repo_root, updates)
        self.assertIn("VERSION_APPPACKAGEINSTALLER: '4.2.0'", self.master_path.read_text())
        self.assertIn(
            "$DATAMINER_SDK_VERSION = '2.5.5'", self.action_script_path.read_text()
        )

    def test_updates_sdk_pin_and_test_expectation_together(self):
        updates, _ = self._prepare(sdk_version="2.5.7")
        self.assertEqual(
            {
                Path(
                    ".github/actions/update-global-json-sdks/"
                    "update-global-json-sdks.ps1"
                ),
                Path(".github/workflows/Test composite actions.yml"),
            },
            set(updates),
        )
        UPDATER.write_updates(self.repo_root, updates)
        self.assertIn(
            "$DATAMINER_SDK_VERSION = '2.5.7'", self.action_script_path.read_text()
        )
        self.assertIn('echo "version=2.5.7"', self.test_workflow_path.read_text())

    def test_prerelease_pin_waits_for_matching_or_newer_stable_release(self):
        self._write_fixture_versions("4.1.0", "2.6.2-internal.1", "2.6.2-internal.1")
        updates, current = self._prepare(sdk_version="2.6.1")
        self.assertEqual({}, updates)
        self.assertEqual("2.6.2-internal.1", current["dataminer-sdk"])

        updates, _ = self._prepare(sdk_version="2.6.2")
        self.assertEqual(2, len(updates))
        UPDATER.write_updates(self.repo_root, updates)
        self.assertIn(
            "$DATAMINER_SDK_VERSION = '2.6.2'", self.action_script_path.read_text()
        )
        self.assertIn('echo "version=2.6.2"', self.test_workflow_path.read_text())

    def test_updates_all_dependencies_and_second_run_is_idempotent(self):
        latest = {
            "apppackageinstaller": "4.2.0",
            "dataminer-sdk": "2.5.7",
            "agent-marketplace-publisher": "1.3.0",
        }
        updates, _ = UPDATER.prepare_updates(self.repo_root, latest)
        self.assertEqual(4, len(updates))
        UPDATER.write_updates(self.repo_root, updates)
        second_updates, current = UPDATER.prepare_updates(self.repo_root, latest)
        self.assertEqual({}, second_updates)
        self.assertEqual(latest, current)

    def test_real_repository_targets_are_present_and_synchronized(self):
        updates, current = UPDATER.prepare_updates(
            REPO_ROOT,
            {
                "apppackageinstaller": "0.0.0",
                "dataminer-sdk": "0.0.0",
                "agent-marketplace-publisher": "0.0.0",
            },
        )
        self.assertEqual({}, updates)
        self.assertEqual(
            {"apppackageinstaller", "dataminer-sdk", "agent-marketplace-publisher"},
            set(current),
        )

    def test_write_failure_rolls_back_already_replaced_files(self):
        latest = {
            "apppackageinstaller": "4.2.0",
            "dataminer-sdk": "2.5.7",
            "agent-marketplace-publisher": "1.3.0",
        }
        updates, _ = UPDATER.prepare_updates(self.repo_root, latest)
        originals = {
            path: UPDATER.read_text_preserving_newlines(self.repo_root / path)
            for path in updates
        }
        calls = 0

        def fail_second_replace(source, destination):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("injected replacement failure")
            os.replace(source, destination)

        with self.assertRaisesRegex(UPDATER.UpdateError, "all replaced files were restored"):
            UPDATER.write_updates(self.repo_root, updates, replace_file=fail_second_replace)

        for path, original in originals.items():
            self.assertEqual(
                original,
                UPDATER.read_text_preserving_newlines(self.repo_root / path),
            )

    def test_update_preserves_crlf_line_endings(self):
        content = "name: Main workflow\r\n\r\nenv:\r\n  VERSION_APPPACKAGEINSTALLER: '4.1.0'\r\n"
        with self.master_path.open("w", encoding="utf-8", newline="") as master:
            master.write(content)

        updates, _ = self._prepare(app_version="4.2.0")
        UPDATER.write_updates(self.repo_root, updates)

        with self.master_path.open("r", encoding="utf-8", newline="") as master:
            updated = master.read()
        self.assertIn("VERSION_APPPACKAGEINSTALLER: '4.2.0'\r\n", updated)
        self.assertNotIn("\n", updated.replace("\r\n", ""))

    def test_mismatched_sdk_assignments_fail_before_any_write(self):
        original_master = self.master_path.read_text()
        self._write_fixture_versions("4.1.0", "2.5.5", "2.5.4")
        with self.assertRaisesRegex(UPDATER.UpdateError, "not synchronized"):
            self._prepare(app_version="4.2.0", sdk_version="2.5.7")
        self.assertEqual(original_master, self.master_path.read_text())
        self.assertIn(
            "$DATAMINER_SDK_VERSION = '2.5.5'", self.action_script_path.read_text()
        )
        self.assertIn('echo "version=2.5.4"', self.test_workflow_path.read_text())

    def test_missing_or_duplicate_assignment_fails_before_any_write(self):
        original_action_script = self.action_script_path.read_text()
        for content in (
            "name: missing\n",
            original_action_script + "$DATAMINER_SDK_VERSION = '2.5.5'\n",
        ):
            with self.subTest(content=content):
                self.action_script_path.write_text(content, encoding="utf-8")
                with self.assertRaisesRegex(UPDATER.UpdateError, "Expected one version assignment"):
                    self._prepare(sdk_version="2.5.7")
                self.assertIn("VERSION_APPPACKAGEINSTALLER: '4.1.0'", self.master_path.read_text())
        self.action_script_path.write_text(original_action_script, encoding="utf-8")


if __name__ == "__main__":
    unittest.main()
