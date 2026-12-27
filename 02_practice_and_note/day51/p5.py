# p5 · 用模板 3（信息抽取）从一句话里抽 name / city / age 三个字段
import sys
sys.path.append('../day50')
from llm_client import chat
from no4 import parse_json

prompt = '从下面文本中抽取 name / city / age 三个字段。只输出 JSON，没有的填 null。\n小林住在杭州，今年 24 岁。'
text, usage, cost = chat('qwen', prompt, temperature=0.1, max_tokens=80)
print(parse_json(text, ['name', 'city', 'age']))
