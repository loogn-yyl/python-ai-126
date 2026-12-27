import json

def parse_json(text, required=None):
    t = text.strip()
    if t.startswith('```'):
        t = t.split('\n', 1)[1] if '\n' in t else t
        t = t.rsplit('```', 1)[0].strip()
    if not t.startswith('{'):
        i, j = t.find('{'), t.rfind('}')
        if i != -1 and j != -1 and j > i:
            t = t[i:j + 1]
    data = json.loads(t)
    if required:
        missing = [k for k in required if k not in data]
        if missing:
            raise ValueError('缺少字段：' + ','.join(missing))
    return data

samples = [
    '{"category": "退换", "reason": "封面折损"}',
    '```json\n{"category": "物流", "reason": "三天未发货"}\n```',
    '好的，分类结果如下：{"category": "其他", "reason": "咨询发票"} 希望有帮助',
]
for s in samples:
    print(parse_json(s, required=['category', 'reason']))
try:
    parse_json('{"category": "退换"}', required=['category', 'reason'])
except ValueError as e:
    print('校验失败：', e)
