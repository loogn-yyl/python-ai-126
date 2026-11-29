# D026 Git 进阶笔记

## 一、push / pull / fetch
fetch 只更新 origin/main，不动工作区
pull = fetch + merge；pull --rebase = fetch + rebase
git log --oneline HEAD..origin/main   落后几条
git log --oneline origin/main..HEAD   领先几条

## 二、rebase 的本质
摘下来 → 接到新底座 → 重新提交 → 提交号变了
铁律：已共享的分支不 rebase

## 三、tag
git tag -a v1.0 -m "说明"
git push origin v1.0        ← 不推等于没打

## 四、作品集放在哪（我的决定）
选了：（A 留在子目录 / B 单开仓库）
理由：

## 五、我今天犯的错
1.

## 六、还没弄明白的
1.