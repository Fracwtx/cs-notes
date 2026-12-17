import { defineConfig } from 'vitepress'
import { katex } from '@mdit/plugin-katex'

const compiler = [
  { text: '编译器工程', items: [
    { text: '阅读指南与全书地图', link: '/compiler/' },
    { text: '01　翻译一句程序要做哪些决定', link: '/compiler/01-introduction' },
    { text: '02　怎样用有限记忆识别单词', link: '/compiler/02-lexical-analysis' },
    { text: '03　从正则式生成扫描器', link: '/compiler/02-scanner-construction' },
    { text: '04　向前看一个词能决定什么', link: '/compiler/03-syntax-analysis' },
    { text: '05　为什么要等到右端才决定', link: '/compiler/03-lr-parsing' },
    { text: '06　怎样表示尚未执行的程序', link: '/compiler/04-intermediate-representations' },
    { text: '07　如何让语法带上含义', link: '/compiler/05-syntax-driven-translation' },
    { text: '08　一次调用需要保存什么', link: '/compiler/06-implementing-procedures' },
    { text: '09　同一句源程序可以长成什么样', link: '/compiler/07-code-shape' },
    { text: '10　如何发现局部冗余', link: '/compiler/08-local-optimization' },
    { text: '11　怎样对所有控制流路径推理', link: '/compiler/09-data-flow' },
    { text: '12　让每个使用找到唯一定义', link: '/compiler/09-ssa' },
    { text: '13　从一个过程走向整个程序', link: '/compiler/08-interprocedural' },
    { text: '14　怎样安全地删掉或移动计算', link: '/compiler/10-scalar-optimization' },
    { text: '15　为什么优化顺序会改变结果', link: '/compiler/10-advanced-optimization' },
    { text: '16　怎样挑选目标指令', link: '/compiler/11-instruction-selection' },
    { text: '17　什么时候发射下一条指令', link: '/compiler/12-instruction-scheduling' },
    { text: '18　寄存器不够时怎么办', link: '/compiler/13-register-allocation' },
    { text: '19　程序运行以后还要编译吗', link: '/compiler/14-runtime-optimization' },
    { text: '附录 A　读写 ILOC', link: '/compiler/appendix-iloc' },
    { text: '附录 B　为分析选择数据结构', link: '/compiler/appendix-structures' }
  ] },
  { text: '练习与实验', items: [
    { text: '自测参考答案', link: '/compiler/answers' },
    { text: '贯通实验与离线下载', link: '/compiler/labs' }
  ] },
  { text: '查阅教材', collapsed: false, items: [
    { text: '知识覆盖清单', link: '/compiler/coverage' },
    { text: '原书逐节目录', link: '/compiler/textbook' },
    { text: '图表定位', link: '/compiler/figures' },
    { text: '阅读与核对记录', link: '/compiler/audit' }
  ] }
]

export default defineConfig({
  lang: 'zh-CN',
  title: 'CS Notes',
  description: '计算机科学自学笔记。以程序为例，推导算法，验证实现。',
  base: '/cs-notes/',
  head: [['link', { rel: 'icon', type: 'image/svg+xml', href: '/cs-notes/images/mark.svg' }]],
  markdown: {
    config(md) {
      md.use(katex, {
        throwOnError: true, logger: () => 'ignore',
        transformer: (html: string) => {
          if (html.includes('katex-error')) throw Error('KaTeX 公式无法解析 ' + html)
          return html
        }
      })
      const fence = md.renderer.rules.fence!
      md.renderer.rules.fence = (tokens, i, options, env, self) => {
        const block = tokens[i]
        if (block.info.trim() !== 'mermaid') return fence(tokens, i, options, env, self)
        const source = md.utils.escapeHtml(block.content.trim())
        return '<Diagram source="' + source + '" />\n'
      }
    }
  },
  themeConfig: {
    logo: '/images/mark.svg',
    nav: [
      { text: '课程目录', link: '/', activeMatch: '^/$' },
      { text: '编译器工程', link: '/compiler/', activeMatch: '^/compiler/(?!labs)' },
      { text: '实验', link: '/compiler/labs' }
    ],
    sidebar: { '/compiler/': compiler },
    socialLinks: [{ icon: 'github', link: 'https://github.com/Fracwtx/cs-notes' }],
    outline: { level: 2, label: '本页目录' },
    docFooter: { prev: '上一篇', next: '下一篇' },
    sidebarMenuLabel: '课程目录',
    darkModeSwitchLabel: '外观',
    lightModeSwitchTitle: '切换到浅色',
    darkModeSwitchTitle: '切换到深色',
    returnToTopLabel: '回到顶部',
    skipToContentLabel: '跳到正文',
    notFound: { title: '页面未找到', quote: '请从课程目录重新选择章节。', linkLabel: '回到首页', linkText: '回到课程目录' },
    search: {
      provider: 'local',
      options: {
        miniSearch: {
          options: {
            // 以相邻汉字建立索引，长句中的中文术语也能命中。
            tokenize: (text: string) => {
              const terms = text.match(/[\u3400-\u9fff]+|[a-zA-Z0-9_]+/g) || []
              return terms.flatMap(t =>
                /^[\u3400-\u9fff]/.test(t) && t.length > 1
                  ? Array.from(t.slice(1), (_, i) => t.slice(i, i + 2))
                  : [t])
            }
          },
          searchOptions: { combineWith: 'AND', fuzzy: false, prefix: true }
        },
        translations: {
          button: { buttonText: '搜索笔记', buttonAriaLabel: '搜索笔记' },
          modal: {
            displayDetails: '显示上下文', resetButtonTitle: '清空', backButtonTitle: '返回',
            noResultsText: '没有找到相关内容',
            footer: { selectText: '选择', navigateText: '切换', closeText: '关闭' }
          }
        }
      }
    }
  }
})
