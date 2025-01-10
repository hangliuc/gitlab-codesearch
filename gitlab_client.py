import requests 
from logger import Logger

class GitLabClient:
    def __init__(self, giturl, token):
        self.giturl = giturl
        self.headers = {"PRIVATE-TOKEN": token}
        self.logger = Logger("GitLabClient")
        self.session = requests.Session()
        self.session.headers.update(self.headers)


    def handle_request_exceptions(self, e, context):
        if isinstance(e, requests.exceptions.HTTPError):
            self.logger.error(f"HTTPError in {context} status_code: {e.response.status_code} {e}")
        elif isinstance(e, requests.exceptions.RequestException):
            self.logger.error(f"RequestException in {context}: {e}")
        elif isinstance(e, requests.exceptions.ConnectionError):
            self.logger.error(f"ConnectionError in {context}: {e}")
        elif isinstance(e, requests.exceptions.Timeout):
            self.logger.error(f"Timeout in {context}: {e}")
        elif isinstance(e, ValueError):
            self.logger.error(f"ValueError in {context}: {e}")
        else:
            self.logger.error(f"Error in {context}: {e}")
        return []

    def search_in_project(self, project_id, keyword):
        self.logger.info(f"Searching in project {project_id} for keyword '{keyword}'")
        try:
            url = f"https://{self.giturl}/api/v4/projects/{project_id}/search"
            params = {"scope": "blobs", "search": keyword}
            response = self.session.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            self.logger.info(f"Search completed in project {project_id}")
            return response.json()
        except Exception as e:
            return self.handle_request_exceptions(e, project_id)
    
    def search_in_group(self, group_id, keyword):
        results = []
        self.logger.info(f"Searching in group {group_id} for keyword '{keyword}'")
        self._search_in_group_recursive(group_id, keyword, results)
        return results

    def _search_in_group_recursive(self, group_id, keyword, results):
        page = 1

        while True:
            try:
                url = f"https://{self.giturl}/api/v4/groups/{group_id}/projects"
                params = {"page": page, "per_page": 50} 
                response = self.session.get(url, headers=self.headers, params=params)
                response.raise_for_status()
                projects = response.json()
            except Exception as e:
                return self.handle_request_exceptions(e, group_id)
                

            if not projects:
                break

            for project in projects:
                project_id = project['id']
                search_results = self.search_in_project(project_id, keyword)
                results.extend(search_results)

            page += 1

        page = 1

        while True:
            try:
                url = f"https://{self.giturl}/api/v4/groups/{group_id}/subgroups"
                params = {"page": page, "per_page": 50} 
                response = self.session.get(url, headers=self.headers, params=params)
                response.raise_for_status()
                subgroups = response.json()
            except Exception as e:
                return self.handle_request_exceptions(e, group_id)

            if not subgroups:
                break

            for subgroup in subgroups:
                self.logger.info(f"Searching in subgroup {subgroup['id']} for keyword '{keyword}'")
                self._search_in_group_recursive(subgroup['id'], keyword, results)
            
            page += 1
    
    # top_level_only: True 只获取顶级组
    def get_all_groups(self):
        groups = []
        page = 1

        while True:
            try:
                url = f"https://{self.giturl}/api/v4/groups"
                params = {"page": page, "per_page": 50, "top_level_only": True}
                response = self.session.get(url, headers=self.headers, params=params)
                response.raise_for_status()
                group_page = response.json()
            except Exception as e:
                return self.handle_request_exceptions(e, "get_all_groups")

            if not group_page:
                break

            groups.extend(group_page)
            page += 1

        return groups
    
    def get_project_details(self, project_id):
        try:
            url = f"https://{self.giturl}/api/v4/projects/{project_id}"
            project = self.session.get(url, headers=self.headers)
            project.raise_for_status()
            return project.json()
        except Exception as e:
            return self.handle_request_exceptions(e, project_id)