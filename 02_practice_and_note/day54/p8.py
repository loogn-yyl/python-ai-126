# p8 · 用 RecursiveCharacterTextSplitter 切同一份文档，对比手写版块数
from split_demo import DOCS, SEPS, split_text
from langchain_text_splitters import RecursiveCharacterTextSplitter

sp = RecursiveCharacterTextSplitter(chunk_size=150, chunk_overlap=0, separators=SEPS, keep_separator=True)
lc = sp.split_text(DOCS['会员权益'])
mine = split_text(DOCS['会员权益'], SEPS, 150)
print('langchain 块数:', len(lc), '手写块数:', len(mine))
print([len(c) for c in lc])
print([len(c) for c in mine])
