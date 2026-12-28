# p1 · 用 ChatPromptTemplate 写一个带 system + 两轮示例的模板
from langchain_core.prompts import ChatPromptTemplate

p = ChatPromptTemplate.from_messages([
    ('system', '你是评论分类器。'),
    ('human', '评论：物流很快'),
    ('ai', '{{"sentiment": "正面"}}'),
    ('human', '评论：{review}'),
])

for m in p.format_messages(review='封面折了'):
    print(m.type, '|', m.content)
