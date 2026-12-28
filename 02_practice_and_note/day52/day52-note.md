# D052 · LangChain 入门与 LCEL

## 三件套各一句话
- ChatPromptTemplate：用 (角色, 模板) 列表拼消息，每条都是 f-string 模板，JSON 示例里的花括号要写两遍 {{ }}
- ChatOpenAI：OpenAI 兼容接口的统一壳，改 base_url + api_key 就能换 Qwen / DeepSeek / GLM
- OutputParser：把 AIMessage 转成想要的东西——StrOutputParser 取文本（原样返回、不去空白），JsonOutputParser 取 dict

## LCEL 速查
| 写法 | 我什么时候用 |
|---|---|
| invoke | 单条输入，最常用；输入一律是 dict |
| batch | 一批同类输入并行跑，配 max_concurrency 控并发 |
| stream | 要逐字输出、做打字机效果时 |
| RunnableLambda | 把普通 Python 函数（如 judge 规则）塞进管道 |
| RunnablePassthrough | 原样传下去；.assign() 在保留原字段的同时追加新字段 |

## 我的 chain_demo 跑出的三条结果（摘一条）
- 评论：书收到时封面折了，联系客服还没回，太失望了
- 分析 JSON：{'sentiment': '负面', 'topic': '包装', 'severity': 4, 'need_human': True}
- 回复：很抱歉给您带来不好的体验！已转交专员跟进。

## 一个坑
- 现象：ChatPromptTemplate 里写 {'sentiment': '正面'} 作示例，报 KeyError: '"sentiment"'
- 原因：每条消息都是 f-string 模板，单层花括号被当成变量名去取值
- 解决：JSON 示例的花括号写两遍：{{"sentiment": "正面"}}；跟 D051 的 {{保留}} 同一个道理
