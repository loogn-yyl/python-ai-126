# p1 · 给「差提示词」补上五个零件：把「帮我写个请假条」改成完整提示词
import sys
sys.path.append('../day50')
from llm_client import chat

bad = '帮我写个请假条'
good = '''角色：你是大学生，熟悉请假条的规范写法。
任务：请帮我写一份给任课老师的请假条。
背景：我今天因感冒去医院就诊，本节课需请假。
约束：语气正式、简洁，全文不超过 80 字。
格式：依次包含 标题、称呼、正文、落款（署名和日期用 ____ 占位）。
'''

for name, p in [('差提示词', bad), ('好提示词', good)]:
    text, usage, cost = chat('qwen', p, temperature=0.3, max_tokens=300)
    print('==', name, 'tokens:', usage.get('total_tokens'))
    print(text)
    print('字数（去空白）：', len(''.join(text.split())))
