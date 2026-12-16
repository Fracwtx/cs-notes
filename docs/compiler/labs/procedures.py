"""第 8 章的可执行模型。地址和对象均为模拟数据，只使用标准库。"""
from itertools import product
from math import factorial


def fact_stack(n):
    # 原始栈顶 1000，不计外层 Main。用具体槽位模拟控制转移。
    memory, fp, sp = {}, None, 1000
    peak = sp
    while True:
        newfp = sp + 20
        memory[newfp - 20] = n
        memory[newfp - 8] = 'M' if fp is None else 'R'
        memory[newfp] = fp
        fp, sp = newfp, sp + 32
        peak = max(peak, sp)
        if n <= 1:
            rv = 1
            break
        n -= 1
    while True:
        ra = memory[fp-8]
        fp = memory[fp]
        if ra == 'M':
            assert fp is None
            return rv, peak-1000
        assert ra == 'R' and fp is not None
        sp = fp + 12
        rv *= memory[fp-20]


def links():
    parents = {'Main': None, 'Right': 'Main', 'Inner': 'Right',
               'Deep': 'Inner', 'Left': 'Main'}
    levels = {'Main': 0, 'Right': 1, 'Inner': 2, 'Deep': 3, 'Left': 1}
    display = [None]*4
    stack = []
    for name in ('Main', 'Right', 'Right', 'Inner', 'Deep', 'Left'):
        q = levels[name]
        base = None
        if q:
            base = len(stack)-1
            p = levels[stack[base][0]]
            for _ in range(p-q+1):
                base = stack[base][1]
            assert stack[base][0] == parents[name]
            assert base == display[q-1]
        stack.append((name, base, display[q]))
        display[q] = len(stack)-1
    assert display == [0, 5, 3, 4] and stack[5][1] == 0
    assert stack[2][1] == 0 and stack[3][1] == 2
    while stack:
        name, _, old = stack.pop()
        display[levels[name]] = old
        if stack:
            assert display[levels[stack[-1][0]]] == len(stack)-1
    assert display == [None]*4

    def add(env, arg):
        return env['x'] + arg

    closure = add, {'x': 7}
    apply_env = {'x': 100}
    code, captured = closure
    assert code(captured, 2) == 9 and code(apply_env, 2) == 102


def bindings(mode, initial=(1, 10, 77), exercise=False):
    a, i = list(initial), 0
    fixed = i
    local = [a[i]]

    def locate():
        if mode == 'name':
            return a, i
        if mode == 'ref':
            return a, fixed
        return local, 0

    def add(delta):
        target, index = locate()
        target[index] += delta

    add(3)
    a[i] = 5
    i = 1
    add(a[0] if exercise else 4)
    if mode == 'restore':
        a[fixed] = local[0]
    return a


def dispatch():
    # 一个固定选择子，B、C 继承共同的实现。
    parent = {'B': 'A', 'C': 'A'}
    for classes, change in [('BBCBB', 3), ('BB', 1)]:
        methods = {'A': 'old'}
        entry, epoch, hits = None, 0, []
        for i, cls in enumerate(classes):
            if i == change:
                methods['B'] = 'new'
                epoch += 1
            key = cls, epoch
            if entry and entry[0] == key:
                target = entry[1]
                hits.append(True)
            else:
                base = cls
                while base not in methods:
                    base = parent[base]
                target = methods[base]
                entry = (key, target)
                hits.append(False)
            assert target == ('new' if i >= change and cls == 'B' else 'old')
        assert hits == ([False, True, False, False, True] if change == 3
                        else [False, False])


class Heap:
    """用区间作分配决策的参照实现，链表次序为头插。地址单位是字。"""
    def __init__(self):
        self.free = [(0, 32)]
        self.used = {}

    def check(self):
        blocks = sorted(self.free + list(self.used.values()))
        cursor = 0
        for start, end in blocks:
            assert start == cursor and end-start >= 4
            cursor = end
        assert cursor == 32
        ordered = sorted(self.free)
        assert all(x[1] < y[0] for x, y in zip(ordered, ordered[1:]))

    def alloc(self, k):
        assert k > 0
        t = max(4, k+2)
        for pos, (a, b) in enumerate(self.free):
            if b-a < t:
                continue
            self.free.pop(pos)
            if b-a-t >= 4:
                self.free.insert(0, (a+t, b))
                b = a+t
            self.used[a+1] = (a, b)
            self.check()
            return a+1
        self.check()
        return None

    def release(self, ptr):
        a, b = self.used.pop(ptr)
        for x, y in self.free[:]:
            if y == a or x == b:
                self.free.remove((x, y))
                a, b = min(a, x), max(b, y)
        self.free.insert(0, (a, b))
        self.check()


def heap_tests():
    for order in ('ABC', 'BAC', 'ACB', 'BCA', 'CBA', 'CAB'):
        h = Heap()
        ptr = dict(zip('ABC', [h.alloc(k) for k in (6, 8, 6)]))
        assert list(ptr.values()) == [1, 9, 19]
        for name in order:
            h.release(ptr[name])
            if order == 'ABC' and name == 'A':
                assert sum(b-a for a, b in h.free) == 14 and h.alloc(10) is None
            if order == 'ABC' and name == 'B':
                temp = h.alloc(14)
                assert h.used[temp] == (0, 18)
                h.release(temp)
        assert h.free == [(0, 32)]


def trace(graph, roots):
    marked = set(roots)
    todo = list(marked)
    while todo:
        for v in graph[todo.pop()]:
            if v not in marked:
                marked.add(v)
                todo.append(v)
    return marked


def copy_live(graph, roots):
    forwarding, queue, new = {}, [], []

    def forward(old):
        if old not in forwarding:
            forwarding[old] = len(queue)
            queue.append(old)
        return forwarding[old]

    target_roots = [forward(r) for r in roots]
    scan = 0
    while scan < len(queue):
        new.append([forward(v) for v in graph[queue[scan]]])
        scan += 1
    return forwarding, new, target_roots


def graph_tests():
    tested = 0
    for bits in product((0, 1), repeat=9):
        g = [[j for j in range(3) if bits[3*i+j]] for i in range(3)]
        for mask in range(8):
            roots = [i for i in range(3) if mask & (1 << i)]
            # 3 个结点的最短简单路径至多 2 条边。
            reach = set(roots)
            for _ in range(2):
                reach = reach | {v for u in reach for v in g[u]}
            f, new, out = copy_live(g, roots)
            assert set(f) == trace(g, roots) == reach
            assert len(new) == len(reach) == len(set(f.values()))
            assert out == [f[u] for u in roots]
            assert all(new[f[u]] == [f[v] for v in g[u]] for u in reach)
            tested += 1
    g = {'A': 'BC', 'B': 'C', 'C': 'A', 'U': 'V', 'V': 'U', 'X': ''}
    assert trace(g, 'A') == set('ABC') and not trace(g, '')
    f, new, _ = copy_live(g, 'A')
    assert new[f['A']][1] == new[f['B']][0] == f['C']
    return tested


def main():
    for n in range(40):
        assert fact_stack(n) == (factorial(n), 32*max(1, n))
    print('fact(4), peak bytes:', fact_stack(4))
    links()
    modes = ('value', 'ref', 'name', 'restore')
    results = [bindings(m) for m in modes]
    assert results == [[5, 10, 77], [9, 10, 77], [5, 14, 77], [8, 10, 77]]
    assert [bindings(m, (2, 20, 4), True) for m in modes] == [
        [5, 20, 4], [10, 20, 4], [5, 25, 4], [10, 20, 4]]
    print('value/ref/name/restore:', results)
    dispatch()
    heap_tests()
    print('graphs with roots:', graph_tests())
    print('all checks passed')


if __name__ == '__main__':
    main()
