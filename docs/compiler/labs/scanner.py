"""第 3 章。可运行 python3 scanner.py 或 python3 scanner.py 'a(b|c)*' abcb 。
输入正则式支持连接、分组、|、*、ε、∅，其余单个字符按字面解释。
实验有意采用清楚的集合实现，划分步骤不使用高性能的逆边索引。
"""
from collections import defaultdict, deque
from itertools import product
import re
import sys

EPS = None


class Thompson:
    def __init__(self):
        self.n = 0
        self.edge = defaultdict(set)

    def vertex(self):
        q = self.n
        self.n += 1
        return q

    def link(self, p, q, c=EPS):
        self.edge[p, c].add(q)

    def parse(self, s):
        """先得到表达式树。竖线的两个分支都不能缺省，空串须明写 ε。"""
        i = 0

        def choice():
            nonlocal i
            x = seq()
            while i < len(s) and s[i] == '|':
                i += 1
                x = ('alt', x, seq())
            return x

        def seq():
            nonlocal i
            xs = []
            while i < len(s) and s[i] not in '|)':
                ch = s[i]
                i += 1
                if ch == '(':
                    x = choice()
                    if i >= len(s) or s[i] != ')':
                        raise ValueError('缺少右括号')
                    i += 1
                elif ch == '*':
                    raise ValueError('星号缺少操作数')
                else:
                    x = ('char', ch)
                while i < len(s) and s[i] == '*':
                    i += 1
                    x = ('star', x)
                xs.append(x)
            if not xs:
                raise ValueError('空分支应写成 ε')
            return ('seq', xs)

        root = choice()
        if i != len(s):
            raise ValueError('多余的右括号')
        return root

    def emit(self, node):
        op = node[0]
        if op == 'seq':
            chunks = [self.emit(x) for x in node[1]]
            for (_, b), (c, _) in zip(chunks, chunks[1:]):
                self.link(b, c)
            return chunks[0][0], chunks[-1][1]
        start = self.vertex()
        if op == 'char':
            stop = self.vertex()
            if node[1] != '∅':
                self.link(start, stop, EPS if node[1] == 'ε' else node[1])
        elif op == 'alt':
            a, b = self.emit(node[1])
            c, d = self.emit(node[2])
            stop = self.vertex()
            for u, v in [(start, a), (start, c), (b, stop), (d, stop)]:
                self.link(u, v)
        else:
            a, b = self.emit(node[1])
            stop = self.vertex()
            for u, v in [(start, stop), (start, a), (b, a), (b, stop)]:
                self.link(u, v)
        return start, stop


def close(edge, seed):
    seen = set(seed)
    stack = list(seen)
    while stack:
        p = stack.pop()
        for q in edge.get((p, EPS), ()):
            if q not in seen:
                seen.add(q)
                stack.append(q)
    return frozenset(seen)


def subset(edge, alphabet, start, tags):
    # DFA 初态始终编号 0。标签为优先级整数，数字越小优先级越高。
    first = close(edge, start)
    names = {first: 0}
    queue = deque([first])
    rows, outputs = [], []
    while queue:
        states = queue.popleft()
        assert names[states] == len(rows)
        outputs.append(min((tags[q] for q in states if q in tags), default=None))
        row = {}
        for c in alphabet:
            targets = {p for q in states for p in edge.get((q, c), ())}
            dest = close(edge, targets)
            if dest not in names:
                names[dest] = len(names)
                queue.append(dest)
            row[c] = names[dest]
        rows.append(row)
    return (rows, outputs), list(names)


def compile_rules(expressions):
    t = Thompson()
    parts = [t.emit(t.parse(s)) for s in expressions]
    if not parts:
        raise ValueError('至少需要一个表达式')
    root = parts[0][0] if len(parts) == 1 else t.vertex()
    if len(parts) > 1:
        for a, _ in parts:
            t.link(root, a)
    tags = {b: i for i, (_, b) in enumerate(parts)}
    alphabet = sorted({c for _, c in t.edge if c is not EPS})
    return subset(t.edge, alphabet, [root], tags)


def minimize(machine):
    rows, out = machine
    groups = defaultdict(set)
    for q, tag in enumerate(out):
        groups[tag].add(q)
    blocks = set(map(frozenset, groups.values()))
    todo = set(blocks)
    while todo:
        target = todo.pop()
        for c in rows[0]:
            pred = {p for p, row in enumerate(rows) if row[c] in target}
            for y in list(blocks):
                a, b = y & pred, y - pred
                if not a or not b:
                    continue
                blocks.remove(y)
                blocks.update([a, b])
                if y in todo:
                    todo.remove(y)
                    todo.update([a, b])
                else:
                    todo.add(min((a, b), key=len))
    ordered = sorted(blocks, key=min)
    owner = {q: i for i, block in enumerate(ordered) for q in block}
    new_rows = [{c: owner[p] for c, p in rows[min(g)].items()} for g in ordered]
    return new_rows, [out[min(g)] for g in ordered]


def reverse_det(machine):
    rows, out = machine
    edge = defaultdict(set)
    for p, row in enumerate(rows):
        for c, q in row.items():
            edge[q, c].add(p)
    roots = {i for i, value in enumerate(out) if value is not None}
    return subset(edge, sorted(rows[0]), roots, {0: 0})[0]


def classify(machine, word):
    rows, out = machine
    state = 0
    for c in word:
        if c not in rows[state]:
            return None
        state = rows[state][c]
    return out[state]


def compress(machine):
    rows, _ = machine
    signatures, col = {}, {}
    for c in rows[0]:
        s = tuple(row[c] for row in rows)
        col[c] = signatures.setdefault(s, len(signatures))
    return col, [[s[q] for s in signatures] for q in range(len(rows))]


def scan(machine, src, memo=True):
    rows, out = machine
    if out[0] is not None:
        raise ValueError('普通记号不可接受空串')
    trap = {q for q, row in enumerate(rows)
            if out[q] is None and all(p == q for p in row.values())}
    i, reads = 0, 0
    failed, tokens = set(), []
    while i < len(src):
        q, j, best, trail = 0, i, None, []
        while True:
            if out[q] is not None:
                best = j, out[q]
                trail.clear()
            elif (q, j) in failed:
                break
            elif memo:
                trail.append((q, j))
            if j == len(src):
                break
            dest = rows[q].get(src[j])
            reads += 1
            if dest is None or dest in trap:
                break
            q, j = dest, j+1
        failed.update(trail)
        if best is None:
            raise ValueError(f'词法错误，位置 {i}')
        end, tag = best
        tokens.append((tag, src[i:end], i, end))
        i = end
    return tokens, reads


def tests():
    n = 0
    for expr in ['a(b|c)*','(ab|ac)*','(0|1)*11001*','(01|10|00)*11',
                 'abc|bc|ad','fee|fie','(a|ε)*b','∅','ε','a*ab']:
        dfa, _ = compile_rules([expr])
        mini = minimize(dfa)
        twice = reverse_det(reverse_det(dfa))
        assert len(mini[0]) == len(twice[0])
        for k in range(7):
            for letters in product(dfa[0][0], repeat=k):
                word = ''.join(letters)
                expected = re.fullmatch(expr.replace('ε','').replace('∅','(?!)'), word) is not None
                for m in [dfa, mini, twice]:
                    assert (classify(m, word) is not None) == expected, (expr, word)
                n += 1
        print(expr, len(dfa[0]), '->', len(mini[0]))
    print(n, 'whole-word cases')
    demo, _ = compile_rules(['if','(i|f|x)(i|f|x)*','=', '=='])
    for m in (demo, minimize(demo)):
        assert scan(m,'if==ifx=')[0] == [(0,'if',0,2),(3,'==',2,4),(1,'ifx',4,7),(2,'=',7,8)]
        col, table = compress(m)
        for q, row in enumerate(m[0]):
            assert all(table[q][col[c]]==row[c] for c in row)
        assert scan(m,'')==([],0)
    m = minimize(compile_rules(['ab','(ab)*c'])[0])
    for k in [4,8,32,128]:
        slow, a = scan(m,'ab'*k,False)
        fast, b = scan(m,'ab'*k)
        assert slow==fast and len(fast)==k and a==k*(k+1)
        print('ab pairs', k, 'reads', a, 'with memo', b)
    assert len(scan(m,'ababababc')[0])==1
    for expr, word in [('a*','aa'), ('ab','a'), ('ab','abx')]:
        try:
            scan(compile_rules([expr])[0],word)
        except ValueError:
            continue
        raise AssertionError('没有报告空词或坏输入')


if __name__=='__main__':
    if len(sys.argv)==1:
        tests()
    else:
        machine, states = compile_rules([sys.argv[1]])
        for i, s in enumerate(states):
            print(i, sorted(s), machine[0][i], 'tag', machine[1][i])
        mini = minimize(machine)
        print('minimized', mini)
        for w in sys.argv[2:]:
            print(w, classify(mini,w) is not None)
