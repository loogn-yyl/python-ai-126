# chain_demo.py · 提取 → 判断 → 生成（LangChain 1.x LCEL）
import json
import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser, StrOutputParser
from langchain_core.runnables import RunnableLambda

model = ChatOpenAI(
    model='qwen-plus',
    base_url='https://cn-beijing.maas.qianwenaiapi.com/compatible-mode/v1',
    api_key=os.environ['DASHSCOPE_API_KEY'],
    temperature=0.1,
)

# 第 1 步：提取（模型 → JSON）
extract_prompt = ChatPromptTemplate.from_messages([
    ('system', '你是评论信息抽取器。只输出 JSON，不要解释。字段：sentiment(正面/负面/中性)、topic(物流/包装/内容/价格/其他)、severity(1-5 整数)。'),
    ('human', '{review}'),
])
extractor = extract_prompt | model | JsonOutputParser()

# 第 2 步：判断（纯 Python 规则，不用模型）
def judge(data):
    a = data['analysis']
    a['need_human'] = a.get('sentiment') == '负面' and int(a.get('severity', 0)) >= 4
    return {'review': data['review'], 'analysis': a}

# 第 3 步：生成回复（模型 → 文本）
reply_prompt = ChatPromptTemplate.from_messages([
    ('system', '你是青柠书店客服。先共情再给处理方案，不超过 60 字；need_human 为 true 时说「已转交专员跟进」。'),
    ('human', '评论：{review}\n分析结果：{analysis}'),
])
replier = reply_prompt | model | StrOutputParser()

# 拼成一条链：提取 → 判断 → 生成
# 第一段 dict：extractor 吃原评论产出 analysis，同时把 review 原样带下去
chain = (
    {'analysis': extractor, 'review': lambda x: x['review']}
    | RunnableLambda(judge)
    | {'reply': replier, 'analysis': lambda x: x['analysis']}
)

if __name__ == '__main__':
    reviews = [
        '书收到时封面折了，联系客服还没回，太失望了',
        '内容不错，就是价格有点贵',
        '物流很快，书很新，下次还来',
    ]
    results = chain.batch([{'review': r} for r in reviews])
    for r, res in zip(reviews, results):
        print('评论:', r[:20])
        print('  分析:', res['analysis'])
        print('  回复:', res['reply'])
    json.dump(results, open('review.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
