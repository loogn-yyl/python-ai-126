# D049 · 里程碑 1 检查

## 三个作品 · 项目卡

### ① CLI 小工具（命令行工具四件套）
- 一句话：四个纯标准库命令行小工具，覆盖通讯录管理、限流下载、nginx 日志分析
- 技术栈：Python 标准库（argparse / json / re / Counter / ThreadPoolExecutor）+ pytest
- 关键决策 / 难点：通讯录 v3 拆 4 个模块做类分层、20 个用例；下载器限流 + 失败清单 + 串行对照（3 线程比串行快 2.1 倍）；日志用正则解析、三种输出格式
- 可验证产出：`00_portfolio/01_contacts_v1/`、`02_contacts_v3/`、`03_downloader/`、`04_logtool/` 各自 README + 代码
- 一个数字：115 行（v1）/ 20 个用例全绿（v3）/ 快 2.1 倍（下载器）

### ② todo-api
- 一句话：FastAPI + MySQL + Redis + Docker 的待办事项接口，一条命令起全栈
- 技术栈：FastAPI、SQLAlchemy、Pydantic、JWT（HTTPBearer）、MySQL、Redis、Docker Compose
- 关键决策 / 难点：user_id 只从 token 取、越权返回 404 不暴露存在性；Redis 提交成功后再删缓存；分层（路由 → 服务 → 模型）；容器内主机名 db:3306 与宿主机 3308 两个地址别混
- 可验证产出：README 启动命令 `docker compose up -d --build`；接口文档 `http://localhost:8000/docs`；截图 `02_practice_and_note/day42/todo-api/docs/` 4 张
- 一个数字：8 个接口；3 个 pytest 用例

### ③ 青柠书店问答机器人
- 一句话：把 6 节购书规则做成 RAG 客服机器人，Coze 与 Dify 双平台各搭一遍
- 技术栈：Coze（TRAE 轻量版）、Dify 1.21（Docker Compose，16 容器）、Ollama（qwen3:8b + bge-m3）、知识库 / 工作流 / API
- 关键决策 / 难点（提示词约束 / 分段 / 变量）：分段标识符 `\n` → 36 块、改 `##` → 7 块（标题与正文同块）；向量索引 Top1 0.71，经济倒排对同义改写「书坏了能换吗」0 命中；qwen3 开「启用推理标签分离」后答案不再带 `<think>`、24.4s → 12.3s；提示词第 2 条兜住「查不到」
- 可验证产出：Coze 链接（公开可见，有效期「永久」）：https://code-lite.trae.cn/web-sdk/7722328696480333866 ；Dify WebApp（本机）：http://localhost:8080/chat/Vo7kQGMVCvRKxvp0 ；API：`POST http://localhost:8080/v1/workflows/run`
- 一个数字：8 题两平台各答对 8/8

### ＋ 青柠书店销售分析（数据背景）
- 一句话：1,508 行订单明细清洗成 1,489 × 21 宽表，输出 5 条业务结论
- 关键数字：GMV 100,816.70 元 / 984 单 / 客单价 102.46 元 / 复购率 58.7%；Web 取消率 9.0%（App 5.5%）；历史退款率 14.1%（心理 6.4%）
- 产出：`02_practice_and_note/day47/day47.ipynb`、`output/monthly_gmv.png`、`day47-note.md`

## 缺口清单（每个作品缺什么、什么时候补）
| 作品 | 缺什么 | 怎么补 | 截止 |
|---|---|---|---|
| 简历 | 个人信息（姓名 / 城市 / 手机 / 邮箱 / 教育经历）与 PDF 导出均未做 | 按本人决定：推迟到 126 天学习结束、真正写简历时再补信息并导出 PDF | 126 天结束写简历时 |
| 问答机器人 | Dify WebApp 仅本机 `localhost:8080`，外部打不开 | 作品集放笔记与截图；对外演示用 Coze 公开链接 | 已处理 |
| todo-api | 未收入 `00_portfolio/`，作品集页用相对链接指向 `02_practice_and_note/day42/todo-api` | 视需要搬进 `00_portfolio/05_todo_api/` | 第 8 周内 |
| 三个作品 | 3 分钟演示未录屏 | 录一条：CLI 敲三条命令 / todo-api 一行启动 + curl / Coze 问两个问题 | 投递前 |

## 作品集与简历
- 作品集地址：https://loogn-yyl.github.io/python-ai-126/00_portfolio/
- 简历 PDF：本阶段不导出（按本人决定，126 天学习结束后真正写简历时再导出 PDF、补个人信息）
- 简历 v0.1 抬头用 GitHub 用户名 `loogn-yyl`，联系方式只留 GitHub
- 我删掉的「没做过 / 不敢被问」的句子：模板里的「处理 25 条缺失」改成「25 个缺失折扣按 1.0 填充」；没写压测 req/s；没写教育经历；没用「精通」
- 下一版简历（v0.2）要加的项目：D050 起自己用 Python 调大模型 API 的项目

## 里程碑 1 十条自查
- [x] ① 三个作品各有一张项目卡（含一句话 / 技术栈 / 关键决策 / 可验证产出 / 一个数字）
- [ ] ② 每个作品 3 分钟演示：能口头说，尚未录屏（进缺口清单）
- [x] ③ todo-api README 有是什么 + 一行启动 + 4 张截图
- [x] ④ Coze 链接公开可对话（永久）；Dify 本机 WebApp 与 curl API 已通
- [x] ⑤ `00_portfolio/index.html` 无占位、已 push，Pages 地址可访问（待提交后最终确认）
- [x] ⑥ 项目卡数字与 day47 / day48 实测一致（抽：100,816.70 / 0.71 / 58.7% / 12.3s）
- [ ] ⑦ 简历 v0.1 写完（Markdown）；导出 PDF 与个人信息按决定推迟到 126 天结束时做
- [x] ⑧ 简历没有「精通」、没有没做过的技术；每个数字能说出口径
- [x] ⑨ 本笔记写完（三张项目卡 + 缺口清单 + 作品集与简历）
- [x] ⑩ 仓库三个目录都在、根 `index.html` 未动
