"""第 15 章。整数按数学整数计算，除专门标出的 8 位反例外。"""
from collections import deque
from itertools import product
from math import factorial

TOP, BOT = "?", "many"


def meet(x, y):
    if x == TOP or x == y:
        return y
    return x if y == TOP else BOT


def mul(x, y):
    if TOP in (x, y):
        return TOP
    if 0 in (x, y):
        return 0
    return BOT if BOT in (x, y) else x * y


def equal(x, y):
    if TOP in (x, y):
        return TOP
    return BOT if BOT in (x, y) else int(x == y)


def solve(back, flag, forced=False, reverse=False, show=False):
    # φ 用前驱标记槽。每对块至多一条边，E 是虚拟入口。
    phi = {"H": {"x": {"E": 1, "L": back, "P": 2}}}
    body = {"H": [("test", equal, ("x", 1))],
            "F": [("y", mul, ("x", 4))]}
    end = {"H": ("test", "L", "P"), "L": ("flag", "H", "F"),
           "P": ("H",), "F": ()}
    v = {"x": TOP, "y": TOP, "test": TOP, "flag": flag}
    readers = {"x": ["H", "F"], "test": ["H"], "y": []}
    live, seen = set(), set()
    control, data = deque([("E", "H")]), deque()

    def lower(name, candidate):
        old = v[name]
        v[name] = meet(old, candidate)
        if old != v[name]:
            if show:
                print(name, old, "->", v[name])
            data.extend(readers[name])

    def evaluate(b):
        pending = []
        for target, slots in phi.get(b, {}).items():
            val = TOP
            for p, a in slots.items():
                if (p, b) in live:
                    val = meet(val, v.get(a, a))
            pending.append((target, val))
        for target, val in pending:
            lower(target, val)
        for target, op, args in body.get(b, []):
            lower(target, op(*(v.get(x, x) for x in args)))
        term = end[b]
        if len(term) < 2:
            dests = term
        else:
            c, t, f = term
            cond = v[c]
            if forced or cond == BOT:
                dests = (t, f)
            elif cond == TOP:
                dests = ()
            else:
                dests = (t if cond else f,)
        control.extend((b, j) for j in dests if (b, j) not in live)

    while control or data:
        if control and (not reverse or not data):
            edge = control.pop() if reverse else control.popleft()
            if edge in live:
                continue
            live.add(edge)
            if show:
                print("edge", edge)
            b = edge[1]
            seen.add(b)
            evaluate(b)
        else:
            b = data.pop() if reverse else data.popleft()
            if b in seen:
                evaluate(b)
    return v, live


def components(graph):
    index, low, stack, inside, result = {}, {}, [], set(), []

    def dfs(u):
        index[u] = low[u] = len(index)
        stack.append(u)
        inside.add(u)
        for v in graph[u]:
            if v not in index:
                dfs(v)
                low[u] = min(low[u], low[v])
            elif v in inside:
                low[u] = min(low[u], index[v])
        if low[u] == index[u]:
            part = set()
            while True:
                v = stack.pop()
                inside.remove(v)
                part.add(v)
                if v == u:
                    break
            result.append(part)

    for u in graph:
        if u not in index:
            dfs(u)
    return result


def check_components():
    # 所有带自环选择的三个顶点有向图，与双向可达定义比较。
    for bits in range(512):
        g = {u: [v for v in range(3) if bits & (1 << (3*u + v))]
             for u in range(3)}
        reach = {u: {u} | set(g[u]) for u in g}
        for k, u in product(g, repeat=2):
            if k in reach[u]:
                reach[u] |= reach[k]
        parts = components(g)
        ids = {u: i for i, group in enumerate(parts) for u in group}
        for u, v in product(g, repeat=2):
            assert (ids[u] == ids[v]) == (v in reach[u] and u in reach[v])
            if v in g[u]:
                assert ids[v] <= ids[u]


def clone_recurrence():
    # 假设分量已分类。每个环仅含一个 φ 和一个 add。
    graph = {"i": ("phi", 1, "next"), "next": ("add", "i", 1)}
    memo = {}

    def reduce(name, scale, bias):
        key = (name, scale, bias)
        if key in memo:
            return memo[key]
        new = "v" + str(len(memo))
        memo[key] = new  # 在访问回边之前登记
        op, x, y = graph[name]
        if op == "phi":
            graph[new] = ("phi", scale * x + bias, reduce(y, scale, bias))
        else:
            graph[new] = ("add", reduce(x, scale, bias), scale * y)
        return new

    name = "i"
    for k, d, expected in [(1, -1, (0, 1)), (4, 0, (0, 4)), (1, 1000, (1000, 4))]:
        old = name
        name = reduce(old, k, d)
        assert reduce(old, k, d) == name
        _, start, nxt = graph[name]
        _, parent, step = graph[nxt]
        assert parent == name and (start, step) == expected
    assert len(graph) == 8
    print("recurrences", graph)
    return graph[name][1], graph[graph[name][2]][2]


def check_addresses():
    start, step = clone_recurrence()
    limit, p, used = 1000 + 396, start, []
    while True:
        used.append(p)
        p += step
        if p > limit:
            break
    assert used == [1000 + 4*(i-1) for i in range(1, 101)]
    assert p == 1400 and used[-1] == 1396
    count = 0
    for base, stride, k, d, bound in product(range(-3, 4), range(-3, 4),
                                             (-4, -1, 1, 3), (-7, 0, 5), range(-4, 5)):
        t = k * base + d
        for it in range(12):
            x = base + it * stride
            assert t == k*x + d
            rhs = k*bound + d
            assert (x <= bound) == (t <= rhs if k > 0 else t >= rhs)
            t += k*stride
            count += 1
    assert count == 63504
    assert 63 < 64 and (4*63) % 256 > (4*64) % 256
    print("affine checks:", count)


def check_sccp():
    for back, flag in product((1, 2), (0, 1, BOT)):
        v, live = solve(back, flag, show=(flag == BOT))
        assert (v, live) == solve(back, flag, reverse=True)
        changed = back == 2 and flag != 0
        assert v["x"] == (BOT if changed else 1)
        assert (("H", "P") in live) == changed
        if flag != 1:
            assert v["y"] == (BOT if changed else 4)
        else:
            assert v["y"] == TOP
    assert solve(1, BOT, forced=True)[0]["x"] == BOT
    domain = (TOP, 0, 1, 2, BOT)
    for x, y, a, b in product(domain, repeat=4):
        if meet(x, a) == x and meet(y, b) == y:
            for op in (mul, equal, meet):
                lo, hi = op(x, y), op(a, b)
                assert meet(lo, hi) == lo


if __name__ == "__main__":
    check_sccp()
    check_components()
    check_addresses()
    print("sequences:", 15**10, factorial(15)//factorial(5))
    print("Chapter 15 checks passed.")
