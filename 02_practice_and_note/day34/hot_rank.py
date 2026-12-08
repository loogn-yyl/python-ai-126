"""借阅排行榜：总榜 + 日榜 + 周榜。

运行：python hot_rank.py
前提：MySQL 里有 bookloop 库、隔壁 day33/ 下有 models.py（name_of 要用）
"""
import datetime
import sys
from pathlib import Path

import redis
from sqlalchemy import select
from sqlalchemy.orm import Session

r = redis.Redis(host="127.0.0.1", port=6379, db=0, decode_responses=True)

KEY = "book:hot"                       # 总榜（hot_demo.py 一直读它）
WEEK_KEY = "book:hot:week"             # 周榜合并结果的落地 key

def today():
    return datetime.date.today().isoformat()

def daily_key(day=None):
    """某一天的日榜 key。不传就是今天"""
    return f"book:hot:{day or today()}"

def add_borrow(book_id: int, delta: int = 1) -> float:
    """每次借阅，给这本书加分。ZINCRBY 是原子操作，并发下不会丢分数。"""
    member = str(book_id)
    r.zincrby(KEY, delta, member)
    dk = daily_key()
    score = r.zincrby(dk, delta, member)
    r.expire(dk, 8 * 86400)              # 日榜留 8 天，够合并一周还有余量
    return score

def top_n(n: int = 10, key=None):
    """取前 n 名，返回 [(book_id, 分数), ...]，分数高的在前。"""
    return r.zrange(key or KEY, 0, n - 1, desc=True, withscores=True)

def rank_of(book_id: int, key=None):
    """某个 book 的排名（从 1 开始；不存在返回 None）"""
    pos = r.zrevrank(key or KEY, str(book_id))
    return None if pos is None else pos + 1

def daily(n: int = 10, day=None):
    """某一天的日榜前 n。"""
    return top_n(n, key=daily_key(day))

def weekly(days=7, aggregate="SUM"):
    """把最近 days 天的日榜合并成周榜，返回合并后的成员数。

    aggregate="SUM" = 一周累计借阅次数；"MAX" = 一周里最高的那一天。
    """
    keys = [
        daily_key((datetime.date.today() - datetime.timedelta(days=i)).isoformat()) for i in range(days)
    ]
    r.delete(WEEK_KEY)                 # 重跑时先清掉，避免旧结果残留
    n = r.zunionstore(WEEK_KEY, keys, aggregate=aggregate)
    r.expire(WEEK_KEY, 3600)           # 周榜只缓存 1 小时
    return n

def name_of(book_ids):
    """把 book_id 换成书名，复用 day33 的 models。"""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "day33"))
    from models import Book, engine
    with Session(engine) as sess:
        rows = sess.execute(
            select(Book).where(Book.book_id.in_(book_ids))
        ).scalars().all()
        return {b.book_id: b.title for b in rows}

if __name__ == "__main__":
    # 清场，保证每次跑结果一致（不清的话分数会一直累加）
    # ★ 这会清掉今天的日榜：你要是刚手敲过 ZINCRBY，那几条分会没
    r.delete(KEY, daily_key(), WEEK_KEY)

    for bid in [2, 2, 2, 5, 5, 3]:      # 模拟 6 次借阅
        add_borrow(bid)

    titles = name_of([2, 3, 5, 6])

    print("总榜前 3：")
    for i, (bid, score) in enumerate(top_n(3), 1):
        print(f"  {i}. {titles.get(int(bid), '未知')}  {int(score)} 次")

    print("\n今日榜前 3：")
    for i, (bid, score) in enumerate(daily(3), 1):
        print(f"  {i}. {titles.get(int(bid), '未知')}  {int(score)} 次")

    print("\n5 号排名：", rank_of(5))
    print("99 号排名：", rank_of(99), "（不在榜上就是 None，不报错）")

    n = weekly()
    print(f"\n周榜合并了 {n} 个成员（只有今天有数据，所以等于日榜的成员数）")
    print("周榜前 4：", top_n(4, key=WEEK_KEY))
