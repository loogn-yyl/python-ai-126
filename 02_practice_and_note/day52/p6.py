# p6 · StrOutputParser 只取文本、不去空白：直接 startswith 会 False，strip 后才是 True
from langchain_core.output_parsers import StrOutputParser

text = StrOutputParser().parse('  非常抱歉给您带来不便  ')
print(text.startswith('非常抱歉'))
print(text.strip().startswith('非常抱歉'))
