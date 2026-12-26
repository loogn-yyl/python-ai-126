# p4 · 给 llm_client.chat 加一个 system 参数为「你只回答一个字」的调用
from llm_client import chat

text, usage, cost = chat('qwen', '中国首都是哪里？', system='你只回答一个字。', max_tokens=10)
print(text)
