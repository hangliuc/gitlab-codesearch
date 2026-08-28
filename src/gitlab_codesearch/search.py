from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List

from rich.console import Console
from rich.progress import BarColumn, Progress, SpinnerColumn, TaskProgressColumn, TextColumn, TimeRemainingColumn

from .client import GitLabClient
from .models import SearchResult


class GitLabSearchTool(GitLabClient):
    """按项目或分组执行 GitLab 代码搜索。"""

    def __init__(self, gitlab_url: str, token: str, branch: str = "master", verbose: bool = False):
        super().__init__(gitlab_url, token)
        self.branch = branch
        self.verbose = verbose
        self.console = Console()

    def search_in_project(self, project_id: int, keyword: str) -> List[SearchResult]:
        """搜索单个项目。"""
        try:
            if self.verbose:
                print(f"🔍 正在搜索项目 {project_id} 中的关键字: {keyword}")

            url = f"{self.base_url}/projects/{project_id}/search"
            items = self.make_request(
                url, {"scope": "blobs", "search": keyword, "ref": self.branch}
            )
            project = self.get_project_info(project_id)
            return [
                SearchResult(
                    keyword=keyword,
                    project_id=project["id"],
                    project_name=project["name"],
                    branch=self.branch,
                    project_path=project["web_url"],
                    file_path=item["path"],
                    line_number=self._matched_line_number(item, keyword),
                    line_content=item["data"].strip(),
                    url=(
                        f"{project['web_url']}/-/blob/{self.branch}/"
                        f"{item['path']}#L{self._matched_line_number(item, keyword)}"
                    ),
                )
                for item in items
            ]
        except Exception as exc:
            if self.verbose:
                print(f"项目 {project_id} 搜索失败: {exc}")
            return []

    @staticmethod
    def _matched_line_number(item: dict, keyword: str) -> int:
        """Return the one-based line containing a match in a GitLab search snippet."""
        # startline is the one-based line where GitLab's returned snippet begins.
        start_line = item["startline"]
        normalized_keyword = keyword.casefold()
        for offset, line in enumerate(item.get("data", "").splitlines()):
            if normalized_keyword in line.casefold():
                return start_line + offset
        return start_line

    def search_in_group(self, group_id: int, keywords: List[str]) -> List[SearchResult]:
        """并发搜索分组下所有项目。"""
        all_results = []
        columns = [
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            TimeRemainingColumn(),
        ]
        with Progress(*columns, console=self.console) as progress:
            task_id = progress.add_task(
                f"正在获取分组 {group_id} · {self.branch} 的项目列表", total=None
            )
            projects = self.get_group_projects(group_id)
            progress.update(
                task_id,
                description=f"搜索分组 {group_id} · {self.branch}（{len(projects)} 个项目）",
                total=len(projects) * len(keywords),
                completed=0,
            )

            with ThreadPoolExecutor(max_workers=10) as executor:
                future_to_task = {
                    executor.submit(self.search_in_project, project["id"], keyword): (
                        project["name"],
                        keyword,
                    )
                    for project in projects
                    for keyword in keywords
                }
                for future in as_completed(future_to_task):
                    project_name, keyword = future_to_task[future]
                    try:
                        all_results.extend(future.result())
                    except Exception as exc:
                        if self.verbose:
                            self.console.print(
                                f"[yellow]项目 {project_name} 搜索 {keyword!r} 失败: {exc}[/yellow]"
                            )
                    finally:
                        progress.update(task_id, advance=1)
        return all_results
