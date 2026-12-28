class Step:
    def __init__(self, fn, name):
        self.fn, self.name = fn, name
    def __or__(self, other):
        return Step(lambda x: other.fn(self.fn(x)), self.name + ' -> ' + other.name)
    def invoke(self, x):
        return self.fn(x)

def prompt_tpl(d):
    return '问题：' + d['q']

def fake_model(text):
    return '答：' + text + '（模型输出）'

def parser(text):
    return text.replace('问题：', '').replace('（模型输出）', '')

chain = Step(prompt_tpl, 'prompt') | Step(fake_model, 'model') | Step(parser, 'parser')
print('链名：', chain.name)
print('结果：', chain.invoke({'q': '什么是 LCEL？'}))
