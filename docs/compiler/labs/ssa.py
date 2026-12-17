"""第 12 章。Python 3.9+，须与 flow.py 在同一目录。"""
from collections import Counter, defaultdict, deque
from itertools import product
import operator
from flow import NINE, reverse, orders, immediate, by_deletion, solve

# 每个单字符是变量或单个数字，支持五种二元运算，> 表示右移。
OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul,
       ">": operator.rshift, "=": lambda x, _: x}


def parse(rows):
    blocks = []
    for row in rows:
        block = []
        for s in row.split():
            x, rhs = s.split("=")
            op = rhs[1] if len(rhs) > 1 else "="
            args = tuple(int(v) if v.isdigit() else v for v in rhs[::2])
            block.append((x, op, args))
        blocks.append(block)
    return blocks


def frontiers(g):
    # 约定有一个无前驱的入口 0，所有结点可达，块对之间至多一条边。
    pred = reverse(g)
    assert not pred[0] and all(len(set(s)) == len(s) for s in g)
    rpo = orders(g)[1]
    assert len(rpo) == len(g)
    parent = immediate(g, rpo)[-1]
    df = [set() for _ in g]
    for y, ps in enumerate(pred):
        if len(ps) < 2:
            continue
        for p in ps:
            while p != parent[y]:
                if y in df[p]:
                    break
                df[p].add(y)
                p = parent[p]
    dom = by_deletion(g)
    for x in range(len(g)):
        direct = {y for y, ps in enumerate(pred)
                  if any(x in dom[p] for p in ps) and x not in dom[y]-{y}}
        assert df[x] == direct
    return parent, df


def place(g, code, mode):
    parent, df = frontiers(g)
    gen, kill, sites = [], [], defaultdict(set)
    for b, block in enumerate(code):
        u, k = set(), set()
        for x, _, args in block:
            u.update(y for y in args if type(y) is str and y not in k)
            k.add(x)
            sites[x].add(b)
        gen.append(u)
        kill.append(k)
    if mode == "maximal":
        return parent, [set(sites) if len(ps) > 1 else set() for ps in reverse(g)]
    if mode == "pruned":
        out = solve(g, range(len(g)), gen, kill)[-1]
        live = [u | (s-k) for u, k, s in zip(gen, kill, out)]
    phi = [set() for _ in g]
    candidates = set(sites) if mode == "minimal" else set.union(*gen)
    for x in sorted(candidates):
        seen = sites[x].copy()
        work = deque(sorted(seen))
        while work:
            for y in df[work.popleft()]:
                if mode == "pruned" and x not in live[y]:
                    continue
                if x not in phi[y]:
                    phi[y].add(x)
                    if y not in seen:
                        seen.add(y)
                        work.append(y)
    return parent, phi


def rename(g, code, mode, inputs):
    parent, phi = place(g, code, mode)
    children = [[] for _ in g]
    for b in range(1, len(g)):
        children[parent[b]].append(b)
    stack = defaultdict(list)
    counter = Counter()
    incoming = [{x: {} for x in sorted(xs)} for xs in phi]
    targets, result = [{} for _ in g], [[] for _ in g]

    def define(x):
        v = x + str(counter[x])
        counter[x] += 1
        stack[x].append(v)
        return v

    for x in inputs:
        define(x)

    def visit(b):
        saved = []

        def new(x):
            saved.append(x)
            return define(x)

        for x in incoming[b]:
            targets[b][x] = new(x)
        for x, op, args in code[b]:
            actual = tuple(v if type(v) is int else stack[v][-1] for v in args)
            result[b].append((new(x), op, actual))
        for c in g[b]:
            for x, slots in incoming[c].items():
                slots[b] = stack[x][-1]
        for child in children[b]:
            visit(child)
        for x in reversed(saved):
            stack[x].pop()

    visit(0)
    phis = [{targets[b][x]: slots for x, slots in d.items()}
            for b, d in enumerate(incoming)]
    validate(g, result, phis, inputs)
    return result, phis


def validate(g, code, phis, inputs):
    dom, pred = by_deletion(g), reverse(g)
    site = {x+"0": (0, -2) for x in inputs}
    for b, block in enumerate(code):
        for x in phis[b]:
            assert x not in site
            site[x] = b, -1
        for j, (x, _, _) in enumerate(block):
            assert x not in site
            site[x] = b, j
    for b, block in enumerate(code):
        for slots in phis[b].values():
            assert set(slots) == set(pred[b])
            for p, arg in slots.items():
                assert site[arg][0] in dom[p]
        for j, (_, _, args) in enumerate(block):
            for arg in args:
                if type(arg) is int:
                    continue
                d, k = site[arg]
                assert d in dom[b] and (d != b or k < j)


def execute(path, code, env, phis=None):
    env = env.copy()
    prev, log = None, []
    for b in path:
        if phis:
            # 先取完本组的旧值再写，不能在循环中边取边写。
            updates = {x: env[slots[prev]] for x, slots in phis[b].items()}
            env.update(updates)
        for x, op, args in code[b]:
            data = [y if type(y) is int else env[y] for y in args]
            env[x] = OPS[op](data[0], data[-1])
            log.append(env[x])
        prev = b
    return log


def serial(pairs):
    # 实验用易读的扫描版，位置名均不带 $ 前缀。
    todo = {d: s for d, s in pairs.items() if d != s}
    code = []
    while todo:
        sources = set(todo.values())
        ready = next((d for d in todo if d not in sources), None)
        if ready is not None:
            code.append((ready, todo.pop(ready)))
        else:
            d = next(iter(todo))
            tmp = "$" + str(len(code))
            code.append((tmp, d))
            todo = {x: tmp if y == d else y for x, y in todo.items()}
    return code


def test_serial():
    cases = 0
    for n in range(1, 7):
        for src in product(range(n), repeat=n):
            env = {x: x for x in range(n)}
            for dst, arg in serial(dict(enumerate(src))):
                env[dst] = env[arg]
            assert tuple(env[i] for i in range(n)) == src
            cases += 1
    assert cases == 50069
    print("parallel groups:", cases)
    for trips in range(1, 11):
        i, a, b = 1, 7, 11
        for _ in range(trips):
            # 入口发布 i1，尾部只写隔离位置 i。
            i1 = i
            i = i1+1
            x, y = a, b
            a, b = x, y
            env = {"a": a, "b": b}
            for d, s in serial({"a": "b", "b": "a"}):
                env[d] = env[s]
            a, b = env["a"], env["b"]
        assert i1 == trips and i == trips+1
        assert (a, b) == ((11, 7) if trips % 2 else (7, 11))


TOP, BOT = "?", "*"


def meet(a, b):
    return b if a == TOP else a if b == TOP or a == b else BOT


def transfer(op, data):
    if op == "phi":
        x = TOP
        for y in data:
            x = meet(x, y)
        return x
    if TOP in data:
        return TOP
    if op == "*" and 0 in data:
        return 0
    if BOT in data:
        return BOT
    return OPS[op](data[0], data[-1])


def sscp(eq, seeds):
    values = dict.fromkeys(eq, TOP)
    values.update(seeds)
    users = defaultdict(list)
    for dst, (_, args) in eq.items():
        for x in args:
            users[x].append(dst)
    work = deque(seeds)
    changes = []
    while work:
        x = work.popleft()
        for dst in users[x]:
            op, args = eq[dst]
            v = transfer(op, [values[a] for a in args])
            if v != values[dst]:
                assert meet(v, values[dst]) == v
                values[dst] = v
                changes.append((dst, v))
                work.append(dst)
    return values, changes


def test_sscp():
    eq = {"h": ("phi", ["start", "next"]), "next": ("+", ["h", "delta"])}
    for delta in (0, 2, BOT):
        result, log = sscp(eq, {"start": 17, "delta": delta})
        print("delta", delta, log)
        assert result["h"] == result["next"] == (17 if delta == 0 else BOT)
    domain = [TOP, BOT, -1, 0, 1, 2]
    for x, y, z in product(domain, repeat=3):
        assert meet(x, x) == x and meet(x, y) == meet(y, x)
        assert meet(x, meet(y, z)) == meet(meet(x, y), z)
        if meet(x, y) == y:
            for op in "+-*":
                a, b = transfer(op, [x, z]), transfer(op, [y, z])
                assert meet(a, b) == b


BOOK = parse(["i=1", "a=2 c=3", "b=i+1 c=i+2 d=i+3", "y=a+b z=c+d i=i+1",
              "", "a=i+4 d=i+5", "d=i+6", "b=i+7", "c=i+8"])
# 习题 5 增加入口 0，原块 k 在数组中为 k+1。
TASK = [(1,), (2, 4), (3,), (1,), (5, 7), (6,), (3,), (6,)]
EX = parse(["", "a=k+2 c=d-b d=a+b", "f=b-d k=d>2 e=c+a",
            "k=a-e f=e+k d=c+b", "f=i-d e=k>2 b=a+f",
            "d=b*2 g=2*2", "i=i+1 c=d>4", "d=b+1"])


def checks(g, code, routes, inputs):
    modes = ["maximal", "minimal", "semi", "pruned"]
    programs = []
    for mode in modes:
        new, phis = rename(g, code, mode, inputs)
        counts = (21, 13, 11, 7) if g == NINE else (27, 19, 14, 9)
        assert sum(map(len, phis)) == counts[modes.index(mode)]
        programs.append((new, phis))
        print(mode, sum(map(len, phis)), [list(p) for p in phis])
        if (g == NINE and mode == "semi") or (g == TASK and mode == "pruned"):
            for i in range(len(g)):
                print(i, phis[i], new[i])
    tested = 0
    for n in range(1, 5):
        for choices in product(routes, repeat=n):
            path = [0] + [b for r in choices for b in r] + ([4] if g == NINE else [])
            assert all(y in g[x] for x, y in zip(path, path[1:]))
            for start in (-7, 0, 5):
                data = {x: start+j for j, x in enumerate(inputs)}
                ref = execute(path, code, data)
                for result, phis in programs:
                    actual = execute(path, result, {x+"0": v for x, v in data.items()}, phis)
                    assert actual == ref
                tested += 1
    assert tested == 360
    print("path/input pairs:", tested)


def exercise_graphs():
    # 图 a 增加无前驱起点，标签平移一位。
    a = [(0,), (1, 2), (2,), (3,), (4, 9), (5,), (6,), (7, 8, 0), (0,), (), (5,)]
    a = [tuple(i+1 for i in row) for row in a]
    b = [(1, 6, 8), (2,), (3,), (4,), (5,), (), (7,), (2, 8), (4,)]
    c = [(1,), (2, 8), (3, 7), (4,), (2, 5), (1, 6), (), (4,), (9, 11), (10,), (5,), (10,)]
    for g, shift, wanted in [(a, 1, (3, 5)), (b, 0, (4, 5)), (c, 0, (2, 10))]:
        p, df = frontiers(g)
        print("parents:", [x-shift for x in p[shift:]], "DF:",
              [{v-shift for v in df[x+shift]} for x in wanted])


if __name__ == "__main__":
    exercise_graphs()
    checks(NINE, BOOK, [(1, 2, 3), (1, 5, 6, 7, 3), (1, 5, 8, 7, 3)], "abcdyz")
    checks(TASK, EX, [(1, 2, 3), (1, 4, 5, 6, 3), (1, 4, 7, 6, 3)], "abcdefgik")
    test_serial()
    test_sscp()
    print("Chapter 12 checks passed.")
