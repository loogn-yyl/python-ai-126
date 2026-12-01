# 我的 Git 工作流

## 每天的三步
1. 改文件 → `git status --short` 看改了什么（左暂存右工作区）
2. `git add -A` → `git diff --cached` 看这次要提交什么（必看！）
3. `git commit -m "写清做了什么"` → `git pull --rebase` → `git push`

## 我的 gl 做了什么（逐行解释）
```
git add -A                    # 全部放进暂存区
git diff --cached --quiet     # 没改动就早退（空提交守卫）
git commit -m "${1:-...}"     # 提交，默认信息是日期
git pull --rebase             # 先拉远端，把我的提交接到后面
git push                      # 推上去
```
- 顺序固定：先 commit 再 rebase 再 push
- 反过来（先 pull 再 commit）会遇到「有未提交改动不能 rebase」

## 看状态
```
git status --short       左=暂存区 右=工作区
git diff                工作区 vs 暂存区
git diff --cached       暂存区 vs 最新提交
git log --oneline --graph -10
git branch -vv          看跟踪谁、领先落后几条
git log --oneline HEAD..origin/main    落后几条
```

## 分支
```
git switch -c feat-x        新建并切
git switch main             切回
git merge feat-x            合并
git branch -d feat-x        删掉（已合并的）
```

## 冲突
UU 文件 → 手工改（删掉 <<< === >>> 三行）→ `git add 文件` → `git commit`  
解不下去：`git merge --abort`

## 后悔
```
git restore 文件              丢掉工作区改动（单文件）
git restore --staged 文件     取消 add
git reset --soft HEAD~1      退一条提交，改动留暂存区
git reset --hard HEAD~1      全丢（先 git stash！）
git revert 提交号             已 push 的用这个
git reflog                   删错了来这儿找
```

## 远端
```
git remote -v
git push -u origin main      第一次要 -u
git tag -a v1.0 -m "说明"  →  git push origin v1.0   ← 别忘了推
git rebase main             接到最新 main 上（改提交号！）
```
**铁律：已 push 的分支不 rebase**

## 我踩过的坑
- .gitignore 对已跟踪文件无效 → git rm --cached
- add 之后 git diff 变空是正常的，用 --cached 看
- reset --hard 没有确认框
- 新仓库首次 push 被拒 → 远端建仓时勾了 README，先 pull --rebase
