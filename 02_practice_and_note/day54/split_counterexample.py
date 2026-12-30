# 按固定长度硬切的反例（对照看差别）
from split_demo import DOCS

text = DOCS['购书规则']
hard = [text[i:i + 150] for i in range(0, len(text), 150)]
for c in hard:
    print(len(c), c[-12:].replace('\n', ' '), '||', c[:12].replace('\n', ' '))
