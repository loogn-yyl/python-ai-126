# -*- coding: utf-8 -*-
"""固定种子生成「青柠书店」三张 CSV：books / customers / orders。

重跑结果逐字节一致（seed 固定）；orders 里故意留了脏数据，D046 清洗。
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 20261217
OUT = Path(__file__).resolve().parent / "data"

rng = random.Random(SEED)

# ── 1. 图书：7 类 60 本 ────────────────────────────────────────────
TITLES = {
    "计算机": ["代码里的世界", "零基础学算法", "Python 工程实践", "数据库入门课",
              "操作系统漫谈", "网络是怎样连通的", "前沿架构笔记", "数据结构的九堂课",
              "程序员的数学"],
    "文学": ["山茶花开的时候", "旧城记事", "雨落江南", "远行的船", "冬日书店",
            "纸上的星光", "风从海上来", "长街灯火", "南方来信"],
    "经管": ["小店经营课", "定价的艺术", "增长的逻辑", "管理的常识", "财务入门十二讲",
            "营销笔记", "供应链小史", "零售的细节", "个人商业模式"],
    "心理": ["情绪说明书", "习惯的力量", "认识你自己", "压力管理课", "沟通的艺术",
            "专注的练习", "幸福的常识", "决策的陷阱"],
    "童书": ["会飞的蘑菇", "小熊的秋天", "月亮邮递员", "森林运动会", "一颗星星的旅行",
            "云朵面包店", "小狐狸的雨伞", "恐龙博物馆"],
    "历史": ["一座城的记忆", "丝路散记", "明代那些事", "近代风云录", "古人生活图鉴",
            "地图上的中国", "帝国与商路", "时间的刻度"],
    "科幻": ["火星来信", "深海信号", "时间褶皱", "星环之外", "最后一个观测者",
            "量子花园", "月背基地", "平行站台", "银河邮差"],
}
CAT_PRICE = {"计算机": (59, 128), "文学": (39, 68), "经管": (45, 78), "心理": (42, 69),
             "童书": (29, 59), "历史": (52, 89), "科幻": (45, 79)}
AUTHORS = ["林知远", "周明川", "苏晚晴", "陈墨", "叶青禾", "许南乔", "沈一舟", "顾清和",
           "唐小满", "江晚照", "陆行舟", "宋清欢", "程砚秋", "夏知微", "韩松", "白露",
           "秦川", "方雨桐", "何思远", "温言", "谢云舒", "程越", "黎晓", "季白"]
PUBLISHERS = ["青柠出版社", "知行书局", "远山出版", "木棉文化", "星图出版"]

books = []
bid = 0
for cat, titles in TITLES.items():
    lo, hi = CAT_PRICE[cat]
    for t in titles:
        bid += 1
        price = round(rng.uniform(lo, hi) * 2) / 2          # 0.5 元步进
        stock = rng.randint(8, 90)
        if bid in (7, 23, 41, 56):                          # 断货
            stock = 0
        if bid in (3, 18, 33, 47, 60):                      # 高库存
            stock = rng.randint(95, 130)
        books.append({
            "book_id": bid, "title": t, "author": rng.choice(AUTHORS),
            "category": cat, "price": price,
            "publish_year": rng.randint(2019, 2026), "stock": stock,
            "publisher": rng.choice(PUBLISHERS),
        })

# ── 2. 用户：400 人 ────────────────────────────────────────────────
CITIES = ["北京", "上海", "广州", "深圳", "杭州", "成都", "武汉", "西安", "南京", "重庆"]
CITY_W = [0.17, 0.16, 0.11, 0.11, 0.09, 0.09, 0.07, 0.07, 0.07, 0.06]
LEVELS = ["普通", "银卡", "金卡"]
LEVEL_W = [0.60, 0.28, 0.12]

customers = []
for uid in range(1001, 1401):
    customers.append({
        "user_id": uid,
        "nickname": f"书友{uid}",
        "city": rng.choices(CITIES, weights=CITY_W)[0],
        "register_date": (date(2025, 1, 1) + timedelta(days=rng.randint(0, 660))).isoformat(),
        "member_level": rng.choices(LEVELS, weights=LEVEL_W)[0],
    })

# ── 3. 订单：1150 个订单，1500 行明细（每行 = 订单里的一本书）──────────
N_ORDERS, N_ROWS = 1150, 1500
MONTH_W = [0.07, 0.065, 0.075, 0.08, 0.085, 0.105, 0.09, 0.095, 0.11, 0.095, 0.13]
CAT_W = {"计算机": 0.24, "文学": 0.22, "经管": 0.16, "心理": 0.11,
         "科幻": 0.12, "童书": 0.08, "历史": 0.07}
CATS = list(CAT_W)
cat_books = {c: [b for b in books if b["category"] == c] for c in CATS}

# 下单次数分布：重度 30 人 / 中度 70 人 / 轻度 250 人 / 沉默 50 人
user_seq = []
for u in customers[:30]:                     # 重度：每人 15–34 单
    user_seq += [u] * rng.randint(15, 34)
for u in customers[30:100]:                  # 中度：每人 3–6 单
    user_seq += [u] * rng.randint(3, 6)
for u in customers[100:350]:                 # 轻度：43% 买 1 单，12% 买 2 单
    r = rng.random()
    user_seq += [u] * (2 if r < 0.12 else (1 if r < 0.55 else 0))
rng.shuffle(user_seq)
assert len(user_seq) >= N_ORDERS


def pick_book():
    cat = rng.choices(CATS, weights=[CAT_W[c] for c in CATS])[0]
    return rng.choice(cat_books[cat])


def pick_discount(month):
    if month == 11:                          # 双 11
        return rng.choices([1.0, 0.95, 0.9, 0.85, 0.8],
                           [0.30, 0.15, 0.20, 0.20, 0.15])[0]
    if month == 6:                           # 年中促
        return rng.choices([1.0, 0.95, 0.9, 0.85], [0.35, 0.20, 0.25, 0.20])[0]
    return rng.choices([1.0, 0.95, 0.9, 0.85], [0.50, 0.20, 0.18, 0.12])[0]


def make_row(head, exclude=None):
    b = pick_book()
    while b["book_id"] == exclude:          # 同一订单的两行不撞同一本书
        b = pick_book()
    d = pick_discount(head["_month"])
    q = rng.choices([1, 2, 3], [0.80, 0.15, 0.05])[0]
    return {
        "order_id": head["order_id"], "user_id": head["user_id"],
        "book_id": b["book_id"], "quantity": q,
        "unit_price": round(b["price"] * d, 2), "discount": d,
        "order_time": head["order_time"], "channel": head["channel"],
        "status": head["status"],
    }


heads = []
for i in range(1, N_ORDERS + 1):
    m = rng.choices(range(1, 12), weights=MONTH_W)[0]
    d = rng.randint(1, 28)
    hh, mm, ss = rng.randint(9, 22), rng.randint(0, 59), rng.randint(0, 59)
    heads.append({
        "order_id": f"O2026{i:04d}", "_month": m,
        "user_id": user_seq[i - 1]["user_id"],
        "order_time": f"2026-{m:02d}-{d:02d} {hh:02d}:{mm:02d}:{ss:02d}",
        "channel": rng.choices(["App", "小程序", "Web"], [0.56, 0.31, 0.13])[0],
        "status": rng.choices(["已完成", "已取消", "已退款"], [0.845, 0.075, 0.08])[0],
    })

orders = [make_row(h) for h in heads]                      # 1150 行
for idx in rng.sample(range(N_ORDERS), N_ROWS - N_ORDERS):  # 350 单多一本书
    orders.append(make_row(heads[idx], exclude=orders[idx]["book_id"]))
rng.shuffle(orders)
assert len(orders) == N_ROWS

# ── 4. 注入脏数据（D046 的清洗对象）──────────────────────────────────
pool = list(range(N_ROWS))
rng.shuffle(pool)
it = iter(pool)


def take(n):
    return [next(it) for _ in range(n)]


for i in take(6):
    orders[i]["channel"] = "APP"
for i in take(4):
    orders[i]["channel"] = "app"
for i in take(4):
    orders[i]["channel"] = " App"
for i in take(5):
    orders[i]["channel"] = "小程序 "
for i in take(3):
    orders[i]["channel"] = "WEB"
for i in take(10):                          # 末尾带空格，strip 后还原
    orders[i]["status"] = orders[i]["status"] + " "
for i in take(25):
    orders[i]["discount"] = ""
for i, bad in zip(take(4), [1.5, 0, -0.1, 0.3]):
    orders[i]["discount"] = bad
for i, bad in zip(take(4), [0, -1, 0, -2]):
    orders[i]["quantity"] = bad
for i, bad in zip(take(3), [9999.0, 0.0, -9.9]):
    orders[i]["unit_price"] = bad
for i in take(60):                          # 斜杠、无前导零、无秒
    t = orders[i]["order_time"]
    y, mo, rest = t.split("-")[0], t.split("-")[1], t.split("-")[2]
    d, hm = rest.split(" ")[0], rest.split(" ")[1][:5]
    orders[i]["order_time"] = f"{y}/{int(mo)}/{int(d)} {hm}"
for i in rng.sample(range(N_ROWS), 8):     # 8 条完全重复行
    orders.append(dict(orders[i]))
rng.shuffle(orders)

# ── 5. 写文件 ─────────────────────────────────────────────────────
OUT.mkdir(parents=True, exist_ok=True)


def write_csv(name, rows):
    with open(OUT / name, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"{name}: {len(rows)} 行")


# customers 也带一点脏：20 人城市缺失、25 人城市带前后空格
for i in rng.sample(range(400), 20):
    customers[i]["city"] = ""
for i in rng.sample([j for j in range(400) if customers[j]["city"]], 25):
    customers[i]["city"] = (" " + customers[i]["city"]) if i % 2 else (customers[i]["city"] + " ")

write_csv("books.csv", books)
write_csv("customers.csv", customers)
write_csv("orders.csv", orders)