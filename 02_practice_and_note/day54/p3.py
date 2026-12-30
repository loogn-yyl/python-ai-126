# p3 · 直方图函数：按 50 字一档打印 # 柱状图
from split_demo import DOCS, SEPS, split_text

def hist(lens, step=50):
    top = max(lens)
    for lo in range(0, top + 1, step):
        n = sum(1 for x in lens if lo <= x < lo + step)
        print('%3d-%3d %s %d' % (lo, lo + step, '#' * n, n))

hist([len(c) for c in split_text(DOCS['购书规则'], SEPS, 150)])
