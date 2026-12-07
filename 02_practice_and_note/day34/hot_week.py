import datetime

import redis

r = redis.Redis(decode_responses=True)

# 模拟过去 7 天每天的借阅次数：{book_id: 次数}
# 下标 0 = 今天，6 = 六天前
DAILY = [
    {2: 3, 3: 1, 5: 2},
    {2: 5, 3: 2, 5: 1, 6: 1},
    {2: 2, 3: 4, 6: 2},
    {2: 1, 5: 3},
    {2: 4, 3: 1, 5: 1, 6: 1},
    {3: 2, 5: 2},
    {2: 2, 3: 1, 6: 6},
]

today = datetime.date.today()
keys = []
for days_ago, counts in enumerate(DAILY):
    day = (today - datetime.timedelta(days=days_ago)).isoformat()
    key = f"book:hot:{day}"
    r.delete(key)                       # 重跑时先清掉，避免分数叠加
    for bid, times in counts.items():
        r.zincrby(key, times, str(bid))
    r.expire(key, 8 * 86400)            # 8 天后自动消失
    keys.append(key)

print("7 个日榜:", [k.replace("book:hot:", "") for k in keys])

# 合并成周榜
r.delete("book:hot:week")
n = r.zunionstore("book:hot:week", keys, aggregate="SUM")
r.expire("book:hot:week", 3600)          # 周榜只缓存 1 小时
print("ZUNIONSTORE 返回:", n)
print("周榜 SUM:", r.zrange("book:hot:week", 0, 3, desc=True, withscores=True))

# 换成 MAX 看差别
r.delete("book:hot:week:max")
r.zunionstore("book:hot:week:max", keys, aggregate="MAX")
r.expire("book:hot:week:max", 3600)
print("周榜 MAX:", r.zrange("book:hot:week:max", 0, 3, desc=True, withscores=True))
