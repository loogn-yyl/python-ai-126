def backoff_delays(max_retries=4):
    # 第 1 次失败等 1 秒，第 2 次 2 秒，第 3 次 4 秒……上限 30 秒
    return [min(2 ** i, 30) for i in range(max_retries)]

def cost(pin, pout, prompt_tokens, completion_tokens):
    return (prompt_tokens * pin + completion_tokens * pout) / 1_000_000

print('重试等待序列：', backoff_delays(4))
print('一次 1.2k 输入 + 300 输出（deepseek-flash）：%.6f 元' % cost(1.0, 2.0, 1200, 300))
print('同一问换成 pro（3 / 6）：%.6f 元' % cost(3.0, 6.0, 1200, 300))
print('100 次同样的调用，flash 总计：%.4f 元' % (cost(1.0, 2.0, 1200, 300) * 100))
