# D026 Git 进阶笔记

## 一、push / pull / fetch
- fetch 只更新 origin/main，不动工作区
- pull = fetch + merge；  
  pull --rebase = fetch + rebase
- `git log --oneline HEAD..origin/main` → 落后几条
- `git log --oneline origin/main..HEAD` → 领先几条

## 二、rebase 的本质
- 摘下来 → 接到新底座 → 重新提交 → 提交号变了
- 实测：rebase 之前和之后，`git log --oneline` 里同一句提交信息的短哈希不一样了，文件内容没变
- 铁律：已共享的分支不 rebase（别人的本地还在旧提交上，一推就是一团乱）

## 三、tag
- 打标签：    
  `git tag -a v1.0 -m "说明"` → 打标签    
  `git push origin v1.0` → 不推等于没打
- `git ls-remote --tags origin` → 远端有没有这个标签  
  中文标签名推到远端会被转义成八进制：`v1.0-练习` 在 `git ls-remote --tags` 里显示为 `refs/tags/v1.0-\347\273\203\344\271\240`，属正常现象
- `git tag -l` → 本地有没有标签
- 删除标签（先远端后本地）：  
  `git push origin --delete v1.0` / `git push origin :refs/tags/v1.0`(--delete报错找不到时使用显式形式) → 删远端标签    
  `git tag -d v1.0`  → 删本地标签
- 覆盖标签：`git tag -f -a v1.0 -m "说明2"` + `git push -f origin v1.0`
- 查看 tag 的说明：`git tag -n`
- 从标签创建分支：`git switch -c try-tag v1.0`
- `git cat-file -t v1.0` → tag = 注释标签，commit = 轻量标签
- `git show --stat v1.0^{}` →  ^{} 剥掉标签层，直接看提交的diffstat   
  为什么不加 `^{}` 看不到文件列表：注释标签自己是一个对象，`git show` 先打印它的头部（`tag`、`Tagger`、`Date`、空行、标签说明，共 6 行），再用 `head -12` 就被这 6 行占掉一半
- `origin` 不是 git 自动创建的：只有 `git clone` 或 `git remote add` 才有。在 `~/git-lab/demo` 里 `git push origin v1.0` 直接报 `fatal: 'origin' does not appear to be a git repository` —— 那个练习仓库从没配过远端，标签只能留在本地

## 四、删除分支
- 本地删分支：   
  `git branch -d 分支名` → d 安全删除，**合并到 HEAD 或它的 upstream 才放行**；两条都不满足才拒绝    
  `git branch -D 分支名` → D 强制删除，不管有没有合并   
  若 -d 报错，先运行 `git log 分支名 --not main` 看看提交是否没用了，再决定要不要 -D
- 远程删分支：  
  `git push origin --delete 分支名`  
  `git push origin :分支名` → 古老写法
- 注意：
  1. 删分支前必须 `git switch main`
  2. `-d` 的真实判据不是「合并进 main」，是「合并进 HEAD **或** HEAD 的 upstream」。`squash`
  合并过的分支不在 `git branch --merged` 列表里（squash 生成的是新提交，原分支不是它的祖先），但只要 `refs/remotes/origin/分支名` 这个远程跟踪引用还在，`-d` 就只打一条警告然后照删
  3. 真被拒绝的时机：`git fetch --prune`（或 `git remote prune origin`）把那个远程跟踪引用清掉之后再 `-d`，这时两条判据都不成立，才会 `error: The branch ... is not fully merged`
- 恢复被删分支:   
  ```
  git reflog    # 找到被删分支的最后一次 commit
  git switch -c 恢复的分支名 <那个 commit>
  ```
- 顺手清理已合并的分支（别用 `xargs`，空输入时它仍会执行一次 `git branch -d`，报 `fatal: branch name required`）：
  ```
  git branch --merged main | grep -vE '^\*' | grep -vx 'main' | while read -r b; do git branch -d "$b"; done
  ```
  三处讲究：`grep -v 'main\|dev'` 里的 `\|` 是 GNU 扩展，BSD grep 要用 `-E 'main|dev'`；`-v 'main'` 是子串匹配，会把 `mainfix`、`domain` 一起误杀，所以排自己用 `-vx`（整行匹配）；排除当前分支用 `-vE '^\*'`
- 找「upstream 已经没了」的本地分支：`git branch -vv | grep 'gone]'`

## 五、PR 与 Squash and merge
- PR 不是权限流程，是「请别人看一眼」的机制。一个人也能开：base `main` ← compare `docs/xxx`
- 一条完整链路：  
  ```
  git switch -c docs/better-readme
  # 改文件
  git add README.md && git commit -m "docs: 补运行说明"
  git push -u origin docs/better-readme
  ```
  网页上点 Create pull request → 选 **Squash and merge** → 确认 → 删远端分支
- squash = 把 PR 里的 N 条提交压成 1 条落在 main 上，main 的历史保持一条直线，不会出现「合进去一堆 WIP 提交」
- **单提交的 PR，squash 默认用那条提交自己的信息，不是 PR 标题**。这次 PR #1 标题写的是「补运行说明」，落到 main 上的却是 `99fe11e` 那条提交的信息 —— 标题只在网页上好看，进历史的是提交信息，所以提交信息必须写准
- squash 生成的是一条新提交，原分支的提交既不是它的祖先也不在了。这就是上面第四节 `-d` 判据的由来
- 合完的收尾：  
  ```
  git fetch --prune
  git branch -vv | grep 'gone]'
  ```
- 单人项目也值得走一次 PR：它逼你把「改什么」写成一句能被别人看懂的说明

## 六、revert：撤销已经 push 的提交
- `git revert <sha>` → 造一条「反向操作」的新提交，历史保留、别人拉下来不会出事。适合已 push 的提交  
  `git reset --hard <sha>` → 直接抹掉历史，本地随便用，已 push 的会害到别人
- 一句话分工：**还没 push 用 reset，已经 push 用 revert**
- 撤销一串：`git revert --no-commit A..B` 先攒着，再一次性提交
- 有个坑：revert 一个合并提交要 `-m 1` 指定主线父提交，否则报 `commit ... is a merge but no -m option was given`

## 七、我今天犯的错
1. **`git add -A` 在子目录里执行，等于全仓库**。在 `00_portfolio/` 下 `git add -A`，把 `02_practice_and_note/day26/day26-note.md` 一起提交了（提交 `eaa153b`）。`git add .` 才只看当前目录。命令全成功、`git log` 也对，所以三天后才发现
2. **`git show --stat <tag> | head -12` 看不到文件列表**。注释标签的头部占 6 行，一截就没了。要用 `v1.0^{}` 剥掉标签层
3. **`ls -a | head -n 5` 当判据**（今天顺手修 D022 学习包时踩的）。目录里多了 `.coverage`、`.DS_Store` 之后前 5 行全变，`ls -a ~/python-learn | head -n 5` 再也证明不了「`.gitignore` 在不在」。改成按名匹配 `ls -a | grep '^\.git'`

## 八、还没弄明白的
1. **多提交的 rebase，冲突要解几次**。单个提交 rebase 一遍就完了，但学习包里那种「5 个提交 rebase 到新 main」的情况，是每个提交都可能冲突一次、逐个解，还是最后解一次就够？没有实测
2. **`git pull --rebase` 碰上工作区有未提交改动会怎样**。文档说会自动 stash 再恢复，但我没验证失败时改动还在不在
3. **Pages 生效延迟是构建队列还是 CDN 缓存**。改完 `index.html` 到线上看到新内容大约 1–2 分钟，这期间同一地址拿到的是旧的；不知道是 GitHub 在排队构建，还是构建完了但 CDN 没刷新
4. **squash 之后原分支的提交对象还在不在**。`reflog` 里能捞到，`git fsck --lost-found` 大概也能，但被 GC 的时间是从哪个时间点算的，不清楚