from typing import Dict, List, Optional
from urllib.parse import urlparse

import requests
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential


class GitLabClient:
    """GitLab REST API 的请求、重试与分页封装。"""

    def __init__(self, gitlab_url: str, token: str):
        self.base_url = f"{self._normalize_gitlab_url(gitlab_url)}/api/v4"
        self.headers = {"PRIVATE-TOKEN": token}
        self.project_cache: Dict[int, Dict] = {}

    @staticmethod
    def _normalize_gitlab_url(gitlab_url: str) -> str:
        """返回绝对 GitLab URL；裸域名默认使用 HTTPS。"""
        value = gitlab_url.strip().rstrip("/")
        if not value:
            raise ValueError("GitLab URL 不能为空")

        if "://" not in value:
            value = f"https://{value}"

        parsed = urlparse(value)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("GitLab URL 必须是有效地址，例如 https://git.ushareit.me")
        if parsed.query or parsed.fragment:
            raise ValueError("GitLab URL 不应包含查询参数或锚点")
        return value

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(requests.exceptions.RequestException),
    )
    def make_request(self, url: str, params: Optional[Dict] = None):
        """发起 GET 请求，并在网络错误时自动重试。"""
        response = requests.get(url, headers=self.headers, params=params, timeout=15)
        if response.status_code == 429:
            import time

            wait_time = int(response.headers.get("Retry-After", 5))
            time.sleep(wait_time)
            return self.make_request(url, params)
        response.raise_for_status()
        return response.json()

    def get_project_info(self, project_id: int) -> Dict:
        """获取项目详情，并缓存已查询过的项目。"""
        if project_id not in self.project_cache:
            self.project_cache[project_id] = self.make_request(
                f"{self.base_url}/projects/{project_id}"
            )
        return self.project_cache[project_id]

    def get_group_projects(self, group_id: int) -> List[Dict]:
        """分页获取分组及其子组下的全部项目。"""
        projects = []
        page = 1
        while True:
            url = f"{self.base_url}/groups/{group_id}/projects"
            data = self.make_request(
                url,
                {"per_page": 100, "page": page, "include_subgroups": True},
            )
            if not data:
                break
            projects.extend(data)
            page += 1
        return projects

