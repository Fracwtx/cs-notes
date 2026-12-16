"""第 10 章。Python 3.9+，只用标准库，运行时请保留 assert。"""
from collections import defaultdict
from copy import deepcopy
from itertools import product, count
from heapq import heappush, heappop
from random import Random
import operator

MASK = 2**32 - 1
OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul}


def block(rows):
    # 一行一个赋值，也可用分号分开。右端只有复制、二元运算两种。
    code = []
    for row in rows.replace(";", "\n").splitlines():
        if not row.strip():
            continue
        dest, eq, *args = row.split()
        assert eq == "=" and len(args) in (1, 3)
        code.append((dest, tuple(int(x) if x.isdigit() else x for x in args)))
    return code


def run(code, inputs):
    env = inputs.copy()

    def read(x):
        return x if type(x) is int else env[x]

    for dst, args in code:
        v = read(args[0])
        if len(args) == 3:
            v = OPS[args[1]](v, read(args[2])) & MASK
        env[dst] = v
    return env


class LVN:
    def __init__(self):
        self.v = {}
        self.holders = defaultdict(dict)  # 按插入顺序选一个代表
        self.expr = {}
        self.const = {}
        self.literal = {}
        self.next_id = 0

    def new(self):
        k = self.next_id
        self.next_id += 1
        return k

    def bind(self, x, k):
        if x in self.v:
            del self.holders[self.v[x]][x]
        self.v[x] = k
        self.holders[k][x] = None

    def value(self, x):
        if type(x) is int:
            x &= MASK
            if x not in self.const:
                k = self.new()
                self.const[x], self.literal[k] = k, x
            return self.const[x]
        if x not in self.v:
            self.bind(x, self.new())
        return self.v[x]

    def simplify(self, op, a, b):
        l, r = self.literal.get(a), self.literal.get(b)
        if l is not None and r is not None:
            return self.value(OPS[op](l, r))
        if op == "-" and a == b:
            return self.value(0)
        if op == "*" and (l == 0 or r == 0):
            return self.value(0)
        if (op in "+-" and r == 0) or (op == "*" and r == 1):
            return a
        if (op == "+" and l == 0) or (op == "*" and l == 1):
            return b
        return self.new()

    def rewrite(self, code):
        out, trace = [], []
        for dst, args in code:
            a = self.value(args[0])
            if len(args) == 1:
                k = a
            else:
                op, b = args[1], self.value(args[2])
                if op in "+*" and a > b:
                    a, b = b, a
                key = (op, a, b)
                if key not in self.expr:
                    self.expr[key] = self.simplify(*key)
                k = self.expr[key]
            if k in self.literal:
                args = (self.literal[k],)
            elif self.holders[k]:
                args = (next(iter(self.holders[k])),)
            out.append((dst, args))
            self.bind(dst, k)
            trace.append(k)
        return out, trace


B0 = block("""t1 = a + b; t2 = t1 + c; t3 = t2 + d
t4 = b + a; t5 = t3 + e; t6 = t4 + f
t7 = a + b; t8 = t4 - t7; t9 = t8 * t6""")
B1 = block("""t1 = a * b; t2 = t1 * 2; t3 = t2 * c
t4 = 7 + t3; t5 = t4 + d; t6 = t5 + 3
t7 = t4 + e; t8 = t6 + f; t9 = t1 + 6""")
TREES = block("""t1 = 13 + s; t2 = t1 + t; t3 = t2 + 4
t4 = t3 * u; t5 = 3 * t4; t6 = v * t5
t7 = w + x; t8 = t7 + y; t9 = t8 + z
t10 = t3 * t7; t11 = t3 + t9""")
BOOK = block("""r0 = 17 + t; t3 = r0 + s; t7 = x + w
r1 = z + y; r2 = r1 + t7; t11 = r2 + t3; t10 = t7 * t3
r3 = 3 * v; r4 = r3 * u; t6 = r4 * t3""")


def uses(code):
    last, clients, positions, reaching = {}, defaultdict(list), defaultdict(set), {}
    for i, (x, args) in enumerate(code, 1):
        for y in args[::2]:
            if type(y) is str:
                j = last.get(y, -1)
                positions[y].add(i)
                reaching[y, i] = j
                clients[y, j].append(i)
        last[x] = i
    return dict(positions), reaching, clients


def balance(code, live):
    # 仅处理输入名与结果名分离、每个结果单定义的纯二元运算块。
    # 只发射出口所需的计算。相同秩时按入堆先后取出。
    defs = dict(code)
    assert len(defs) == len(code)
    _, reaching, clients = uses(code)
    assert all(x not in defs or j > 0 for (x, _), j in reaching.items())
    cuts = set(live)
    for i, (x, (_, op, _)) in enumerate(code, 1):
        js = clients[x, i]
        if len(js) > 1 or any(code[j-1][1][1] != op for j in js):
            cuts.add(x)
    out, rank, seq = [], {}, count()
    fresh = count()
    names = set(defs) | {x for x, _ in reaching}
    assert not any(x.startswith("_") for x in names)

    def visit(x):
        if x in rank or x not in defs:
            return
        l, op, r = defs[x]
        if op not in "+*":
            visit(l)
            visit(r)
            out.append((x, defs[x]))
            rank[x] = 1
            return
        heap = []

        def put(y, weight):
            heappush(heap, (weight, next(seq), y))

        def flatten(y):
            if type(y) is int:
                put(y, 0)
            elif y not in defs:
                put(y, 1)
            elif y in cuts or defs[y][1] != op:
                visit(y)
                put(y, rank[y])
            else:
                flatten(defs[y][0])
                flatten(defs[y][2])

        flatten(l)
        flatten(r)
        while len(heap) > 1:
            u, _, a = heappop(heap)
            v, _, b = heappop(heap)
            if type(a) is int and type(b) is int:
                z = OPS[op](a, b) & MASK
            else:
                z = "_" + str(next(fresh)) if heap else x
                out.append((z, (a, op, b)))
            put(z, u + v)
        rank[x], _, val = heappop(heap)
        if type(val) is int:
            out.append((x, (val,)))

    for root in live:
        visit(root)
    return out


def height(code):
    h = defaultdict(lambda: 1)
    for x, (a, _, b) in code:
        h[x] = 1 + max(h[a], h[b])
    return h


def test_blocks():
    assert LVN().rewrite(B0)[1] == [2, 4, 6, 2, 8, 10, 2, 11, 11]
    assert LVN().rewrite(B1)[1] == list(range(2, 19, 2))
    for code, expected in [(B0, ["147", "147", "2", "3", "5", "6",
                                "2", "3", "5", "68", "", "9", "8", "9", ""]),
                           (B1, ["1", "1", "3", "5", "7", "8",
                                 "29", "3", "4", "57", "6", "8", "", "", ""])]:
        pos, reaching, _ = uses(code)
        names = list("abcdef") + [f"t{i}" for i in range(1, 10)]
        assert [set(map(int, s)) for s in expected] == [pos.get(x, set()) for x in names]
        assert all(d == (int(x[1:]) if x.startswith("t") else -1)
                   for (x, _), d in reaching.items())
    seq = block("x = x + 1; y = x + x; x = y + 1")
    assert uses(seq)[2]["x", 1] == [2, 2]
    assert LVN().rewrite(block("a = b + c; b = a - d; c = b + c; d = a - d"))[1] == [2, 4, 5, 4]
    for end, expected in [("", ("b",)), ("b = 18;", ("x", "+", "y"))]:
        example = block("a = x + y; b = x + y; a = 17;" + end + "c = x + y")
        assert LVN().rewrite(example)[0][-1][1] == expected
    assert LVN().rewrite(block("x = 4294967295 + 1; z = x + y"))[0][-1][1] == ("y",)
    assert [height(code)[x] for code in [TREES, BOOK] for x in ("t6", "t11")] == [7, 5, 4, 4]
    all_const = block("a = 5 + 6; b = a + 7")
    assert balance(all_const, ["b"]) == [("b", (18,))]
    cases = 0
    for code, names, live in [(B0, "abcdef", ["t3", "t9"]),
                              (B1, "abcdef", ["t7", "t8", "t9"]),
                              (TREES, "stuvwxyz", ["t11", "t10", "t6"])]:
        rewrites = [LVN().rewrite(code)[0], balance(code, live)]
        if code == TREES:
            rewrites.append(BOOK)
        for values in product((0, 2, MASK), repeat=len(names)):
            env = dict(zip(names, values))
            ref = run(code, env)
            for result in rewrites:
                got = run(result, env)
                assert all(got[x] == ref[x] for x in live)
            cases += 1
    rng = Random(910)
    for _ in range(1500):
        names = list("abcd")
        atoms = names + [0, 1, 3, MASK]
        code = [(rng.choice(names), (rng.choice(atoms), rng.choice("+-*"), rng.choice(atoms)))
                for _ in range(24)]
        env = {x: rng.getrandbits(32) for x in names}
        assert run(code, env) == run(LVN().rewrite(code)[0], env)
    print("blocks:", cases, "inputs and 1500 redefinition tests")


def regions(code, edges):
    """教学实现。复制每个后继的状态，保留一条父路径供检查。"""
    indegree = [0] * len(code)
    for successors in edges:
        for s in successors:
            indegree[s] += 1
    work, out, paths = {0}, {}, {}

    def visit(b, env, prefix):
        paths[b] = prefix + (b,)
        out[b] = env.rewrite(code[b])[0]
        for s in edges[b]:
            if s in out:
                continue
            if s and indegree[s] == 1:
                visit(s, deepcopy(env), paths[b])
            else:
                work.add(s)

    while work:
        b = work.pop()
        if b not in out:
            visit(b, LVN(), ())
    return out, paths


def paths_test():
    base = LVN()
    base.value("a")
    arm = deepcopy(base)
    assert arm.value("x") == base.value("y") == 1
    assert "x" not in base.v and "y" not in arm.v
    edges = [(1, 3), (2,), (), (4, 6), (5,), (2,), (5,)]
    fragments = [block(s) for s in [
        "m = a + b; n = a + b", "p = c + d; r0 = c + d",
        "y = a + b; z = c + d", "q = a + b; r1 = c + d",
        "e0 = b + 18; s = a + b; u0 = e0 + f",
        "v = a + b; w = c + d; x = e2 + f", "e1 = a + 17; t = c + d; u1 = e1 + f"]]
    # 汇合处用独立入口值表示已经选好的 φ 结果。
    out, _ = regions(fragments, edges)
    copies = {x for code in out.values() for x, args in code if len(args) == 1}
    assert copies == {"n", "r0", "q", "s", "t"}
    out, _ = regions([block(s) for s in ("x = 1", "x = 2", "y = x + 3")], [(1, 2), (), ()])
    assert out[2] == [("y", (4,))]
    edges = [(1,), (3, 2), (), (4, 6), (5,), (2, 1), (7, 5), (5,)]
    code = [block(s) for s in [
        "c = a + b; b = b * c; m = d - d; f = 0",
        "a = a - e; b = b + a", "b = b * c; a = b - a; g = f + 1",
        "b = b * c; f = 1", "e = a + b; d = d - e", "c = b * c; g = f + 3",
        "g = 30; e = b - a", "b = f + g; d = d - e"]]
    out, paths = regions(code, edges)
    assert set(paths.values()) == {(0,), (1,), (1, 3), (1, 3, 4), (1, 3, 6),
                                   (1, 3, 6, 7), (5,), (2,)}
    assert out[0][2] == ("m", (0,)) and out[7][0] == ("b", (31,))
    assert out[5] == code[5]
    totals = 0

    def walk(b, before, after, visits):
        nonlocal totals
        left, right = run(code[b], before), run(out[b], after)
        assert left == right
        if b == 2:
            totals += 1
        for s in edges[b]:
            if s != 1 or visits < 3:
                walk(s, left, right, visits + (s == 1))

    for values in product((0, 1, MASK), repeat=4):
        init = dict(zip("abde", values))
        walk(0, init, init, 0)
    print("terminating graph paths with inputs:", totals)


def matrix(n, m, h, k):
    # 参照版按列取二维列表。分组版用有填充的扁平存储。
    cols = [[2*i - j + 1 for i in range(n)] for j in range(m)]
    x = [3*j - 7 for j in range(m)]
    flat = [v for col in cols for v in col + [None]*(h-n)]
    ref = list(range(n))
    got = ref.copy()
    for j, col in enumerate(cols):
        for i in range(n):
            ref[i] += col[i] * x[j]
    r = m % k
    sizes = [1 << t for t in range(r.bit_length()) if r & (1 << t)] + [k]*(m//k)
    first, accesses = 0, 0
    for width in sizes:
        base = first * h
        for i in range(n):
            z = got[i]
            for t in range(width):
                z += flat[base+t*h] * x[first+t]
            got[i] = z
            base += 1
            accesses += width + 2
        first += width
    assert ref == got and first == m
    return sizes, accesses


def stencil(n, m, fast):
    # Python 下标从 0 开始。两版严格保留五项加法顺序。
    a = [[float(3*i*i - 7*j + i*j) for j in range(m)] for i in range(n)]
    if min(n, m) < 3:
        return a
    for i in range(1, n-1):
        def step(j, left, mid, right):
            a[i][j] = .2 * (left + mid + right + a[i-1][j] + a[i+1][j])
        p, q = a[i][:2]
        if not fast:
            for j in range(1, m-1):
                r = a[i][j+1]
                step(j, p, q, r)
                p, q = q, r
            continue
        j = 1
        for _ in range((m-2)//3):
            r = a[i][j+1]
            step(j, p, q, r)
            p = a[i][j+2]
            step(j+1, q, r, p)
            q = a[i][j+3]
            step(j+2, r, p, q)
            j += 3
        if j < m-1:
            r = a[i][j+1]
            step(j, p, q, r)
        if j+1 < m-1:
            p = a[i][j+2]
            step(j+1, q, r, p)
    return a


def loops():
    assert matrix(3, 19, 5, 16) == ([1, 2, 16], 75)
    assert matrix(3, 45, 5, 16)[0] == [1, 4, 8, 16, 16]
    cases = 0
    for n, m, pad, k in product(range(8), range(35), range(3), (1, 2, 4, 8, 16)):
        matrix(n, m, n+pad, k)
        cases += 1
    for n, m in product(range(12), range(20)):
        assert stencil(n, m, True) == stencil(n, m, False)
    print("matrix:", cases, "stencil: 240")


if __name__ == "__main__":
    test_blocks()
    paths_test()
    loops()
    print("Chapter 10 checks passed.")
