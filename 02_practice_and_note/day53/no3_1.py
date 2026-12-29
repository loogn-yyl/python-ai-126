def summarize_old(messages, keep_last=4, summarizer=None):
    if len(messages) <= keep_last + 4:
        return messages, None
    old, recent = messages[:-keep_last], messages[-keep_last:]
    if summarizer is None:
        summarizer = lambda ms: '摘要：' + '；'.join(m['content'] for m in ms if m['role'] == 'user')
    summary = summarizer(old)
    new = [{'role': 'system', 'content': summary}] + recent
    return new, summary

history = [{'role': 'user', 'content': '我叫小林，在杭州'}, {'role': 'assistant', 'content': '你好小林'},
           {'role': 'user', 'content': '我买了《Python 工程实践》'}, {'role': 'assistant', 'content': '好的'},
           {'role': 'user', 'content': '书封面折了'}, {'role': 'assistant', 'content': '抱歉，可换货'},
           {'role': 'user', 'content': '怎么换？'}, {'role': 'assistant', 'content': '7 天内联系客服'},
           {'role': 'user', 'content': '那怎么联系？'}, {'role': 'assistant', 'content': '订单页点在线客服'}]
before_chars = sum(len(m['content']) for m in history) 
new, summary = summarize_old(history, keep_last=4)
after_chars = sum(len(m['content']) for m in new)
print('压缩前：', len(history), '条 /', before_chars, '字')
print('压缩后：', len(new), '条 /', after_chars, '字')
print('摘要：', summary)
print('第一条：', new[0])
