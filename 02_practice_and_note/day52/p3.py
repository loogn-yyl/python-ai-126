# p3 · 用 RunnableLambda 写一个「长度超过 20 字就截断」的函数并拼接
from langchain_core.runnables import RunnableLambda

cut = RunnableLambda(lambda s: s[:20] + '…' if len(s) > 20 else s)
s = '这是一段很长很长很长很长很长很长很长很长的文本'
print(len(s), '->', cut.invoke(s))
print(len('短文本'), '->', cut.invoke('短文本'))
