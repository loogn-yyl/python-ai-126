# p4 · 用 batch 一次分类三条评论（max_concurrency=2；前提：extractor 已按第 4 节定义）
from chain_demo import extractor

reviews = ['物流很快', '封面折了', '有点贵']
results = extractor.batch([{'review': r} for r in reviews], {'max_concurrency': 2})
for r, res in zip(reviews, results):
    print(r, res)
