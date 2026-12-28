# p7 · 用 RunnablePassthrough.assign 同时保留原文与长度
from langchain_core.runnables import RunnablePassthrough, RunnableLambda

pipe = RunnablePassthrough.assign(length=RunnableLambda(lambda d: len(d['text'])))
print(pipe.invoke({'text': '你好'}))
