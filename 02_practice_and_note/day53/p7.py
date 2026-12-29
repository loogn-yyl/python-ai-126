# chat_cli.py · 命令行多轮聊天机器人（保留上下文 + 窗口记忆）
import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory

WINDOW = 12     # 最多保留最近 12 条历史消息（6 轮）
SYSTEM = '你是青柠书店的客服助手「小柠」。回答简洁、先结论后依据；不知道就说不确定。'

# 读 day50/.env 里的 Key（不依赖 python-dotenv）
env_path = os.path.join(os.path.dirname(__file__), '..', 'day50', '.env')
if os.path.exists(env_path):
    for line in open(env_path, encoding='utf-8'):
        line = line.strip()
        if line and not line.startswith('#') and '=' in line:
            k, v = line.split('=', 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

model = ChatOpenAI(
    model='qwen-plus',
    base_url='https://cn-beijing.maas.qianwenaiapi.com/compatible-mode/v1',
    api_key=os.environ['DASHSCOPE_API_KEY'],
    temperature=0.3,
)

prompt = ChatPromptTemplate.from_messages([
    ('system', SYSTEM),
    MessagesPlaceholder(variable_name='history'),
    ('human', '{input}'),
])
chain = prompt | model

store = {}

def get_history(session_id):
    if session_id not in store:
        store[session_id] = InMemoryChatMessageHistory()
    h = store[session_id]
    if len(h.messages) > WINDOW:
        h.messages = h.messages[-WINDOW:]    # 窗口记忆：只留最近 WINDOW 条 
    return h

chat = RunnableWithMessageHistory(chain, get_history,
                                  input_messages_key='input',
                                  history_messages_key='history')

def main():
    sid = 'cli'
    turns = 0
    print('小柠已上线。命令：/history 看历史，/clear 清空，/exit 退出')
    while True:
        try:
            user = input('你> ').strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not user:
            continue
        if user in ('/exit', '/quit'):
            break
        if user == '/clear':
            store.pop(sid, None)
            turns = 0
            print('（已清空历史）')
            continue
        if user == '/history':
            for m in get_history(sid).messages:
                print('  [%s] %s' % (type(m).__name__.replace('Message', ''), m.content[:60]))
            continue
        turns += 1
        if turns > 20:    # p7 · 给 chat_cli 加「轮数上限 20」：超过就提示用户 /clear
            print('（已聊 %d 轮，早期内容已被窗口裁掉，建议 /clear 重开）' % turns)
        resp = chat.invoke({'input': user}, config={'configurable': {'session_id': sid}})
        print('小柠>', resp.content)

if __name__ == '__main__':
    main()
