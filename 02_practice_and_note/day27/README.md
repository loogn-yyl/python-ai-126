# day27 · 服务器入门与部署

三个脚本，分工不同，别混着用。

| 脚本 | 在哪跑 | 作用 | 行数 |
| --- | --- | --- | --- |
| `troubleshoot.sh` | Mac 终端 | 五层排查，**遇错即停**并打印下一步该敲的命令 | 64 |
| `deploy-check.sh` | 机器内部 | 11 项交付前体检，**跑完再汇总** | 50 |
| `deploy.sh` | Mac 终端 | 一条命令做完「同步 → 上线 → 自检」 | 17 |

前两个思路刚好相反，不能互相替代：**排错脚本要停在第一个坏掉的地方，体检脚本要把所有问题一次列完。**&#8203;

## 1. troubleshoot.sh——网页打不开时先跑这个

在 Mac 终端运行：

```bash
bash ~/python-learn/02_practice_and_note/day27/troubleshoot.sh
```