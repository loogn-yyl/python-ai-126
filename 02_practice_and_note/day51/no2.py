import sys
sys.path.append('../day50')
from llm_client import chat

text, usage, cost = chat( 
    'qwen',
    '书收到时封面折了，能换吗？',
    system='你是一名青柠书店的在线客服。回答要简洁、先给结论再给依据，每次不超过两句话。',
    temperature=0.2,
)
print(text)
print('tokens:', usage.get('total_tokens'), '费用：%.6f 元' % cost)
