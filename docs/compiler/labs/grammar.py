"""第 4、5 章的文法工具。符号间用空格，第一行左部是起始符号。
epsilon 用 ε 单独表示，eof 与 @ 保留。仅处理无优先级声明的纯文法。
"""
from collections import defaultdict, deque

END, EMPTY = 'eof', 'ε'


class Grammar:
    def __init__(self, text):
        self.rules = []
        for line in text.strip().splitlines():
            lhs, rhs = map(str.strip, line.split('->'))
            for variant in rhs.split('|'):
                parts = tuple(variant.split())
                if not parts or parts == (EMPTY,):
                    parts = ()
                assert EMPTY not in parts and END not in parts and '@' not in parts
                self.rules.append((lhs, parts))
        self.goal = self.rules[0][0]
        self.nt = {lhs for lhs, _ in self.rules}
        assert not self.nt & {END, EMPTY, '@'}
        self.term = {x for _, rhs in self.rules for x in rhs} - self.nt
        self.first = {x: {x} for x in self.term | {END}}
        self.first.update({x:set() for x in self.nt})
        self.follow = {x:set() for x in self.nt}
        self.follow[self.goal].add(END)
        self.solve()

    def first_of(self, seq):
        result = set()
        for x in seq:
            result.update(self.first[x] - {EMPTY})
            if EMPTY not in self.first[x]:
                return result
        return result | {EMPTY}

    def solve(self):
        change = True
        while change:
            change = False
            for lhs, rhs in self.rules:
                new = self.first_of(rhs) - self.first[lhs]
                if new:
                    self.first[lhs].update(new)
                    change = True
        change = True
        while change:
            change = False
            for lhs, rhs in self.rules:
                trail = self.follow[lhs].copy()
                for x in reversed(rhs):
                    if x in self.nt and trail - self.follow[x]:
                        self.follow[x].update(trail)
                        change = True
                    if EMPTY in self.first[x]:
                        trail |= self.first[x] - {EMPTY}
                    else:
                        trail = self.first[x].copy()

    def ll_table(self):
        cells = defaultdict(set)
        for i, (lhs, rhs) in enumerate(self.rules, 1):
            f = self.first_of(rhs)
            start = (f - {EMPTY}) | (self.follow[lhs] if EMPTY in f else set())
            for a in start:
                cells[lhs,a].add(i)
        return dict(cells)

    def ll(self, sequence, trace=False):
        table = self.ll_table()
        if any(len(cell)>1 for cell in table.values()):
            raise ValueError('文法有 LL(1) 冲突')
        tokens = sequence.split()
        assert END not in tokens
        tokens.append(END)
        pos, stack = 0, [END, self.goal]
        while stack:
            a = tokens[pos]
            if trace:
                print(' '.join(reversed(stack)), '  |  ', ' '.join(tokens[pos:]))
            x = stack.pop()
            if x in self.nt:
                if (x,a) not in table:
                    return False
                index, = table[x,a]
                stack.extend(reversed(self.rules[index-1][1]))
            elif x == a:
                pos += 1
            else:
                return False
        return pos == len(tokens)

    def lr_table(self):
        rules = [('@',(self.goal,))]+self.rules
        by_head = defaultdict(list)
        for i, (a, _) in enumerate(rules):
            by_head[a].append(i)

        def closure(items):
            result = set(items)
            todo = list(result)
            while todo:
                i, dot, la = todo.pop()
                _, rhs = rules[i]
                if dot == len(rhs) or rhs[dot] not in self.nt:
                    continue
                for look in self.first_of(rhs[dot+1:]+(la,)):
                    for rule in by_head[rhs[dot]]:
                        item = rule, 0, look
                        if item not in result:
                            result.add(item)
                            todo.append(item)
            return frozenset(result)

        first = closure([(0,0,END)])
        ids, todo = {first:0}, deque([first])
        action, goto = defaultdict(set), {}
        while todo:
            state = todo.popleft()
            p = ids[state]
            moves = defaultdict(set)
            for i, dot, look in state:
                _, rhs = rules[i]
                if dot == len(rhs):
                    action[p,look].add('acc' if i==0 else f'r{i}')
                else:
                    moves[rhs[dot]].add((i,dot+1,look))
            for x, shifted in sorted(moves.items()):
                dest = closure(shifted)
                if dest not in ids:
                    ids[dest]=len(ids)
                    todo.append(dest)
                q=ids[dest]
                if x in self.nt:
                    goto[p,x] = q
                else:
                    action[p,x].add(f's{q}')
        return list(ids), dict(action), goto

    def lr(self, sequence, trace=False):
        _, act, go = self.lr_table()
        if any(len(cell)>1 for cell in act.values()):
            raise ValueError('文法有 LR(1) 冲突')
        tokens = sequence.split()
        assert END not in tokens
        tokens.append(END)
        pos, states = 0, [0]
        while True:
            cell = act.get((states[-1],tokens[pos]),{'error'})
            a, = cell
            if trace:
                print(' '.join(map(str,states)), '|', ' '.join(tokens[pos:]), '|', a)
            if a=='error':
                return False
            if a=='acc':
                return pos==len(tokens)-1
            if a.startswith('s'):
                states.append(int(a[1:]))
                pos+=1
            else:
                lhs, rhs = self.rules[int(a[1:])-1]
                if rhs:
                    del states[-len(rhs):]
                states.append(go[states[-1],lhs])

    def dump(self):
        states, act, go = self.lr_table()
        rules = [('@',(self.goal,))]+self.rules
        for p, items in enumerate(states):
            print('I',p)
            for i, dot, a in sorted(items):
                lhs, rhs = rules[i]
                print(lhs,'→',' '.join(rhs[:dot]+('·',)+rhs[dot:]),',',a)
            print({x:sorted(v) for (q,x),v in act.items() if p==q},
                  {x:v for (q,x),v in go.items() if p==q})


EXPR = """E -> T R
R -> + T R | - T R | ε
T -> F U
U -> * F U | / F U | ε
F -> ( E ) | num | id"""
PAREN = """L -> L P | P
P -> ( L ) | ( )"""


if __name__=='__main__':
    g=Grammar(EXPR)
    for x in sorted(g.nt):
        print(x,sorted(g.first[x]),sorted(g.follow[x]))
    for s, valid in [('id + id * id',True), ('id + * id',False),
                     ('( num - num ) / id',True),('num num',False),('',False)]:
        assert g.ll(s,True)==valid
        assert g.lr(s)==valid
    h=Grammar(PAREN)
    h.dump()
    assert h.lr('( ( ) ) ( )',True)
    assert not h.lr('( ) )',True)
    assert not h.lr('')
    for src in ['S -> a b | a c',PAREN]:
        v=Grammar(src)
        assert any(len(s)>1 for s in v.ll_table().values())
        assert all(len(s)==1 for s in v.lr_table()[1].values())
    tricky=Grammar('S -> A a\nA -> ε | a')
    assert any(len(s)>1 for s in tricky.ll_table().values())
    assert any(len(s)>1 for s in tricky.lr_table()[1].values())
