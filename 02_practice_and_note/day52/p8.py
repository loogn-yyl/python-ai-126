# p8 · 把 chain_demo 的第 3 步换成「按 sentiment 选三种模板」（提示：用 RunnableLambda 分支）
from chain_demo import extractor, judge
from langchain_core.runnables import RunnableLambda

def pick_reply(data):
    a = data['analysis']
    if a['need_human']:
        return '非常抱歉，已转交专员跟进。'
    if a['sentiment'] == '正面':
        return '感谢认可，期待再次光临！'
    return '感谢反馈，我们会持续改进。'

chain2 = (
    {'analysis': extractor, 'review': lambda x: x['review']}
    | RunnableLambda(judge)
    | RunnableLambda(pick_reply)
)

for r in ['物流很快，书很新', '内容不错，就是价格有点贵', '书收到时封面折了，联系客服还没回，太失望了']:
    print(r[:12], '->', chain2.invoke({'review': r}))
