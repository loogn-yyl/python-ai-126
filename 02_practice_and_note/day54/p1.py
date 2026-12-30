# p1 · 把第 3 节的 split_text 改成支持 overlap（相邻块重叠 N 字符）
from split_demo import DOCS, SEPS, split_text

def add_overlap(chunks, overlap):
    if overlap <= 0 or len(chunks) <= 1:
        return chunks
    res = [chunks[0]]
    for i in range(1, len(chunks)):
        res.append(chunks[i - 1][-overlap:] + chunks[i])
    return res

chunks = split_text(DOCS['会员权益'], SEPS, 150)
ov = add_overlap(chunks, 20)
print([len(c) for c in chunks], '->', [len(c) for c in ov])
