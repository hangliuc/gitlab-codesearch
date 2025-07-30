import argparse
from search import GitLabSearchTool
from output import OutputHandler

def main():
    parser = argparse.ArgumentParser(description='GitLab代码关键字搜索工具')

    parser.add_argument('-u', '--url', required=True, default='https://git.ushareit.me', help='GitLab服务器URL')
    parser.add_argument('-t', '--token', required=True, help='GitLab API Token')
    parser.add_argument('-k', '--keywords', required=True, nargs='+', help='要搜索的关键字列表')
    parser.add_argument('-g', '--group', help='按组搜索')
    parser.add_argument('-p', '--project', type=int, help='按项目ID搜索')
    parser.add_argument('-b', '--branch', default='master', help='指定分支，默认为master')

    #输出参数
    parser.add_argument('-o', '--output', help='输出文件路径')
    parser.add_argument('-f', '--format', choices=['excel', 'csv', 'json'], default='excel', help='输出格式')
    parser.add_argument('-v', '--verbose', action='store_true', help='显示详细搜索过程')


    args = parser.parse_args()

    if not (args.group or args.project):
        parser.error('请指定 --group 或 --project 参数')

    try:
        search_tool = GitLabSearchTool(
            gitlab_url=args.url,
            token=args.token,
            branch=args.branch,
            verbose=args.verbose
        )
        
        results = []
        if args.group:
            for kw in args.keywords:
                results.extend(search_tool.search_in_group(args.group, kw))
        elif args.project:
            for kw in args.keywords:
                results.extend(search_tool.search_in_project(args.project, kw))
        
        # 输出结果
        output_handler = OutputHandler()
        output_handler.handle(results, args.output)
        
    except Exception as e:
        print(f"执行搜索时发生错误: {e}")

if __name__ == "__main__":
    main()