# p8 · 用模板 8（评分）给一段商品文案打分，输出 total 与 comment
import sys
sys.path.append('../day50')
from llm_client import chat
from no4 import parse_json

prompt = ('按以下标准打分（每项 1-5 分）：信息准确、吸引力、简洁度。'
          '输出 JSON：{"scores":{"信息准确":0、"吸引力":0、"简洁度":0},"total":0,"comment":""}。'
          '\n文案：本书是 Python 入门经典，适合零基础读者，附 100 个实例。')
text, usage, cost = chat('qwen', prompt, temperature=0.1, max_tokens=150)
data = parse_json(text, ['scores', 'total', 'comment'])
print(data)
scores = data['scores']
print('total 核对：', data['total'], 'vs 三项相加', sum(v for v in scores.values() if isinstance(v, (int, float))))
