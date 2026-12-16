"""第 11 章。Python 3.9+，标准库。不要关闭 assert。"""
from itertools import product


def reverse(graph):
    rev = [[] for _ in graph]
    for b, children in enumerate(graph):
        for c in children:
            rev[c].append(b)
    return rev


def orders(graph, start=0):
    seen, before, after = set(), [], []

    def dfs(b):
        seen.add(b)
        before.append(b)
        for c in sorted(graph[b]):
            if c not in seen:
                dfs(c)
        after.append(b)
    dfs(start)
    return before[::-1], after[::-1]


def solve(neighbors, order, gen, kill, universe=None, boundary=None):
    # 每个 X[b] 都是从 neighbors[b] 合流而来的事实。
    # universe=None 选并集与空集初值，否则选交集与全集初值。
    boundary = boundary or {}
    initial = set() if universe is None else set(universe)
    x = [set(boundary.get(i, initial)) for i in range(len(neighbors))]
    history = [x.copy()]
    assert sorted(order) == list(range(len(neighbors)))
    while True:
        for b in order:
            if b in boundary:
                continue
            v = initial.copy()
            for p in neighbors[b]:
                effect = set(gen[p]) | (x[p] - set(kill[p]))
                if universe is None:
                    v |= effect
                else:
                    v &= effect
            x[b] = v
        history.append(x.copy())
        if history[-1] == history[-2]:
            return history


def dominance(graph, order):
    # 储存严格支配集，来自前驱 p 的贡献为 strict[p] 加上 p 自己。
    nodes = set(range(len(graph)))
    history = solve(reverse(graph), order, [{i} for i in nodes],
                    [set() for _ in nodes], nodes, {0: set()})
    return [[s | {i} for i, s in enumerate(step)] for step in history]


def immediate(graph, order):
    pred = reverse(graph)
    pos = {x: i for i, x in enumerate(order)}
    parent = [0] + [None]*(len(graph)-1)
    history = [parent.copy()]

    def common(x, y):
        while x != y:
            if pos[x] > pos[y]:
                x = parent[x]
            else:
                y = parent[y]
        return x

    while True:
        for b in order[1:]:
            ready = [p for p in pred[b] if parent[p] is not None]
            a = min(ready, key=pos.get)
            for p in ready:
                a = common(a, p)
            parent[b] = a
        history.append(parent.copy())
        if history[-1] == history[-2]:
            return history


def by_deletion(graph):
    # 去掉一个点，若从 0 再也到不了 b，这个点就支配 b。
    nodes = set(range(len(graph)))
    result = [set() for _ in graph]
    for avoid in nodes:
        seen, todo = set(), [0]
        while todo:
            b = todo.pop()
            if b == avoid or b in seen:
                continue
            seen.add(b)
            todo.extend(graph[b])
        for b in nodes - seen:
            result[b].add(avoid)
    return result


def reduce_graph(graph):
    edges = {(i, j) for i, adj in enumerate(graph) for j in adj}
    nodes, trace = set(range(len(graph))), []
    while True:
        for i in sorted(nodes):
            if (i, i) in edges:
                edges.remove((i, i))
                trace.append((i,))
                break
            ps = {p for p, q in edges if q == i}
            if i and len(ps) == 1:
                p = ps.pop()
                nodes.remove(i)
                edges.remove((p, i))
                edges = {(p if u == i else u, v) for u, v in edges}
                trace.append((p, i))
                break
        else:
            return nodes, trace


def cycles_have_header(graph, dom):
    # 每个简单环只从编号最小的点开始枚举。
    def explore(start, path):
        for y in graph[path[-1]]:
            if y == start:
                if not any(all(h in dom[x] for x in path) for h in path):
                    return False
            elif y > start and y not in path:
                if not explore(start, path+[y]):
                    return False
        return True
    return all(explore(s, [s]) for s in range(len(graph)))


def check_graphs():
    checked = reducible = quick_bad = 0
    # 4 个点，不向入口连边，无自环。允许互相连边。
    arcs = [(i, j) for i in range(4) for j in range(1, 4) if i != j]
    for bits in product((0, 1), repeat=len(arcs)):
        graph = [[] for _ in range(4)]
        for (i, j), bit in zip(arcs, bits):
            if bit:
                graph[i].append(j)
        rpo = orders(graph)[1]
        if len(rpo) < 4:
            continue
        ref = by_deletion(graph)
        assert dominance(graph, rpo)[-1] == ref
        ok = reduce_graph(graph)[0] == {0}
        assert cycles_have_header(graph, ref) == ok
        for order in [rpo, opposite_order(graph)]:
            history = immediate(graph, order)
            p = history[-1]
            for x in range(1, 4):
                assert ref[x] - {x} == ref[p[x]]
            if ok:
                assert len(history) == 3
        checked += 1
        reducible += ok
        quick_bad += not ok and len(immediate(graph, rpo)) == 3
    print("reachable graphs, reducible, irreducible but two sweeps:", checked, reducible, quick_bad)


def opposite_order(graph):
    # 重标号后利用 orders 的升序遍历，得到按原编号降序访问孩子的 RPO。
    n = len(graph)
    relabeled = [[n-1-v for v in graph[i]] for i in reversed(range(n))]
    return [n-1-v for v in orders(relabeled, n-1)[1]]


def by_search(graph, gen, kill):
    # 从每个块出口分别出发。遇到入口使用则成功，遇到覆盖就不再前进。
    result = [set() for _ in graph]
    for x in set().union(*map(set, gen)):
        for origin in range(len(graph)):
            work, seen = list(graph[origin]), set()
            while work:
                b = work.pop()
                if b in seen:
                    continue
                seen.add(b)
                if x in gen[b]:
                    result[origin].add(x)
                    break
                if x not in kill[b]:
                    work.extend(graph[b])
    return result


def show(history):
    for i, row in enumerate(history):
        print(i, " ".join("".join(map(str, sorted(x))) or "-" for x in row))


def live(graph, gen, kill, order):
    history = solve(graph, order, gen, kill)
    assert history[-1] == by_search(graph, gen, kill)
    show(history)
    return history


def backwards(code, out):
    # 单字符 a..f 表示输入，1..9 表示临时值，右端常量不参加。
    history = [set(out)]
    for dst, uses in reversed(code):
        history.append((history[-1] - {dst}) | set(uses))
    return history[::-1]


NINE = [(1,), (2, 5), (3,), (1, 4), (), (6, 8), (7,), (3,), (7,)]
SIX = [(1, 5), (2,), (3,), (2, 4), (3,), (3, 4)]
EIGHT = [(1,), (2, 3), (), (4, 6), (5,), (1, 2), (5, 7), (5,)]
FIVE = [(1,), (2, 3), (3,), (1, 4), ()]


def traces():
    rpo = orders(NINE)[1]
    rev_order = orders(reverse(NINE), 4)[1]
    print("orders", rpo, rev_order)
    for g, order in [(NINE, range(9)), (NINE, rpo), (SIX, [0, 5, 1, 2, 3, 4]),
                     (SIX, [4, 2, 1, 5, 3, 0])]:
        h = dominance(g, order)
        assert h[-1] == by_deletion(g)
        show(h)
    print("idom")
    for g, order in [(NINE, rpo), (SIX, [0, 1, 5, 4, 3, 2])]:
        print(immediate(g, order))
    print("live")
    for order in [range(5), reversed(range(5))]:
        live(FIVE, ["", "i", "", "is", "s"], ["i", "", "s", "is", ""], list(order))
    for order in [rpo, rev_order]:
        live(NINE, ["", "", "", "abcdi", "", "", "", "", ""],
             ["i", "ac", "bcd", "iyz", "", "ad", "d", "b", "c"], order)
    live(EIGHT, ["abd", "abe", "abcf", "bc", "abd", "bcf", "ab", "defg"],
         ["bcfm", "ab", "abg", "bf", "de", "cg", "eg", "bd"], range(8))
    for rhs, out in [(["ab", "1c", "2d", "ba", "3e", "4f", "ab", "47", "86"], "39"),
                     (["ab", "1", "2c", "3", "4d", "5", "4e", "6f", "1"], "789")]:
        show([backwards(list(zip("123456789", rhs)), out)])
    # 无读无写的自环。两种不动点都有方程依据，却只有空集有路径依据。
    assert solve([(0,)], [0], [""], [""])[-1] == [set()]
    assert solve([(0,)], [0], [""], [""], {"x"})[-1] == [{"x"}]


def extra():
    a = [(1, 6), (2,), (3,), (2, 4), (5,), (), (7, 10), (8,), (6, 9), (5,), (8,)]
    b = [(1,), (2,), (3, 6), (2, 4), (3, 5), (4,), (2, 7), (6, 8), (7,)]
    for g, end in [(a, 5), (b, 5), (b, 8)]:
        print("rev-pre, RPO, reverse graph (rev-pre, RPO)", orders(g), orders(reverse(g), end))
    cases = [[(1, 4), (2, 3), (0,), (0,), (2, 3)],
             [(1, 4), (2, 3), (1,), (4,), (2, 3)],
             [(1,), (2,), (0, 3), (1, 4), (0, 1)],
             [(1, 4), (2,), (3,), (4,), (2,)]]
    for g in [NINE, SIX] + cases:
        print(reduce_graph(g))
        assert cycles_have_header(g, by_deletion(g)) == (reduce_graph(g)[0] == {0})
    # 简单菱形。两臂产生同一表达式 e 和不同定义点 l,r。
    g = [(1, 2), (3,), (3,), ()]
    assert solve(reverse(g), range(4), ["", "l", "r", ""], ["", "lr", "lr", ""])[-1][3] == set("lr")
    gen, kill = ["", "e", "e", ""], [""]*4
    assert solve(reverse(g), range(4), gen, kill, {"e"}, {0: set()})[-1][3] == {"e"}
    assert solve(g, range(4), gen, kill, {"e"}, {3: set()})[-1][0] == {"e"}


if __name__ == "__main__":
    traces()
    extra()
    check_graphs()
    print("Chapter 11 checks passed.")
