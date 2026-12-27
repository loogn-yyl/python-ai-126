# p4 · 用模板 4（分类）真跑三条评论，统计三条的 category
import sys
sys.path.append('../day50')
from collections import Counter
from llm_client import chat
from no4 import parse_json

cats = ['退换', '物流', '其他']
counts = Counter()
for review in ['书封面折了', '三天还没发货', '能开发票吗']:
    prompt = ('把下面文本分类到以下类别之一：%s。只输出 JSON：'
              '{"category":"类别","reason":"15字内原因"}。\n%s') % (cats, review)
    text, usage, cost = chat('qwen', prompt, temperature=0.1, max_tokens=80)
    data = parse_json(text, ['category'])
    if data['category'] not in cats:
        print('枚举不符：', data)
    counts[data['category']] += 1
    print(review, '->', data)
print('统计：', dict(counts))
