"""GitLab 代码关键字搜索工具。"""

from .models import SearchResult
from .search import GitLabSearchTool

__all__ = ["GitLabSearchTool", "SearchResult"]

