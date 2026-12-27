# p2 · 写 render 函数，缺变量抛 KeyError（抄一遍第 7 节，改成支持 {{双花括号}} 转义）
import re

def render(template, **kwargs):
    t = template.replace('{{', '\x00').replace('}}', '\x01')
    keys = set(re.findall(r'\{([a-zA-Z_][a-zA-Z0-9_]*)\}', t))
    missing = sorted(k for k in keys if k not in kwargs)
    if missing:
        raise KeyError('缺少变量：' + ', '.join(missing))
    for k, v in kwargs.items():
        t = t.replace('{' + k + '}', str(v))
    return t.replace('\x00', '{').replace('\x01', '}')

print(render('你好 {name}, {{保留}}', name='小林'))
