import requests
from typing import List, Dict, Any

class GitLabSearchTool:
    def __init__(self, gitlab_url: str, token: str, branch: str = 'master', 
                 verbose: bool = False):
        self.base_url = f"{gitlab_url}/api/v4"
        self.token = token
        self.branch = branch
        self.verbose = verbose
        self.headers = {"PRIVATE-TOKEN": token}

        self._verify_connection()

    def _verify_connection(self) -> None:
        try:
            response = requests.get(f"{self.base_url}/user", headers=self.headers)
            response.raise_for_status()
            if self.verbose:
                print(f"成功连接到GitLab: {self.base_url}")
        except requests.exceptions.RequestException as e:
            print(f"认证失败: {e}")
            raise

    def search_in_project(self, project_id: int, keyword: str) -> List[Dict[str, Any]]:
        """
        搜索指定项目的当前分支（self.branch）下的关键字。
        """
        search_results = self._execute_project_search(project_id, keyword)
        project_details = self._get_project_details(project_id)
        return self._format_search_results(search_results, project_details, keyword)
    
    def _execute_project_search(self, project_id: int, keyword: str) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/projects/{project_id}/search"
        params = {"scope": "blobs", "search": keyword, "ref": self.branch}
        response = requests.get(url, headers=self.headers, params=params)
        response.raise_for_status()
        return response.json()
    
    def _get_project_details(self, project_id: int) -> Dict[str, Any]:
        url = f"{self.base_url}/projects/{project_id}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def _format_search_results(self, search_results: List[Dict[str, Any]], 
                              project_details: Dict[str, Any], keyword: str) -> List[Dict[str, Any]]:
        formatted = []
        for item in search_results:
            formatted.append({
                "keyword": keyword,
                "project_id": project_details["id"],
                "project_name": project_details["name"],
                "project_path": project_details["web_url"],
                "keyword_line": f"{project_details['web_url']}/-/blob/{self.branch}/{item['path']}#L{item['startline'] + 2}",
                "keyword_data": item["data"]
            })
        return formatted
    
    def search_in_group(self, group_id: int, keyword: str) -> List[Dict[str, Any]]:
        """
        搜索指定分组下所有项目的当前分支（self.branch）下的关键字。
        """
        results = []
        projects = self._get_group_projects(group_id)
        for project in projects:
            if self.verbose:
                print(f"正在搜索项目 {project['name']} ({project['id']}) 中的关键字 '{keyword}'")
            results.extend(self.search_in_project(project['id'], keyword))
        return results
    
    def _get_group_projects(self, group_id: int) -> List[Dict[str, Any]]:
        projects = []
        page = 1
        
        while True:
            url = f"{self.base_url}/groups/{group_id}/projects"
            params = {"per_page": 100, "page": page, "include_subgroups": True}
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            page_projects = response.json()
            
            if not page_projects:
                break
                
            projects.extend(page_projects)
            page += 1
            
        return projects
    