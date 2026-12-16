"""Offline tests for catalogue comparison and API pagination."""
import unittest
from unittest.mock import patch
from sync_github import audit_releases, compare, public_repositories


def repository(name, *, private=False, owner="RufusTheDwarf"):
    return {
        "name": name,
        "owner": {"login": owner},
        "private": private,
        "visibility": "private" if private else "public",
        "html_url": f"https://github.com/{owner}/{name}",
    }


class CatalogueTests(unittest.TestCase):
    def test_comparison_preserves_editorial_entries(self):
        projects = [{"repo": "Old", "summary": "Custom"}, {"repo": "GONE"}]
        report = compare(projects, [repository("old"), repository("New")])
        self.assertEqual(report["new_public_repositories"][0]["repo"], "New")
        self.assertEqual(report["catalogue_entries_not_in_public_listing"], ["GONE"])
        self.assertEqual(projects[0]["summary"], "Custom")

    def test_only_public_owned_repos_and_pagination(self):
        first = [repository(f"repo-{i}") for i in range(97)] + [
            repository("RufusTheDwarf"), repository("secret", private=True),
            repository("other", owner="Different"),
        ]
        with patch("sync_github.fetch_json", side_effect=[first, [repository("last")]]) as fetch:
            result = public_repositories("RufusTheDwarf")
        self.assertEqual(len(result), 98)
        self.assertEqual(fetch.call_count, 2)
        self.assertEqual(result[-1]["name"], "last")

    def test_unlisted_fork_is_separate(self):
        fork = repository("Fork")
        fork["fork"] = True
        report = compare([], [fork, repository("Own")])
        self.assertEqual([r["repo"] for r in report["unlisted_public_forks"]], ["Fork"])
        self.assertEqual([r["repo"] for r in report["new_public_repositories"]], ["Own"])

    def test_release_asset_validation(self):
        project = {"repo": "App", "release": {"tag": "v1.0", "date": "2026-12-16"},
                   "downloads": [{"asset": "app.exe"}, {"asset": "SHA256SUMS.txt"}]}
        actual = {"tag_name": "v1.0", "draft": False, "published_at": "2026-12-16T12:00:00Z",
                  "assets": [{"name": "app.exe"}]}
        with patch("sync_github.fetch_json", return_value=[actual]):
            report = audit_releases([project], [repository("App")], "RufusTheDwarf")
        self.assertEqual(report[0]["issues"], ["Missing assets: SHA256SUMS.txt"])

    def test_new_release_and_drafts(self):
        releases = [{"draft": True, "tag_name": "internal"},
                    {"tag_name": "v2", "published_at": "2026-12-16T12:00:00Z"}]
        with patch("sync_github.fetch_json", return_value=releases):
            rows = audit_releases([{"repo": "App"}], [repository("App")], "RufusTheDwarf")
        self.assertEqual([row["tag"] for row in rows], ["v2"])
        self.assertTrue(rows[0]["issues"])

    def test_changed_release(self):
        project = {"repo": "App", "release": {"tag": "v1", "published": "2026-12-16T12:00:00Z"},
                   "downloads": [{"asset": "file.exe", "size": 1, "sha256": "0" * 64}]}
        actual = {"tag_name": "v1", "published_at": project["release"]["published"],
                  "assets": [{"name": "file.exe", "size": 2}]}
        with patch("sync_github.fetch_json", return_value=[actual]):
            rows = audit_releases([project], [repository("App")], "RufusTheDwarf")
        self.assertEqual(rows[0]["issues"], ["Asset metadata changed: file.exe"])

    def test_archived_repository(self):
        remote = repository("Old")
        remote["archived"] = True
        self.assertEqual(compare([{"repo": "Old"}], [remote])["status_changes"], ["Old"])

    def test_empty_catalogue(self):
        report = compare([], [])
        self.assertEqual(report["public_count_excluding_profile"], 0)
        self.assertEqual(report["new_public_repositories"], [])


if __name__ == "__main__":
    unittest.main()
