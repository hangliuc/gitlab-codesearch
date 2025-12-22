import pandas as pd
import json
from typing import List
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from search import SearchResult

class OutputHandler:
    def __init__(self):
        self.console = Console()

    def handle(self, results: List[SearchResult], output_file: str = None):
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

        for res in results:
            # 高亮代码中的关键字
            highlighted_code = res.line_content.replace(res.keyword, f"[bold yellow]{res.keyword}[/bold yellow]")
            table.add_row(
                res.project_name,
                res.keyword,
                f"{res.file_path}:{res.line_number}",
                highlighted_code,
                res.branch
            )
        self.console.print(table)

    def _export_to_file(self, results: List[SearchResult], output_file: str):
        # 转换为普通 dict 列表供 pandas 使用
        data = [res.__dict__ for res in results]
        df = pd.DataFrame(data)
        
        if output_file.endswith('.xlsx'):
            df.to_excel(output_file, index=False)
        elif output_file.endswith('.csv'):
            df.to_csv(output_file, index=False)
        elif output_file.endswith('.json'):
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        
        self.console.print(f"[bold green]✅ 结果已成功导出至: {output_file}[/bold green]")