---
search: false
prev: false
next: false
outline: false
---

# 实验 15　让控制边参与传播，再复制递推环

[回到第 15 章](../10-advanced-optimization.md#sec-15-10)　·　[下载 advanced.py](https://raw.githubusercontent.com/Fracwtx/cs-notes/main/docs/compiler/labs/advanced.py)

用 Python 3.9 或更新版本执行 `python3 -B advanced.py`。只依赖标准库，请保留断言。

## 15.1 先选哪条边

`solve(back, flag)` 固定使用 15.1 的小图。`back` 是 L 的输入槽，`flag` 取 0、1 或 `BOT`。`forced=True` 强制所有条件都走两边，用来隔离“忽略控制可行性”的效果。`reverse=True` 改变取边次序并优先处理数据。代码按使用块合并通知，每次处理时重算整个小块，代价与正文按单个使用计的优化实现不同。比较两种事件次序得到的最终字典和标记集，再手工解释回边送 2 时的变化。`check_sccp` 还在五元素抽象输入域内检查乘法、相等和汇合的单调性。

## 15.2 从小图核对到大循环

`components` 按使用指向定义搜索。穷举三个顶点的 $2^9=512$ 张有向图，包括自环。用传递闭包独立判断两点能否互达，并核对跨分量边都指向更早弹出的分量。

`clone_recurrence` 专门处理已识别的单 φ、单加法递推，把初值和步长按仿射变换复制三次。可尝试将缓存登记移到递归返回之后，观察为何终止条件会失效。它不做一般循环发现和插入点分析。`check_addresses` 取 1000 为基址，对照 100 个访问地址，检查 63,504 次递推值和比较，并给出 8 位回绕反例。整数试验不代表真实指针范围与机器成本。

## 15.3 完整源码

<<< @/compiler/labs/advanced.py
