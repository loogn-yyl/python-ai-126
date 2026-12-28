import json

def extract(review):
    # 假模型：规则版「提取」，输出 JSON 字符串（真实版由 LLM 返回）
    if '失望' in review or '折了' in review:
        return '{"sentiment": "负面", "topic": "包装", "severity": 5}'
    if '贵' in review:
        return '{"sentiment": "中性", "topic": "价格", "severity": 2}'
    return '{"sentiment": "正面", "topic": "物流", "severity": 1}'

def judge(data):
    data['need_human'] = data['sentiment'] == '负面' and data['severity'] >= 4
    return data

def reply(data):
    if data['need_human']:
        return '非常抱歉，已转交专员跟进。'
    return '感谢反馈，期待再次光临。'

reviews = ['书收到时封面折了，太失望了', '内容不错，就是价格有点贵', '物流很快，书很新']
for r in reviews:
    step1 = json.loads(extract(r))
    step2 = judge(step1)
    step3 = reply(step2)
    print(r[:10], '->', step2, '->', step3)
