# 实验　把字符送到语法分析器

[阅读指南](./index.md)　·　[第 3 章](./02-scanner-construction.md)　·　[第 4 章](./03-syntax-analysis.md)　·　[第 5 章](./03-lr-parsing.md)

## 1　先预测输出

先[下载全书离线包](/compiler/course.zip)，解压后进入 `编译器工程` 目录。本节实验只需要 Python 3.9 或更新版本和标准库。第 8 章另有 C++17 派发实验。以下命令采用 Bash 写法。建议保留原来的目录结构，`check.py` 会读正文中的两张表。不要使用 `python3 -O`，它会关闭断言。

```bash
python3 实验/frontend.py 'a = a * 2 * b * c * d;'
python3 实验/frontend.py 'a=(a+2)*b;' --trace
python3 实验/frontend.py
python3 实验/check.py
```

第一条命令的输出应有 12 个记号。第一个是 `('id','a',0,1)`，最后一个是 `(';',';',21,22)`。当前位置按 Python 字符串下标计，右端不含。空白被单独识别后跳过，所以记号序号和源位置并不相等。

第二条命令会先给出 LL 的待处理栈和剩余输入，再给出 LR 的状态栈、剩余输入和动作。两边采用了不同的表达式文法，也都额外放入语句规则 `S → id = E ;`，所以请勿把本实验的状态号套入教材括号表。第三条命令跑 10 个小例子，包含预期拒绝的代码。最后一条命令检查调度、有限自动机、LL、LR 和正文中的 115 个表格单元。另可运行 `python3 实验/grammar.py` 打印括号项目集，运行 `python3 实验/scanner.py 'a(b|c)*' abcb` 打印子集。

## 2　读懂四个容易误判的输入

| 输入 | 观察 | 产生这个结果的规则 |
|---|---|---|
| `a=@;` | 在位置 2 拒绝 | 没有一条词法规则能从 `@` 起步 |
| `a=2*;` | 在位置 4 拒绝 | 乘号之后的因子只能从左括号、名字或数字开始 |
| `a=03;` | 在位置 3 拒绝 | `0` 与 `3` 分别成词，两个数之间缺少运算符 |
| `a=z;` | 通过 | 本实验只判断结构，没有引入声明和名字解析 |

第三行最值得亲手改。若想让错误定位在整个数字的开始，可以新增一条专门识别“零后紧跟一个或多个数字”的错误规则，让最长匹配抓住整串，再在记号处理处报告。若只是希望允许前导零，可以把数字规则放宽成一个或多个数字。两种修改解决不同的问题。

## 3　怎样读代码

下面的链接供查阅站点仓库中的源码。仓库版 `check.py` 从 `docs/compiler/` 读取章节表格。运行离线实验时，请用压缩包里的版本，它读取同一份内容的 `04.md` 和 `05.md`。

[scanner.py](./labs/scanner.md) 的 `Thompson.emit` 接收表达式树，返回入口与出口。`subset` 把各状态集合编号。`minimize` 按输出划分。`scan` 交付四元组并记录字符探查次数。[frontend.py](./labs/frontend.md) 直接建立规则树，让星号和括号作为待认的字面字符。独立正则式演示程序的文本语法则将它们视为元字符。

[grammar.py](./labs/grammar.md) 的 `Grammar.solve` 求集合，`ll_table` 把所有候选放进格子，`lr_table` 返回规范族与两张表。表项用集合保存，因而两个不同候选不会互相覆盖。`ll` 与 `lr` 分别模拟两种栈。[check.py](./labs/check.md) 另用括号高度和前缀条件作独立核对。[words.py](./labs/words.md) 和 [timing.py](./labs/timing.md) 可单独运行。

**实验边界。** 这里的源语言只接受一条赋值，标识符为 ASCII 字母或下划线开头，后续可有数字。表达式支持十进制无符号整数、名字、四则运算与圆括号。无声明、注释、字符串或一元负号。`frontend.py` 先完整扫描再解析，不负责执行运算或生成目标代码。诊断中列出的“期望”来自当前 LL 行的非空列，在某个具体外层栈中还可能进一步缩小。手写的集合操作重在呈现算法，未作工业级性能优化。

## 4　补充练习与验收

把 `x_1 = 8-3-2;` 送入实验，先观察负号前后有哪些词。再在 `grammar.py` 里为每个移进的词同步压入一个叶子，在归约时按相同数量弹出孩子，用产生式左部作父结点并压回。要求输出能区分 `8-3-2` 和 `8-(3-2)`。每次动作后检查“状态栈长度等于树栈长度加一”。若直接用连续 `pop` 的顺序接孩子，会错把减法两侧颠倒。[第 6 章](./04-intermediate-representations.md)研究哪些结点应当留在交给后端的表示中。

## 5　第 6 章实验

[查看实验、运行方法和源码](./labs/ir.md)　·　[返回第 6 章](./04-intermediate-representations.md)

## 6　第 7 章实验

[查看实验、运行方法和源码](./labs/translation.md)　·　[返回第 7 章](./05-syntax-driven-translation.md)

## 7　第 8 章实验

[查看实验、运行方法和源码](./labs/procedures.md)　·　[返回第 8 章](./06-implementing-procedures.md)

## 8　第 9 章实验

[查看实验、运行方法和源码](./labs/shape.md)　·　[返回第 9 章](./07-code-shape.md)

## 9　第 10 章实验

[查看实验、运行方法和源码](./labs/local.md)　·　[返回第 10 章](./08-local-optimization.md)

## 10　第 11 章实验

[查看实验、运行方法和源码](./labs/flow.md)　·　[返回第 11 章](./09-data-flow.md)

## 11　第 12 章实验

[查看实验、运行方法和源码](./labs/ssa.md)　·　[返回第 12 章](./09-ssa.md)

## 12　第 13 章实验

[查看实验、运行方法和源码](./labs/inter.md)　·　[返回第 13 章](./08-interprocedural.md)

## 13　第 14 章实验

[查看实验、运行方法和源码](./labs/scalar.md)　·　[返回第 14 章](./10-scalar-optimization.md)

## 14　第 15 章实验

[查看实验、运行方法和源码](./labs/advanced.md)　·　[返回第 15 章](./10-advanced-optimization.md)

## 15　第 16 章实验

[查看实验、运行方法和源码](./labs/selection.md)　·　[返回第 16 章](./11-instruction-selection.md)

## 16　第 17 章实验

[查看实验、运行方法和源码](./labs/schedule.md)　·　[返回第 17 章](./12-instruction-scheduling.md)

## 17　第 18 章实验

[查看实验、运行方法和源码](./labs/allocation.md)　·　[返回第 18 章](./13-register-allocation.md)

## 18　第 19 章实验

[查看实验、运行方法和源码](./labs/runtime.md)　·　[返回第 19 章](./14-runtime-optimization.md)

## 19　附录 B 实验

[查看实验、运行方法和源码](./labs/structures.md)　·　[返回附录 B](./appendix-structures.md)
