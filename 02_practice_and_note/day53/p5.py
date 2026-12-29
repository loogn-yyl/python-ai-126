# p5 · 换一个 session_id 再问「我在哪个城市」，确认它不知道
from chat_cli import chat

cfg2 = {'configurable': {'session_id': 'p5'}}
print(chat.invoke({'input': '我在哪个城市？'}, config=cfg2).content)
