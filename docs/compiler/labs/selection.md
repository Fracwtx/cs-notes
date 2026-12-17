---
search: false
prev: false
next: false
outline: false
---

# 实验 16　枚举全部覆盖，解释执行九条指令

[回到第 16 章](../11-instruction-selection.md#sec-16-11)　·　[下载 selection.py](https://raw.githubusercontent.com/Fracwtx/cs-notes/main/docs/compiler/labs/selection.py)

用 Python 3.9 或更新版本执行 `python3 -B selection.py`。只依赖标准库，请保留断言。

## 16.1 看懂 match 输出

脚本把 Reg、Stmt、T1、T2、T3 依次简写为 R、S、A、B、I。常量范围采用补充的教学约定，NUM 为 0 至 31，池基址 1000 属于 CON，标签的地址存在偏移 8 的表项里。`match` 按后序为每个类别保留最低费用和对应方案。第 3 行的 `B: [(22,0)]` 表示无需单独指令就能给父结点提供基址和立即数。根的 S 列应选费用为 20 的规则 4。两次运行仅改变是否保留各类别的全部候选，前者按最小费用递推，后者直接取子方案的笛卡儿积。

## 16.2 用执行结果检查选择

`emit` 沿方案发射，`execute` 解释这一小组 ILOC。每组 b、c 在 $-5$ 至 5 之间取值，核对写后的整份内存。全树 64 种覆盖再加一个保留独立常量装载的版本，共 $65\times121=7865$ 次。对照版本用同一安全读序隔离立即数选择差异，未实现完整的滑动窗口。以模拟器检查题 10 的结果，另枚举立即数在左右两侧的加、减、乘，特别检查反向减法。

可尝试去掉规则 22 后重算。访问常量位移的读写将失去一种免费地址形式，已有的费用断言会提醒哪些位置受影响。解释器只模拟无异常整数、有效地址及本题给定内存，不模拟缓存和发射周期。

## 16.3 完整源码

<<< @/compiler/labs/selection.py
