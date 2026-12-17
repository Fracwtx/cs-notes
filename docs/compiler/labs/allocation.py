"""第18章。逆扫、实际插入溢出代码、穷举离线替换与小图着色。"""
from itertools import product, combinations
from functools import lru_cache
from math import inf
from collections import Counter

# (目的源名, 操作, 输入源名)。a..d 表示从四个输入位置读，2 是立即数。
block = [("a", "a", ""), ("t", "2", ""), ("b", "b", ""),
         ("c", "c", ""), ("d", "d", ""), ("a", "*", "at"),
         ("a", "*", "ab"), ("a", "*", "ac"), ("a", "*", "ad"),
         (None, "out", "a")]


def rename(code):
    vr, nu, rows, peak = {}, {}, [], 0

    def name(x):
        if x not in vr:
            vr[x] = name.count
            name.count += 1
        return vr[x], nu.get(x, inf)
    name.count = 0
    for i in range(len(code), 0, -1):
        dst, op, args = code[i - 1]
        target = None
        if dst is not None:
            target = name(dst)
            del vr[dst]
            nu.pop(dst, None)
        uses = [name(x) for x in args]  # 读完同一条的全部 NU 才能更新
        for x in args:
            nu[x] = i
        peak = max(peak, len(vr))
        rows.append((target, op, uses))
    assert not vr, "该实验的普通输入必须先定义"
    return rows[::-1], peak


def allocate(code, k):
    """统一按脏值首次溢出处理，帧指针专用，使用固定偏移。"""
    rows, _ = rename(code)
    where, owner, next_use = {}, {}, {}
    free = list(reversed(range(k)))
    saved, out = set(), []

    def release(p):
        v = owner.pop(p)
        del where[v], next_use[p]
        free.append(p)

    def acquire(v, distance, protected):
        if not free:
            p = max((q for q in owner if q not in protected),
                    key=lambda q: (next_use[q], -q))
            old = owner[p]
            if old not in saved:
                out.append(("save", old, (p,)))
                saved.add(old)
            release(p)
        p = free.pop()
        where[v], owner[p], next_use[p] = p, v, distance
        return p

    for target, op, reads in rows:
        protected = {where[v] for v, _ in reads if v in where}
        sources = []
        for v, distance in reads:
            if v not in where:
                assert v in saved
                p = acquire(v, distance, protected)
                out.append(("get", p, (v,)))
            p = where[v]
            sources.append(p)
            protected.add(p)
            next_use[p] = distance
        for v, distance in dict(reads).items():
            if distance == inf:
                release(where[v])
        p = None
        if target:
            v, distance = target
            p = acquire(v, distance, set())
        out.append((op, p, tuple(sources)))
        if target and target[1] == inf:
            release(p)
        assert len(owner) == len(where) == len(next_use)
        assert all(owner[p] == v for v, p in where.items())
        assert sorted(free + list(owner)) == list(range(k))
    return out


def execute(ops, data):
    r, slots = {}, {}
    for op, dest, args in ops:
        if op == "save":
            slots[dest] = r[args[0]]
        elif op == "get":
            r[dest] = slots[args[0]]
        elif op == "out":
            return r[args[0]]
        elif op in ("*", "+"):
            x, y = (r[i] for i in args)
            r[dest] = x * y if op == "*" else x + y
        else:
            r[dest] = 2 if op == "2" else data[op]
    raise AssertionError("missing output")


def cache_costs(seq, k):
    """只考查单次读请求，等价于干净缓存，每次缺失花 1。"""
    @lru_cache(None)
    def optimum(i, held):
        if i == len(seq):
            return 0
        x = seq[i]
        if x in held:
            return optimum(i + 1, held)
        if len(held) < k:
            return 1 + optimum(i + 1, held | {x})
        return 1 + min(optimum(i + 1, (held - {v}) | {x}) for v in held)

    held, cost = set(), 0
    for i, x in enumerate(seq):
        if x not in held:
            if len(held) == k:
                tail = seq[i + 1:]
                held.remove(max(held, key=lambda v: tail.index(v) if v in tail else inf))
            held.add(x)
            cost += 1
    return cost, optimum(0, frozenset())


def build(rows, live_out=()):
    """逆扫一个块。每行是目的、输入元组、是否纯复制。"""
    edges, live = set(), set(live_out)
    for dst, args, move in reversed(rows):
        if dst is not None:
            live.discard(dst)
            for x in live:
                if not (move and x == args[0]):
                    edges.add(''.join(sorted((x, dst))))
        live.update(args)
    return edges, live


def graph(n, pairs):
    g = {v: set() for v in range(1, n + 1)}
    for a, b in pairs:
        g[a].add(b)
        g[b].add(a)
    return g


def color(g, k, force=None):
    active, stack, mark = set(g), [], []
    while active:
        degree = {v: len(g[v] & active) for v in active}
        low = [v for v in active if degree[v] < k]
        if low:
            v = min(low)
        else:
            v = force if force in active else min(active, key=lambda u: (-degree[u], u))
            mark.append(v)
            force = None
        active.remove(v)
        stack.append(v)
    assignment, failed = {}, []
    for v in reversed(stack):
        left = set(range(1, k + 1)) - {assignment.get(u) for u in g[v]}
        if left:
            assignment[v] = min(left)
        else:
            failed.append(v)
            assert v in mark
    assert all(assignment.get(u) != assignment[v] for v in assignment for u in g[v])
    return stack, mark, assignment, failed


def possible(g, k):
    return any(all(c[u-1] != c[v-1] for v in g for u in g[v])
               for c in product(range(k), repeat=len(g)))


def main():
    rows, peak = rename(block)
    assert peak == 5
    assert [dst[0] for dst, op, uses in rows if dst] == [7, 8, 6, 4, 2, 5, 3, 1, 0]
    double = [("a", "a", ""), ("a", "+", "aa"), (None, "out", "a")]
    assert rename(double)[0][1][2] == [(1, inf), (1, inf)]
    assert execute(allocate(double, 1), {"a": 7}) == 14
    for k in range(2, 6):
        ops = allocate(block, k)
        print("k", k, "counts", Counter(x[0] for x in ops))
        if k == 3:
            print(*ops, sep="\n")
        for a, b, c, d in product(range(-2, 3), repeat=4):
            assert execute(ops, dict(a=a, b=b, c=c, d=d)) == 2*a*b*c*d
    for seq in product(range(3), repeat=8):
        assert len(set(cache_costs(seq, 2))) == 1
    before = [("b", "a", True), ("v", "ab", False), ("c", "a", True),
              ("x", "bw", False), ("z", "cy", False)]
    after = [("v", "aa", False), ("c", "a", True), ("x", "aw", False), ("z", "cy", False)]
    assert "bc" in build(before)[0] and "ac" not in build(after)[0]
    for code, edges in [([("b", "", False), (None, "b", False), ("d", "", False)], {"ab", "ad"}),
                        ([("b", "", False), ("d", "", False), (None, "b", False)], {"ab", "ad", "bd"})]:
        assert build(code, "ad") == (edges, {"a"})
    pairs = [(int(x), int(y)) for x, y in "12 13 15 24 25 26 27 35 46 47 56 57".split()]
    g = graph(7, pairs)
    assert possible(g, 3) and not possible(g, 2)
    for v in [None, 4, 5, 6, 7]:
        print("choice", v, color(g, 3, v))
    all_edges = list(combinations(range(1, 6), 2))
    counts = Counter()
    for mask in range(1 << len(all_edges)):
        g = graph(5, [e for i, e in enumerate(all_edges) if mask >> i & 1])
        stack, marked, painted, failed = color(g, 3)
        exact = possible(g, 3)
        assert failed or exact
        counts[bool(marked), bool(failed), exact] += 1
    print("candidate, failure, feasible:", counts)
    print("OK: 2500 block executions, 6561 reference strings, 1024 graphs")


if __name__ == "__main__":
    main()
