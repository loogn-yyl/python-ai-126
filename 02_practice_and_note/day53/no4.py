import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory

model = ChatOpenAI(
    model='qwen-plus',
    base_url='https://cn-beijing.maas.qianwenaiapi.com/compatible-mode/v1',
    api_key=os.environ['DASHSCOPE_API_KEY'],
    temperature=0.3,
)

prompt = ChatPromptTemplate.from_messages([
    ('system', '你是一个简洁的中文助手。'),
    MessagesPlaceholder(variable_name='history'),
    ('human', '{input}'),
])
chain = prompt | model

store = {}
def get_history(session_id):
    if session_id not in store:
        store[session_id] = InMemoryChatMessageHistory()
    return store[session_id]

chat = RunnableWithMessageHistory(chain, get_history,
                                  input_messages_key='input',
                                  history_messages_key='history')
cfg = {'configurable': {'session_id': 'demo'}}
print(chat.invoke({'input': '我叫小林，在学 Python。'}, config=cfg).content)
print(chat.invoke({'input': '我叫什么名字'}, config=cfg).content)
