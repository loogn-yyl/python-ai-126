# p5 · 把第 2 步 judge 的规则改成「severity >= 3 或 sentiment == 负面」并测试边界
def judge2(data):
    data['need_human'] = data['severity'] >= 3 or data['sentiment'] == '负面'
    return data

for d in [{'sentiment': '中性', 'severity': 3}, {'sentiment': '正面', 'severity': 1}, {'sentiment': '负面', 'severity': 2}]:
    print(judge2(dict(d))['need_human'])
