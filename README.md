# Python AI 应用开发 · 126天

有 C 基础，每天 4 小时，从语法到 AI 应用

在线学习包：<https://loogn-yyl.github.io/python-ai-126/>

作品集：[00_portfolio/](00_portfolio/) — 五个能直接跑的项目：命令行工具四件套 + 待办事项 API

## 目录结构

| 目录 | 内容 |
| --- | --- |
| `00_portfolio/` | 作品集 |
| `01_daily_learn/` | 学习包与配套速查表 |
| `02_practice_and_note/` | 每天的练习代码与笔记 |

## 作品集

| 项目 | 一句话 | 技术点 |
| --- | --- | --- |
| [01_contacts_v1](00_portfolio/01_contacts_v1/) | 115 行命令行通讯录，数据存 JSON | dict + 文件读写 |
| [02_contacts_v3](00_portfolio/02_contacts_v3/) | 拆成 4 个模块，20 个测试用例全绿 | 类、分层、pytest |
| [03_downloader](00_portfolio/03_downloader/) | 限流 + 失败清单 + 串行对照，3 线程比串行快 2.1 倍 | ThreadPoolExecutor、as_completed |
| [04_logtool](00_portfolio/04_logtool/) | 解析 nginx 日志，支持三种输出格式 | 正则、Counter、argparse |
| [05_todo_api](00_portfolio/05_todo_api/) | 待办事项 API：注册登录 + 待办增删改查，一条命令起全栈 | FastAPI、JWT、MySQL、Redis、Docker |