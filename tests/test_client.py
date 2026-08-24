import unittest

from gitlab_codesearch.client import GitLabClient


class GitLabClientTests(unittest.TestCase):
    def test_bare_host_defaults_to_https(self):
        client = GitLabClient("git.ushareit.me", "token")
        self.assertEqual(client.base_url, "https://git.ushareit.me/api/v4")

    def test_invalid_scheme_is_rejected(self):
        with self.assertRaises(ValueError):
            GitLabClient("ftp://git.ushareit.me", "token")

