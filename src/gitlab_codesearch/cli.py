import argparse

from .output import OutputHandler
from .search import GitLabSearchTool


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="GitLab 高级代码搜索工具")
    parser.add_argument(
        "-u",
        "--url",
        required=True,
        help="GitLab 服务器 URL（如 git.example.com 或 https://git.example.com）",
    )
    parser.add_argument("-t", "--token", required=True, help="GitLab API Token")
    parser.add_argument("-k", "--keywords", required=True, nargs="+", help="关键字列表")
    parser.add_argument("-g", "--group", help="按组搜索 ID")
    parser.add_argument("-p", "--project", type=int, help="按单个项目 ID 搜索")
    parser.add_argument(
        "-b",
        "--branch",
        nargs="+",
        default=["master", "main"],
        help="搜索分支，可指定多个 (默认: master main)",
    )
    parser.add_argument("-o", "--output", help="输出路径 (.xlsx/.csv/.json)")
    parser.add_argument("-v", "--verbose", action="store_true", help="显示详细调试信息")
    return parser


def main():
    args = build_parser().parse_args()
    if not (args.group or args.project):
        raise SystemExit("必须指定 --group 或 --project")

    output_handler = OutputHandler()
    all_results = []
    try:
        for branch in args.branch:
            if args.verbose:
                print(f"\n🚀 正在搜索分支: {branch}.....")
            search_tool = GitLabSearchTool(args.url, args.token, branch, args.verbose)
            if args.project:
                for keyword in args.keywords:
                    all_results.extend(search_tool.search_in_project(args.project, keyword))
            else:
                all_results.extend(search_tool.search_in_group(args.group, args.keywords))
        output_handler.handle(all_results, args.output)
    except Exception as exc:
        print(f"\n❌ 程序运行出错: {exc}")

