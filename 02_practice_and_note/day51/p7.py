# p7 · 把模板 1 的规则换成「订单规则」，问两个问题：一个能答、一个不能答
import sys, re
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

rules = '1. 满 59 元包邮。\n2. 签收 7 天内质量问题可换货。'
for q in ['满多少包邮？', '支持货到付款吗？']:
    text, usage, cost = chat('qwen', render(tpl, role='客服', rules=rules, question=q), temperature=0.2, max_tokens=120)
    print(q, '->', text)
