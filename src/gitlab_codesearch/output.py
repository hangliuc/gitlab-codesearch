import json
from typing import List, Optional

import pandas as pd
from rich.console import Console
from rich.table import Table

from .models import SearchResult


class OutputHandler:
    """终端展示及 CSV、JSON、XLSX 导出。"""

    def __init__(self):
        self.console = Console()

    def handle(self, results: List[SearchResult], output_file: Optional[str] = None):
        if not results:
            self.console.print("[bold red]未找到任何匹配结果[/bold red]")
            return
        if output_file:
            self._export_to_file(results, output_file)
        else:
            self._print_to_console(results)

    def _print_to_console(self, results: List[SearchResult]):
        table = Table(title=f"🔍 搜索结果 (共 {len(results)} 项)", show_lines=True)
        table.add_column("项目名称", style="cyan")
        table.add_column("关键字", style="magenta")
        table.add_column("文件路径:行号", style="green")
        table.add_column("代码片段", style="white")
        table.add_column("分支", style="yellow")
        for result in results:
            code = result.line_content.replace(
                result.keyword, f"[bold yellow]{result.keyword}[/bold yellow]"
            )
            table.add_row(
                result.project_name,
                result.keyword,
                f"{result.file_path}:{result.line_number}",
                code,
                result.branch,
            )
        self.console.print(table)

    def _export_to_file(self, results: List[SearchResult], output_file: str):
        data = [result.__dict__ for result in results]
        frame = pd.DataFrame(data)
        if output_file.endswith(".xlsx"):
            frame.to_excel(output_file, index=False)
        elif output_file.endswith(".csv"):
            frame.to_csv(output_file, index=False)
        elif output_file.endswith(".json"):
            with open(output_file, "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=2)
        self.console.print(f"[bold green]✅ 结果已成功导出至: {output_file}[/bold green]")

