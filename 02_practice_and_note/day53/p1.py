# p1 · 手写 WindowMemory，max_messages=4，加 6 条后看剩哪 4 条
class WindowMemory:
    def __init__(self, max_messages=4):
        self.max_messages = max_messages
        self.messages = []
    def add(self, role, content):
        self.messages.append({'role': role, 'content': content})
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]
    def render(self):
        return '\n'.join(m['role'] + ': ' + m['content'] for m in self.messages)

mem = WindowMemory(max_messages=4)
for i in range(6):
    mem.add('user', '消息%d' % i)
print([m['content'] for m in mem.messages])
