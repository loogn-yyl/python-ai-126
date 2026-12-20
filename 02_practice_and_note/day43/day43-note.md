# D043 Jupyter 与 NumPy 基础

## Notebook 三句话
- 单元格分 Code / Markdown；Shift+Enter 运行并跳下一格
- 变量住在内核里，Restart 会清空；交付前必须 Restart Kernel and Run All Cells
- 当前目录 = 启动 jupyter 的目录（Path.cwd() 看）

## ndarray vs list
- 逐元素运算：arr * 3 是每个元素乘 3；list * 3 是重复
- 类型统一：一个数组只有一种 dtype；混入 float 全部升 float64
- 连续内存：strides 说「走一步跳几个字节」；转置只改 strides

## 创建
array / zeros / ones / full / arange(不含终点) / linspace(含终点) / eye / identity / empty
默认 dtype：zeros/ones float64，arange int64

## 索引
a[行, 列]；a[:, 2] 第 3 列；a[0:2, 1:3] 子块（左闭右开）；a[:, ::-1] 倒序     
布尔：a[a > 6]；多条件 (a > 3) & (a < 10)；b[b % 2 == 0] = 0      
花式：a[[0, 2], [1, 3]] 是配对取点，不是子矩阵

## 视图 vs 副本
基本切片返回视图（shares_memory True），改它 = 改原数组     
布尔/花式索引返回副本；要独立就 .copy()      
ravel 视图 / flatten 副本

## 形状变换
reshape(总数不变，-1 自动算一个轴)；T 转置；x[:, None] 升列向量；squeeze 去长度为 1 的轴     
concatenate 拉长已有轴；stack 新开一个轴

## 踩过的坑
1. a > 3 and a < 10 → ValueError: The truth value of an array ... is ambiguous，必须写 (a > 3) & (a < 10) 且每个条件带括号
2. a.reshape(5, 2) → ValueError: cannot reshape array of size 12 into shape (5,2)，换形状元素总数不变
3. np.arange(0, 1, 0.1) 只有 10 个数、到 0.9 为止，要固定个数含终点用 linspace
