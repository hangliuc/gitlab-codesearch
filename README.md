# GitLab 代码关键字搜索工具 

这是一个的 GitLab 代码审计与关键字搜索工具。它支持**多线程并发搜索**、**多分支自动切换**以及**富文本终端输出**，旨在帮助开发人员和安全审计人员快速定位多个项目中的敏感信息或特定代码逻辑。

## 🌟 核心功能

* **多分支联动**：默认同时搜索 `master` 和 `main` 分支，确保覆盖不同仓库的默认命名习惯。
* **高性能并发**：通过 `ThreadPoolExecutor` 支持跨项目、跨关键字并行搜索，极大提升扫描效率。
* **富文本美化**：使用 `rich` 库生成带颜色的表格，并自动高亮代码片段中的匹配关键字。
* **健壮性增强**：内置 `tenacity` 自动重试机制，并能智能处理 GitLab API 的 `429 (Too Many Requests)` 速率限制。
* **多格式导出**：支持将搜索结果导出为 `.xlsx` (Excel)、`.csv` 或 `.json` 文件。

## 🎯 应用场景

本工具用于**已获授权**的内部代码审计、泄露排查和配置治理。典型使用场景包括：

1. **云上访问密钥排查**：在 AWS、华为云、阿里云等相关项目中检索疑似硬编码的 Access Key / Secret Key（AKSK），核实是否应迁移至密钥管理服务或 CI/CD 变量。
2. **服务连接配置梳理**：定位 S3、MySQL、Redis 等服务的地址、连接串、端口及相关配置，支持环境迁移、资产盘点和过期配置清理。
3. **敏感配置审计**：检查代码、配置文件和部署清单中是否意外提交 Token、密码、证书路径或第三方服务凭据。
4. **基础设施配置定位**：检索 Kubernetes、监控、消息队列、对象存储等配置引用，辅助故障排查和变更影响分析。

示例：在授权的 Group 中检索常见配置字段，并导出结果供后续核查：

```bash
gitlab-codesearch -u https://gitlab.example.com -t YOUR_TOKEN -g 123 \
  -k "AWS_ACCESS_KEY_ID" "access_key" "s3://" "redis://" "mysql://" \
  -o config-audit.xlsx
```

> 搜索结果可能包含敏感信息。请仅在获授权范围内使用，并将导出文件按敏感数据妥善保存、处理和清理。

## 📦 依赖安装

在运行工具前，请确保安装以下 Python 第三方库：

```bash
pip3 install .
```

开发时可使用 `pip3 install -e .`；依赖和命令行入口统一由 `pyproject.toml` 管理。

## 🚀 使用方法

### 1. 按组搜索 (最常用)
搜索指定分组（Group）及其所有子组下项目的 `master` 和 `main` 分支：
```bash
gitlab-codesearch -u https://gitlab.example.com -t YOUR_TOKEN -g 123 -k "password" "api_key"
```

### 2. 按项目搜索

搜索指定项目的 `master` 和 `main` 分支：
```bash
gitlab-codesearch -u https://gitlab.example.com -t YOUR_TOKEN -p 456 -k "password" "api_key"
```

### 3. 指定搜索分支
搜索指定项目的自定义分支（默认 `master` 和 `main`）：
```bash
gitlab-codesearch -u https://gitlab.example.com -t YOUR_TOKEN -p 456 -b feature-branch -k "password" "api_key"
```

## 🛠 参数说明

| 短参数 | 长参数 | 描述 | 默认值 |
| :--- | :--- | :--- | :--- |
| `-u` | `--url` | GitLab 服务器 URL (例如: `https://gitlab.com`) | - |
| `-t` | `--token` | GitLab API Private Token (需具备 `read_api` 权限) | - |
| `-k` | `--keywords` | 要搜索的关键字列表，支持同时输入多个关键字 | - |
| `-g` | `--group` | GitLab 分组 ID (按组搜索时必填) | - |
| `-p` | `--project` | 单个项目 ID (按特定项目搜索时使用) | - |
| `-b` | `--branch` | 搜索的目标分支列表，支持指定多个分支进行扫描 | `master main` |
| `-o` | `--output` | 导出文件路径 (支持扩展名: `.xlsx`, `.csv`, `.json`) | 默认终端展示 |
| `-v` | `--verbose` | 开启详细模式，显示搜索过程中的调试信息与速率限制提醒 | `False` |


## ⚠️ 注意事项
1. 权限要求：确保你的 API Token 具有 read_api 或 api 权限。

2. 速率限制：如果遇到 API 限制，工具会自动休眠并重试。你也可以在 GitLab 管理后台调高搜索频率限制。
![image.png](./images/speed_limit.png)
1. 并发调节：默认并发数为 10，如需扫描极大规模的 Group，请在 `src/gitlab_codesearch/search.py` 中调整 `max_workers` 参数。

## 📁 项目结构

```text
src/gitlab_codesearch/
├── cli.py       # 命令行参数和流程编排
├── client.py    # GitLab API 请求、重试、分页
├── search.py    # 项目/分组搜索与并发调度
├── output.py    # 终端展示和文件导出
└── models.py    # 数据模型
tests/           # 自动化测试
pyproject.toml   # 项目元数据、依赖和命令行入口
```

仍兼容旧命令：`python3 main.py ...`。
