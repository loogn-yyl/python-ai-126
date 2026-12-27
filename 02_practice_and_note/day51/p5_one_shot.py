# p5 · 用模板 3（信息抽取）从一句话里抽 name / city / age 三个字段
import sys
sys.path.append('../day50')
from llm_client import chat
from no4 import parse_json

prompt = '''从下面文本中抽取 name / city / age 三个字段。只输出 JSON，没有的填 null。
示例输入：周明住在上海，今年 30 岁。
示例输出：{'name': '周明', 'city': '上海', 'age': 30}
现在抽取：小林住在杭州，今年 24 岁。'''
text, usage, cost = chat('qwen', prompt, temperature=0.1, max_tokens=80)
data = parse_json(text, ['name', 'city', 'age'])
print(data)
if data['name'] is None:
    raise ValueError('name 抽空了')
