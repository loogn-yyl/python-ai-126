# p3 · 写 summarize_old 的边界测试：消息数 <= keep_last+4 时不压缩
def summarize_old(messages, keep_last=4, summarizer=None):
    if len(messages) <= keep_last + 4:
        return messages, None
    old, recent = messages[:-keep_last], messages[-keep_last:]
    if summarizer is None:
        summarizer = lambda ms: '摘要：' + '；'.join(m['content'] for m in ms if m['role'] == 'user')
    summary = summarizer(old)
    new = [{'role': 'system', 'content': summary}] + recent
    return new, summary

new, summary = summarize_old([{'role': 'user', 'content': 'hi'}], keep_last=4)
print(len(new), summary)
