---
search: false
prev: false
next: false
outline: false
---

# 实验 8　把调用和堆画成可以运行的模型

[回到第 8 章](../06-implementing-procedures.md#sec-8-9)　·　[下载 Python 源码](https://raw.githubusercontent.com/Fracwtx/cs-notes/main/docs/compiler/labs/procedures.py)

在脚本所在目录运行 `python3 -B procedures.py`，只需 Python 3 标准库，保持断言开启。这里模拟的是地址、槽和图，不读取实际进程的栈或堆。

## 8.1 恢复哪一个值

`fact_stack` 只用循环、字典和两个模拟地址保存活动。把断点放在 `fp = memory[fp]`，检查先读返回地址和先换帧基址的区别。输入 4，结果应为 24，峰值 128 字节。0 和 1 都只产生一次活动。模型使用 Python 大整数，额外测试 $0$ 至 $39$ 的输入重在核对嵌套与返回次序，不模拟 32 位机器的溢出。

`links` 让 Right 连续出现两次。第二个 Right 的动态父亲和静态父亲不同，Inner 应取较新的 Right，回到第一个 Right 后，显示表应恢复旧项。另一次实验给 `add` 分别传入定义处和调用处的环境，比较 9 与 102。

`bindings` 内部用 Python 的 0、1 对应正文的第 1、2 项。`locate` 把“读取哪个位置”的规则集中在一处。试把 `name` 分支改为使用 `fixed`，观察两组测试分别会混淆哪两种模式。`dispatch` 的第二组输入只有两次 B，专门核对同一类发生方法替换时能否使旧缓存失效。

## 8.2 用另一种算法核对

`Heap` 直接存半开区间并线性找邻居。它用简单的表示检查正文的分块结果，不能用来测量双向链表或边界标记的运行时间。对 A、B、C 的六种释放次序，每步都检查分区无重叠、无缺口、无相邻空闲块，最终应恢复 `[0,32)`。

`graph_tests` 枚举三个带编号结点、允许自环的 $2^9=512$ 张有向图，每张图再选 $2^3=8$ 种根集合。最短路径若重复结点就可以删去中间的环，所以在三结点图上最多走两步即可求全可达集合。脚本用两次集合扩张作为独立判据，同时核对标记、转发映射、复制后的根和每条出边。再检查正文的六结点图。有限穷举不能代替对任意规模对象图的归纳证明。

## 8.3 实验程序

<<< @/compiler/labs/procedures.py

## 8.4 补充实验 · 用 C++17 区分三种调用

将 [dispatch.cpp](https://github.com/Fracwtx/cs-notes/blob/main/docs/compiler/labs/dispatch.cpp) 保存到本地，在有 C++17 编译器的目录运行以下两行。程序用 1 和 2 区分父类与子类的方法。成功时不打印内容。先尝试预测四个断言，再把向上转换的引用和按值复制的对象画出来。

```bash
c++ -std=c++17 -Wall -Wextra -pedantic dispatch.cpp -o dispatch
./dispatch
```

<<< @/compiler/labs/dispatch.cpp
