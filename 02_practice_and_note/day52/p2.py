# p2 · 手写 Step 管道：加一步 strip 去空白，验证链名和结果（前提：先运行第 3 节的 Step / prompt_tpl / fake_model / parser）
from no3_1 import Step, prompt_tpl, fake_model, parser

strip = Step(lambda s: s.strip(), 'strip')
chain = Step(prompt_tpl, 'prompt') | Step(fake_model, 'model') | Step(parser, 'parser') | strip
print(chain.name)
print(chain.invoke({'q': '  LCEL  '}))
