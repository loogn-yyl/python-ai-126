# p5 · 把 temperature 设成 0 和 1.0 各问三次「给书店起个名字」，观察差异
from llm_client import chat

for t in (0.0, 1.5):
    names = [chat('qwen', '给书店起个名字，只输出名字，不要解释。', temperature=t, max_tokens=20)[0] for _ in range(3)]
    print('t=%.1f' % t, names)
