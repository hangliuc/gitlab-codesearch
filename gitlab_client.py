import requests # type: ignore
from logger import Logger

class GitLabClient:
    def __init__(self, giturl, token):
        self.giturl = giturl
        self.headers = {"PRIVATE-TOKEN": token}
        self.logger = Logger("GitLabClient")

    def search_in_project(self, project_id, keyword):
        try:
            self.logger.info(f"Searching in project {project_id} for keyword '{keyword}'")
            url = f"https://{self.giturl}/api/v4/projects/{project_id}/search"
            params = {"scope": "blobs", "search": keyword}
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            self.logger.info(f"Search completed in project {project_id}")
            return response.json()
        except requests.exceptions.HTTPError as e:
            self.logger.error(f"Error searching in project {project_id}: {e}")
            return []
    
    def get_project_details(self, project_id):
        try:
            url = f"https://{self.giturl}/api/v4/projects/{project_id}"
            project = requests.get(url, headers=self.headers)
            project.raise_for_status()
            return project.json()
        except requests.exceptions.HTTPError as e:
            self.logger.error(f"Error getting project details for project {project_id}: {e}")
            return {}
    
    def search_in_group(self, group_id, keyword):
        results = []
        self._search_in_group_recursive(group_id, keyword, results)
        return results

    def _search_in_group_recursive(self, group_id, keyword, results):
        self.logger.info(f"Search completed in group {group_id}")
        page = 1

        while True:
            try:
                url = f"https://{self.giturl}/api/v4/groups/{group_id}/projects"
                params = {"page": page, "per_page": 50} 
                response = requests.get(url, headers=self.headers, params=params)
                response.raise_for_status()
                projects = response.json()

                if not projects:
                    break

                for project in projects:
                    project_id = project['id']
                    search_results = self.search_in_project(project_id, keyword)
                    results.extend(search_results)

                page += 1
            except requests.exceptions.HTTPError as e:
                self.logger.error(f"Error searching in group {group_id}: {e}")
                break

        page = 1

        while True:
            url = f"https://{self.giturl}/api/v4/groups/{group_id}/subgroups"
            params = {"page": page, "per_page": 50} 
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            subgroups = response.json()

            if not subgroups:
                break

            for subgroup in subgroups:
                self.logger.info(f"Searching in subgroup {subgroup['id']} for keyword '{keyword}'")
                self._search_in_group_recursive(subgroup['id'], keyword, results)
            
            page += 1
    
    def get_all_groups(self):
        groups = []
        page = 1

        while True:
            url = f"https://{self.giturl}/api/v4/groups"
            params = {"page": page, "per_page": 50, "owned": True}
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            group_page = response.json()

            if not group_page:
                break

            groups.extend(group_page)
            page += 1

        return groups