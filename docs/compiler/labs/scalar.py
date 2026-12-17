"""第 14 章手算的独立核对。使用不可变的集合运算，方便观察每轮变化。"""
from collections import deque
from itertools import product


def mark(roots, deps):
    seen = set(roots)
    queue = deque(roots)
    while queue:
        for v in deps[queue.popleft()]:
            if v not in seen:
                seen.add(v)
                queue.append(v)
    return seen


def test_dead():
    # 输出依赖选择，选择还依赖由哪条边到达
    deps = {"read": [], "test": ["read"], "br": ["test"],
            "left": ["read"], "right": [],
            "phi": ["left", "right", "br"], "out": ["phi"],
            "dead1": ["dead2"], "dead2": ["dead1"]}
    live = mark(["out", "read"], deps)
    assert set(deps) - live == {"dead1", "dead2"}
    closed = []
    for flags in product([False, True], repeat=len(deps)):
        s = {v for v, flag in zip(deps, flags) if flag}
        if s == {"read", "out"} | {v for u in s for v in deps[u]}:
            closed.append(s)
    assert len(closed) == 2 and live == set.intersection(*closed)
    print("fixed points:", sorted(map(len, closed)))


def meet(sets, universe):
    value = set(universe)
    for s in sets:
        value.intersection_update(s)
    return value


def fixed(nodes, initial, update):
    result = {b: set(initial) for b in nodes}
    while True:
        nxt = {b: update(result, b) for b in nodes}
        if result == nxt:
            return result
        result = nxt


def lcm(g, ue, de, kill, universe, low=False):
    start, end = min(g), max(g)
    edges = [(i, j) for i in g for j in g[i]]
    preds = {j: [p for p, q in edges if j == q] for j in g}
    assert not preds[start] and not g[end]

    def avail(out, b):
        before = set() if b == start else meet((out[i] for i in preds[b]), universe)
        return de[b] | (before - kill[b])

    def ant_out(ins, b):
        return set() if b == end else meet((ins[j] for j in g[b]), universe)

    def ant(ins, b):
        return ue[b] | (ant_out(ins, b) - kill[b])

    av = fixed(g, universe, avail)
    ai = fixed(g, universe, ant)
    ao = {b: ant_out(ai, b) for b in g}
    early = {}
    for i, j in edges:
        limit = universe if i == start else kill[i] | (universe - ao[i])
        early[i, j] = (ai[j] - av[i]) & limit

    def later(ins, i, j):
        return early[i, j] | (ins[i] - ue[i])

    def delay(ins, b):
        if b == start:
            return set()
        return meet((later(ins, p, b) for p in preds[b]), universe)

    li = fixed(g, set() if low else universe, delay)
    la = {(i, j): later(li, i, j) for i, j in edges}
    insert = {(i, j): la[i, j] - li[j] for i, j in edges}
    delete = {b: ue[b] - li[b] if b != start else set() for b in g}
    return av, ai, ao, early, li, la, insert, delete


def test_lcm():
    g = {1: [2, 3], 2: [2, 3], 3: []}
    ue = {1: {10, 11}, 2: {13, 15, 16}, 3: set()}
    de = {1: {10, 11, 12}, 2: {14, 15, 16}, 3: set()}
    kill = {1: {12, 13, 14}, 2: {12, 13, 14}, 3: set()}
    result = lcm(g, ue, de, kill, set(range(10, 17)))
    av, ai, ao, early, li, la, ins, rem = result
    assert av == {1: {10, 11, 12}, 2: {10, 11, 14, 15, 16}, 3: {10, 11}}
    assert ai == ue and not any(ao.values())
    assert early == la == {(1, 2): {13, 15, 16}, (1, 3): set(),
                           (2, 2): {13}, (2, 3): set()}
    assert li == {1: set(), 2: {13}, 3: set()}
    assert {e: s for e, s in ins.items() if s} == {(1, 2): {15, 16}}
    assert {b: s for b, s in rem.items() if s} == {2: {15, 16}}
    for key, info in zip("av ai ao early li la insert delete".split(), result):
        print(key, info)

    # 菱形左边算过 e，右边没有，汇合点再次求值。
    dag = {0: [1, 2], 1: [3], 2: [3], 3: [4], 4: []}
    use = {i: ({1} if i in (1, 3) else set()) for i in dag}
    none = {b: set() for b in dag}
    ins, rem = lcm(dag, use, use, none, {1})[-2:]
    # 最早位置在入口出边，沿缺值的右路推迟到汇合点之前
    print("diamond:", ins, rem)
    assert [e for e in ins if ins[e]] == [(2, 3)]
    assert [b for b in rem if rem[b]] == [3]

    # 入口 -> 空自环头 -> 唯一求值 -> 出口，检查 LaterIn 的两种初值。
    loop = {0: [1], 1: [1, 2], 2: [3], 3: []}
    use = {i: ({1} if i == 2 else set()) for i in loop}
    none = {b: set() for b in loop}
    for low in (False, True):
        li, la, ins, rem = lcm(loop, use, use, none, {1}, low)[4:]
        assert li[1] == li[2] == (set() if low else {1})
        assert bool(ins[0, 1]) == bool(rem[2]) == low
        print("bottom" if low else "top", li)


def run_loop(a, b, c, n, old, moved):
    i, x, muls = 1, old, 0
    if i <= n:
        if moved:
            t = a + b * c
            muls += 1
        while True:
            if not moved:
                t = a + b * c
                muls += 1
            x = t
            i += 1
            if i > n:
                break
    return (x, i), muls


def test_loop():
    cases = 0
    for args in product(range(-2, 3), range(-2, 3), range(-2, 3),
                        range(-2, 9), (-7, 0, 13)):
        before, old = run_loop(*args, False)
        after, new = run_loop(*args, True)
        n = args[3]
        assert before == after
        assert old == max(0, n) and new == int(n > 0)
        cases += 1
    assert cases == 4125
    print("loop cases:", cases)


def dvnt_example(order, changed):
    # 作用域表按支配树传递。VN 按 SSA 名全局保存，φ 记录沿边收到的输入。
    vn = {"a": "a", "b": "b", "c": "c"}
    slots = {}
    emitted = []

    def visit(b, prior):
        table = prior.copy()

        def add(out, x, y):
            key = ("+", *sorted((vn[x], vn[y])))
            if key not in table:
                table[key] = out
                emitted.append(out)
            vn[out] = table[key]

        if b == "entry":
            add("t", "a", "b")
            for child in order:
                visit(child, table)
        elif b in ("L", "R"):
            vn[b] = "c" if changed and b == "R" else "a"
            add("only" + b, "b", "c")
            slots[b] = vn[b]
        else:
            vals = [slots.get(p, p) for p in ("L", "R")]
            vn["phi"] = vals[0] if vals[0] == vals[1] else "phi"
            add("j1", "b", "a")
            add("j2", "phi", "b")
            add("j3", "b", "c")
    visit("entry", {})
    assert "onlyL" in emitted and "onlyR" in emitted and "j3" in emitted
    assert "j1" not in emitted and vn["j1"] == "t"
    return vn["j2"], slots


def mul_shift(x, k, bits):
    mask = (1 << bits) - 1
    r = 0
    for j in range(k.bit_length() - 1, -1, -1):
        r = ((r << 1) + (x if (k >> j) & 1 else 0)) & mask
    return r


def test_special():
    for x, k in product(range(256), repeat=2):
        assert mul_shift(x, k, 8) == (x * k) % 256
    print("8-bit products:", 256**2)

    def recursive(n, a, b):
        return a if n == 0 else recursive(n - 1, b, a + b)

    for n, a, b in product(range(11), range(-3, 4), range(-3, 4)):
        expect = recursive(n, a, b)
        while n:
            n, a, b = n - 1, b, a + b
        assert a == expect

    def simulate(alias, promoted):
        mem = [2, 5]
        q = 0 if alias else 1
        if promoted:
            t = mem[0] + 1
            got = mem[q]
            mem[0] = t
        else:
            mem[0] += 1
            got = mem[q]
        return got, mem

    assert simulate(False, True) == simulate(False, False)
    assert simulate(True, True)[0] == 2 and simulate(True, False)[0] == 3
    assert dvnt_example("LRJ", False) == ("t", {"L": "a", "R": "a"})
    assert dvnt_example("LRJ", True)[0] == "j2"
    assert dvnt_example("JRL", False) == ("j2", {"L": "a", "R": "a"})

    def execute(n, x, y, split):
        data = list(range(n))
        out = []
        if split and n > 0:
            factor = x if x > y else y
            out = [z * factor for z in data]
        elif not split:
            for z in data:
                out.append(z * (x if x > y else y))
        return out

    for args in product(range(-1, 8), range(-4, 5), range(-4, 5)):
        assert execute(*args, False) == execute(*args, True)


if __name__ == "__main__":
    test_dead()
    test_lcm()
    test_loop()
    test_special()
    print("Chapter 14 checks passed.")
