# 用 LangChain 版切刚写进 data/ 的同一份文档（注意 length_function=len 量的是字符）
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter

text = Path('data/购书规则.md').read_text(encoding='utf-8')
splitter = RecursiveCharacterTextSplitter(
    chunk_size=150,
    chunk_overlap=20,
    separators=['\n\n', '\n', '。', '；', '，', ' ', ''],
    keep_separator=True,
)
chunks = splitter.split_text(text)
print('块数：', len(chunks))
for i, c in enumerate(chunks, 1):
    print('[%d] %d 字：%s' %(i, len(c), c[:24].replace('\n', ' ')))
