import re

def render(template, **kwargs):
    keys = set(re.findall(r'\{([a-zA-Z_][a-zA-Z0-9_]*)\}', template))
    missing = sorted(k for k in keys if k not in kwargs)
    if missing:
        raise KeyError('缺少变量：' + ', '.join(missing))
    out = template
    for k, v in kwargs.items():
        out = out.replace('{' + k + '}', str(v))
    return out

tpl = '你是{role}。只依据【资料】回答。\n【资料】\n{rules}\n【问题】\n{question}'
print(render(tpl, role='图书客服', rules='质量问题 7 天内可换。', question='书坏了能换吗？'))
try:
    render(tpl, role='图书客服')
except KeyError as e:
    print('缺变量：', e)
