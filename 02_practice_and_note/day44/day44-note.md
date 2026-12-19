# D044 NumPy 进阶与图像灰度化

环境：Python 3.12.16（.venv）· NumPy 2.5.5 · Pillow 13.0.0

## 广播三条规则

- 从右往左对齐
- 对应维相等，或其中一个是 1（缺失当 1）
- 为 1 的那一维被拉伸复制

| 写法 | 结果 |
|---|---|
| `(3,4) + (4,)` | ✓ `(3,4)`，每行加同一个向量 |
| `(3,4) + (3,1)` | ✓ `(3,4)`，每列加同一个数 |
| `(3,4) + (3,)` | ✗ ValueError: shapes (3,4) (3,) not aligned |
| `(3,1) + (1,4)` | ✓ `(3,4)`，外积式广播（结果全 2） |

- 想给每行加一个数：`arr[:, None]` 先变成 `(3,1)` 列向量再广播。
- `np.broadcast_to(...)` 得到的是只读视图，赋值会抛 ValueError。

## * 与 @

- `*` 逐元素相乘（同形状或可广播）；`@` 矩阵乘法：`(m,k) @ (k,n) -> (m,n)`，左行 · 右列；`.dot()` 等价于 `@`；一维 `@` 一维 = 点积
- `np.linalg.solve(A, b)` 解 `A x = b`；`np.linalg.inv(A)`、`np.linalg.det(A)`
- `np.eye(n)` 单位阵；`inv(A) @ A` 应该接近 `I`

## axis

- **axis = 被消掉的那一维**：`(3,4)` 上 `sum(axis=0)` → `(4,)` 每列；`sum(axis=1)` → `(3,)` 每行
- `keepdims=True` 保留被消掉的那一维，方便接着广播：`mean(axis=1, keepdims=True)` → `(3,1)`
- `argmax()` 展平后的下标；`argmax(axis=1)` 每行最大值的位置
- `np.median`、`np.percentile(x, 50)`
- `np.sort(arr)` 返回副本；`arr.sort()` 原地排序
- NaN 会污染 `mean`：`x.mean()` 得 `nan`，用 `np.nanmean(x)`；`np.isnan(x).sum()` 数 NaN 个数

## 随机数

- 新代码用 `rng = np.random.default_rng(seed)`；seed 任意非负整数，可复现
- `rng.integers(low, high, size)` 左闭右开（high 取不到）：`integers(1, 7)` 是掷 1–6
- `rng.random(n)` → [0,1)；`rng.normal(均值, 标准差, size)`；`rng.choice(列表, size=, p=)`；`rng.permutation(n)` 洗牌
- 同一 seed 新起的 rng 序列完全相同；不用 `np.random.seed`（旧流派 MT19937，与 `default_rng` 序列不同）

## 向量化

- 100 万元素：list 推导 0.025 s vs ndarray 0.0015 s（约 **19 倍**，本机）
- 500×500 双层 for：0.068 s vs 0.0003 s（约 **250 倍**，本机）
- 耗时随机器变，倍数量级一致；循环交给 C 层，别在 Python 里逐元素写

## 图像灰度化

- 图像 = `(H, W, 3)` uint8，值域 0–255；`arr[y, x]` 先上下后左右
- 公式 `Y = 0.299R + 0.587G + 0.114B`（BT.601，绿色权重最大）
- 向量版：`img_arr[..., :3] @ weights` → float64 `(H,W)` → `.astype(np.uint8)` 截断
  - `...` 保留前面所有维；`:3` 丢掉可能的 alpha；`@` 对 54 万个像素同时做加权和
- 循环版 vs 向量版（本机）：**0.171 s vs 0.0027 s，约 62.3 倍**
- 核对 `pixel checks`：`76 107 207 129`（`[0,0]`、`[100,100]`、`[300,650]`、`[599,899]`）
- 为什么 maxdiff 不是恒定的：0.299/0.587/0.114 在二进制里不精确，`[186,80,109]` 真值正好 115，浮点可能算成 `114.999...`，截断丢 1；探针机器 `maxdiff 1 / diffcount 687`，本机 loop vs vec 均截到 114，`maxdiff 0 / diffcount 0`；整数真值版 exact 与两者均 `maxdiff 1 / diffcount 687`（`[186 80 109]` 真值 115，浮点 114.999… → 114）
- 怎么做到逐位一致：整数权重 `to_gray_exact`：`(299R + 587G + 114B) // 1000`，全程不碰浮点，任何机器结果相同（`[186,80,109]` 恒为 115）
- 加权 vs 简单平均 `mean(axis=2)`：教材探针 maxdiff 36、54 万像素全不同（绿色感知差异明显）

## 踩过的坑

1. 浮点灰度转 uint8 是**截断**不是四舍五入，所以会出现差 1；跨机器逐位一致用整数权重 `//1000`
2. `np.random.seed(42)` 和 `default_rng(42)` 不是同一流派，老教程里 seed=42 的数字对不上是正常的
3. 本机 macOS 实测：g_loop 与 g_vec 逐位一致（maxdiff 0），因 Accelerate 的累加顺序与 Python 循环一致；以 to_gray_exact 做仲裁：exact vs loop maxdiff 1、diffcount 687，[186 80 109] 三条路径为 115 / 114 / 114