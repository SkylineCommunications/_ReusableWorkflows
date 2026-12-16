import io
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from create_release import GitHubAPI, ensure_release, resolve_tag  # noqa: E402


REPOSITORY = "SkylineCommunications/Example"


def release(tag, draft=False, prerelease=False):
    return {"tag_name": tag, "draft": draft, "prerelease": prerelease,
            "html_url": f"https://github.com/{REPOSITORY}/releases/tag/{tag}"}


class FakeAPI:
    def __init__(self, releases=(), tags=("1.2.3",), post_error=None):
        self.releases = list(releases)
        self.tags = set(tags)
        self.post_error = post_error
        self.posts = []
        self.gets = []

    def get(self, path):
        self.gets.append(path)
        if "/git/ref/tags/" in path:
            if path.rsplit("/", 1)[1] in self.tags:
                return {"object": {"sha": "a" * 40}}
            raise LookupError(path)
        if "/releases?" in path:
            page = int(path.rsplit("page=", 1)[1])
            return self.releases[(page - 1) * 100:page * 100]
        if "/releases/tags/" in path:
            tag = path.rsplit("/", 1)[1]
            for item in self.releases:
                if item["tag_name"] == tag and not item["draft"]:
                    return item
            raise LookupError(path)
        raise AssertionError(path)

    def post(self, path, data):
        self.posts.append((path, data))
        if self.post_error is not None:
            raise self.post_error
        return release(data["tag_name"])


class CreateReleaseTests(unittest.TestCase):
    def test_creates_titled_release_with_generated_notes_as_latest(self):
        api = FakeAPI(releases=[release("1.2.2"), release("2.0.0", prerelease=True), release("9.0.0", draft=True)])
        result = ensure_release(api, REPOSITORY, "1.2.3")
        self.assertTrue(result.created)
        self.assertEqual(api.posts, [(f"/repos/{REPOSITORY}/releases", {
            "tag_name": "1.2.3", "name": "Release v1.2.3", "generate_release_notes": True, "make_latest": "true"})])

    def test_maintenance_release_does_not_take_latest(self):
        api = FakeAPI(releases=[release("2.0.0"), release("1.2.2")])
        ensure_release(api, REPOSITORY, "1.2.3")
        self.assertEqual(api.posts[0][1]["make_latest"], "false")

    def test_leading_v_is_not_repeated_in_title(self):
        api = FakeAPI(tags=("v1.2.3",))
        ensure_release(api, REPOSITORY, "v1.2.3")
        self.assertEqual(api.posts[0][1]["name"], "Release v1.2.3")

    def test_skips_prerelease_and_non_version_tags_without_api_calls(self):
        for tag, level in (("1.2.3-beta.1", "notice"), ("1.2.3-internal.4", "notice"), ("nightly", "warning"),
                           ("1", "warning"), ("1.2.3.4.5", "warning")):
            with self.subTest(tag=tag):
                api = FakeAPI(tags=(tag,))
                result = ensure_release(api, REPOSITORY, tag)
                self.assertFalse(result.created)
                self.assertEqual(result.level, level)
                self.assertEqual((api.gets, api.posts), ([], []))

    def test_refuses_missing_tag(self):
        api = FakeAPI(tags=())
        with self.assertRaisesRegex(ValueError, "does not exist"):
            ensure_release(api, REPOSITORY, "1.2.3")
        self.assertEqual(api.posts, [])

    def test_leaves_existing_published_release(self):
        api = FakeAPI(releases=[release("1.2.3")])
        self.assertFalse(ensure_release(api, REPOSITORY, "1.2.3").created)
        self.assertEqual(api.posts, [])

    def test_leaves_draft_found_on_later_page(self):
        api = FakeAPI(releases=[release(f"0.{n}.0") for n in range(100)] + [release("1.2.3", draft=True)])
        result = ensure_release(api, REPOSITORY, "1.2.3")
        self.assertFalse(result.created)
        self.assertIn("Draft", result.message)
        self.assertEqual(api.posts, [])

    def test_concurrently_created_release_is_not_an_error(self):
        api = FakeAPI(post_error=RuntimeError("GitHub returned 422: Validation Failed"))
        original_post = api.post

        def racing_post(path, data):
            api.releases.append(release(data["tag_name"]))
            return original_post(path, data)

        api.post = racing_post
        self.assertFalse(ensure_release(api, REPOSITORY, "1.2.3").created)

    def test_creation_failure_is_reported_when_no_release_exists(self):
        api = FakeAPI(post_error=RuntimeError("GitHub returned 403: Resource not accessible by integration"))
        with self.assertRaisesRegex(RuntimeError, "Resource not accessible"):
            ensure_release(api, REPOSITORY, "1.2.3")

    def test_resolve_tag(self):
        self.assertEqual(resolve_tag("1.0.0", "workflow_dispatch", "branch", "main", {}), "1.0.0")
        self.assertEqual(resolve_tag("", "push", "tag", "1.2.3", {"deleted": False}), "1.2.3")
        self.assertEqual(resolve_tag("", "create", "tag", "1.2.3", {}), "1.2.3")
        self.assertIsNone(resolve_tag("", "push", "tag", "1.2.3", {"deleted": True}))
        self.assertIsNone(resolve_tag("", "create", "branch", "feature", {}))

    def test_http_error_message_is_exposed(self):
        api = GitHubAPI("test-token")
        path = f"/repos/{REPOSITORY}/releases"
        response = io.BytesIO(b'{"message":"Resource not accessible by integration"}')
        with patch("create_release.urlopen", side_effect=HTTPError(path, 403, "Forbidden", {}, response)):
            with self.assertRaisesRegex(RuntimeError, "403 .*Resource not accessible by integration"):
                api.post(path, {"tag_name": "1.2.3"})


if __name__ == "__main__":
    unittest.main()
