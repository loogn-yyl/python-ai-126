# p4 · 写 load_md：返回 {page_content, metadata} 字典列表
from pathlib import Path

def load_md(path):
    return [{'page_content': Path(path).read_text(encoding='utf-8'),
             'metadata': {'source': Path(path).name}}]

print(load_md('data/购书规则.md')[0]['metadata'])
