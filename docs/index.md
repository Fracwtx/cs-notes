---
layout: page
title: 计算机科学笔记
search: false
---

<main class="shelf">
  <header class="shelf-title">
    <h1>计算机科学笔记</h1>
    <span>FRACWTX &nbsp; / &nbsp; CS NOTES</span>
  </header>
  <section class="featured">
    <div class="intro">
      <p class="eyebrow">自学教程 &nbsp; / &nbsp; 从源代码到机器代码</p>
      <h2>编译器工程</h2>
      <p>给定一行赋值语句，编译器怎样认出每个单词，又怎样确定运算顺序？从一条表达式出发，写出语法分析器，推导类型与存储布局，跟踪一次递归调用如何保存现场，再为循环选择指令、安排寄存器，直到程序运行时决定哪些部分值得重新编译。</p>
      <div class="actions">
        <a class="start" href="./compiler/01-introduction.html">从第 1 章读起 <span aria-hidden="true">→</span></a>
        <a href="./compiler/">全书地图</a>
      </div>
    </div>
    <figure class="tree-example">
      <img src="/images/expression.svg" width="444" height="280" alt="赋值 a = (a + 2) * b 的语法树。根是赋值，左侧是 a，右侧是乘法，乘法左子树为 a 加 2，右子树为 b。"/>
    </figure>
  </section>
  <div class="collection">
    <section>
      <h2>已发布章节</h2>
      <div class="chapters">
        <a href="./compiler/01-introduction.html"><span>01</span>翻译一句程序要做哪些决定</a>
        <a href="./compiler/02-lexical-analysis.html"><span>02</span>怎样用有限记忆识别单词</a>
        <a href="./compiler/02-scanner-construction.html"><span>03</span>从正则式生成扫描器</a>
        <a href="./compiler/03-syntax-analysis.html"><span>04</span>向前看一个词能决定什么</a>
        <a href="./compiler/03-lr-parsing.html"><span>05</span>为什么要等到右端才决定</a>
        <a href="./compiler/04-intermediate-representations.html"><span>06</span>怎样表示尚未执行的程序</a>
        <a href="./compiler/05-syntax-driven-translation.html"><span>07</span>如何让语法带上含义</a>
        <a href="./compiler/06-implementing-procedures.html"><span>08</span>一次调用需要保存什么</a>
        <a href="./compiler/07-code-shape.html"><span>09</span>同一句源程序可以长成什么样</a>
        <a href="./compiler/08-local-optimization.html"><span>10</span>如何发现局部冗余</a>
        <a href="./compiler/09-data-flow.html"><span>11</span>怎样对所有控制流路径推理</a>
        <a href="./compiler/09-ssa.html"><span>12</span>让每个使用找到唯一定义</a>
        <a href="./compiler/08-interprocedural.html"><span>13</span>从一个过程走向整个程序</a>
        <a href="./compiler/10-scalar-optimization.html"><span>14</span>怎样安全地删掉或移动计算</a>
        <a href="./compiler/10-advanced-optimization.html"><span>15</span>为什么优化顺序会改变结果</a>
        <a href="./compiler/11-instruction-selection.html"><span>16</span>怎样挑选目标指令</a>
        <a href="./compiler/12-instruction-scheduling.html"><span>17</span>什么时候发射下一条指令</a>
        <a href="./compiler/13-register-allocation.html"><span>18</span>寄存器不够时怎么办</a>
        <a href="./compiler/14-runtime-optimization.html"><span>19</span>程序运行以后还要编译吗</a>
        <a href="./compiler/appendix-iloc.html"><span>A</span>读写 ILOC</a>
        <a href="./compiler/appendix-structures.html"><span>B</span>为分析选择数据结构</a>
      </div>
    </section>
    <section>
      <h2>配套资料</h2>
      <div class="chapters">
        <a href="./compiler/labs.html">贯通实验 <small>Python · C++</small></a>
        <a href="./compiler/answers.html">自测参考答案 <small>252 题</small></a>
        <a href="./compiler/coverage.html">知识覆盖清单</a>
        <a href="./compiler/textbook.html">原书逐节目录</a>
        <a href="./compiler/figures.html">图表定位</a>
        <a href="./compiler/course.zip" download>下载全书 <small>Markdown + 源码</small></a>
      </div>
    </section>
  </div>
  <section class="subjects">
    <h2>其他专题 <small>尚未发布</small></h2>
    <nav aria-label="其他专题">
      <a href="./software-analysis/">软件分析</a>
      <a href="./automata/">形式语言与自动机</a>
      <a href="./machine-learning/">机器学习</a>
      <a href="./numerical-analysis/">数值分析</a>
      <a href="./cryptography/">密码学</a>
      <a href="./rust/">Rust</a>
      <a href="./llvm/">LLVM</a>
    </nav>
  </section>
</main>
