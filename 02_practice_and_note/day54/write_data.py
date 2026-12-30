from pathlib import Path
from split_demo import DOCS

Path('data').mkdir(exist_ok=True)
for name, text in DOCS.items():
    (Path('data') / (name + '.md')).write_text(text, encoding='utf-8')
print('已写入 data/:', sorted(p.name for p in Path('data').glob('*.md')))
