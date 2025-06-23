import pandas as pd
import json
from typing import List, Dict, Any, Optional

class OutputHandler:
    def handle(self, results: List[Dict[str, Any]], output_file: Optional[str] = None) -> None:
        """处理搜索结果输出"""
        if not results:
            print("未找到匹配结果")
            return
            
        if output_file:
            self._export_to_file(results, output_file)
        else:
            self._print_to_console(results)
    
    def _print_to_console(self, results: List[Dict[str, Any]]) -> None:
        """将结果打印到控制台"""
        print(f"找到 {len(results)} 个匹配项")
        for i, result in enumerate(results, 1):
            print(f"\n匹配项 {i}:")
            print(f"  关键字: {result['keyword']}")
            print(f"  项目ID: {result['project_id']}")
            print(f"  项目名称: {result['project_name']}")
            print(f"  项目路径: {result['project_path']}")
            print(f"  关键字所在地址: {result['keyword_line']}")
            print(f"  代码片段: {result['keyword_data']}")

    def _export_to_file(self, results: List[Dict[str, Any]], output_file: str) -> None:
        if output_file.endswith('.xlsx'):
            self._export_to_excel(results, output_file)
        elif output_file.endswith('.csv'):
            self._export_to_csv(results, output_file)
        elif output_file.endswith('.json'):
            self._export_to_json(results, output_file)
        else:
            print(f"不支持的文件格式: {output_file}")
    
    def _export_to_excel(self, results: List[Dict[str, Any]], output_file: str) -> None:
        df = pd.DataFrame(results)
        df.to_excel(output_file, index=False)
        print(f"结果已导出到 {output_file}")
    
    def _export_to_csv(self, results: List[Dict[str, Any]], output_file: str) -> None:
        df = pd.DataFrame(results)
        df.to_csv(output_file, index=False)
        print(f"结果已导出到 {output_file}")
    
    def _export_to_json(self, results: List[Dict[str, Any]], output_file: str) -> None:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"结果已导出到 {output_file}")    