# Linux 速查（我的版本）

## wc —— word count
| 选项 | 含义 | 用途 |
| --- | --- | --- |
| -l | lines，换行符个数 | 数文件行数 |
| -w | words，空白分隔的词数 | 数词数 |
| -c | bytes，字节数 | 等于文件真实体积，相当于 `ls -l` 的第五列 |
| -m | chars，字符数 | 受 **locale** 影响，一个汉字算 1 |
| -L | 最长一行的显示宽度（列数） | Tab 补到 8 的倍数、中文占 2 列；macOS 也支持（`wc -L /etc/hosts` → 56）|
| (无) | 同时输出 l、w、c 三列 | 默认行为 | 

**注意：** `wc -l` 在最后一行没有换行符时则不计入，而且多文件时会带 total 行，此时用 `wc -l | tr -d ' '`

## du（= disk usage 磁盘占用） VS df（= disk free 磁盘剩余）
- du 常用选项
| 选项 | 作用 |
| --- | --- |
| -h | 人类可读（K/M/G） |
| -s | 只给总计，不列子目录 |
| -d 1 | 只下钻一层（GNU 写法 --max-depth=1）|
| -a | 连文件也列，不只目录 |
| -x | 不跨文件系统，跳过挂载点和 /proc |
| -c | 末尾加一行总计 |
| -k / -m | 强制 KB / MB 单位 |
| -L | 跟随符号链接（默认不跟随）|

**最常用的一条**，按大小排序：`du -xhd1 ~/python-learn | sort -h`

- df 常用选项
| 选项 | 作用 |
| --- | --- |
| -h | 人类可读 |
| -H | 1000 进制（和 Finder 的 GB 口径一致）|
| -i | 看 inode 使用率，不看块 |
| -a | 连 0 块的伪文件系统一起列 |
| -P | POSIX 格式，脚本里用这个更稳 |

| 想做什么 | GNU Linux | macOS / BSD |
| --- | --- | --- |
| 显示文件系统类型那一列 | df -T | 没有对应项，得用 mount |
| 只看某种类型 | df -t ext4 | df -T apfs |
| 排除某种类型 | df -x tmpfs | df -t devfs |

**最实用的五条：**
```
df -h
du -xhd1 ~ | sort -h | tail -15
du -sh ~/python-learn
df -ih
du -sh ~/.Trash ~/Library/Caches
```

## grep —— g 是 global（对全文所有行），re 是正则，p 是 print —— 搜文件内容
- grep [选项] 模式 [文件名...]（GNU 下选项可混排；**macOS/BSD 必须全写在模式之前**，否则被当成文件名；模式后面一律当文件名）
  **常用找文件**
  ```
  grep -rn "关键词" .                      # 内容搜索（代码必带 -rn）
  grep -rn --include="*.py" "TODO" .      # 限定文件类型（GNU 专有，macOS 不支持）
  grep -v " 200 " access.log              # 反选（排错第一招）
  ```

- 选项（短选项可以合并）：
  1. 匹配方式：
  | 选项 | 作用 |
  | --- | --- |
  | -i | 忽略大小写 |
  | -v | 反选，输出不匹配的行 |
  | -w | 全词匹配（cat 不会命中 concatenate）|
  | -x | 整行匹配，不是部分包含 |
  | -F | 固定字符串，不解释正则 |
  | -E | 扩展正则（ERE） |
  | -P | PCRE，GNU 才有，macOS 不支持 |

  2. 搜索范围：
  | 选项 | 作用 |
  | --- | --- |
  | -r | 递归目录 |
  | -R | 递归并跟随所有符号链接 |
  | --include='*.py' | 只搜匹配的文件（GNU 扩展，BSD 不支持）|
  | --exclude-dir=.git | 跳过目录（同上） |

  3. 输出形式：
  | 选项 | 作用 |
  | --- | --- |
  | -n | 带行号 |
  | -c | 只给匹配行数 |
  | -l | 只给有匹配的文件名 |
  | -L | 只给没有匹配的文件名 |
  | -o | 只输出匹配到的那一段，不输出整行 |
  | -q | 静默，只看退出码 |

  4. 上下文：
  | 选项 | 作用 |
  | --- | --- |
  | -A 3 | 匹配行后 3 行 |
  | -B 3 | 匹配行前 3 行 |
  | -C 3 | 前后各 3 行 |

- 模式：
  -e —— 显式划出模式   
  -F —— 找字面文本  
  默认、-E、-P —— 正则表达（只认 `^ $ . * [ ]` 这六个）   
  **注意：** 其余正则必须前面加 **-E** ，否则就会按文本查找，如：`grep -E 'ab+' 文件名`

- 退出码：
  | 码 | 含义 |
  | --- | --- |
  | 0 | 找到匹配 |
  | 1 | 没找到 |
  | 2 | 出错（文件不存在、正则写错）|

## find —— 搜文件本身
- find 起点 条件 动作
  1. 起点：从哪个目录开始找
     ① 起点可省略，代表当前目录 `.`
     ② 起点是递归下钻的，可以用 `-maxdepth 数字` 限定递归层数
  2. 条件：筛选规则
  3. 动作：拿到结果干什么    
     ① 不写默认 `-print` ，直接打印路径    
     ② `-ls` —— 带详细信息，相当于结果跑一次 `ls -l`  
     ③ `-exec` —— 执行命令，`-exec 命令 {} \;`，{} 代表当前文件路径，结尾用 \;（每个文件跑一次）或者 +（一批一起跑）  
     ④ `-delete` —— 边找边删   
     ⑤ `-print0` —— 文件名带空格时使用

- 常用：
  ```
  find . -name "*.py"                     按名字
  find . -type d                          只要目录
  find . -name "*.log" -mtime -1          一天内改过的
  find . -size +50M                       大于 50M
  find . -print0 | xargs -0 命令            文件名带空格时必用
  ```

- 条件列表
  | 条件 | 意义 |  
  | --- | --- |
  | `-name / -iname 通配符`  | 找名字（前者区分大小写，后者不区分），**通配符** 必须加引号 |
  | `-type f/d/l` 和 `-empty` | 按类型（普通文件 / 目录 / 符号链接 / 空文件或空目录） |
  | `-mtime -/+天数` 和 `-mmin -/+分钟数` 和 `-newer 文件名` | 按时间，`-` 表示「之内」，`+` 表示 「之前」 |
  | `-size -/+数字c（字节）/k/M/G` | 按大小 |
  | `-perm``-user` | 按权限和属主 |
  | `-maxdepth``-mindepth` | 按深度 |
  | 空格（AND）、`-o`（OR）、`! `(取反) | 组合条件 |

## 统计（一条管道通吃）
`awk '{print $N}' f | sort | uniq -c | sort -rn | head`
**N = 你要统计的那一列；uniq 前必须 sort**

`awk '模式 { 动作 }' 文件` 
- 把行拆成字段再算，自动按空白（或 -F 指定的分隔符）把每行切开，$1 是第一列、$2 是第二列、$NF 取最后一列；$0 是整行，NR 是当前第几行（只有 END 块里的 NR 才等于总行数），NF 是这行有几个字段
- 模式不写就是“每行都算”，动作不写就是 print $0（打印整行）。但 `awk '{}' f` 是空动作块、什么都不打印，要等价于 cat 得写 `awk '1' f` 或 `awk '{print}' f`

## 权限
```
chmod 755 目录/脚本      rwxr-xr-x
chmod 644 普通文件       rw-r--r--
chmod 600 私钥           rw-------
chown -R www-data:www-data 目录
sudo -u www-data test -r 文件      「那个用户到底读不读得到」
```
**删文件看的是【目录】的 w 位，不是文件的**

## 管道
| 命令 | 意义 |
| --- | --- |
| cmd > f | 覆盖 |
| cmd >> f | 追加（循环里默认用这个）|
| cmd 2> f | 只收报错 |
| cmd > f 2>&1 | 全收（顺序不能反）|
| cmd \| tee f | 既存又看 |
| set -o pipefail | 管道里任一失败就算失败 |
| set -e | 命令失败就退出 |
| set -u | 用未定义变量就报错 |

## 打包
```
tar -czf out.tar.gz 目录/
tar -tzf out.tar.gz                # 先看内容再解
tar -xzf out.tar.gz -C /目标/
tar -czf out.tar.gz --exclude="*.log" 目录/
```

## 进程与服务
| 命令 | 意义 |
| --- | --- |
| ps aux \| grep 名字 | 查进程 |
| lsof -i :8080 | 谁占了端口 |
| systemctl status / start / restart / enable 服务 | 服务状态与开关 |
| journalctl -u 服务 -n 30 | 服务日志 |
| du -sh * \| sort -h | 谁占空间 |
| df -h | 磁盘剩多少 |

## 排错第一反应
[x] 报 Permission denied → ls -l 看属主 + ls -ld 看上级目录 x 位
[x] 报 command not found → which -a 名字，看 PATH
[x] 报 illegal option    → BSD 与 GNU 差异，换参数或装 GNU 版
[x] 命令无声失败         → echo $? 看退出码，别只看输出

## 我这周实际踩的
1. `for line in $(cat f)` 逐行读，按空格也切；要用 `while IFS= read -r`
2. `sed -i` 生成了一个怪名字文件 → BSD sed 的 `-i` 必须跟备份后缀，Mac 上写 `sed -i ''`；`\?` 在粘贴时容易丢，跨平台一律用 `perl -i -pe`
3. `if [[ $fail -eq 0]]` 报 `syntax error near unexpected token` → `[[ ]]` 里每个词之间都要有空格，写成 `0 ]]`；`bash -n 脚本` 能一次抓全所有语法错
4. `ss -lntp` 的 users 列是空的 → `-p` 不加 `sudo` 等于没加，普通用户读不到别人进程的 fd
5. `systemctl is-active ssh` 显示 `inactive` 不一定是坏了 → ssh 常由 `ssh.socket` 激活，以 `ss -lnt` 里有 22 才算数
6. `df -T` 报 `option requires an argument`、`awk -W version` 报 `unknown option -W ignored` → BSD 与 GNU 同名不同义：macOS 的 `df -T` 要参数（筛选），`awk` 版本得用 `--version`