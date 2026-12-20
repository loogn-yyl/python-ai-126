# D045 · Pandas 入门与十组筛选查询

环境：Python 3.12.16（.venv）· pandas 3.1.2

## 三张表（原始态）
- books 60×8 / customers 400×5 / orders 1508×9（1150 张订单 + 350 张第二本书 + 8 条重复行）
- orders 是明细表：一行 = 某人在某单里买了某本书

## 两种容器
- Series = 值 + index；DataFrame = 共享 index 的多个 Series
- df["列"] → Series；df[["列1","列2"]] → DataFrame
- dtypes：pandas 3 起字符串列显示 `str`（不再是 `object`），price 是 `float64`，book_id / publish_year / stock 是 `int64`

## 选数据（各写一句自己的话）
- loc：按标签（index 名）取，切片**包含**右端点 —— `books.loc[0:2, "title"]` 得 3 本
- iloc：按位置（整数下标）取，切片**不包含**右端点 —— `books.iloc[0:2, 0]` 只得到 `[1, 2]`
- at / iat：只取单个值，写法分别跟 loc / iloc 一样
- `set_index("title")` 之后索引变成书名，可以用 `idx.loc["银河邮差", "price"]` → 64.0
- 布尔过滤：多个条件用 `&` / `|` / `~` 连接，每个条件要**加括号**；Series 不能直接用 and / or
- `df["title"]` 是 Series，`df[["title"]]` 是 DataFrame；`df["title", "price"]` 会 KeyError

## 三种糖
- isin：判断一列的值在不在给定清单里（多选一）；如 `orders["status"].str.strip().isin(["已取消", "已退款"])` → 210 行
- between：数值是否落在区间内，两端默认都含（`inclusive="both"`），想不含某端改 `inclusive="left"` / `"right"`；如 `books["price"].between(50, 80)`
- str.contains：字符串是否包含某个子串，默认按正则（`regex=True`），含 `.` `*` `(` 等特殊字符要传 `regex=False`；如 `books["title"].str.contains("数据")` → 2 本；同族还有 `startswith` / `endswith`
- query()：把条件写成字符串，直接用列名和 `and / or / not`，不用反复写 `df["列"]`，外部变量用 `@变量`；条件一长串的时候最可读，返回的行序还是原表顺序

## 十组查询里的三个发现
1. orders 第 0 行 unit_price 就是 -9.9（读取层照单全收）
2. status 有 10 条末尾带空格，isin 208 vs strip 后 210，差在哪：用 `map(repr).value_counts()` 才看得见 —— `'已完成 '` 8 条、`'已退款 '` 1 条、`'已取消 '` 1 条；带空格的值命不中 `isin(["已取消", "已退款"])`，少的 2 条正好是 `'已退款 '` 和 `'已取消 '`，另外 8 条是「已完成」本来就不该算；strip 后是 1298 / 112 / 98，合计 1508
3. nlargest 遇到并列（quantity 全表最大 3 共 76 行）：`nlargest` 默认 `keep="first"`，并列时按原表出现顺序取前几行，换一份行序不同的同数据结果就变；要可复现就写成显式多列排序 + 唯一 tie-breaker：`sort_values(["quantity", "unit_price", "order_id"], ascending=[False, False, True]).head(10)`，把 order_id 放最后保底

## 踩过的坑（报错原文 / 现象）
1. 链式赋值 `b2[b2["stock"] == 0]["price"] = 0`：弹 `ChainedAssignmentError: A value is being set on a copy of a DataFrame or Series through chained assignment...`，改完值没变 `[66.5, 55.0, 54.0, 71.5]`；换成 `b3.loc[b3["stock"] == 0, "price"] = 0` 才真改到，`[0.0, 0.0, 0.0, 0.0]`
2. 运算符优先级：`orders["discount"] < 0.9 & orders["quantity"] >= 2` 报 `TypeError: Cannot perform 'rand_' with a dtyped [int64] array and scalar of type [bool]` —— `&` 比 `<` 先算；加括号 `(orders["discount"] < 0.9) & (orders["quantity"] >= 2)`。另外 Series 上用 `and` 会报 `ValueError: The truth value of a Series is ambiguous. Use a.empty, a.item(), a.any() or a.all().`
3. NaN 比较：`discount < 0.9` 是 233 行，`>= 0.9` 是 1250 行，233 + 1250 = 1483，比 1508 少 25 —— 缺失的 25 条两边都不算；要确认非空用 `notna()` / `isna()`
4. `books["title", "price"]` 报 `KeyError: ('title', 'price')`，多列要双括号
5. 字符串列 `["order_id"].sum()` 是拼接不是计数，得到 37 个订单号首尾相接的 333 字符长串；数行用 `len(df)` 或 `df.shape[0]`
6. 日期混合格式：有 60 条是 `2026/8/28 09:36` 斜杠写法，直接 `pd.to_datetime(orders["order_time"])` 报 ValueError，要加 `format="mixed"`；转完 dtype 是 `datetime64[us]`，之后才能用 `.dt.year` / `.dt.month`
7. 肉眼看不见的差异：channel 原始 8 种写法（`'App'` 893 / `'小程序'` 428 / `'Web'` 165 / `'APP'` 6 / `'小程序 '` 5 / `' App'` 4 / `'app'` 4 / `'WEB'` 3），strip 后剩 6 种；customers 的城市有 25 条带前后空格、20 条缺失，直接 isin 四个一线城市 192 人，strip 后 205 人
8. `to_csv` 不写 `index=False`，表头会多一个前导逗号：`,book_id,title,...`