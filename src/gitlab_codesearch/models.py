from dataclasses import dataclass


@dataclass
class SearchResult:
    """结构化搜索结果模型。"""

    keyword: str
    project_id: int
    project_name: str
    branch: str
    project_path: str
    file_path: str
    line_number: int
    line_content: str
    url: str

