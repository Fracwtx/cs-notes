"""章 13。仅标准库。无向生成树用有向端点对保存边的身份。"""
from collections import defaultdict, deque
from heapq import heappush, heappop
from itertools import groupby, permutations, product

HOT = [(0, 1, 7), (2, 3, 5), (4, 3, 5), (1, 2, 5),
       (0, 5, 3), (5, 4, 3), (1, 4, 2)]
SMALL = [(2, 3, 8), (0, 2, 7), (0, 4, 2), (4, 3, 2),
         (0, 1, 1), (1, 2, 1)]


def layout(edges):
    adj = defaultdict(list)
    w = {}
    for x, y, k in edges:
        assert (x, y) not in w
        w[x, y] = k
        adj[x].append(y)
    nodes = {i for e in w for i in e}
    owner = {i: i for i in nodes}
    chains = {i: [i] for i in nodes}
    rank = {i: len(edges) for i in nodes}
    for p, (x, y, _) in enumerate(sorted(
            (e for e in edges if e[0] != e[1]), key=lambda e: -e[2])):
        a, b = owner[x], owner[y]
        rank[b] = min(rank[b], p)
        if a != b and chains[a][-1] == x and chains[b][0] == y and y != 0:
            rank[a] = min(rank[a], rank.pop(b))
            for z in chains.pop(b):
                owner[z] = a
                chains[a].append(z)
    heap, seen, order = [(rank[0], 0)], {0}, []
    while heap:
        _, a = heappop(heap)
        order.extend(chains[a])
        for x in chains[a]:
            for y in adj[x]:
                b = owner[y]
                if b not in seen:
                    seen.add(b)
                    heappush(heap, (rank[b], b))
    assert sorted(order) == sorted(nodes)
    score = sum(w.get(pair, 0) for pair in zip(order, order[1:]))
    return score, order, [(chains[i], rank[i]) for i in sorted(chains)]


def variants(edges):
    # 只供很小的同权组。组内输入顺序就是基准判平规则。
    sorted_edges = sorted(edges, key=lambda e: -e[2])
    groups = [list(g) for _, g in groupby(sorted_edges, key=lambda e: e[2])]
    for batch in product(*(permutations(g) for g in groups)):
        flat = sum(batch, ())
        yield layout(flat), flat


def recover(tree, measured):
    unknown = defaultdict(set)
    net = defaultdict(int)
    for x, y in tree:
        assert x != y
        for v in (x, y):
            unknown[v].add((x, y))
    counts = dict(measured)

    def add(x, y, k):
        assert k >= 0
        net[x] -= k
        net[y] += k

    for (x, y), k in measured.items():
        add(x, y, k)
    q = deque(v for v in unknown if len(unknown[v]) == 1)
    while q:
        v = q.popleft()
        if not unknown[v]:
            continue
        x, y = e = next(iter(unknown[v]))
        k = net[v] if v == x else -net[v]
        counts[e] = k
        add(x, y, k)
        for z in (x, y):
            unknown[z].remove(e)
            if len(unknown[z]) == 1:
                q.append(z)
    assert not any(net.values()) and len(counts) == len(tree) + len(measured)
    return counts

CASES = [
    [(0, 1, 10), (0, 2, 5), (1, 3, 5), (1, 4, 5),
     (2, 3, 4), (2, 4, 1), (3, 5, 9), (4, 5, 6)],
    [(0, 1, 9), (0, 2, 7), (1, 3, 5), (1, 4, 4),
     (2, 3, 5), (2, 4, 2), (3, 5, 10), (4, 5, 6)]
]
CALLS = [(5, 5, 50), (5, 6, 104), (5, 4, 52), (1, 2, 20),
         (1, 4, 10), (1, 3, 10), (0, 1, 10), (0, 5, 2)]


def cluster(nodes, calls, choices=()):
    lists = {i: [i] for i in nodes}
    weights = defaultdict(int)
    for x, y, k in calls:
        if x != y:
            weights[x, y] += k
    choices = iter(choices)
    trace = []
    while weights:
        maximum = max(weights.values())
        edges = sorted(e for e, k in weights.items() if k == maximum)
        e = next(choices, edges[0]) if len(edges) > 1 else edges[0]
        assert e in edges
        x, y = e
        lists[x].extend(lists.pop(y))
        fresh = defaultdict(int)
        for (a, b), w in weights.items():
            a, b = (x if a == y else a), (x if b == y else b)
            if a != b:
                fresh[a, b] += w
        weights = fresh
        trace.append((x, y, maximum, lists[x][:]))
    return lists, trace


def test_layout():
    assert layout(HOT) == (20, [0, 1, 2, 3, 5, 4],
                           [([0, 1, 2, 3], 0), ([5, 4], 4)])
    other = HOT[:1] + [HOT[2], HOT[1]] + HOT[3:]
    assert layout(other) == (20, [0, 1, 2, 5, 4, 3],
                             [([0, 1, 2], 0), ([5, 4, 3], 1)])
    assert layout(SMALL)[:2] == (15, [0, 2, 3, 4, 1])
    assert layout([(0, 1, 1), (1, 2, 9), (2, 1, 8), (2, 3, 1)])[0] == 11
    got = recover([(0, 1), (1, 2), (2, 3), (4, 3), (5, 4)],
                  {(3, 0): 10, (0, 5): 3, (1, 4): 2})
    assert got == {(x, y): k for x, y, k in HOT + [(3, 0, 10)]}
    for case, base in zip(CASES, (25, 26)):
        balance = [0] * 6
        for x, y, k in case:
            balance[x] -= k
            balance[y] += k
        assert balance[0] == -balance[-1] and not any(balance[1:-1])
        best, _ = max(variants(case), key=lambda a: a[0][0])
        assert layout(case)[:2] == (base, [0, 1, 3, 5, 2, 4])
        assert best[:2] == (28, [0, 1, 4, 2, 3, 5])
        print("tie:", layout(case), best)
    for choices in [[(1, 5)], [(1, 3), (0, 1)], [(0, 1)]]:
        lists, trace = cluster(range(7), CALLS, choices)
        if choices[0] == (1, 5):
            assert trace[4][2] == 12 and lists[0] == [0, 1, 2, 5, 6, 4, 3]
        else:
            assert lists[0] == ([0, 1, 2, 3, 5, 6, 4] if len(choices) == 2
                                else [0, 1, 2, 5, 6, 4, 3])
        print("clusters:", trace)
    assert cluster(range(4), [(1, 0, 2), (1, 0, 1), (0, 1, 2),
                              (3, 3, 8)])[0] == {1: [1, 0], 2: [2], 3: [3]}


TOP, BOT = "T", "B"


def meet(a, b):
    if a == TOP:
        return b
    if b == TOP or a == b:
        return a
    return BOT


def propagate(names, bindings, sparse=True):
    # (接收者, 支持集的有序表示, 整数函数)。空支持集也可产生 BOT。
    values = dict.fromkeys(names, TOP)
    users = defaultdict(list)
    for binding in bindings:
        for x in set(binding[1]):
            users[x].append(binding)

    def update(binding):
        y, support, fn = binding
        args = [values[x] for x in support]
        new = TOP if TOP in args else BOT if BOT in args else fn(*args)
        old = values[y]
        values[y] = meet(old, new)
        return values[y] != old

    trail = []
    if sparse:
        q = deque(names)
        pending = set(names)
        for binding in bindings:
            update(binding)
        trail.append(("init", values.copy()))
        while q:
            x = q.popleft()
            pending.remove(x)
            for binding in users[x]:
                y = binding[0]
                if update(binding):
                    trail.append((y, values.copy()))
                    if y not in pending:
                        q.append(y)
                        pending.add(y)
    else:
        while any([update(binding) for binding in bindings]):
            pass
    return {x: v for x, v in values.items() if v not in (TOP, BOT)}, trail


def test_flow():
    exact = {("a", "c"), ("b", "d")}
    coarse = set(product({x for x, _ in exact}, {y for _, y in exact}))
    assert coarse - exact == {("a", "d"), ("b", "c")}
    names = ("p.a", "q.b", "r.c", "u.d")
    for seed in [3, 4, BOT]:
        graph = [('r.c', ('q.b',), lambda b: b * 2),
                 ('q.b', ('p.a',), lambda a: a + 1),
                 ('p.a', ('q.b',), lambda b: b - 1),
                 ('p.a', (), lambda: 3),
                 ('u.d', ('u.d',), lambda d: d),
                 ('q.b', (), lambda: seed)]
        expect = {"p.a": 3, "q.b": 4, "r.c": 8} if seed == 4 else {}
        for order in permutations(graph):
            found, trace = propagate(names, order)
            assert found == expect == propagate(names, order, False)[0]
        print("seed:", seed, propagate(names, graph))
    for n in (0, 1, 1000):
        data = [i % 13 for i in range(1000)]
        total = 17
        for i in range(n):
            total += data[i]
        assert total == 17 + sum(data[:n])
    print("inter: 2160 binding orders and layout checks passed")


if __name__ == "__main__":
    test_layout()
    test_flow()
