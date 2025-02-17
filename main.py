import argparse
import excel_exporter as excel_exporter
from gitlab_client import GitLabClient
from concurrent.futures import ThreadPoolExecutor, as_completed
from logger import Logger 
import time

logger = Logger("Main")

def parse_arguments():
    parser = argparse.ArgumentParser(description="Search GitLab for a keyword and export results to Excel.")
    parser.add_argument("-u", "--giturl", required=True, help="Gitlab的地址")
    parser.add_argument("-t", "--token", required=True, help="Gitlab认证token")
    parser.add_argument("-k", "--keyword", required=True, help="检索的关键字")
    parser.add_argument("-p", "--project-id", help="Gitlab Project ID， 不指定默认搜索全局项目")
    parser.add_argument("-g", "--group-id", help="Gitlab Group ID， 不指定默认搜索全局项目")
    parser.add_argument("-o", "--output", help="输出excel文件名称")
    return parser.parse_args()

def search_gitlab(client, args):
    if args.project_id:
        return client.search_in_project(project_id=args.project_id, keyword=args.keyword)
    elif args.group_id:
        return client.search_in_group(group_id=args.group_id, keyword=args.keyword)
    else:
        all_groups = client.get_all_groups()
        results = []
        
        with ThreadPoolExecutor(max_workers=3) as executor:
            future_to_group = {executor.submit(client.search_in_group, group['id'], args.keyword): group for group in all_groups}
            for future in as_completed(future_to_group):
                    group = future_to_group[future]
                    try:
                        group_results = future.result()
                        results.extend(group_results)
                    except Exception as exc:
                        logger.error(f"Group {group['id']} generated an exception: {exc}")                     
        return results

def process_results(client, results, args):
    for result in results:
        project_details = client.get_project_details(result['project_id'])
        if args.output:
            excel_exporter.write_excel_data(result, project_details, keyword=args.keyword, file_name=args.output)
        else:
            print(f"关键字: {args.keyword}")
            print(f"项目ID: {result['project_id']}")
            print(f"项目名称: {project_details['path']}")
            print(f"项目地址: {project_details['web_url']}")
            print(f"文件名称: {result['path']}")
            print(f"代码具体地址: {project_details['web_url']}/-/blob/master/{result['path']}#L{result['startline'] + 2}")
            print(f"代码片段: {result['data']}")
            print('-' * 100)

    if args.output:
        print(f"数据已经写入Excel文件: {args.output}")

def main():
    args = parse_arguments()
    client = GitLabClient(giturl=args.giturl, token=args.token)
    results = search_gitlab(client, args)
    process_results(client, results, args)

if __name__ == "__main__":  
    main()