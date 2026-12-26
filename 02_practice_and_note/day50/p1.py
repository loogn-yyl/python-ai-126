# p1 · 估算一条提示词的 token 数（中文按 1、英文按 1/4）
def rough_tokens(text):
    cjk = sum(1 for ch in text if '\u4e00' <= ch <= '\u9fff')
    other = len(text) - cjk
    return int(cjk * 1.0 + other / 4 + 0.5)

print(rough_tokens('Python 是一门简洁的语言。'))
