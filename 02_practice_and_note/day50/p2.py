# p2 · 按「输入 1 元 / 输出 2 元每百万」写费用函数，算 50 次对话的钱
def cost(pin, pout, prompt_tokens, completion_tokens):
    return (prompt_tokens * pin + completion_tokens * pout) / 1_000_000

one = cost(1.0, 2.0, 800, 200)
print('一次 %.6f 元，50 次 %.4f 元' % (one, one * 50))
