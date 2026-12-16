"""运行 python3 check.py。验证前五章主要例题，检查有限范围不代替数学证明。"""
from itertools import product
from pathlib import Path
import re
import runpy
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
CHAPTERS = HERE.parent
from grammar import Grammar, EXPR, PAREN, END
from scanner import compile_rules, minimize, scan

def balanced(w):
    h = 0
    for c in w:
        h += 1 if c == '(' else -1
        if h < 0:
            return False
    return h == 0

def parentheses():
    g = Grammar(PAREN)
    predictive = Grammar("S -> ( S ) S | ε")
    machine = g.lr_table()
    assert len(machine[0]) == 14
    # 重用已经构造好的只读表，避免为每个串反复建表。
    g.lr_table = lambda: machine
    count = 0
    for n in range(12):
        for w in product("()", repeat=n):
            s = ' '.join(w)
            assert predictive.ll(s) == balanced(w), s
            assert g.lr(s) == (bool(w) and balanced(w)), s
            count += 1
    print('括号输入', count)
    markdown = (CHAPTERS/'03-lr-parsing.md').read_text()
    printed = markdown.split('| 状态 | `(` | `)` | eof | L | P |')[1].split('\n\n')[0]
    cells = [list(map(str.strip,line.strip('|').split('|'))) for line in printed.splitlines()[2:]]
    assert len(cells)==14
    _, actions, goto = machine
    for i, row in enumerate(cells):
        result=[str(i)]+[next(iter(actions.get((i,c),{'—'}))) for c in ['(',')',END]]
        result+=[str(goto.get((i,c),'—')) for c in ['L','P']]
        assert result == row, (i,result,row)
    print("括号表的 70 个动作与转移格一致")

def expressions():
    g = Grammar(EXPR)
    cells=g.ll_table()
    text=(CHAPTERS/'03-syntax-analysis.md').read_text()
    table=text.split('| 栈顶 | id | num |')[1].split('\n\n')[0].splitlines()[2:]
    assert len(table)==5
    for line in table:
        row=list(map(str.strip,line.strip('|').split('|')))
        expected=[str(next(iter(cells.get((row[0],x),{'—'})))) for x in 'id num ( + - * / ) eof'.split()]
        assert expected==row[1:]
    print("表达式预测表 45 格一致")
    m1=g.lr_table()
    g.lr_table=lambda:m1
    count=0
    for n in range(6):
        for w in product(['id','+','*','(',')'],repeat=n):
            s=' '.join(w)
            assert g.ll(s)==g.lr(s),s
            count+=1
    print('表达式 LL / LR 交叉检查',count)
    for src, n, total, distinct in [
        ('E -> E + T | E - T | T\nT -> T * F | T / F | F\nF -> ( E ) | id | num',32,384,23),
        ('E -> E addsub T | T\nT -> T muldiv F | F\nF -> ( E ) | val',22,198,17)]:
        h=Grammar(src)
        states,action,_=h.lr_table()
        assert n==len(states) and n*(len(h.term)+len(h.nt)+1)==total
        rows={tuple(frozenset(action.get((i,c),())) for c in sorted(h.term|{END})) for i in range(n)}
        assert len(rows)==distinct
        print('表达式规范表', n, total, len(rows))
    a=Grammar("S -> A a\nA -> B C | B C f\nB -> b\nC -> c")
    assert len(a.lr_table()[0])==9
    assert [a.lr(s) for s in ['b c a','b c f a','b c f']]==[True,True,False]
    h=Grammar("L -> L tick tock | tick tock")
    assert len(h.lr_table()[0])==6 and h.lr("tick tock tick tock")
    d=Grammar("S -> A | B\nA -> ( A ) | a\nB -> ( B ] | b")
    assert len(d.lr_table()[0])==18 and d.lr("( ( a ) )") and d.lr("( ( b ] ]") and not d.lr("( ( a ) ]")
    for text in ["S -> if S | if S else S | x", "S -> A a\nA -> ε | a"]:
        m=Grammar(text).lr_table()
        assert any(len(v)>1 for v in m[1].values())
    # 按长度截断生成集合。每轮只增加可由有限树生成的串。
    def language(g, limit):
        known={x:{x} for x in g.term}
        known.update({x:set() for x in g.nt})
        changed=True
        while changed:
            changed=False
            for lhs,rhs in g.rules:
                candidates={''}
                for x in rhs:
                    candidates={a+b for a in candidates for b in known[x] if len(a+b)<=limit}
                if candidates-known[lhs]:
                    known[lhs].update(candidates)
                    changed=True
        return known[g.goal]
    left=Grammar("A -> B a | a\nB -> A b")
    right=Grammar("A -> B a | a\nB -> a b C\nC -> a b C | ε")
    assert language(left,7)==language(right,7)=={'a','aba','ababa','abababa'}
    assert any(len(s)>1 for s in right.lr_table()[1].values())
    for k in range(8):
        for w in product('ab',repeat=k):
            s=' '.join(w)
            assert left.lr(s)==bool(re.fullmatch('(ab)*a',''.join(w)))

if __name__=='__main__':
    for name in ('timing','words','scanner'):
        runpy.run_path(str(HERE/(name+'.py')), run_name='__main__')
    parentheses()
    expressions()
    print('所有断言通过')
