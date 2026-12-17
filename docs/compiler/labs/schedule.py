"""第 17 章　最早发射、列表调度、踪迹与流水内核。Python 3.9+。"""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from heapq import heappop, heappush


def graph(delays, edges):
    out = {x: {} for x in delays}
    for u, v, gap in edges:
        assert gap > 0 and v in delays
        out[u][v] = max(gap, out[u].get(v, 0))
    return out


def check(delays, edges, start, lanes, caps):
    assert set(delays) == set(start) and min(start.values()) == 1
    for u, v, gap in edges:
        assert start[v] >= start[u] + gap, (u, v, gap)
    for (slot, lane), n in Counter((start[u], lanes[u]) for u in start).items():
        assert n <= caps[lane], slot
    return max(start[u] + d - 1 for u, d in delays.items())


def schedule(delays, edges, lanes, caps, reverse=False):
    """每个操作仅属一类，完全流水，边距为正。相同优先级按输入次序。"""
    out = graph(delays, edges)

    @lru_cache(None)
    def height(u):
        return max([delays[u]] + [gap + height(v) for v, gap in out[u].items()])

    priority = {u: (-height(u), i, u) for i, u in enumerate(delays)}
    # 反向图保留原边距，仍用正向图计算的高度。
    adj = graph(delays, [(v, u, w) for u, v, w in edges]) if reverse else out
    need = Counter(v for u in adj for v in adj[u])
    ready = defaultdict(list)
    for u in delays:
        if not need[u]:
            heappush(ready[lanes[u]], priority[u])
    events = defaultdict(list)
    start = {}
    t = 1
    while len(start) < len(delays):
        for v in events.pop(t, []):
            need[v] -= 1
            if not need[v]:
                heappush(ready[lanes[v]], priority[v])
        for lane, capacity in caps.items():
            for _ in range(capacity):
                if not ready[lane]:
                    break
                u = heappop(ready[lane])[-1]
                start[u] = t
                for v, w in adj[u].items():
                    events[t + w].append(v)
        if not events and not any(ready.values()):
            assert len(start) == len(delays), "unreachable operations"
        t += 1
    if reverse:
        start = {u: t - s for u, s in start.items()}
    return start, check(delays, edges, start, lanes, caps)


def single(delays, chains, expected):
    """用所有拓扑序作独立对照。单发射、全长数据边、无额外出口约束。"""
    edges = [(u, v, delays[u]) for c in chains for u, v in zip(c, c[1:])]
    lanes = dict.fromkeys(delays, 'U')
    result, length = schedule(delays, edges, lanes, {'U': 1})
    pred = {v: {x for x, y, w in edges if y == v} for v in delays}

    def orders(starts, next_cycle):
        if len(starts) == len(delays):
            yield check(delays, edges, starts, lanes, {'U': 1}), ''.join(starts)
            return
        for v in delays:
            if v not in starts and pred[v] <= starts.keys():
                t = max([next_cycle] + [starts[u] + delays[u] for u in pred[v]])
                yield from orders({**starts, v: t}, t + 1)

    results = list(orders({}, 1))
    assert length == min(results)[0] == expected
    print("single", result, length, "orders", len(results), "min", min(results))
    return dict((order, n) for n, order in results)


def go():
    delay = dict.fromkeys("1X234", 1)
    delay.update(dict.fromkeys("ABCD", 2))
    delay["I"] = 1
    delay.update(dict.fromkeys("pqrst", 4))
    delay.update(CMP=1, BR=1)
    pairs = list(zip("1234XXX", "ABCDABC"))
    pairs.extend(zip("ABCDI", "pqrst"))
    pairs.extend((x, "BR") for x in ["p", "q", "r", "s", "t", "CMP"])
    edges = [(x, y, delay[x]) for x, y in pairs]
    lanes = {x: "M" if x in "pqrst" else "I" for x in delay}
    for direction, n, first in [(False, 13, 5), (True, 12, 4)]:
        s, length = schedule(delay, edges, lanes, {"M": 1, "I": 2}, direction)
        assert length == n and min(s[x] for x in "pqrst") == first
        print("backward" if direction else "forward", length, sorted(s.items(), key=lambda p: p[1]))


def traces(weights, closing):
    """教材的选边法。去掉给定回边后须无环，同频选字典序小的边。"""
    used = set()
    result = []
    while True:
        path = []
        while True:
            eligible = [(a, b) for a, b in weights
                        if (a, b) not in closing and not {a, b} <= used
                        and (not path or (b == path[0] and a not in path)
                             or (a == path[-1] and b not in path))]
            if not eligible:
                break
            a, b = min(eligible, key=lambda x: (-weights[x], x))
            if not path:
                path = [a, b]
            elif b == path[0]:
                path.insert(0, a)
            else:
                path.append(b)
        if not path:
            return result
        used.update(path)
        result.append(path)


def profiles():
    book = {(0, 1): 8, (1, 2): 5, (1, 4): 3, (2, 3): 5,
            (4, 3): 10, (0, 5): 7, (5, 4): 7, (5, 6): 70,
            (6, 7): 55, (6, 9): 15, (7, 8): 55, (9, 8): 15, (8, 5): 70}
    assert traces(book, {(8, 5)}) == [[0, 5, 6, 7, 8], [6, 9, 8], [5, 4, 3], [0, 1, 2, 3]]
    ex = {(0, 1): 15, (0, 5): 20, (1, 2): 5, (1, 3): 10, (2, 4): 5,
          (3, 4): 10, (5, 6): 250, (5, 7): 750, (6, 8): 250, (7, 8): 750,
          (8, 9): 520, (8, 10): 480, (9, 11): 520, (10, 11): 480, (11, 5): 980}
    seq = traces(ex, {(11, 5)})
    assert seq == [[0, 5, 7, 8, 9, 11], [5, 6, 8, 10, 11], [0, 1, 3, 4], [1, 2, 4]]
    print("traces", seq)
    for joint in range(251):
        assert joint + (250 - joint) + (520 - joint) + (230 + joint) == 1000


def kernels(size, mode):
    """用绝对周期执行两个循环。寄存器先读后写，访存记录地址及提交时刻。"""
    assert mode in (4, 5)
    x = [i * 7 - 17 for i in range(size)]
    y = [i * i - 13 for i in range(size)]
    reference = [a * b for a, b in zip(x, y)]
    if size < 2:                  # 独立的短循环路径
        return [x[i] * y[i] for i in range(size)]
    pending = defaultdict(list)
    busy = set()
    issued = Counter()
    regs = {"px": 0, "py": 0, "pz": 0, "offset": 0}
    stores, result = [], {}
    reads = Counter()
    t = 0

    def tick(*bundle):
        nonlocal t
        for target, value in pending.pop(t, []):
            if type(target) is int:
                assert target not in result
                result[target] = value
            else:
                regs[target] = value
        assert len(bundle) <= 2
        for unit, op in enumerate(bundle):
            if op == "-":
                continue
            if op in ("X", "Y", "S"):
                assert unit == 0
            issued[op] += 1
            if op in ("X", "Y"):
                addr = regs["offset" if mode == 4 else "p" + op.lower()]
                assert addr % 4 == 0 and 0 <= addr < 4 * size
                reads[op, addr // 4] += 1
                key, val, d = op, (x if op == "X" else y)[addr // 4], 3
            elif op == "M":
                key, val, d = "product", regs["X"] * regs["Y"], 2
            elif op == "S":
                addr = regs["offset"] - 4 if mode == 4 else regs["pz"]
                assert addr % 4 == 0 and 0 <= addr < 4 * size
                stores.append(addr // 4)
                key, val, d = addr // 4, regs["product"], 3
            elif op == "cmp":
                condition = (regs["offset"] <= 4 * (size - 2) if mode == 4
                             else regs["px"] <= 4 * (size - 1))
                key, val, d = "cc", condition, 1
            elif op == "br":
                assert "cc" in regs
                continue
            else:
                assert op in ("px", "py", "pz", "offset")
                key, val, d = op, regs[op] + 4, 1
            assert (key, t + d) not in busy
            busy.add((key, t + d))
            pending[t + d].append((key, val))
        t += 1

    if mode == 5:                 # 常量装入已折到初态，保留序言时刻
        tick()
        tick("X")
        tick("Y", "px")
        tick("-", "py")
        tick()
        tick("M")
    else:                         # 已经准备好 x、y、z-4 与界限
        tick("X")
        tick("Y")
        tick("offset")
        tick()

    for j in range(1, size):
        assert t == (6 if mode == 5 else 4) + (j - 1) * mode
        if mode == 5:
            tick("X", "px")
            tick("Y", "py")
            tick("cmp")
            tick("S", "pz")
            tick("br", "M")
        else:
            tick("X", "M")
            tick("Y", "cmp")
            tick("S", "offset")
            tick("br")
        assert regs["cc"] == (j < size - 1)
        if not regs["cc"]:
            break
    if mode == 5:
        tick()
        tick("S")
    else:
        tick("M")
        tick()
        tick("S")
    last_issue = t
    while pending:
        tick()
    assert reads == Counter(product("XY", range(size)))
    assert stores == list(range(size))
    assert issued["M"] == size and issued["br"] == size - 1
    actual = [result[i] for i in range(size)]
    assert actual == reference
    if size == 200:
        print("II", mode, "products", len(actual), "branch", issued["br"],
              "elapsed through last store issue", last_issue, "completion", t - 1)
    return actual


def main():
    seq = single(dict(zip("abcdefghi", [1, 3, 3, 1, 3, 3, 2, 1, 3])),
                 ["abch", "defgh", "hi"], 13)
    assert seq["abcdefghi"] == 18 and seq["deabfcghi"] == 13
    seq = single(dict(zip("abcdefghi", [3, 1, 3, 2, 3, 2, 3, 2, 3])),
                 ["abdfhi", "cd", "ef", "gh"], 13)
    assert seq["abcdefghi"] == 20 and seq["acebdgfhi"] == 13
    # 一条序列化短边和一条全延迟边。
    d = {"load": 3, "store": 3, "read": 3}
    edges = [("load", "store", 1), ("store", "read", 3)]
    start, n = schedule(d, edges, dict.fromkeys(d, "M"), {"M": 1})
    assert start == {"load": 1, "store": 2, "read": 5} and n == 7
    go()
    profiles()
    for size in range(257):
        assert kernels(size, 5) == kernels(size, 4)
    print("OK: 2 single-issue graphs, memory gaps, go, traces, II=5/4 for n=0..256")


if __name__ == "__main__":
    main()
