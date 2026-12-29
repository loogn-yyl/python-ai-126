class WindowMemory:
    def __init__(self, max_messages=6):
        self.max_messages = max_messages
        self.messages = []
    def add(self, role, content):
        self.messages.append({'role': role, 'content': content})
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]
    def render(self):
        return '\n'.join(m['role'] + ': ' + m['content'] for m in self.messages)

mem = WindowMemory(max_messages=6)
pairs = [('user', '我叫小林'), ('assistant', '你好小林'),
         ('user', '我在学 Python'), ('assistant', '很棒'),
         ('user', '今天学 Memory'), ('assistant', '记忆就是重发历史'),
         ('user', '我叫什么？')]
for role, content in pairs:
    mem.add(role, content)
print('保留条数：', len(mem.messages), '/ 总轮次条数：', len(pairs))
print(mem.render())
