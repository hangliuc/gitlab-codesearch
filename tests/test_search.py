import unittest
from unittest.mock import patch

from gitlab_codesearch.search import GitLabSearchTool


class GroupSearchTests(unittest.TestCase):
    def test_group_search_submits_one_task_per_project_and_keyword(self):
        projects = [{"id": 1, "name": "one"}, {"id": 2, "name": "two"}]
        tool = GitLabSearchTool("git.ushareit.me", "token", branch="main")
        with patch.object(tool, "get_group_projects", return_value=projects), patch.object(
            tool, "search_in_project", return_value=[]
        ) as search:
            self.assertEqual(tool.search_in_group(146, ["first", "second"]), [])

        self.assertEqual(search.call_count, 4)


class ProjectSearchTests(unittest.TestCase):
    def test_project_search_uses_line_containing_match_in_gitlab_snippet(self):
        tool = GitLabSearchTool("https://git.ushareit.me", "token", branch="master")
        item = {
            "path": "Dockerfile",
            "startline": 9,
            "data": "cd build && make install\n\nFROM example/image",
        }
        project = {
            "id": 1,
            "name": "dpa-lite-mixer",
            "web_url": "https://git.ushareit.me/sprs-ads/ecom-dpa/dpa-lite-mixer",
        }
        with patch.object(tool, "make_request", return_value=[item]), patch.object(
            tool, "get_project_info", return_value=project
        ):
            results = tool.search_in_project(1, "example")

        self.assertEqual(results[0].line_number, 11)
        self.assertEqual(
            results[0].url,
            "https://git.ushareit.me/sprs-ads/ecom-dpa/dpa-lite-mixer/-/blob/master/Dockerfile#L11",
        )
