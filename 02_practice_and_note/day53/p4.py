# p4 · 用 chat_cli 的逻辑跑两轮：第一轮说名字，第二轮问名字（把 config 写对）
from chat_cli import chat

cfg = {'configurable': {'session_id': 'p4'}}
print(chat.invoke({'input': '我叫阿青，在杭州。'}, config=cfg).content)
print(chat.invoke({'input': '我在哪个城市？'}, config=cfg).content)
