#  2026-12 查得（元 / 百万 token）：flash 输入 1 输出 2；pro 输入 3 输出 6；GLM-4-Flash 免费

PRICES = {
    'deepseek-v4-flash': (1.0, 2.0),
    'deepseek-v4-pro':   (3.0, 6.0),
    'glm-4-flash-250414':(0.0, 0.0),
}

def rough_tokens(text):
    cjk = sum(1 for ch in text if '\u4e00' <= ch <= '\u9fff')
    other = len(text) - cjk
    return int(cjk * 1.0 + other / 4 + 0.5)

def cost(model, prompt_tokens, completion_tokens):
    pin, pout = PRICES[model]
    return (prompt_tokens * pin + completion_tokens * pout) / 1_000_000

q = '用一句话解释什么是 Token，以及它和计费的关系。'
print('输入估算 token：', rough_tokens(q))
print('一次问答（输入 60 / 输出 120）：%.6f 元' % cost('deepseek-v4-flash', 60, 120))
print('同样 1000 次问答：%.2f 元' % (cost('deepseek-v4-flash', 60, 120) * 1000))
print('换成 pro：%.2f 元' % (cost('deepseek-v4-pro', 60, 120) * 1000))
