# p8 · 用假摘要函数把 10 条历史压成 1 条摘要 + 4 条最近消息，打印条数与总字数
def summarize_old(messages, keep_last=4, summarizer=None):
    if len(messages) <= keep_last + 4:
        return messages, None
    old, recent = messages[:-keep_last], messages[-keep_last:]
    if summarizer is None:
        summarizer = lambda ms: '摘要：' + '；'.join(m['content'] for m in ms if m['role'] == 'user')
    summary = summarizer(old)
    new = [{'role': 'system', 'content': summary}] + recent
    return new, summary

history = [{'role': 'user' if i % 2 == 0 else 'assistant', 'content': '第%d条内容' % i} for i in range(10)]
new, summary = summarize_old(history, keep_last=4)
print(len(new), sum(len(m['content']) for m in new), summary)
