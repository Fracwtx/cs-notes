---
search: false
prev: false
next: false
outline: false
---

# 实验 B　检验集合、边链和索引的约定

[回到附录 B](../appendix-structures.md#sec-b-7)　·　[下载 structures.py](https://raw.githubusercontent.com/Fracwtx/cs-notes/main/docs/compiler/labs/structures.py)

用 Python 3.9 或更新版本执行 `python3 -B structures.py`。只依赖标准库，请保留断言。

## B.1 先试着让错误暴露

把程序复制到临时目录再改。删掉 `__contains__` 的最后一次相等检查。仅做“刚插入就查询”容易误判实现正确，试着预测 `erase(2)` 后第一次断言会发生什么。恢复原程序，再把 `locate` 遇到墓碑的分支改成立刻返回缺失。键 13 本该在哪一格被找到？

## B.2 用另一种表示做参照

程序应输出以下一行。

```text
OK: 4096 pairs, 20000 updates, 512 graphs, 4950 periods, IR and bindings
```

6 个元素产生 64 个子集，两两组合检查有序归并、位运算和内置集合。归并用只向右走的下标模拟链表游标。双数组集合另与内置集合逐次对照，随机种子固定，整字边界和空全集单验。3 个节点含自环有 9 种有向端点对，枚举所有子集，非空时再复制第一条边，按插入流逆序过滤出预期的两组边链。

对 2 到 100 的每个表长，按所有非零步长生成探查序列，比对不同位置数和周期。定长探查另测满表、全墓碑和墓碑后的同名键。最后还原自测中的树、绕行访问次序和作用域。符号表用字典重建可见绑定索引，记录列只演示行号与字段的关系。程序检验语义，没有测量链表的缓存表现或散列的平均速度。

## B.3 完整源码

<<< @/compiler/labs/structures.py
