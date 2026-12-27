# p3 · 给 parse_json 加「枚举校验」：category 必须在「退换 / 物流 / 其他」里
from no4 import parse_json

def parse_enum(text, field, allowed):
    data = parse_json(text, required=[field])
    if data[field] not in allowed:
        raise ValueError('%s=%r 不在枚举里' % (field, data[field]))
    return data

print(parse_enum('{"category": "退换"}', 'category', ['退换', '物流', '其他']))
try:
    print(parse_enum('{"category": "投诉"}', 'category', ['退换', '物流', '其他']))
except ValueError as e:
    print('校验失败：', e)
