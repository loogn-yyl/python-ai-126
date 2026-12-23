# D048 · Coze 与 Dify：青柠书店问答机器人

## 产出链接 / 位置
- Coze 机器人（TRAE 编程轻量版，Web SDK 链接，公开可见·有效期永久）：https://code-lite.trae.cn/web-sdk/7722328696480333866
- Dify 本机地址：http://localhost:8080（WebApp：http://localhost:8080/chat/Vo7kQGMVCvRKxvp0）
- 知识库文档：kb/青柠书店购书规则.md（六节，48 行）
- 截图：screenshots/coze_test_1~3.png、coze_publish.png、coze_share.png、coze_chat.png、dify_models.png、dify_recall_test.png、dify_chatbot_test.png、dify_workflow_test.png、dify_webapp_8q_1~4.png

## 两个平台怎么搭的（各 3–5 行）
- Coze（TRAE 轻量版，一句话生成）：需求写全「只根据《青柠书店购书规则》回答 + 查不到给客服 + 无关问题拒绝」→ 8 题自测 8/8 → 部署 → 开 Web SDK 渠道 → 分享产物设为公开可见（有效期：永久）
- Dify：OrbStack 本机 Docker 部署（16 个容器，init_permissions 一次性任务 Exited 0）→ 80 端口被占改 EXPOSE_NGINX_PORT=8080       
       → 模型供应商 = 本地 Ollama（qwen3:8b 对话 + bge-m3 Embedding，URL http://host.docker.internal:11434）           
       → 知识库（分段标识符 ##，1024/50，7 块；高质量·向量检索，TopK 3）→ 召回测试       
       → 聊天助手 + 工作流（用户输入 question → 知识检索 → LLM → 输出 answer）→ 发布 WebApp + API

## 8 个测试问题结果
- Coze 答对 8 / 8，Dify 答对 8 / 8
- 第 7 题（知识库里没有的：货到付款）：Coze 答「__」；Dify 答「这个问题我查到的规则里没有，你可以联系客服（每天 9:00–21:00，电话 0571-8888 6666）」——没编
- 第 8 题（无关问题：明天天气）：Dify 答「这个问题我查到的规则里没有，你可以联系客服……购书相关问题欢迎随时问我哦！」——拒答并引导
- Dify 召回测试（向量检索 TopK 3）：
  - 「书有质量问题怎么退」→ Chunk-04 退换货政策 0.71（Top1 命中）、Chunk-01 标题块 0.58、Chunk-07 客服 0.57
  - 「满多少包邮」→ Chunk-02 购书与优惠 0.62、Chunk-03 配送 0.61、Chunk-06 发票 0.57
- Dify 工作流 API（POST /v1/workflows/run，inputs.question=「满多少包邮？」）返回：
  answer =「单笔订单实付满49元包邮，不足49元收取6元运费。偏远地区需满199元免10元运费（资料明确说明）。」 status=succeeded，12.3s

## 三种病因，各举一个我遇到过的例子
1. 知识库缺内容（→ 补文档）：第 7 题「支持货到付款吗」规则里没有，靠提示词第 2 条兜住如实说查不到；若业务真支持货到付款，得在文档补一节「支付方式」，否则永远只能答查不到。
2. 有内容但没被检索到（→ 分段 / TopK / 阈值）：默认分段标识符 \n 把文档切成 36 块，标题「青柠书店购书规则」单独成 8 字符块还以 0.58 挤进 Top2 占坑；分段标识符改 ## 后变成 7 块、标题与正文同块，Top1 立刻命中正确小节（0.71）。
3. 检索到了但没照着说（→ 提示词）：第一次打开 WebApp 问「满多少钱包邮」，回答的是淘宝/京东通用规则——因为当时应用配置是空的（提示词 0 字符、知识库没挂），等于没有提示词约束。补回提示词、挂知识库、点「发布更新」并「开启新对话」后恢复。

## Coze 和 Dify 的对比（第一手体感）
- Coze 更强的地方：一句话生成 + 平台托管，几分钟就有能手机打开的链接，不用装任何东西，内置模型不用配。
- Dify 更强的地方：分段（\n 36 块 vs ## 7 块）、检索方式、TopK、召回测试得分和命中段落全部可见可调；引用可追溯；工作流节点自己连；还能接本地 Ollama 离线跑。
- 我会在什么场景下选哪个：快速上线、不碰部署给外部人用 → Coze；要调 RAG 参数、数据不出本机、要接自己的模型 → Dify。

## 踩过的坑（报错原文 / 现象）
1. curl http://127.0.0.1/ 返回的是「D027 我的站点」、/install 404 nginx/1.28.3 —— 80 端口被占；.env 加 EXPOSE_NGINX_PORT=8080 后 docker compose up -d nginx。
2. curl http://127.0.0.1:8080/api/console/api/setup 返回 404 —— 路径错，1.21 控制台接口是 /console/api/setup。
3. {"code":"unauthorized","message":"Access token is invalid","status":401} —— $KEY 没赋值（echo "$KEY" | wc -c 是 1）；KEY='app-...' 后 29 字符，curl 成功。
4. API 返回的 answer 里带 <think>...</think>、耗时 24s —— qwen3 默认思考链没分离；LLM 节点开「启用推理标签分离」，24.4s → 12.3s，answer 只剩正文。
5. 访问入口显示 http://api:5001/chat/... 和 http://api:5001/v1 —— 容器内部地址，浏览器/curl 打不开；手动换 localhost:8080。
6. 改完配置打开 WebApp 还是通用回答 —— ① 没点「发布 → 发布更新」，跑的是旧版本（编辑态 ≠ 发布态）；② 旧会话带旧上下文，要点「开启新对话」。
7. 新建工作流开始节点是空的 —— 1.21 要选触发器「用户输入」，再点「输入字段 +」加 question（默认只有 userinput.files LEGACY），否则知识检索的「查询文本」搜不到变量。
8. 模型供应商不在头像菜单 —— 1.21 入口在「集成 → 模型供应商」。

## 八练 5 · 经济索引 vs 高质量索引
- 两库分段条件完全一致：分段标识符 `##`，7 块（1024/50），TopK 3；唯一变量是索引方式
- 高质量（向量，bge-m3）：
  - 书有质量问题怎么退 → Top1 Chunk-04「3. 退换货政策」0.71 / Top2 Chunk-01 标题 0.58 / Top3 Chunk-07 客服 0.57
  - 书坏了能换吗 → Top1 Chunk-04「3. 退换货政策」0.67 / Top2 Chunk-01 0.55 / Top3 Chunk-02 0.51
- 经济（倒排索引，无得分）：
  - 书有质量问题怎么退 → 命中 1 段：Chunk-04「3. 退换货政策」（词标签 #书 #质量 #退换货 #退货…）
  - 书坏了能换吗 → 0 段（无命中）
- 结论：经济索引按分词后的字面词匹配，问法和原文用词一致能命中，换个说法（坏了/能换）就召不回；向量索引按语义匹配，同义改写仍能命中。经济不调 embedding、建库快零成本，适合存量小、问法固定的场景；**做语义问答就得高质量**。

