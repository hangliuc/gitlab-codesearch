## 使用方法

```
python main.py -u <giturl> -t <token> -k <keyword> [-p <project-id>] [-g <group-id>] [-o <output-file>]

```

- `-u`：GitLab的地址
- `-t`：GitLab认证token
- `-k`：检索的关键字
- `-p`：GitLab项目ID，不指定搜索全局（可选）
- `-g`：GitLab组ID，不指定搜索全局（可选）
- `-o`：输出Excel文件名称，不指定控制台输出（可选）
- `-h`：查看帮助信息

⚠️ 默认搜索主分支（master、main...）

## gitlab 认证 token

需要授予read_api 权限

![描述](./images/token.png)




## 解除gitlab查询速率限制

 管理中心 -- 设置 -- 网络 -- 搜索速率限制 

![描述](./images/speed_limit.png)

## 项目参考

https://github.com/eryajf/gitlabCodeSearch