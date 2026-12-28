import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser

def get_model(provider='qwen', temperature=0.2):
    if provider == 'qwen':
        return ChatOpenAI(
            model='qwen-plus',
            base_url='https://cn-beijing.maas.qianwenaiapi.com/compatible-mode/v1',
            api_key=os.environ['DASHSCOPE_API_KEY'],
            temperature=temperature
        )
    raise ValueError('未知平台：' + provider)

model = get_model('qwen')

prompt = ChatPromptTemplate.from_messages([
    ('system', '你是一名{role}，回答简洁，先结论后依据。'),
    ('human', '{question}'),
])
messages = prompt.format_messages(role='图书客服', question='书坏了能换吗？')
print(messages[0].content)

print(StrOutputParser().parse('  你好  '))
print(JsonOutputParser().parse('{"category": "退换", "reason": "封面折损"}'))

chain = prompt | model | StrOutputParser()
print(chain.invoke({'role': '图书客服', 'question': '满多少包邮？'}))
