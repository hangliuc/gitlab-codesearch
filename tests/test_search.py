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

