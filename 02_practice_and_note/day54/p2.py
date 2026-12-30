# p2 · 统计函数：给一个 chunks 列表返回 min / max / mean / median
import statistics
from split_demo import DOCS, SEPS, split_text

def stats(chunks):
    lens = [len(c) for c in chunks]
    return {'n': len(lens), 'min': min(lens), 'max': max(lens),
            'mean': round(statistics.mean(lens), 1), 'median': statistics.median(lens)}

print(stats(split_text(DOCS['购书规则'], SEPS, 150)))
