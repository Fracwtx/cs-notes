---
search: false
prev: false
next: false
outline: false
---

# 实验 6　从同一棵树出发

[回到第 6 章](../04-intermediate-representations.md#sec-6-9)　·　[下载源码](https://raw.githubusercontent.com/Fracwtx/cs-notes/main/docs/compiler/labs/ir.py)

用 Python 3 在脚本所在目录执行 `python3 ir.py`。三棵输入树分别出自第 6.1 节、第 6.2 节和自测 2。每棵树枚举两个变量各从 −4 到 4 的 81 种赋值，逐一比较树解释、栈机和 DAG 顺序求值。第二棵树应有 6 个不同结点，只有 3 个运算结点。

构图器用首行号给块命名，`0` 代表退出。第 6 行只去第 9 行，输出中应出现 `3: {9}`。若误加顺落边，集合会多出 7。没有把异常、延迟槽或运行时目标推断放进这个构图器。

最后将循环的结果与闭式含义对照。$x<4$ 时累加 $x+1$ 到 4，否则不加。脚本用整数序列求和作独立判据，共验证 255 组输入。可以尝试把计算 `y2` 的右端改用 `x1`，再找出哪一类输入仍能通过。

<<< @/compiler/labs/ir.py
