import sys
sys.path.append('../day50')
from llm_client import chat, load_env

load_env('../day50/.env')

def llm_summarize(old_messages):
    text = '\n'.join(m['role'] + ': ' + m['content'] for m in old_messages)
    prompt = '把下面这段对话压缩成 100 字以内的摘要，保留姓名、订单号、偏好等关键事实，不要评论：\n' + text
    reply, usage, cost = chat('qwen', prompt, temperature=0.2, max_tokens=200)
    return '此前对话摘要：' + reply

print(llm_summarize([{'role': 'user', 'content': '我叫小林，在杭州'}]))
