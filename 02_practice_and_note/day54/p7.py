# p7 · 对比 chunk_size=100 与 400 的块数、平均长度
import statistics
from split_demo import DOCS, SEPS, split_text

def stats(chunks):
    lens = [len(c) for c in chunks]
    return {'n': len(lens), 'min': min(lens), 'max': max(lens),
            'mean': round(statistics.mean(lens), 1), 'median': statistics.median(lens)}

for size in (100, 400):
    cs = split_text(DOCS['会员权益'], SEPS, size)
    print(size, stats(cs))
