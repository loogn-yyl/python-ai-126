# D026 Git 进阶笔记

## 一、push / pull / fetch
- fetch 只更新 origin/main，不动工作区
- pull = fetch + merge；  
  pull --rebase = fetch + rebase
- `git log --oneline HEAD..origin/main` → 落后几条
- `git log --oneline origin/main..HEAD` → 领先几条

## 二、rebase 的本质
- 摘下来 → 接到新底座 → 重新提交 → 提交号变了
- 铁律：已共享的分支不 rebase

## 三、tag
- 打标签：    
  `git tag -a v1.0 -m "说明"` → 打标签    
  `git push origin v1.0` → 不推等于没打
- `git ls-remote --tags origin` → 远端有没有这个标签
- `git tag -l` → 本地有没有标签
- 删除标签（先远端后本地）：  
  `git push origin --delete v1.0` / `git push origin :refs/tags/v1.0`(--delete报错找不到时使用显式形式) → 删远端标签    
  `git tag -d v1.0`  → 删本地标签
- 覆盖标签：`git tag -f -a v1.0 -m "说明2"` + `git push -f origin v1.0`
- 查看 tag 的说明：`git tag -n`
- 从标签创建分支：`git switch -c try-tag v1.0`
- `git cat-file -t v1.0` → tag = 注释标签，commit = 轻量标签
- `git show --stat v1.0^{}` →  ^{} 剥掉标签层，直接看提交的diffstat

## 四、删除分支
- 本地删分支：   
  `git branch -d 分支名` → d 安全删除，未合并会拒绝    
  `git branch -D 分支名` → D 强制删除，不管有没有合并   
  若 -d 报错，先运行 `git log 分支名 --not main` 看看提交是否没用了，再决定要不要 -D
- 远程删分支：  
  `git push origin --delete 分支名`  
  `git push origin :分支名` → 古老写法
- 注意：删分支前必须 `git switch main`
- 恢复被删分支:   
  ```
  git reflog    # 找到被删分支的最后一次 commit
  git switch -c 恢复的分支名 <那个 commit>
  ```
- 顺手清理已合并的分支：`git branch --merged main | grep -v 'main\|dev' | xargs git branch -d`