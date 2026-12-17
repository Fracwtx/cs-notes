# CS Notes · 计算机科学笔记

[课程目录](https://fracwtx.github.io/cs-notes/) · [编译器工程](https://fracwtx.github.io/cs-notes/compiler/) · [全书离线版](https://fracwtx.github.io/cs-notes/compiler/course.zip)

## 1　从哪里读起

用 `a = (a + 2) * b;` 做一次实验。空格可以去掉吗？括号能不能去掉？如果右括号丢了，分析器在哪里第一次有了足够的证据来报告错误？

《编译器工程》以这行程序为起点，依次推导扫描、分析、翻译、优化、代码生成与运行时决策。共 19 章、两篇附录和 252 道附独立答案的自测，配套 Python 实验及 C++ 派发对照程序。以 Cooper 和 Torczon 的 *Engineering a Compiler* 第三版为知识范围。仓库不包含教材 PDF。

| 教程 | 原书 | Markdown |
| --- | --- | --- |
| 01 | 第 1 章 | [翻译一句程序要做哪些决定](docs/compiler/01-introduction.md) |
| 02 | 第 2 章 | [怎样用有限记忆识别单词](docs/compiler/02-lexical-analysis.md) |
| 03 | 第 2 章 | [从正则式生成扫描器](docs/compiler/02-scanner-construction.md) |
| 04 | 第 3 章 | [向前看一个词能决定什么](docs/compiler/03-syntax-analysis.md) |
| 05 | 第 3 章 | [为什么要等到右端才决定](docs/compiler/03-lr-parsing.md) |
| 06 | 第 4 章 | [怎样表示尚未执行的程序](docs/compiler/04-intermediate-representations.md) |
| 07 | 第 5 章 | [如何让语法带上含义](docs/compiler/05-syntax-driven-translation.md) |
| 08 | 第 6 章 | [一次调用需要保存什么](docs/compiler/06-implementing-procedures.md) |
| 09 | 第 7 章 | [同一句源程序可以长成什么样](docs/compiler/07-code-shape.md) |
| 10 | 8.1–8.5 | [如何发现局部冗余](docs/compiler/08-local-optimization.md) |
| 11 | 8.6.1、9.1–9.2、9.5 | [怎样对所有控制流路径推理](docs/compiler/09-data-flow.md) |
| 12 | 9.3 | [让每个使用找到唯一定义](docs/compiler/09-ssa.md) |
| 13 | 8.6.2–8.7、9.4 | [从一个过程走向整个程序](docs/compiler/08-interprocedural.md) |
| 14 | 10.1–10.6 | [怎样安全地删掉或移动计算](docs/compiler/10-scalar-optimization.md) |
| 15 | 10.7–10.8 | [为什么优化顺序会改变结果](docs/compiler/10-advanced-optimization.md) |
| 16 | 第 11 章 | [怎样挑选目标指令](docs/compiler/11-instruction-selection.md) |
| 17 | 第 12 章 | [什么时候发射下一条指令](docs/compiler/12-instruction-scheduling.md) |
| 18 | 第 13 章 | [寄存器不够时怎么办](docs/compiler/13-register-allocation.md) |
| 19 | 第 14 章 | [程序运行以后还要编译吗](docs/compiler/14-runtime-optimization.md) |
| 附录 A | 附录 A | [读写 ILOC](docs/compiler/appendix-iloc.md) |
| 附录 B | 附录 B | [为分析选择数据结构](docs/compiler/appendix-structures.md) |

文件名前缀取自原书章号。逐节范围和验证边界见[覆盖清单](docs/compiler/coverage.md)及[核对记录](docs/compiler/audit.md)。软件分析、形式语言与自动机、机器学习、数值分析、密码学、Rust、LLVM 暂为专题入口。

## 2　开发和验证

使用 Node.js 24、npm 和 Python 3.9 或更高版本。第 8 章的派发对照实验另需支持 C++17 的编译器。在仓库根目录执行以下命令。

```bash
npm ci
npm run docs:dev
```

开发地址见终端，路径带 `/cs-notes/`。编辑 `docs/` 下的 Markdown 可实时预览。新增章节时同步更新 `docs/index.md`、专题首页和 `docs/.vitepress/config.ts` 中的侧栏。数学公式由 KaTeX 在构建时排版，Mermaid 图在阅读时按需加载。

```bash
python3 -B docs/compiler/labs/frontend.py 'a=(a+2)*b;' --trace
python3 -B docs/compiler/labs/check.py
python3 -B docs/compiler/labs/ir.py
python3 -B docs/compiler/labs/translation.py
python3 -B docs/compiler/labs/procedures.py
python3 -B docs/compiler/labs/shape.py
python3 -B docs/compiler/labs/local.py
python3 -B docs/compiler/labs/flow.py
python3 -B docs/compiler/labs/ssa.py
python3 -B docs/compiler/labs/inter.py
python3 -B docs/compiler/labs/scalar.py
python3 -B docs/compiler/labs/advanced.py
python3 -B docs/compiler/labs/selection.py
python3 -B docs/compiler/labs/schedule.py
python3 -B docs/compiler/labs/allocation.py
python3 -B docs/compiler/labs/runtime.py
python3 -B docs/compiler/labs/structures.py
c++ -std=c++17 -Wall -Wextra -pedantic docs/compiler/labs/dispatch.cpp -o /tmp/cs-notes-dispatch
/tmp/cs-notes-dispatch
npm run docs:build
python3 scripts/check_site.py
npm run docs:preview
```

`check.py` 会读取第 4、5 章中的两张表。站点检查会验证构建后的链接、锚点、资源路径和压缩包。`docs/compiler/labs/` 的源码直接嵌入相应实验页。

使用 Typora 或 Obsidian 可下载[全书 ZIP](https://fracwtx.github.io/cs-notes/compiler/course.zip)，解压后打开 `00-阅读指南.md`。开发和发布构建都会运行 `scripts/export_course.py`，由当前正文生成带中文目录、相对链接和实验源码的离线包。另保留[第一卷初版归档](docs/public/compiler/volume-1.zip)。

## 3　发布

[GitHub Pages 设置](https://github.com/Fracwtx/cs-notes/settings/pages)中的发布源选用 GitHub Actions。推送到 `main` 或手动运行 [Publish CS Notes](https://github.com/Fracwtx/cs-notes/actions/workflows/deploy.yml) 后，工作流会安装锁定的依赖、复算实验、构建站点并检查链接，全部通过后发布 `docs/.vitepress/dist/`。

如需改仓库名，应同步修改 VitePress 的 `base`、站点图标路径、`scripts/check_site.py` 中的 `BASE` 和文档内的 GitHub 链接。部署配置参见 [VitePress 部署指南](https://vitepress.dev/guide/deploy)与 [GitHub Pages 工作流文档](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)。
