import base64
import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import yaml


WORKFLOW = Path(__file__).resolve().parents[2] / "workflows" / "Master Workflow.yml"
JOB = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]["push_nuget"]
PUSH = next(step for step in JOB["steps"] if step.get("name") == "Push NuGet packages")
BASH = shutil.which("bash") or next(
    (str(p) for p in (Path("C:/Program Files/Git/bin/bash.exe"),) if p.is_file()), None,
)
PAT = "fixture-publish-pat"


class Feed(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def authenticated(self):
        scheme, _, value = self.headers.get("Authorization", "").partition(" ")
        if scheme == "Basic":
            username, _, password = base64.b64decode(value).decode().partition(":")
            if username and password == PAT:
                return True
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="test feed"')
        self.end_headers()
        return False

    def do_GET(self):
        if self.authenticated():
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"version": "3.0.0", "resources": [
                {"@id": f"http://127.0.0.1:{self.server.server_port}/publish",
                 "@type": "PackagePublish/2.0.0"},
            ]}).encode())

    def do_PUT(self):
        if self.authenticated():
            if self.headers.get("Transfer-Encoding") == "chunked":
                while size := int(self.rfile.readline(), 16):
                    self.rfile.read(size + 2)
                self.rfile.readline()
            else:
                self.rfile.read(int(self.headers["Content-Length"]))
            self.server.push_keys.append(self.headers.get("X-NuGet-ApiKey"))
            self.send_response(201)
            self.end_headers()


@unittest.skipUnless(BASH, "Bash is required")
class NuGetPushTests(unittest.TestCase):
    def push(self, directory, source, *, azure, caller_key="", vault_key="", prelude=""):
        environment = os.environ | {
            "IS_AZURE_ARTIFACTS": str(azure).lower(), "PUSH_SOURCE_INPUT": source,
            "CALLER_NUGET_API_KEY": caller_key, "NUGET_API_KEY_GITHUB": vault_key,
            "REPO_OWNER": "example", "GH_TOKEN": "fixture-github-token",
            "PACKAGE_NAMES": "package files/Sample.1.0.0.nupkg",
            "RUNNER_TEMP": directory.as_posix(), "DOTNET_CLI_HOME": str(directory),
            "DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1",
            "NUGET_HTTP_CACHE_PATH": str(directory / "http-cache"),
            "NO_PROXY": "127.0.0.1", "no_proxy": "127.0.0.1",
        }
        return subprocess.run(
            [BASH, "--noprofile", "--norc", "-eo", "pipefail"], input=prelude + "\n" + PUSH["run"],
            cwd=directory, env=environment, capture_output=True, text=True, timeout=30,
        )

    @unittest.skipUnless(shutil.which("dotnet"), "The .NET SDK is required")
    def test_authenticated_index_and_upload(self):
        with tempfile.TemporaryDirectory() as temp, ThreadingHTTPServer(("127.0.0.1", 0), Feed) as feed:
            directory = Path(temp)
            package = directory / "package files" / "Sample.1.0.0.nupkg"
            package.parent.mkdir()
            with zipfile.ZipFile(package, "w") as archive:
                archive.writestr("Sample.nuspec", "<package><metadata><id>Sample</id><version>1.0.0</version>"
                                 "<authors>Test</authors><description>Test</description></metadata></package>")
            feed.push_keys = []
            thread = threading.Thread(target=feed.serve_forever)
            thread.start()
            try:
                # Only this loopback fixture uses HTTP; run the actual NuGet client and push step.
                result = self.push(directory, f"http://127.0.0.1:{feed.server_port}/v3/index.json",
                                   azure=True, caller_key=PAT, vault_key="fixture-github-key",
                                   prelude='dotnet() { command dotnet "$@" --allow-insecure-connections; }')
            finally:
                feed.shutdown()
                thread.join()
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertEqual(1, len(feed.push_keys))
            self.assertTrue(feed.push_keys[0])
            self.assertNotIn(feed.push_keys[0], (PAT, "fixture-github-key", "fixture-github-token"))
            self.assertNotIn(PAT, result.stdout + result.stderr)

    def test_azure_does_not_fall_back_to_github_credentials(self):
        with tempfile.TemporaryDirectory() as temp:
            result = self.push(Path(temp), "https://pkgs.dev.azure.com/example/_packaging/feed/nuget/v3/index.json",
                               azure=True, vault_key="fixture-github-key",
                               prelude='dotnet() { echo "unexpected NuGet invocation"; }')
        self.assertNotEqual(0, result.returncode)
        self.assertIn("NUGET_API_KEY", result.stdout + result.stderr)
        self.assertNotIn("unexpected NuGet invocation", result.stdout + result.stderr)

    def test_api_key_feeds_keep_their_source_and_key(self):
        github = "https://nuget.pkg.github.com/example/index.json"
        nuget = "https://api.nuget.org/v3/index.json"
        with tempfile.TemporaryDirectory() as temp:
            for source, caller, vault, expected_source, expected_key in (
                ("", "", "", github, "fixture-github-token"),
                ("", "", "fixture-vault-key", github, "fixture-vault-key"),
                (nuget, "fixture-nuget-key", "fixture-vault-key", nuget, "fixture-nuget-key"),
            ):
                with self.subTest(source=source, vault=vault):
                    result = self.push(Path(temp), source, azure=False, caller_key=caller, vault_key=vault,
                                       prelude='dotnet() { printf "%s\\n" "$@"; }')
                    self.assertEqual(0, result.returncode, result.stderr)
                    args = result.stdout.splitlines()
                    self.assertIn("package files/Sample.1.0.0.nupkg", args)
                    self.assertEqual(expected_source, args[args.index("--source") + 1])
                    self.assertEqual(expected_key, args[args.index("--api-key") + 1])
