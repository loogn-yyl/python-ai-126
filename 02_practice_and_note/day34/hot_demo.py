import redis

from hot_rank import KEY, add_borrow, name_of, rank_of, top_n

redis.Redis(decode_responses=True).delete(KEY)

# 模拟 6 次借阅
for bid in [2, 2, 2, 5, 5, 3]:
    add_borrow(bid)

print("原始返回：", top_n(3))

titles = name_of([2, 3, 5])
for i, (bid, score) in enumerate(top_n(3), 1):
    print(f"{i}. {titles.get(int(bid), '未知')}  {int(score)} 次")

print("5  号排名：", rank_of(5))
print("99 号排名：", rank_of(99))
