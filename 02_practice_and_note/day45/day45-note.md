# D045 · Pandas 入门与十组筛选查询

## 三张表（原始态）
- books 60×8 / customers 400×5 / orders 1508×9（1150 张订单 + 350 张第二本书 + 8 条重复行）
- orders 是明细表：一行 = 某人在某单里买了某本书

## 两种容器
- Series = 值 + index；DataFrame = 共享 index 的多个 Series
- df["列"] → Series；df[["列1","列2"]] → DataFrame

## 选数据（各写一句自己的话）
- loc：按标签，切片______右端点
- iloc：按位置，切片______右端点
- 布尔过滤：多个条件用____ / ____ / ____ 连接，每个条件要______

## 三种糖
- isin / between / str.contains 各自用来做什么：
- query() 适合什么时候用：

## 十组查询里的三个发现
1. orders 第 0 行 unit_price 就是 -9.9（读取层照单全收）
2. status 有 10 条末尾带空格，isin 208 vs strip 后 210，差在哪：
3. nlargest 遇到并列（quantity 全表最大 3 共 76 行），我打算怎么保证可复现：

## 踩过的坑（报错原文 / 现象）
