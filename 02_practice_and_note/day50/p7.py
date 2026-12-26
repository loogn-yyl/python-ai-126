# p7 · 三家各问一遍「用一句话解释上下文窗口」，把 token 与费用打成表格
# 先练 qwen，若练三家换成 PROVIDERS
from llm_client import chat

for name in ['qwen']:
    text, usage, cost = chat(name, '用一句话解释上下文窗口。', max_tokens=120)
    print('%-8s tokens=%-4s cost=%.6f  %s' % (name, usage.get('total_tokens'), cost, text[:30]))
