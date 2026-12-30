# p6 · 把切分后的块写成 chunks.json（含完整 text）
import json
from pathlib import Path
from split_demo import DOCS, SEPS, split_text

Path('output').mkdir(exist_ok=True)
chunks = split_text(DOCS['退换货政策'], SEPS, 150)
json.dump([{'text': c, 'length': len(c)} for c in chunks],
          open('output/chunks.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('已写', len(chunks), '块')
