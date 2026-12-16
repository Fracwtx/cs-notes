---
search: false
prev: false
next: false
outline: false
---

# 实验 7　让 LR 表交还值

[回到第 7 章](../05-syntax-driven-translation.md#sec-7-11)　·　[实验源码](https://github.com/Fracwtx/cs-notes/blob/main/docs/compiler/labs/translation.py)　·　[文法工具](https://github.com/Fracwtx/cs-notes/blob/main/docs/compiler/labs/grammar.py)

把 `translation.py` 与 `grammar.py` 放在同一目录。使用 Python 3 运行 `python3 -B translation.py`，只用标准库。保留断言，不加 `-O`。程序直接调用第 5 章的 LR(1) 项目集和分析表构造器。动作列表中的第一个函数对应原始文法第一条产生式，增广产生式只负责接受。

## 7.1 三个可以动手制造的错误

先让两种数字文法读入所有长度 1 到 4 的十进制串，含前导零，共 11,110 个。分别与整数解析结果对照。把空后缀的乘数从 1 改为 0，预测哪个最短输入会失败。再把 `args` 的空右部特判去掉，观察函数收到几个参数。右递归这次特意用了带空后缀的文法，以便同时测试空产生式。

在声明的追加动作里把 `name` 换成 `comma`，检查 `int x,y;` 的符号表。注意还要测试 `int x,x;` 和 `int x,;`。第一例属于语义失败，第二例应由语法分析器拒绝。

最后把 `depths.append` 移到循环开头。接受时会多一次采样，初始空栈也会影响平均数。恢复原位置，对照正文的左右递归深度序列，观察程序为何分别输出两个 1 和两个相同的峰值。

## 7.2 用独立算法检查布局

`place` 采用补余数法求偏移，`optimum` 采用向上取整法。对七件物品枚举 $7!=5040$ 个次序，核对最短末端，再按动态规划返回的次序重算每个位置。最优排列可能不唯一。应看到末端 29 和按字母顺序的 41。最后两行断言用组内最近最少使用策略模拟缓存。试把组数改成 8，先在纸上重做自测 13。

## 7.3 完整程序

<<< @/compiler/labs/translation.py
