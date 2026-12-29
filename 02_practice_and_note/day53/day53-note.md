# D053 · LangChain Memory 与多轮对话

## 一句话说清「记忆」
- 记忆的本质：LLM 无状态，每次调用前把历史消息拼进 messages 重发一遍，调用后把本轮问答写回存储；不是模型记住了，是我们在读写
- 为什么越聊越贵：每轮都把之前所有历史重发，输入 token 随轮数线性涨，还占上下文窗口

## 三种策略对比（自己话）
| 策略 | 保留 | 丢掉 | 适合 |
|---|---|---|---|
| 全量 | 全部历史 | 不丢，但越聊越贵、最终超窗 | 短对话（<10 轮） |
| 窗口 | 最近 N 条 | 更早的细节全丢 | 闲聊、客服 |
| 摘要 | 旧历史压成一段摘要 + 最近 N 条原文 | 早期原话的细节，压缩不可逆 | 长对话、要记住姓名/订单号 |

## chat_cli 验收记录
- 第 2 轮答出名字：是（「你叫小林」）
- 聊 7 轮后 /history 条数：12（≤12，最早的「我叫小林」已被裁掉）
- /clear 后还知道名字吗：否（打印「（已清空历史）」，再问回「不确定」）
- 另测：重启进程后直接问名字也回「不确定」——内存 store 随进程消失，持久化要换 Redis / SQL
- 真实对话已贴到 transcript.md

## 四个坑
- 旧 Memory 类：0.x 的 ConversationBufferMemory 在 1.x 已移除；现在用 RunnableWithMessageHistory + InMemoryChatMessageHistory，两者在 1.9.7 上都已标废弃（2.0 移除）但仍可用，新方向是 LangGraph 短期记忆
- session_id：invoke 必须带 config={'configurable': {'session_id': ...}}，漏了报 ValueError；它是多用户隔离的唯一键
- 历史无限长：会变慢、变贵、超窗；在 get_history 里 h.messages[-WINDOW:] 裁剪，窗口 12 条 = 6 轮
- 摘要丢信息：摘要不可逆，提示词要点名保留姓名、订单号；关键事实落库，不靠模型记
