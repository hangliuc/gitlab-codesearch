# GitLab代码关键字搜索工具

这是一个用于在GitLab项目中搜索特定关键字的命令行工具，可以帮助开发人员快速定位代码中的敏感信息、特定功能实现或进行代码审计。

## 功能特点

- 可以按组或项目维度进行搜索
- 支持搜索单个关键字，多个关键字
- 显示匹配的文件项目ID、项目名、项目路径、定位代码行号及代码片段
- 支持将结果导出为Excel、CSV或JSON格式
- 支持指定搜索分支
- 纯requests库实现，不依赖python-gitlab


## 使用方法

### 基本用法

按组搜索关键字：
python3 main.py --url https://git.ushareit.me --token YOUR_API_TOKEN --group 12345 --keyword "password"

按项目搜索关键字：
python3 main.py --url https://git.ushareit.me --token YOUR_API_TOKEN --project 67890 --keyword "api_key"
### 导出结果

将结果导出为Excel文件：
python3  main.py --url https://git.ushareit.me --token YOUR_API_TOKEN --group 12345 --keyword "password" --output results.xlsx
支持的导出格式有：`.xlsx`（Excel）、`.csv`（CSV）、`.json`（JSON）

## 注意事项

- 搜索大量项目可能需要较长时间
- 默认搜索主分支（通常是master）
- 确保你的API Token需要有redis_api 权限
- 频繁的API请求可能会触发GitLab的速率限制

## 解除API 速率限制

 管理中心 -- 设置 -- 网络 -- 搜索速率限制 

![描述](./images/speed_limit.png)