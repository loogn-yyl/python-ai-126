# p8 · 写一个多轮 messages 的调用：system + 两轮 user/assistant + 新问题
import os, requests

key = os.environ['DASHSCOPE_API_KEY']
messages = [
    {'role': 'system', 'content': '你是一个简洁的中文助手。'},
    {'role': 'user', 'content': '我叫小林，在学 Python。'},
    {'role': 'assistant', 'content': '你好，小林！'},
    {'role': 'user', 'content': '我叫什么名字？'},
]
r = requests.post(
    "https://cn-beijing.maas.qianwenaiapi.com/compatible-mode/v1/chat/completions",
    headers={"Authorization": "Bearer" + key, "Content-Type": "application/json"},
    json={"model": "qwen-plus", "messages": messages, "max_tokens": 50},
    timeout=60,
)
print(r.json()['choices'][0]['message']['content'])
