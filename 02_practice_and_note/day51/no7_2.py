import re
import sys

sys.path.append('../day50')
from llm_client import chat

def render(template, **kwargs):
    keys = set(re.findall(r'\{([a-zA-Z_][a-zA-Z0-9_]*)\}', template))
    missing = sorted(k for k in keys if k not in kwargs)
    if missing:
        raise KeyError('缺少变量：' + ', '.join(missing))
    out = template
    for k, v in kwargs.items():
        out = out.replace('{' + k + '}', str(v))
    return out

tpl = '''你是{role}。只依据【资料】回答；资料里没有就说「规则里没有」。
【资料】
{rules}
【问题】
{question}'''
prompt = render(tpl, role='青柠书店客服',
                rules='1. 签收 7 天内，书有质量问题可换货。\n2. 满 59 元包邮。',
                question='书坏了能换吗？')
text, usage, cost = chat('qwen', prompt, temperature=0.2, max_tokens=200)
print(text)
print('tokens:', usage.get('total_tokens'), '费用：%.6f 元' % cost)
