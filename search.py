import requests
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor, as_completed
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

@dataclass
class SearchResult:
    """结构化搜索结果模型"""
    keyword: str
    project_id: int
    project_name: str
    branch: str
    project_path: str
    file_path: str
    line_number: int
    line_content: str
    url: str

class GitLabSearchTool:
    def __init__(self, gitlab_url: str, token: str, branch: str = 'master', verbose: bool = False):
        self.base_url = f"{gitlab_url.rstrip('/')}/api/v4"
        self.headers = {"PRIVATE-TOKEN": token}
        self.branch = branch
        self.verbose = verbose
        self.project_cache = {}

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10),
           retry=retry_if_exception_type(requests.exceptions.RequestException))
    def _make_request(self, url: str, params: Optional[Dict] = None):
        """统一请求方法，内置重试逻辑处理网络抖动"""
        response = requests.get(url, headers=self.headers, params=params, timeout=15)
        # 处理速率限制
        if response.status_code == 429:
            import time
            wait_time = int(response.headers.get("Retry-After", 5))
            time.sleep(wait_time)
            return self._make_request(url, params)
        response.raise_for_status()
        return response.json()

    def get_project_info(self, project_id: int) -> Dict:
        """带缓存的项目详情查询"""
        if project_id not in self.project_cache:
            self.project_cache[project_id] = self._make_request(f"{self.base_url}/projects/{project_id}")
        return self.project_cache[project_id]

    def search_in_project(self, project_id: int, keyword: str) -> List[SearchResult]:
        """搜索单个项目"""
        try:
            if self.verbose: print(f"🔍 正在搜索项目 {project_id} 中的关键字: {keyword}")

            url = f"{self.base_url}/projects/{project_id}/search"
            params = {"scope": "blobs", "search": keyword, "ref": self.branch}
            items = self._make_request(url, params)
            project = self.get_project_info(project_id)

            results = []
            for item in items:
                results.append(SearchResult(
                    keyword=keyword,
                    project_id=project["id"],
                    project_name=project["name"],
                    branch=self.branch,
                    project_path=project["web_url"],
                    file_path=item["path"],
                    line_number=item['startline'] + 1,
                    line_content=item["data"].strip(),
                    url=f"{project['web_url']}/-/blob/{self.branch}/{item['path']}#L{item['startline'] + 1}"
                ))
            return results
        except Exception as e:
            if self.verbose: print(f"项目 {project_id} 搜索失败: {e}")
            return []

    def search_in_group(self, group_id: int, keywords: List[str]) -> List[SearchResult]:
        """并发搜索分组下所有项目"""
        all_results = []
        projects = self._get_group_projects(group_id)
        
        # 使用线程池并发执行搜索任务
        with ThreadPoolExecutor(max_workers=10) as executor:
            future_to_task = {}

            for p in projects:
                for kw in keywords:
                    future = executor.submit(self.search_in_project, p['id'], kw)
                    future_to_task[future] = (p['name'], kw)

            for future in as_completed(future_to_task):
                all_results.extend(future.result())
        return all_results

    def _get_group_projects(self, group_id: int) -> List[Dict]:
        projects = []
        page = 1
        while True:
            url = f"{self.base_url}/groups/{group_id}/projects"
            data = self._make_request(url, {"per_page": 100, "page": page, "include_subgroups": True})
            if not data: break
            projects.extend(data)
            page += 1
        return projects