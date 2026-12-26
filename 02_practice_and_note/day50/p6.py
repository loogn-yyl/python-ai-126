# p6 · 用 try/except 区分 401、429 与其他错误（提示：RuntimeError 消息里有状态码）
from llm_client import chat

try:
    print(chat('qwen', '你好', max_tokens=20)[0])
except RuntimeError as e:
    msg = str(e)
    if '401' in msg:
        print('Key 错了，检查 .env')
    elif '429' in msg:
        print('限流了，稍后再试')
    else:
        print('其他错误：', msg[:80])
