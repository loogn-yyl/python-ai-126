# D046 · Pandas 进阶与数据清洗

## 体检结论（原始态 orders 1508×9）
- 缺失：discount 25 个（全表唯一缺失）
- 重复：8 行（整行 & 同单同书都是 8）
- 脏字符串：channel 8 种 / status 6 种
- 越界：discount 原始态 5 行（去重后剩 4）/ quantity 4 / unit_price 3
- order_time：str，60 条斜杠写法

## 清洗流水线（1508 → 1489，每一刀）
1. 去重 subset=["order_id","book_id"]：删 8 → 1500
2. strip + replace：channel 8→3（App 905 / 小程序 427 / Web 168）、status 6→3（已完成 1294 / 已退款 110 / 已取消 96）
3. discount 越界删 4 → fillna(1.0)（为什么填 1.0：缺失更像「这单没打折」，1.0 = 原价，不丢这单金额也不编造折扣；删 25 行会丢有效成交，填均值会凭空造折扣）
4. quantity<=0 删 4（-2 / 0 / -1 / 0）
5. unit_price 越界删 3（-9.9 / 9999.0 / 0.0）→ 1489
6. to_datetime(format="mixed") → datetime64[us]，NaT 0
7. amount = quantity*unit_price，reset_index(drop=True)     
customers.city：strip + fillna("未知")，25 种 → 11 种（缺失 20 人）     
merge：books + customers，validate="many_to_one" → 1489×21，NaN 0

## 分组统计
- groupby().agg([...]) 和 named agg 的区别：前者一次出多个统计量，列名是函数名；named agg 用 agg(名字=("列","函数")) 自己命名，一张干净的表，报表直接用
- transform 和 agg 的区别（行数）：agg 每组一行（7 类 → 7 行）；transform 把组统计量贴回原表、长度不变（1286 → 1286 行），用来做组内对比列
- pivot_table 的 fill_value / margins 各是什么：fill_value=0 把空组合填 0；margins=True 加 All 合计行/列（右下 1620 = 已完成总件数）

## apply / map / cut
- apply(axis=1) 耗时 2.9 ms vs 向量化 0.08 ms（本机，约 36 倍，结果一致 True）
- map(字典) 用来：编码 / 重命名（member_level → N 866 / S 356 / G 267）；cut 用来：连续值分箱（amount 四档 256/757/195/78；stock 断货 4 / 低库存 26 / 高库存 30）

## 口径（写进报告的假设）
- GMV = status=="已完成" 的 amount 合计：100816.70（1286 行）；全量 117063.21 含已退款 9036.68 / 已取消 7209.83，不算营收
- 折扣缺失按 1.0（原价）处理，理由：缺失更像「没用折扣」，填 1.0 不丢订单也不编造折扣

## 踩过的坑
1. 清洗前算均值被 9999 拉飞：unit_price 均值 69.1（清洗前）→ 62.58（清洗后），max 9999.0 → 121.5；顺序必须是先体检、再清洗、后统计
2. merge 的 validate 写成 one_to_one 当场 MergeError（book_id 在左表不唯一）；orders→books 用 many_to_one，merge 完先对行数（1489 → 1489）
3. 脏时间用 errors="coerce" 变 NaT 再 isna().sum() 数出来；本数据 NaT 0，说明两种格式都认出来了
4. 口径：不筛状态 amount 合计 117063.21，只算已完成 100816.7；算指标前先想哪些行不该算
5. 去重键用业务定义 (order_id, book_id)，不是整行；本数据两者都是 8 行（脏值是整行复制），keep="first" / "last" 都删 8 行
6. 越界折扣体检数到 5 行、清洗第 3 步只剩 4 行：重复的 0.0 那条在第 1 步去重时已消掉
